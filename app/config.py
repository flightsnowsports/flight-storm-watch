from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict
class Settings(BaseSettings):
    app_name: str = "Flight Storm Watch API"
    environment: str = "development"
    database_url: str = "sqlite:///./stormwatch.db"
    # Free endpoint for testing; production: https://customer-api.open-meteo.com/v1/forecast + key
    open_meteo_base_url: str = "https://api.open-meteo.com/v1/forecast"
    open_meteo_api_key: str = ""
    forecast_days: int = 7
    request_timeout_seconds: int = 30
    max_concurrency: int = 2
    request_pacing_seconds: float = 1.1  # stay under Open-Meteo rate limits
    max_retries: int = 4
    multi_model_confidence: bool = True
    data_retention_days: int = 30
    stale_after_hours: int = 36
    cors_origins: str = "https://flightsnowsports.com.au,https://www.flightsnowsports.com.au"
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")
    @property
    def effective_open_meteo_url(self):
        # Commercial key present + still on free default -> customer endpoint.
        # Explicit OPEN_METEO_BASE_URL always wins. No key = free endpoint,
        # local evaluation only (non-commercial licence).
        if self.open_meteo_api_key and "api.open-meteo.com" in self.open_meteo_base_url \
                and "customer-api" not in self.open_meteo_base_url:
            return "https://customer-api.open-meteo.com/v1/forecast"
        return self.open_meteo_base_url
    @property
    def cors_origin_list(self): return [x.strip() for x in self.cors_origins.split(",") if x.strip()]
    @property
    def is_production(self): return self.environment.lower() == "production"
@lru_cache
def get_settings(): return Settings()
