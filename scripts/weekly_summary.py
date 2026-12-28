"""Monday outlook generator: writes a Markdown draft from the latest successful
run for Jason to approve/publish. Production draft comes from export_static.py (docs/weekly-outlook.md)."""
import sys
sys.path.insert(0,".")
from app.api.public import build_dashboard
from app.database import SessionLocal
if __name__=="__main__":
    db=SessionLocal(); d=build_dashboard(db)
    lines=[f"# Snow Outlook — week of {d.last_updated:%d %B %Y}","",
           f"Biggest forecast: **{d.biggest_forecast.resort.name} {d.biggest_forecast.snowfall_7d_cm:.0f} cm**. "
           f"Flight Pick: **{d.flight_pick.resort.name}** (Powder Index {d.flight_pick.powder_index}).",""]
    for label,items in [("Japan",d.japan),("Canada",d.canada),("USA",d.usa),("Australia",d.australia),("New Zealand",d.new_zealand)]:
        lines.append(f"## {label}")
        for x in items[:5]: lines.append(f"- {x.resort.name}: {x.snowfall_7d_cm:.0f} cm / 7 days, Powder Index {x.powder_index}, best day {x.best_day}")
        lines.append("")
    lines.append(d.attribution)
    open("weekly-outlook.md","w").write("\n".join(lines)); print("weekly-outlook.md written")
