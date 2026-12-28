import os, sys
os.environ["DATABASE_URL"]="sqlite:///./test.db"; sys.path.insert(0,".")
from fastapi.testclient import TestClient
from app.database import Base, SessionLocal, engine
from app.main import app
from app.models import ForecastRun, Resort, ResortSummary
from app.services.runner import seed_resorts
def setup_module():
    Base.metadata.drop_all(bind=engine); Base.metadata.create_all(bind=engine)
    db=SessionLocal(); seed_resorts(db)
    run=ForecastRun(status="success",resorts_expected=59,resorts_succeeded=59); db.add(run); db.commit()
    for r in db.query(Resort).all():
        db.add(ResortSummary(forecast_run_id=run.id,resort_id=r.id,snowfall_7d_cm=10,powder_index=20))
    db.commit(); db.close()
def test_dashboard_has_five_countries():
    c=TestClient(app); d=c.get("/api/v1/dashboard").json()
    assert len(d["australia"])==9 and len(d["new_zealand"])==10
    assert len(d["japan"])==14 and len(d["canada"])==14 and len(d["usa"])==12 and "Open-Meteo" in d["attribution"]
def test_no_admin_endpoint():
    c=TestClient(app)
    assert c.post("/api/v1/admin/run-forecast").status_code in (404,405)
    assert c.get("/api/v1/rankings?country=JP").status_code==200
    assert c.get("/api/v1/rankings?country=US").status_code==200
    assert len(c.get("/api/v1/resorts?country=US").json())==12
    assert c.get("/api/v1/rankings?country=XX").status_code==422
def test_cache_and_security_headers():
    c=TestClient(app); r=c.get("/api/v1/dashboard")
    assert "max-age=900" in r.headers["cache-control"] and r.headers["x-content-type-options"]=="nosniff"
