"""Static-pipeline core: fetch + compute for all resorts, no database/server.

Used by scripts/export_static.py (GitHub Actions). Complete-run semantics:
raises unless EVERY resort succeeds, so a partial run never replaces the
previous good JSON.
"""
from __future__ import annotations
import asyncio, json
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
import httpx
from app.config import get_settings
from app.services.open_meteo import fetch_model_snow_totals, fetch_resort_forecast
from app.services.scoring import summarise

RESORTS = json.loads((Path(__file__).parent.parent / "resorts.json").read_text())
COUNTRIES = {"AU": "australia", "NZ": "new_zealand", "JP": "japan", "CA": "canada", "US": "usa"}
ATTRIBUTION = ("Weather data: Open-Meteo (CC BY 4.0). Indicative forecast only "
               "— check official resort reports.")


async def _one(client, sem, data):
    resort = SimpleNamespace(**data)
    async with sem:
        pts = await fetch_resort_forecast(client, resort)
        totals = (await fetch_model_snow_totals(client, resort)
                  if get_settings().multi_model_confidence else [])
    summary = summarise(pts, resort.base_elevation_m,
                        resort.forecast_elevation_m, totals)
    return {"resort": {k: data[k] for k in (
        "slug", "name", "country", "region", "timezone", "latitude",
        "longitude", "forecast_elevation_m", "base_elevation_m",
        "summit_elevation_m")}, **summary}


async def fetch_all() -> list[dict]:
    sem = asyncio.Semaphore(get_settings().max_concurrency)
    async with httpx.AsyncClient(timeout=get_settings().request_timeout_seconds) as client:
        results = await asyncio.gather(
            *[_one(client, sem, d) for d in RESORTS], return_exceptions=True)
    failures = [f"{RESORTS[i]['slug']}: {r}"
                for i, r in enumerate(results) if isinstance(r, Exception)]
    if failures:
        raise RuntimeError(
            f"Partial run refused ({len(results)-len(failures)}/"
            f"{len(results)} resorts): " + "; ".join(failures)[:2000])
    return list(results)


def build_payload(rows: list[dict], now: datetime | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    ranked = sorted(rows, key=lambda x: (x["snowfall_7d_cm"],
                                         x["powder_index"]), reverse=True)
    by = {v: [x for x in ranked if x["resort"]["country"] == k]
          for k, v in COUNTRIES.items()}
    alerts = [x for x in ranked if x["powder_alert_level"] in
              {"Powder Alert", "Major Storm", "Epic Storm Cycle"}]
    top = ranked[0] if ranked else None
    top_idx = max(rows, key=lambda x: x["powder_index"]) if rows else None
    max_snow = top["snowfall_7d_cm"] if top else 0
    s = get_settings()
    return {
        "generated_at": now.isoformat(),
        "last_updated": now.isoformat(),
        # Client computes staleness from last_updated; stale_after_hours is
        # the threshold (36h = 3 missed refreshes at twice-daily cadence).
        "stale": False,
        "stale_after_hours": s.stale_after_hours,
        "source": ("open-meteo-commercial" if s.open_meteo_api_key
                   else "open-meteo-free-evaluation"),
        "attribution": ATTRIBUTION,
        "biggest_forecast": top,
        "top_powder_index": top_idx,
        "powder_alert_count": len(alerts),
        "overall_storm_risk": ("HIGH" if max_snow >= 70 else
                               "MODERATE" if max_snow >= 30 else "LOW"),
        "powder_alerts": alerts,
        "flight_pick": top_idx,
        **by,
    }


def weekly_outlook_md(d: dict) -> str:
    updated = datetime.fromisoformat(d["last_updated"])
    lines = [f"# Snow Outlook — week of {updated:%d %B %Y}", "",
             f"Biggest forecast: **{d['biggest_forecast']['resort']['name']} "
             f"{d['biggest_forecast']['snowfall_7d_cm']:.0f} cm**. "
             f"Flight Pick: **{d['flight_pick']['resort']['name']}** "
             f"(Powder Index {d['flight_pick']['powder_index']}).", ""]
    for label, key in [("Japan", "japan"), ("Canada", "canada"), ("USA", "usa"),
                       ("Australia", "australia"),
                       ("New Zealand", "new_zealand")]:
        lines.append(f"## {label}")
        for x in d[key][:5]:
            lines.append(f"- {x['resort']['name']}: "
                         f"{x['snowfall_7d_cm']:.0f} cm / 7 days, "
                         f"Powder Index {x['powder_index']}, "
                         f"best day {x['best_day']}")
        lines.append("")
    lines.append(d["attribution"])
    return "\n".join(lines) + "\n"
