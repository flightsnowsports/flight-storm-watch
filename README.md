# Flight Storm Watch (static pipeline)

59 resorts — AU 9, NZ 10, Japan 14, Canada 14, USA 12. Design: dark navy / orange,
real FS logo (reference: `../Flight storm watch dashboard interface.png` only).

**Production = static, no server** (Jason approved 27 Dec 2026):
GitHub Actions runs `scripts/export_static.py` at 04:30 + 16:30 AWST,
publishes `docs/storm-watch.json` (+ `weekly-outlook.md`) to GitHub Pages;
the Shopify section fetches that JSON. Cost ~€29/mo Open-Meteo Standard
commercial licence only; hosting $0. No Render, no database.

## Run locally
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python scripts/export_static.py   # free endpoint = evaluation only
.venv/bin/python -m pytest tests -q
.venv/bin/uvicorn app.main:app --port 8000  # optional local preview /dashboard
```

## Production
Push this folder as a GitHub repo root, add `OPEN_METEO_API_KEY` as an
Actions secret, enable Pages (Source: GitHub Actions). Workflow:
`.github/workflows/storm-watch.yml`. With the key set the Open-Meteo
customer endpoint is used automatically; the workflow refuses to publish
free-endpoint data. Complete-run semantics: a partial/failed run never
replaces the previous good JSON.

## Shopify
`shopify/` holds the section (synced to the dashboard design; demo data only
in theme editor, explicit unavailable state), page template and real-logo
assets. Install on a duplicate theme; Jason publishes.
Full plan + Jason's steps: `INCORPORATION-AND-SEO-PLAN.md`.
