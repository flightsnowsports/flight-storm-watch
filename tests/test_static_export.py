import asyncio, json, sys
sys.path.insert(0, ".")
import pytest
from app.config import Settings
from app.services import pipeline


def _row(name, country, snow, idx):
    return {"resort": {"slug": name.lower(), "name": name, "country": country,
                       "region": "", "timezone": "UTC", "latitude": 0,
                       "longitude": 0, "forecast_elevation_m": 1500,
                       "base_elevation_m": 1000, "summit_elevation_m": 2000},
            "snowfall_24h_cm": 0, "snowfall_72h_cm": 0,
            "snowfall_7d_cm": snow, "rain_7d_mm": 0, "max_wind_kmh": 0,
            "max_gust_kmh": 0, "avg_temperature_c": -5,
            "min_temperature_c": -8, "avg_freezing_level_m": 1000,
            "powder_index": idx, "snow_score": 50,
            "powder_alert_level": "Powder Alert" if snow >= 40 else "No Alert",
            "best_day": "2026-12-31", "confidence": 80,
            "confidence_label": "High"}


def test_payload_shape_matches_dashboard():
    rows = [_row("Hakuba", "JP", 125, 77), _row("Perisher", "AU", 0, 2),
            _row("Whistler", "CA", 41, 55), _row("Cardrona", "NZ", 0, 2),
            _row("Vail", "US", 30, 50)]
    d = pipeline.build_payload(rows)
    for k in ("generated_at", "last_updated", "stale", "stale_after_hours",
              "attribution", "biggest_forecast", "top_powder_index",
              "powder_alert_count", "overall_storm_risk", "powder_alerts",
              "flight_pick", "australia", "new_zealand", "japan", "canada", "usa"):
        assert k in d, k
    assert d["biggest_forecast"]["resort"]["name"] == "Hakuba"
    assert d["overall_storm_risk"] == "HIGH" and d["powder_alert_count"] == 2
    json.dumps(d)  # must be JSON-serialisable as-is
    assert d["usa"][0]["resort"]["name"] == "Vail"
    md = pipeline.weekly_outlook_md(d)
    assert "Hakuba" in md and "## USA" in md and "Vail" in md


def test_partial_run_refused(monkeypatch):
    monkeypatch.setenv("NO_PROXY", "localhost,127.0.0.1")  # sandbox proxy env quirk
    monkeypatch.setenv("no_proxy", "localhost,127.0.0.1")
    async def boom(client, sem, data):
        if data["slug"] == "hakuba":
            raise RuntimeError("429")
        return _row(data["name"], data["country"], 1, 1)
    monkeypatch.setattr(pipeline, "_one", boom)
    with pytest.raises(RuntimeError, match="Partial run refused"):
        asyncio.run(pipeline.fetch_all())


def test_commercial_key_switches_endpoint():
    s = Settings(open_meteo_api_key="test-key")
    assert "customer-api.open-meteo.com" in s.effective_open_meteo_url
    s2 = Settings(open_meteo_api_key="")
    assert s2.effective_open_meteo_url == "https://api.open-meteo.com/v1/forecast"
    s3 = Settings(open_meteo_api_key="k",
                  open_meteo_base_url="https://example.com/forecast")
    assert s3.effective_open_meteo_url == "https://example.com/forecast"
