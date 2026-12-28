from datetime import datetime
from pydantic import BaseModel, ConfigDict
class ResortOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    slug:str; name:str; country:str; region:str; timezone:str
    latitude:float; longitude:float; forecast_elevation_m:int
    base_elevation_m:int|None; summit_elevation_m:int|None
class ResortSummaryOut(BaseModel):
    resort:ResortOut; snowfall_24h_cm:float; snowfall_72h_cm:float; snowfall_7d_cm:float
    rain_7d_mm:float; max_wind_kmh:float; max_gust_kmh:float
    avg_temperature_c:float|None; min_temperature_c:float|None; avg_freezing_level_m:float|None
    powder_index:int; snow_score:int; powder_alert_level:str; best_day:str|None
    confidence:int; confidence_label:str
class DashboardOut(BaseModel):
    generated_at:datetime; forecast_run_id:int; last_updated:datetime
    stale:bool; attribution:str
    biggest_forecast:ResortSummaryOut|None; top_powder_index:ResortSummaryOut|None
    powder_alert_count:int; overall_storm_risk:str
    australia:list[ResortSummaryOut]; new_zealand:list[ResortSummaryOut]
    japan:list[ResortSummaryOut]; canada:list[ResortSummaryOut]; usa:list[ResortSummaryOut]
    powder_alerts:list[ResortSummaryOut]; flight_pick:ResortSummaryOut|None
