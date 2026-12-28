from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
def utcnow(): return datetime.now(timezone.utc)
class Resort(Base):
    __tablename__ = "resorts"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slug: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(120))
    country: Mapped[str] = mapped_column(String(2), index=True)
    region: Mapped[str] = mapped_column(String(80))
    timezone: Mapped[str] = mapped_column(String(80))
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    forecast_elevation_m: Mapped[int] = mapped_column(Integer)
    base_elevation_m: Mapped[int | None] = mapped_column(Integer, nullable=True)
    summit_elevation_m: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
class ForecastRun(Base):
    __tablename__ = "forecast_runs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    retrieved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    source: Mapped[str] = mapped_column(String(80), default="open-meteo")
    status: Mapped[str] = mapped_column(String(20), default="running", index=True)  # running|success|failed
    resorts_expected: Mapped[int] = mapped_column(Integer, default=0)
    resorts_succeeded: Mapped[int] = mapped_column(Integer, default=0)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
class HourlyForecast(Base):
    __tablename__ = "hourly_forecasts"
    __table_args__ = (UniqueConstraint("forecast_run_id", "resort_id", "forecast_time", name="uq_hourly_point"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    forecast_run_id: Mapped[int] = mapped_column(ForeignKey("forecast_runs.id", ondelete="CASCADE"), index=True)
    resort_id: Mapped[int] = mapped_column(ForeignKey("resorts.id", ondelete="CASCADE"), index=True)
    forecast_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    temperature_c: Mapped[float | None] = mapped_column(Float, nullable=True)
    snowfall_cm: Mapped[float | None] = mapped_column(Float, nullable=True)
    rain_mm: Mapped[float | None] = mapped_column(Float, nullable=True)
    freezing_level_m: Mapped[float | None] = mapped_column(Float, nullable=True)
    wind_speed_kmh: Mapped[float | None] = mapped_column(Float, nullable=True)
    wind_gust_kmh: Mapped[float | None] = mapped_column(Float, nullable=True)
class ResortSummary(Base):
    __tablename__ = "resort_summaries"
    __table_args__ = (UniqueConstraint("forecast_run_id", "resort_id", name="uq_summary_run_resort"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    forecast_run_id: Mapped[int] = mapped_column(ForeignKey("forecast_runs.id", ondelete="CASCADE"), index=True)
    resort_id: Mapped[int] = mapped_column(ForeignKey("resorts.id", ondelete="CASCADE"), index=True)
    snowfall_24h_cm: Mapped[float] = mapped_column(Float, default=0)
    snowfall_72h_cm: Mapped[float] = mapped_column(Float, default=0)
    snowfall_7d_cm: Mapped[float] = mapped_column(Float, default=0)
    rain_7d_mm: Mapped[float] = mapped_column(Float, default=0)
    max_wind_kmh: Mapped[float] = mapped_column(Float, default=0)
    max_gust_kmh: Mapped[float] = mapped_column(Float, default=0)
    avg_temperature_c: Mapped[float | None] = mapped_column(Float, nullable=True)
    min_temperature_c: Mapped[float | None] = mapped_column(Float, nullable=True)
    avg_freezing_level_m: Mapped[float | None] = mapped_column(Float, nullable=True)
    powder_index: Mapped[int] = mapped_column(Integer, default=0)
    snow_score: Mapped[int] = mapped_column(Integer, default=0)
    powder_alert_level: Mapped[str] = mapped_column(String(30), default="No Alert")
    best_day: Mapped[str | None] = mapped_column(String(10), nullable=True)
    confidence: Mapped[int] = mapped_column(Integer, default=50)
    confidence_label: Mapped[str] = mapped_column(String(20), default="Moderate")
    resort: Mapped[Resort] = relationship()
