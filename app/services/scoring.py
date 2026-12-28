from __future__ import annotations
from collections import defaultdict
from statistics import mean, median, pstdev
from app.services.open_meteo import ForecastPoint
def clamp(v,lo,hi): return max(lo,min(hi,v))
def snowfall_points(cm):
    if cm<=0: return 0
    if cm<20: return cm/20*15
    if cm<40: return 15+(cm-20)/20*13
    if cm<70: return 28+(cm-40)/30*10
    if cm<100: return 38+(cm-70)/30*7
    return 45
def temperature_points(t):
    if t is None: return 8
    if -8<=t<=-2: return 20
    if -12<=t<-8 or -2<t<=0: return 16
    if -16<=t<-12 or 0<t<=2: return 10
    return 4
def wind_points(g):
    return 15 if g<=25 else 12 if g<=40 else 7 if g<=60 else 3 if g<=80 else 0
def freezing_points(level, base, forecast_elev):
    if level is None: return 5
    delta=level-(base or forecast_elev)
    return 10 if delta<=0 else 7 if delta<=300 else 4 if delta<=600 else 1
def alert_level(cm):
    return ("Epic Storm Cycle" if cm>=100 else "Major Storm" if cm>=70 else
            "Powder Alert" if cm>=40 else "Fresh Snow" if cm>=20 else "No Alert")
def confidence_from_models(totals, snow_7d):
    """Real confidence: agreement between weather models on 7-day snowfall."""
    if len(totals)>=2:
        med=median(totals); spread=pstdev(totals)
        rel=spread/max(med,5.0)  # relative disagreement, floored denominator
        conf=round(clamp(95-rel*90,25,95))
    else:
        conf=55  # single-model fallback, honestly moderate
    label="High" if conf>=75 else "Moderate" if conf>=50 else "Low"
    return conf,label
def summarise(points, base_elevation_m, forecast_elevation_m, model_totals=None):
    snow=[float(p.snowfall_cm or 0) for p in points]
    snow_24=round(sum(snow[:24]),1); snow_72=round(sum(snow[:72]),1); snow_7d=round(sum(snow[:168]),1)
    snow_hours=[p for p in points if (p.snowfall_cm or 0)>0]
    # Temperature/wind during snowfall hours (fallback: whole period)
    ref=snow_hours or points
    temps=[p.temperature_c for p in ref if p.temperature_c is not None]
    all_temps=[p.temperature_c for p in points if p.temperature_c is not None]
    gusts=[float(p.wind_gust_kmh or 0) for p in ref]
    winds=[float(p.wind_speed_kmh or 0) for p in points]
    freezing=[float(p.freezing_level_m) for p in ref if p.freezing_level_m is not None]
    daily=defaultdict(float)
    for p in points: daily[p.forecast_time.date().isoformat()]+=float(p.snowfall_cm or 0)
    conf,label=confidence_from_models(model_totals or [], snow_7d)
    # Powder Index: non-snow components gated by snowfall so no-snow != mid score
    snow_factor=clamp(snow_7d/20,0,1)
    non_snow=(temperature_points(mean(temps) if temps else None)
              +wind_points(max(gusts) if gusts else 0)
              +freezing_points(mean(freezing) if freezing else None,base_elevation_m,forecast_elevation_m)
              +conf/10)
    powder=snowfall_points(snow_7d)+non_snow*snow_factor
    if snow_7d<5: powder=min(powder,10)
    if snow_7d<=0: powder=min(powder,5)
    return {
        "snowfall_24h_cm":snow_24,"snowfall_72h_cm":snow_72,"snowfall_7d_cm":snow_7d,
        "rain_7d_mm":round(sum(float(p.rain_mm or 0) for p in points[:168]),1),
        "max_wind_kmh":round(max(winds),1) if winds else 0,
        "max_gust_kmh":round(max(float(p.wind_gust_kmh or 0) for p in points),1) if points else 0,
        "avg_temperature_c":round(mean(all_temps),1) if all_temps else None,
        "min_temperature_c":round(min(all_temps),1) if all_temps else None,
        "avg_freezing_level_m":round(mean(freezing)) if freezing else None,
        "powder_index":round(clamp(powder,0,100)),
        "snow_score":round(clamp(snowfall_points(snow_7d)/45*100,0,100)),
        "powder_alert_level":alert_level(snow_7d),
        "best_day":max(daily,key=daily.get) if daily else None,
        "confidence":conf,"confidence_label":label}
