from __future__ import annotations
import asyncio, json, logging
from datetime import datetime, timedelta, timezone
from pathlib import Path
import httpx
from sqlalchemy import delete
from app.config import get_settings
from app.database import Base, SessionLocal, engine
from app.models import ForecastRun, HourlyForecast, Resort, ResortSummary
from app.services.open_meteo import fetch_model_snow_totals, fetch_resort_forecast
from app.services.scoring import summarise
log=logging.getLogger("stormwatch")
RESORTS=json.loads((Path(__file__).parent.parent/"resorts.json").read_text())
def seed_resorts(db):
    for data in RESORTS:
        r=db.query(Resort).filter(Resort.slug==data["slug"]).first()
        if r:
            for k,v in data.items(): setattr(r,k,v)
            r.is_active=True
        else: db.add(Resort(**data))
    # Deactivate resorts removed from config
    slugs={d["slug"] for d in RESORTS}
    for r in db.query(Resort).all():
        if r.slug not in slugs: r.is_active=False
    db.commit()
async def _one(client, sem, resort):
    async with sem:
        pts=await fetch_resort_forecast(client,resort)
        totals=await fetch_model_snow_totals(client,resort) if get_settings().multi_model_confidence else []
        return resort,pts,summarise(pts,resort.base_elevation_m,resort.forecast_elevation_m,totals)
async def run_forecast() -> ForecastRun:
    """Complete-run semantics: run is 'success' only if EVERY active resort
    succeeded; otherwise 'failed' and the previous successful run keeps serving."""
    Base.metadata.create_all(bind=engine)
    db=SessionLocal()
    try:
        seed_resorts(db)
        resorts=db.query(Resort).filter(Resort.is_active.is_(True)).all()
        run=ForecastRun(status="running",resorts_expected=len(resorts),
                        source="open-meteo-commercial" if get_settings().open_meteo_api_key else "open-meteo-free")
        db.add(run); db.commit(); db.refresh(run)
        sem=asyncio.Semaphore(get_settings().max_concurrency)
        async with httpx.AsyncClient(timeout=get_settings().request_timeout_seconds) as client:
            results=await asyncio.gather(*[_one(client,sem,r) for r in resorts],return_exceptions=True)
        failures=[f"{resorts[i].slug}: {r}" for i,r in enumerate(results) if isinstance(r,Exception)]
        ok=[r for r in results if not isinstance(r,Exception)]
        run.resorts_succeeded=len(ok)
        if failures:
            run.status="failed"; run.error_message="; ".join(failures)[:2000]; db.commit()
            log.error("Run %s FAILED (%s/%s): %s",run.id,len(ok),len(resorts),failures)
            return run
        for resort,pts,summary in ok:
            db.add(ResortSummary(forecast_run_id=run.id,resort_id=resort.id,**summary))
            db.add_all([HourlyForecast(forecast_run_id=run.id,resort_id=resort.id,forecast_time=p.forecast_time,
                temperature_c=p.temperature_c,snowfall_cm=p.snowfall_cm,rain_mm=p.rain_mm,
                freezing_level_m=p.freezing_level_m,wind_speed_kmh=p.wind_speed_kmh,wind_gust_kmh=p.wind_gust_kmh) for p in pts])
        run.status="success"; db.commit()
        _prune(db)
        log.info("Run %s success: %s resorts",run.id,len(ok))
        return run
    finally: db.close()
def _prune(db):
    cutoff=datetime.now(timezone.utc)-timedelta(days=get_settings().data_retention_days)
    old=[r.id for r in db.query(ForecastRun).filter(ForecastRun.retrieved_at<cutoff).all()]
    if old:
        db.execute(delete(HourlyForecast).where(HourlyForecast.forecast_run_id.in_(old)))
        db.execute(delete(ResortSummary).where(ResortSummary.forecast_run_id.in_(old)))
        db.execute(delete(ForecastRun).where(ForecastRun.id.in_(old))); db.commit()
