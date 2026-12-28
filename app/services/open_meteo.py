from __future__ import annotations
import asyncio, random
from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo
import httpx
from app.config import get_settings
HOURLY = ["temperature_2m","rain","snowfall","freezing_level_height","wind_speed_10m","wind_gusts_10m"]
MODELS = ["ecmwf_ifs025","gfs_seamless","icon_seamless"]
@dataclass
class ForecastPoint:
    forecast_time: datetime; temperature_c: float|None; snowfall_cm: float|None
    rain_mm: float|None; freezing_level_m: float|None; wind_speed_kmh: float|None; wind_gust_kmh: float|None
def _get(v,k,i):
    seq=v.get(k) or []
    return seq[i] if i < len(seq) else None
_pace_lock=asyncio.Lock(); _last_request=[0.0]
async def _pace():
    import time
    async with _pace_lock:
        wait=get_settings().request_pacing_seconds-(time.monotonic()-_last_request[0])
        if wait>0: await asyncio.sleep(wait)
        _last_request[0]=time.monotonic()
async def _get_json(client, params):
    s=get_settings(); last=None
    for attempt in range(s.max_retries):
        try:
            await _pace()
            r=await client.get(s.effective_open_meteo_url, params=params)
            if r.status_code==429 or r.status_code>=500:
                wait=float(r.headers.get("Retry-After", 0) or 0) or min(30, 2**attempt*2)
                await asyncio.sleep(wait+random.uniform(0,1)); last=httpx.HTTPStatusError(f"HTTP {r.status_code}",request=r.request,response=r); continue
            r.raise_for_status(); return r.json()
        except (httpx.TimeoutException, httpx.TransportError) as e:
            last=e; await asyncio.sleep(min(30,2**attempt*2)+random.uniform(0,1))
    raise last or RuntimeError("Open-Meteo request failed")
def _base_params(resort):
    s=get_settings()
    p={"latitude":resort.latitude,"longitude":resort.longitude,"elevation":resort.forecast_elevation_m,
       "timezone":resort.timezone,"forecast_days":s.forecast_days,"temperature_unit":"celsius",
       "wind_speed_unit":"kmh","precipitation_unit":"mm"}
    if s.open_meteo_api_key: p["apikey"]=s.open_meteo_api_key
    return p
async def fetch_resort_forecast(client, resort) -> list[ForecastPoint]:
    payload=await _get_json(client,{**_base_params(resort),"hourly":",".join(HOURLY)})
    h=payload.get("hourly") or {}; times=h.get("time") or []
    if not times: raise ValueError(f"No hourly data for {resort.slug}")
    tz=ZoneInfo(resort.timezone); pts=[]
    for i,ts in enumerate(times):
        pts.append(ForecastPoint(datetime.fromisoformat(ts).replace(tzinfo=tz),
            _get(h,"temperature_2m",i),_get(h,"snowfall",i),_get(h,"rain",i),
            _get(h,"freezing_level_height",i),_get(h,"wind_speed_10m",i),_get(h,"wind_gusts_10m",i)))
    return pts
async def fetch_model_snow_totals(client, resort) -> list[float]:
    """7-day snowfall total per model, for agreement-based confidence. Best-effort."""
    try:
        payload=await _get_json(client,{**_base_params(resort),"daily":"snowfall_sum","models":",".join(MODELS)})
    except Exception:
        return []
    d=payload.get("daily") or {}; totals=[]
    for m in MODELS:
        seq=d.get(f"snowfall_sum_{m}") or d.get("snowfall_sum") or []
        vals=[v for v in seq if v is not None]
        if vals: totals.append(round(sum(vals),1))
    return totals
