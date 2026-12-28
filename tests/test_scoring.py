import sys; sys.path.insert(0,".")
from datetime import datetime, timedelta, timezone
from app.services.open_meteo import ForecastPoint
from app.services.scoring import alert_level, confidence_from_models, summarise
def pts(snow_per_hour, temp=-5, gust=20, hours=168):
    t=datetime(2026,12,28,tzinfo=timezone.utc)
    return [ForecastPoint(t+timedelta(hours=i),temp,snow_per_hour,0,1200,15,gust) for i in range(hours)]
def test_no_snow_scores_near_zero():
    s=summarise(pts(0),1400,1700,[0,0,0]); assert s["snowfall_7d_cm"]==0 and s["powder_index"]<=5
def test_small_snow_capped():
    s=summarise(pts(0.02),1400,1700,[3,4,3]); assert s["snowfall_7d_cm"]<5 and s["powder_index"]<=10
def test_big_cold_storm_scores_high():
    s=summarise(pts(0.6),1400,1700,[95,100,105])
    assert s["snowfall_7d_cm"]>90 and s["powder_index"]>=80 and s["powder_alert_level"]=="Epic Storm Cycle"
def test_alert_bands():
    assert alert_level(19)=="No Alert" and alert_level(20)=="Fresh Snow"
    assert alert_level(40)=="Powder Alert" and alert_level(70)=="Major Storm" and alert_level(100)=="Epic Storm Cycle"
def test_confidence_agreement():
    hi,_=confidence_from_models([50,52,48],50); lo,_=confidence_from_models([10,50,90],50)
    assert hi>lo and hi>=75
def test_warm_rainy_storm_penalised():
    cold=summarise(pts(0.3,temp=-6),1400,1700,[50,50,50])
    warm=summarise(pts(0.3,temp=4),1400,1700,[50,50,50])
    assert cold["powder_index"]>warm["powder_index"]
