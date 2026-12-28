"""Static export: fetch + compute all 47 resorts, write ONE JSON file.

Run by GitHub Actions twice daily (04:30 + 16:30 AWST). No server, no DB.
Complete-run semantics: the output file is replaced atomically ONLY after
every resort succeeds; on any failure the previous good JSON is untouched
and the script exits 1 so the workflow run shows red.

Env:
  OPEN_METEO_API_KEY  commercial key (GitHub secret). When set, the
                      customer endpoint is used automatically.
  OPEN_METEO_BASE_URL optional explicit endpoint override.
  Without a key this uses the free endpoint — local evaluation only,
  the free tier is non-commercial.
"""
import argparse, asyncio, json, logging, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from app.services.pipeline import build_payload, fetch_all, weekly_outlook_md

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger("export_static")


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text)
    os.replace(tmp, path)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", default="docs/storm-watch.json")
    ap.add_argument("--outlook", default="docs/weekly-outlook.md",
                    help="Monday outlook draft path ('' to skip)")
    args = ap.parse_args()
    out = Path(args.output)
    try:
        rows = asyncio.run(fetch_all())
    except Exception as e:
        log.error("Export FAILED, previous JSON kept: %s", e)
        return 1
    payload = build_payload(rows)
    _atomic_write(out, json.dumps(payload, indent=1) + "\n")
    if args.outlook:
        _atomic_write(Path(args.outlook), weekly_outlook_md(payload))
    big = payload["biggest_forecast"]
    log.info("Wrote %s: %d resorts, biggest %s %.0fcm, source=%s",
             out, len(rows), big["resort"]["name"],
             big["snowfall_7d_cm"], payload["source"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
