import json, sys; sys.path.insert(0,".")
from pathlib import Path
from zoneinfo import ZoneInfo
R=json.loads(Path("app/resorts.json").read_text())
def test_four_countries():
    from collections import Counter; c=Counter(r["country"] for r in R)
    assert c=={"AU":9,"NZ":10,"JP":14,"CA":14}, c
def test_unique_slugs_and_valid_geo():
    assert len({r["slug"] for r in R})==len(R)
    for r in R:
        assert -90<=r["latitude"]<=90 and -180<=r["longitude"]<=180
        assert r["base_elevation_m"]<=r["forecast_elevation_m"]<=r["summit_elevation_m"]+50
        ZoneInfo(r["timezone"])
def test_japan_canada_hemispheres():
    for r in R:
        if r["country"] in ("JP","CA"): assert r["latitude"]>0
        if r["country"] in ("AU","NZ"): assert r["latitude"]<0
