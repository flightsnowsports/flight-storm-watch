"""Local-preview DB refresh (production uses scripts/export_static.py). Exit 1 on failed run so the
scheduler's failure alerting fires; previous successful run keeps serving."""
import asyncio, logging, sys
sys.path.insert(0,".")
from app.services.runner import run_forecast
logging.basicConfig(level=logging.INFO)
if __name__=="__main__":
    run=asyncio.run(run_forecast())
    print(f"run {run.id}: {run.status} {run.resorts_succeeded}/{run.resorts_expected}")
    sys.exit(0 if run.status=="success" else 1)
