"""Draft the Stormwatch Monday Outlook email from docs/storm-watch.json.

Season-aware: Nov-Apr Japan+Canada+USA, May-Oct Australia+NZ (Perth month,
same rule as the Shopify section). Writes a Markdown draft for Jason's
approval — NEVER sends anything. Sending is via Shopify Email to the
"Stormwatch Monday Outlook" segment after Jason approves exact text.

Usage: python3 scripts/draft_monday_email.py [--json docs/storm-watch.json]
       [--out docs/monday-email-draft.md] [--month N]  (month override to preview)
"""
import argparse, json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

COUNTRIES = {"northern": [("japan", "Japan"), ("canada", "Canada"), ("usa", "USA")],
             "southern": [("australia", "Australia"), ("new_zealand", "New Zealand")]}

def season(month): return "northern" if month >= 11 or month <= 4 else "southern"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default="docs/storm-watch.json")
    ap.add_argument("--out", default="docs/monday-email-draft.md")
    ap.add_argument("--month", type=int, default=None)
    a = ap.parse_args()
    d = json.loads(Path(a.json).read_text())
    now = datetime.now(ZoneInfo("Australia/Perth"))
    s = season(a.month or now.month)
    rows = []
    for key, label in COUNTRIES[s]:
        for r in d.get(key, []):
            rows.append((label, r))
    rows.sort(key=lambda x: -x[1]["snowfall_7d_cm"])
    top, alerts = rows[:10], [x for x in rows if x[1]["snowfall_7d_cm"] >= 20][:5]
    pick = top[0] if top else None
    where = "Japan, Canada & USA" if s == "northern" else "Australia & NZ"
    L = [f"# Stormwatch Monday Outlook — draft {now:%d %B %Y} ({where})", ""]
    if pick:
        L += [f"**Subject options:**",
              f"1. {pick[1]['resort']['name']} {pick[1]['snowfall_7d_cm']:.0f}cm — your Monday Snow Outlook",
              f"2. Powder alert: {where} outlook for the week ahead",
              f"3. Flight Stormwatch: biggest snow this week in {where}", "",
              f"Morning riders — {pick[1]['resort']['name']} leads {where} this week "
              f"with {pick[1]['snowfall_7d_cm']:.0f}cm forecast over the next seven days "
              f"(Powder Index {pick[1]['powder_index']}/100).", ""]
    if alerts:
        L += ["## Powder alerts", ""]
        L += [f"- **{r['resort']['name']}** ({c}) — {r['snowfall_7d_cm']:.0f}cm, {r['powder_alert_level']}"
              for c, r in alerts] + [""]
    L += ["## Top resorts — 7 day snow", "", "| Resort | Country | 7-day snow | Powder Index | Best day |",
          "|---|---|---|---|---|"]
    L += [f"| {r['resort']['name']} | {c} | {r['snowfall_7d_cm']:.0f}cm | {r['powder_index']} | {r['best_day']} |"
          for c, r in top]
    L += ["", "Full forecast: https://flightsnowsports.com.au/pages/storm-watch", "",
          "Gear up: https://flightsnowsports.com.au/collections/travel-essentials · "
          "Workshop: https://flightsnowsports.com.au/pages/waxing-tuning-and-repairs", "",
          "— Jason, Flight Snowsports (Canadian Born – Mountain Inspired – WA Built)", "",
          f"_{d.get('attribution','')} You're getting this because you signed up for "
          "Stormwatch on our site. Unsubscribe link is added by Shopify Email._"]
    Path(a.out).write_text("\n".join(L) + "\n")
    print(f"Wrote {a.out}: season={s}, top={pick[1]['resort']['name'] if pick else None}, alerts={len(alerts)}")

if __name__ == "__main__":
    main()
