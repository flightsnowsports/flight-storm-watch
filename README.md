# Flight Stormwatch — GitHub static pipeline

47 resorts — Australia 9, New Zealand 10, Japan 14, Canada 14.

GitHub Actions runs `scripts/export_static.py` twice daily
(04:30 + 16:30 AWST = 20:30 + 08:30 UTC), writes `docs/storm-watch.json`
(+ `weekly-outlook.md`) and publishes `docs/` to GitHub Pages:
`https://<github-username>.github.io/<repo>/storm-watch.json`
That URL goes into the Shopify Stormwatch section settings.

## Setup (one time)
1. Create a public GitHub repo (e.g. `flight-storm-watch`).
2. Unzip this package and upload its CONTENTS to the repo root
   (drag-and-drop does not extract zips, and drops the hidden `.github`
   folder — step 4 fixes that).
3. Settings -> Secrets and variables -> Actions: add secret
   `OPEN_METEO_API_KEY` with the Open-Meteo commercial key.
   Never commit the key or paste it in chat/issues.
4. Add file -> Create new file, name it exactly
   `.github/workflows/storm-watch.yml`, paste the contents of
   `storm-watch-workflow-paste-this.txt`, commit.
5. Settings -> Pages -> Source: GitHub Actions.
6. Actions tab -> run the workflow manually once; check it goes green
   and the JSON URL above loads with 47 resorts.

## Safety rails built in
- Complete-run semantics: if any resort fetch fails, the run exits
  non-zero and nothing deploys; the previous good JSON keeps serving.
- The workflow sanity check refuses to publish unless the JSON holds
  exactly 47 resorts AND `source` is `open-meteo-commercial` — so
  free-endpoint evaluation data can never go live by accident.
  Without the secret, runs fail at that check by design.

## Local run (evaluation only without a key)
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python scripts/export_static.py
.venv/bin/python -m pytest tests -q
```

Weather data: Open-Meteo (CC BY 4.0). Indicative forecast only —
check official resort reports.
