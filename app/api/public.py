from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session, joinedload
from app.config import get_settings
from app.database import get_db
from app.models import ForecastRun, Resort, ResortSummary
from app.schemas import DashboardOut, ResortOut, ResortSummaryOut
router=APIRouter(prefix="/api/v1",tags=["public"])
COUNTRIES={"AU":"australia","NZ":"new_zealand","JP":"japan","CA":"canada","US":"usa"}
def latest_successful_run(db):
    run=db.query(ForecastRun).filter(ForecastRun.status=="success").order_by(ForecastRun.retrieved_at.desc()).first()
    if not run: raise HTTPException(503,"Forecast temporarily unavailable")
    return run
def to_out(s):
    return ResortSummaryOut(resort=ResortOut.model_validate(s.resort),
        **{k:getattr(s,k) for k in ("snowfall_24h_cm","snowfall_72h_cm","snowfall_7d_cm","rain_7d_mm",
        "max_wind_kmh","max_gust_kmh","avg_temperature_c","min_temperature_c","avg_freezing_level_m",
        "powder_index","snow_score","powder_alert_level","best_day","confidence","confidence_label")})
def _cache(response): response.headers["Cache-Control"]="public, max-age=900"
@router.get("/health")
def health(db:Session=Depends(get_db)):
    run=db.query(ForecastRun).filter(ForecastRun.status=="success").order_by(ForecastRun.retrieved_at.desc()).first()
    return {"status":"ok","service":"flight-storm-watch",
            "last_successful_run":run.retrieved_at.isoformat() if run else None}
@router.get("/resorts",response_model=list[ResortOut])
def resorts(response:Response,country:str|None=Query(default=None,pattern="^(AU|NZ|JP|CA|US)$"),db:Session=Depends(get_db)):
    _cache(response); q=db.query(Resort).filter(Resort.is_active.is_(True))
    if country: q=q.filter(Resort.country==country)
    return q.order_by(Resort.country,Resort.name).all()
@router.get("/rankings",response_model=list[ResortSummaryOut])
def rankings(response:Response,country:str=Query(pattern="^(AU|NZ|JP|CA|US)$"),limit:int=Query(20,ge=1,le=100),db:Session=Depends(get_db)):
    _cache(response); run=latest_successful_run(db)
    rows=(db.query(ResortSummary).options(joinedload(ResortSummary.resort)).join(Resort)
        .filter(ResortSummary.forecast_run_id==run.id,Resort.country==country,Resort.is_active.is_(True))
        .order_by(ResortSummary.snowfall_7d_cm.desc(),ResortSummary.powder_index.desc()).limit(limit).all())
    return [to_out(x) for x in rows]
def build_dashboard(db) -> DashboardOut:
    run=latest_successful_run(db)
    rows=db.query(ResortSummary).options(joinedload(ResortSummary.resort)).filter(ResortSummary.forecast_run_id==run.id).all()
    ranked=sorted(rows,key=lambda x:(x.snowfall_7d_cm,x.powder_index),reverse=True)
    by={v:[to_out(x) for x in ranked if x.resort.country==k] for k,v in COUNTRIES.items()}
    alerts=[to_out(x) for x in ranked if x.powder_alert_level in {"Powder Alert","Major Storm","Epic Storm Cycle"}]
    top=to_out(ranked[0]) if ranked else None
    top_idx=to_out(max(rows,key=lambda x:x.powder_index)) if rows else None
    max_snow=ranked[0].snowfall_7d_cm if ranked else 0
    updated=run.retrieved_at if run.retrieved_at.tzinfo else run.retrieved_at.replace(tzinfo=timezone.utc)
    stale=(datetime.now(timezone.utc)-updated).total_seconds()>get_settings().stale_after_hours*3600
    return DashboardOut(generated_at=datetime.now(timezone.utc),forecast_run_id=run.id,last_updated=updated,
        stale=stale,attribution="Weather data: Open-Meteo (CC BY 4.0). Indicative forecast only — check official resort reports.",
        biggest_forecast=top,top_powder_index=top_idx,powder_alert_count=len(alerts),
        overall_storm_risk="HIGH" if max_snow>=70 else "MODERATE" if max_snow>=30 else "LOW",
        powder_alerts=alerts,flight_pick=top_idx,**by)
@router.get("/dashboard",response_model=DashboardOut)
def dashboard(response:Response,db:Session=Depends(get_db)):
    _cache(response); return build_dashboard(db)
