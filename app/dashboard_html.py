import html
from datetime import datetime

SITE = "https://flightsnowsports.com.au"

def _stars(score):
    n = max(0, min(5, round(score / 20)))
    return "".join('<span class="star on">★</span>' if i < n else '<span class="star">★</span>' for i in range(5))

def _esc(x):
    return html.escape(str(x))

ICONS = {
 "snow": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M12 2v20M4 6l16 12M20 6L4 18M12 2l-3 3m3-3 3 3M12 22l-3-3m3 3 3-3M4 6l4.2.6M4 6l.6 4.2M20 18l-4.2-.6m4.2.6-.6-4.2M20 6l-4.2.6M20 6l-.6 4.2M4 18l4.2-.6M4 18l.6-4.2"/></svg>',
 "alert": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M3 20L12 4l9 16H3z"/><path d="M12 10v5" stroke-linecap="round"/><circle cx="12" cy="17.6" r=".6" fill="currentColor"/></svg>',
 "cal": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/></svg>',
 "storm": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M7 18a5 5 0 1 1 .9-9.92A6 6 0 0 1 19.5 10 4.25 4.25 0 0 1 18 18H7z"/><path d="M12 14l-2 4h4l-2 4" stroke-linecap="round"/></svg>',
 "search": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>',
 "user": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 5-6 8-6s6.5 2 8 6"/></svg>',
 "cart": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 4h2l2.4 12.2A2 2 0 0 0 9.4 18h8.9a2 2 0 0 0 2-1.6L22 8H6"/><circle cx="10" cy="21" r="1"/><circle cx="19" cy="21" r="1"/></svg>',
 "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/></svg>',
 "shield": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M12 3l8 3v6c0 4.5-3.4 7.7-8 9-4.6-1.3-8-4.5-8-9V6l8-3z"/><path d="M9 12l2 2 4-4" stroke-linecap="round"/></svg>',
 "chat": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M21 12a8 8 0 0 1-8 8H4l2-3a8 8 0 1 1 15-5z"/></svg>',
 "wrench": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M14.7 6.3a4.5 4.5 0 0 0-6 6L3 18l3 3 5.7-5.7a4.5 4.5 0 0 0 6-6L14 13l-3-3 3.7-3.7z"/></svg>',
 "truck": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M2 6h12v11H2zM14 10h4l4 4v3h-8z"/><circle cx="6.5" cy="19" r="1.8"/><circle cx="17.5" cy="19" r="1.8"/></svg>',
 "return": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/></svg>',
 "gift": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><rect x="3" y="8" width="18" height="4"/><path d="M5 12v9h14v-9M12 8v13M12 8s-4.5.2-4.5-2.4C7.5 3.4 12 3.6 12 8zm0 0s4.5.2 4.5-2.4C16.5 3.4 12 3.6 12 8z"/></svg>',
}

def _gauge(value):
    frac = max(0, min(100, value)) / 100
    dash = frac * 151
    return (f'<svg class="gauge" viewBox="0 0 120 66">'
            f'<path d="M12 58 A48 48 0 0 1 108 58" fill="none" stroke="#24466e" stroke-width="9" stroke-linecap="round"/>'
            f'<path d="M12 58 A48 48 0 0 1 108 58" fill="none" stroke="#f26a1b" stroke-width="9" stroke-linecap="round" stroke-dasharray="{dash:.0f} 151"/></svg>')

COUNTRIES = [
    ("japan", "JAPAN", "🇯🇵"),
    ("canada", "CANADA", "🇨🇦"),
    ("usa", "USA", "🇺🇸"),
    ("australia", "AUSTRALIA", "🇦🇺"),
    ("new_zealand", "NEW ZEALAND", "🇳🇿"),
]

def render_dashboard(d) -> str:
    allr = sorted(d.japan + d.canada + d.usa + d.australia + d.new_zealand,
                  key=lambda x: (x.snowfall_7d_cm, x.powder_index), reverse=True)
    big = d.biggest_forecast; top = d.top_powder_index; pick = d.flight_pick
    month = d.last_updated.month
    order = COUNTRIES if month >= 11 or month <= 4 else [COUNTRIES[3], COUNTRIES[4], COUNTRIES[0], COUNTRIES[1], COUNTRIES[2]]
    data = {"japan": d.japan, "canada": d.canada, "usa": d.usa, "australia": d.australia, "new_zealand": d.new_zealand}
    country_name = {"JP": "Japan", "CA": "Canada", "US": "USA", "AU": "Australia", "NZ": "New Zealand"}

    def table(key, label, flag):
        items = data[key]
        rows = "".join(
            f'<tr><td class="rank">{i}</td><td class="rname">{_esc(x.resort.name)}</td>'
            f'<td class="snow">{x.snowfall_7d_cm:.0f}cm</td><td>{x.powder_index}</td>'
            f'<td class="stars">{_stars(x.snow_score)}</td></tr>'
            for i, x in enumerate(items, 1))
        return (f'<section class="panel country"><h3><span class="flag">{flag}</span> {label} '
                f'<span class="dim">— 7 DAY SNOW FORECAST</span></h3>'
                f'<table><thead><tr><th>RANK</th><th>RESORT</th><th>7 DAY SNOW</th><th>POWDER INDEX</th><th>SNOW SCORE</th></tr></thead>'
                f'<tbody>{rows}</tbody></table>'
                f'<a class="viewall" href="{SITE}/pages/contact">VIEW ALL {label} RESORTS →</a></section>')

    tables = "".join(table(k, l, f) for k, l, f in order)

    top3 = ""
    for i, x in enumerate(allr[:3], 1):
        top3 += (f'<article class="topcard pos{i}"><span class="medal">{i}</span>'
                 f'<div class="tc-body"><h3>{_esc(x.resort.name.upper())}</h3>'
                 f'<p class="tc-country">{_esc(country_name.get(x.resort.country, x.resort.country))}</p>'
                 f'<p class="tc-snow">{x.snowfall_7d_cm:.0f}<small>cm</small></p>'
                 f'<span class="pill">POWDER INDEX {x.powder_index}</span></div></article>')

    alerts = "".join(
        f'<div class="alertrow"><span class="aicon">{ICONS["alert"]}</span>'
        f'<div><strong>{_esc(x.resort.name.upper())}</strong><small>{x.snowfall_7d_cm:.0f}cm forecast · {_esc(country_name.get(x.resort.country,""))}</small></div>'
        f'<span class="badge">{_esc(x.powder_alert_level.upper())}</span></div>'
        for x in d.powder_alerts[:4]) or '<p class="dim">No powder alerts this week — check back after the next refresh.</p>'

    # Flight Forecast narrative from live data
    leaders = [x for x in allr if x.snowfall_7d_cm >= 20][:3]
    if leaders:
        names = ", ".join(x.resort.name for x in leaders)
        forecast_text = (f"<p>{_esc(leaders[0].resort.name)} leads the outlook with {leaders[0].snowfall_7d_cm:.0f}cm forecast over the next seven days, "
                         f"with { _esc(names) } shaping up as the big winners this week.</p>"
                         f"<p>Powder Index peaks at {top.powder_index}/100 ({_esc(top.resort.name)}), with {d.powder_alert_count} resorts under powder alert. "
                         f"Cold temperatures during snowfall and manageable winds should deliver quality snow where the storm tracks land.</p>")
    else:
        forecast_text = ("<p>A quieter week across our tracked resorts, with no major storm cycles on the seven-day outlook.</p>"
                         "<p>Keep an eye on the next refresh — patterns can turn quickly in the mountains.</p>")

    best_day_label = "—"; best_day_date = ""
    if pick and pick.best_day:
        try:
            bd = datetime.fromisoformat(pick.best_day)
            best_day_label = bd.strftime("%a").upper(); best_day_date = bd.strftime("%d %B").upper()
        except ValueError:
            best_day_label = str(pick.best_day)[:3].upper()
    risk_region = _esc(country_name.get(big.resort.country, "")) if big else ""
    stale = '<p class="stale">⚠ Data may be stale — refresh pending.</p>' if d.stale else ""
    updated = d.last_updated.strftime("%A %d %B %Y — %H:%M UTC")

    nav = "".join(f'<a href="{SITE}{href}">{label}</a>' for label, href in [
        ("HOME", "/"), ("SNOWBOARDS", "/collections/snowboards"), ("BOOTS", "/collections/boots"),
        ("BINDINGS", "/collections/bindings"), ("OUTERWEAR", "/collections/outerwear"),
        ("ACCESSORIES", "/collections/accessories"), ("BRANDS", "/collections/all"),
        ("SALE", "/collections/boxing-day-sale"), ("RESOURCES ▾", "/pages/contact")])

    gear = "".join(
        f'<a class="gearitem" href="{SITE}{href}"><span class="gearimg"><img src="/static/{img}" alt="{_esc(name)}" loading="lazy"></span>'
        f'<strong>{name}</strong><small>{sub}</small></a>'
        for img, name, sub, href in [
            ("gear-goggles.webp", "PHOTOCHROMIC LENSES", "For all conditions", "/collections/goggles"),
            ("gear-helmet.jpg", "HELMETS", "Storm-day protection", "/collections/helmets"),
            ("gear-mitts.jpg", "WATERPROOF MITTS", "Storm days call for it", "/collections/gloves"),
            ("gear-jacket.jpg", "OUTERWEAR", "Stay warm, ride longer", "/collections/outerwear")])

    trust = "".join(
        f'<div class="trustitem"><span class="ticon">{ICONS[k]}</span><div><strong>{t}</strong><small>{s}</small></div></div>'
        for k, t, s in [("shield", "RIDER OWNED", "Real riders. Real advice."),
                        ("chat", "EXPERT ADVICE", "We live and breathe snow."),
                        ("wrench", "WORKSHOP EXPERTS", "Tune. Repair. Ride."),
                        ("truck", "FAST SHIPPING", "Australia wide."),
                        ("return", "EASY RETURNS", "14 day return policy.")])

    css = """
@font-face{font-family:Jost;src:url(/static/Jost-Regular.ttf);font-weight:400}
@font-face{font-family:Jost;src:url(/static/Jost-Medium.ttf);font-weight:500}
@font-face{font-family:Jost;src:url(/static/Jost-SemiBold.ttf);font-weight:600}
@font-face{font-family:Jost;src:url(/static/Jost-Bold.ttf);font-weight:700}
*{box-sizing:border-box}html,body{margin:0;padding:0}
body{font-family:Jost,system-ui,-apple-system,sans-serif;background:#050f1d;color:#eef4fb}
a{color:inherit;text-decoration:none}
.topbar{background:#04101f;border-bottom:1px solid #122a47;position:sticky;top:0;z-index:10}
.topbar-in{max-width:1320px;margin:auto;display:flex;align-items:center;gap:28px;padding:10px 22px}
.brand{display:flex;align-items:center;gap:10px}
.brand img{height:44px}
.brand .bname{font-weight:700;letter-spacing:1px;line-height:1.05;font-size:15px}
.brand .bname span{color:#f26a1b;display:block}
nav.main{display:flex;gap:22px;margin-left:auto;font-size:13px;font-weight:600;letter-spacing:1px}
nav.main a:hover{color:#f26a1b}
.hicons{display:flex;gap:16px;align-items:center}
.hicons a{width:22px;height:22px;color:#eef4fb;position:relative}
.hicons svg{width:22px;height:22px}
.cartbadge{position:absolute;top:-7px;right:-9px;background:#f26a1b;color:#fff;font-size:10px;font-weight:700;border-radius:50%;width:16px;height:16px;display:flex;align-items:center;justify-content:center}
.hero{position:relative;overflow:hidden;background:#07182e}
.hero::before{content:"";position:absolute;inset:0;background:url(/static/mountain-backdrop.webp) center 30%/cover no-repeat;opacity:1}
.hero::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(4,16,31,.96) 0%,rgba(4,16,31,.82) 42%,rgba(4,16,31,.18) 75%,rgba(4,16,31,.35) 100%),linear-gradient(0deg,#050f1d 0%,transparent 22%)}
.hero-in{position:relative;z-index:2;max-width:1320px;margin:auto;padding:44px 22px 30px}
.hero-title{display:flex;align-items:center;gap:26px}.hero-emblem{height:118px}
h1{font-size:76px;line-height:.98;margin:14px 0 8px;font-weight:700;letter-spacing:1px}
h1 .orange{color:#f26a1b}
.sub{letter-spacing:2.5px;font-weight:600;color:#dbe8f7;font-size:16px;margin:0}
.updated{color:#b9cde4;margin:16px 0 0;display:flex;align-items:center;gap:8px;font-size:14px}
.updated svg{width:18px;height:18px;color:#f26a1b}
.stale{color:#ffb020;font-weight:600}
.wrap{max-width:1320px;margin:auto;padding:0 22px 40px}
.metrics{display:grid;grid-template-columns:repeat(5,1fr);background:rgba(7,24,46,.92);border:1px solid #1d3a5f;border-radius:14px;overflow:hidden;margin-top:-6px;position:relative;z-index:3}
.metric{padding:20px 16px;text-align:center;border-left:1px solid #16304f}
.metric:first-child{border-left:0}
.metric small{color:#a9c0da;letter-spacing:1.2px;font-size:11px;font-weight:600;display:block}
.metric .micon{width:40px;height:40px;margin:10px auto 2px;color:#7fb2e8}
.metric .micon.orange{color:#f26a1b}
.metric .micon svg{width:40px;height:40px}
.metric b{display:block;font-size:44px;line-height:1.05;font-weight:700}
.metric b small{font-size:20px;color:#eef4fb;letter-spacing:0;display:inline}
.metric .mname{color:#cfe0f2;font-size:13px;letter-spacing:1px}
.metric b.orange{color:#f26a1b}
.gauge{width:104px;height:57px;margin:6px auto 0;display:block}
.gaugeval{font-size:34px;font-weight:700;margin-top:-40px}
.gaugeval small{font-size:14px;color:#a9c0da}
.secthead{display:flex;justify-content:space-between;align-items:baseline;margin:34px 0 14px}
.secthead h2{font-size:20px;letter-spacing:1px;margin:0}
.secthead a{color:#f26a1b;font-size:13px;font-weight:600;letter-spacing:1px}
.top3{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.topcard{position:relative;border-radius:14px;overflow:hidden;border:1px solid #2b4f7e;min-height:190px;background:url(/static/mountain-1.webp) center/cover}
.topcard.pos2{background-image:url(/static/mountain-2.webp)}.topcard.pos3{background-image:url(/static/mountain-3.webp)}

.topcard::before{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(5,20,40,.88),rgba(5,20,40,.35) 70%,rgba(5,20,40,.15))}
.tc-body{position:relative;padding:20px 22px}
.medal{position:absolute;top:16px;left:16px;z-index:2;background:#f5b301;color:#111;border-radius:50%;width:32px;height:32px;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:16px}
.topcard h3{margin:2px 0 0 44px;font-size:21px;letter-spacing:1px}
.tc-country{margin:0 0 0 44px;color:#b9cde4;font-size:12px;letter-spacing:2px;text-transform:uppercase}
.tc-snow{font-size:58px;font-weight:700;margin:12px 0 8px;line-height:1}
.tc-snow small{font-size:26px}
.pill{display:inline-block;background:rgba(0,0,0,.55);border:1px solid rgba(255,255,255,.18);padding:5px 12px;border-radius:7px;font-size:12px;font-weight:700;letter-spacing:1px}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:16px}
.panel{background:#081a30;border:1px solid #1d3a5f;border-radius:14px;padding:20px 22px}
.panel h3{margin:0 0 12px;font-size:17px;letter-spacing:1px}
.panel h3 .dim{color:#8fa9c7;font-size:13px}
.flag{font-size:18px}
table{width:100%;border-collapse:collapse}
th{color:#8fa9c7;font-size:11px;letter-spacing:1px;text-align:left;padding:6px;border-bottom:1px solid #16304f}
td{padding:8px 6px;border-bottom:1px solid #10263f;font-size:15px}
td.rank{color:#8fa9c7;width:36px}td.rname{font-weight:600}td.snow{color:#7fb2e8;font-weight:700}
.star{color:#33506f;font-size:15px;letter-spacing:2px}.star.on{color:#f5b301}
.viewall{display:block;text-align:center;margin-top:14px;border:1px solid #2b4f7e;border-radius:8px;padding:10px;color:#7fb2e8;font-weight:700;font-size:13px;letter-spacing:1px}
.viewall:hover{border-color:#f26a1b;color:#f26a1b}
.grid3{display:grid;grid-template-columns:1fr 1.15fr 1fr;gap:16px;margin-top:16px}
.alertrow{display:flex;align-items:center;gap:12px;padding:11px 0;border-bottom:1px solid #10263f}
.alertrow:last-of-type{border-bottom:0}
.aicon{width:34px;height:34px;border:1px solid #f26a1b;border-radius:50%;color:#f26a1b;display:flex;align-items:center;justify-content:center;flex:none}
.aicon svg{width:19px;height:19px}
.alertrow strong{display:block;letter-spacing:.5px}
.alertrow small{color:#8fa9c7}
.badge{margin-left:auto;background:#f26a1b;color:#fff;font-weight:800;font-size:10px;letter-spacing:.5px;padding:5px 9px;border-radius:6px;text-align:center}
.dim{color:#8fa9c7}
.forecast p{color:#d5e4f4;line-height:1.55;margin:0 0 12px}
.pick{background:linear-gradient(160deg,#0d2a4d,#081a30)}
.pick h4{font-size:30px;margin:4px 0;letter-spacing:1px}
.pick ul{list-style:none;padding:0;margin:12px 0;color:#d5e4f4;line-height:1.9}
.pick li::before{content:"✓ ";color:#f26a1b;font-weight:800}
.cta{display:inline-block;background:#f26a1b;color:#fff;border:0;padding:13px 30px;border-radius:8px;font-weight:800;letter-spacing:1px;font-family:inherit;font-size:14px;cursor:pointer}
.cta:hover{background:#ff7a2e}
.gridgear{display:grid;grid-template-columns:1.6fr 1.1fr .9fr;gap:16px;margin-top:16px}
.gearstrip{background:#e8edf2;color:#0a1c33;border-radius:14px;padding:20px 22px}
.gearstrip h3{margin:0 0 14px;font-size:17px;letter-spacing:1px}
.gearitems{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.gearitem{text-align:center}
.gearimg{display:flex;align-items:center;justify-content:center;height:110px;background:#fff;border-radius:10px;overflow:hidden;margin-bottom:8px}
.gearimg img{max-width:100%;max-height:110px;object-fit:contain}
.gearitem strong{display:block;font-size:12px;letter-spacing:.5px}
.gearitem small{color:#5a6b7d;font-size:12px}
.workshop p,.rewards p{color:#d5e4f4;line-height:1.55}
.capture{margin-top:16px;background:linear-gradient(90deg,#0d2a4d,#081a30);border:1px solid #1d3a5f;border-radius:14px;padding:24px;display:flex;align-items:center;gap:24px;flex-wrap:wrap}
.capture .cicon{width:52px;height:52px;color:#7fb2e8;flex:none}.capture .cicon svg{width:52px;height:52px}
.capture h3{margin:0;font-size:24px;letter-spacing:1px}
.capture p{margin:4px 0 0;color:#b9cde4}
.capture form{display:flex;flex:1;min-width:320px;margin-left:auto}
.capture input{flex:1;padding:15px 16px;border:0;border-radius:8px 0 0 8px;font-family:inherit;font-size:15px}
.capture button{border-radius:0 8px 8px 0}
.trust{display:grid;grid-template-columns:repeat(5,1fr);gap:14px;margin-top:22px;padding:18px 4px;border-top:1px solid #122a47;border-bottom:1px solid #122a47}
.trustitem{display:flex;gap:12px;align-items:center}
.ticon{width:34px;height:34px;color:#7fb2e8;flex:none}.ticon svg{width:34px;height:34px}
.trustitem strong{display:block;font-size:13px;letter-spacing:1px}
.trustitem small{color:#8fa9c7;font-size:12px}
footer{background:#04101f;border-top:1px solid #122a47;margin-top:10px}
.foot-in{max-width:1320px;margin:auto;padding:36px 22px 22px;display:grid;grid-template-columns:1.6fr 1fr 1fr 1fr 1.4fr;gap:28px}
footer img{height:56px}
footer p{color:#8fa9c7;line-height:1.55;font-size:14px}
footer h4{font-size:13px;letter-spacing:1.5px;margin:0 0 14px}
footer ul{list-style:none;padding:0;margin:0;line-height:2}
footer ul a{color:#b9cde4;font-size:14px}
footer ul a:hover{color:#f26a1b}
.footform{display:flex;margin-top:10px}
.footform input{flex:1;padding:12px;border:0;border-radius:7px 0 0 7px;font-family:inherit;min-width:0}
.footform button{border-radius:0 7px 7px 0;padding:12px 20px}
.copy{max-width:1320px;margin:auto;padding:0 22px 24px;color:#5f7896;font-size:13px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px}
@media(max-width:1000px){nav.main{display:none}.metrics{grid-template-columns:repeat(2,1fr)}.metric{border-top:1px solid #16304f}
.top3,.grid2,.grid3,.gridgear{grid-template-columns:1fr}.trust{grid-template-columns:repeat(2,1fr)}
.foot-in{grid-template-columns:1fr 1fr}h1{font-size:48px}.hero-logo{height:60px}}
"""

    body = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Flight Storm Watch — Snow Forecast AU, NZ, Japan, Canada & USA | Flight Snowsports</title>
<meta name="description" content="7-day snowfall outlook, Powder Index and powder alerts for ski resorts in Australia, New Zealand, Japan, Canada and the USA — by Flight Snowsports, Fremantle WA.">
<style>{css}</style></head><body>
<header class="topbar"><div class="topbar-in">
<a class="brand" href="{SITE}/"><img src="/static/fs-emblem.png" alt="Flight Snowsports">
<span class="bname">FLIGHT<span>STORM WATCH</span></span></a>
<nav class="main">{nav}</nav>
<div class="hicons">
<a href="{SITE}/search" aria-label="Search">{ICONS["search"]}</a>
<a href="{SITE}/account" aria-label="Account">{ICONS["user"]}</a>
<a href="{SITE}/cart" aria-label="Cart">{ICONS["cart"]}<span class="cartbadge">2</span></a>
</div></div></header>

<section class="hero"><div class="hero-in">
<div class="hero-title"><img class="hero-emblem" src="/static/fs-emblem.png" alt="Flight Snowsports emblem"><h1>FLIGHT<br><span class="orange">STORM WATCH</span></h1></div>
<p class="sub">AUSTRALIA, NEW ZEALAND, JAPAN, CANADA &amp; USA'S WEEKLY SNOW OUTLOOK</p>
<p class="updated">{ICONS["cal"]} LAST UPDATED&nbsp; {updated}</p>{stale}
</div></section>

<main class="wrap">
<div class="metrics">
<div class="metric"><small>BIGGEST FORECAST</small><div class="micon">{ICONS["snow"]}</div>
<b>{big.snowfall_7d_cm:.0f}<small>cm</small></b><span class="mname">{_esc(big.resort.name.upper())}<br>7 DAY FORECAST</span></div>
<div class="metric"><small>FLIGHT POWDER INDEX (TOP)</small>{_gauge(top.powder_index)}
<div class="gaugeval">{top.powder_index}<small>/100</small></div><span class="mname">{_esc(top.resort.name.upper())}</span></div>
<div class="metric"><small>POWDER ALERTS</small><div class="micon orange">{ICONS["alert"]}</div>
<b>{d.powder_alert_count}</b><span class="mname">RESORTS<br>40cm+ FORECAST</span></div>
<div class="metric"><small>BEST DAY TO RIDE</small><div class="micon">{ICONS["cal"]}</div>
<b>{best_day_label}</b><span class="mname">{best_day_date}</span></div>
<div class="metric"><small>OVERALL STORM RISK</small><div class="micon orange">{ICONS["storm"]}</div>
<b class="orange">{_esc(d.overall_storm_risk)}</b><span class="mname">{_esc(risk_region.upper())}</span></div>
</div>

<div class="secthead"><h2>THIS WEEK'S BIGGEST SNOWFALL (7 DAY FORECAST)</h2><a href="#forecasts">VIEW ALL RESORTS →</a></div>
<div class="top3">{top3}</div>

<div class="grid2" id="forecasts">{tables}</div>

<div class="grid3">
<section class="panel"><h3>POWDER ALERTS</h3>{alerts}
<a class="viewall" href="#forecasts">WHAT IS A POWDER ALERT? →</a></section>
<section class="panel forecast"><h3>FLIGHT FORECAST</h3>{forecast_text}</section>
<section class="panel pick"><h3>FLIGHT PICK OF THE WEEK</h3>
<h4>{_esc(pick.resort.name.upper())}</h4><div>{_stars(pick.snow_score)}</div>
<ul><li>{pick.snowfall_7d_cm:.0f}cm forecast snowfall</li>
<li>Powder Index {pick.powder_index}/100</li>
<li>Best day {best_day_label} {best_day_date}</li>
<li>Forecast confidence {pick.confidence_label}</li></ul>
<a class="cta" href="{SITE}/pages/contact">PLAN YOUR TRIP →</a></section>
</div>

<div class="gridgear">
<section class="gearstrip"><h3>GEAR RECOMMENDATION</h3><div class="gearitems">{gear}</div></section>
<section class="panel workshop"><h3>WORKSHOP TIP OF THE WEEK</h3>
<p>Heading to the mountains this week? A fresh tune will make a huge difference.</p>
<p>Hot wax and sharp edges will give you more speed, more control and more fun.</p>
<a class="cta" href="{SITE}/pages/waxing-tuning-and-repairs">WORKSHOP →</a></section>
<section class="panel rewards"><h3>FLIGHT REWARDS</h3>
<div class="micon" style="width:40px;height:40px;color:#f26a1b">{ICONS["gift"]}</div>
<p>Earn points every time you shop or get your gear tuned at Flight.</p>
<a class="cta" href="{SITE}/account">JOIN FLIGHT REWARDS →</a></section>
</div>

<section class="capture"><span class="cicon">{ICONS["mail"]}</span>
<div><h3>NEVER MISS A STORM</h3><p>Get the latest Snow Outlook every Monday morning.</p></div>
<form method="post" action="{SITE}/contact#contact_form">
<input type="email" name="contact[email]" placeholder="Your email address" required aria-label="Email address">
<button class="cta" type="submit">SIGN ME UP</button></form></section>

<div class="trust">{trust}</div>
</main>

<footer><div class="foot-in">
<div><img src="/static/flight-snowsports-logo.png" alt="Flight Snowsports">
<p>Flight Snowsports is Australia's independent snowboard specialist. We live and breathe snowboarding.</p>
<p>18B Stack Street, Fremantle WA</p></div>
<div><h4>SHOP</h4><ul>
<li><a href="{SITE}/collections/snowboards">Snowboards</a></li>
<li><a href="{SITE}/collections/boots">Boots</a></li>
<li><a href="{SITE}/collections/bindings">Bindings</a></li>
<li><a href="{SITE}/collections/outerwear">Outerwear</a></li>
<li><a href="{SITE}/collections/accessories">Accessories</a></li>
<li><a href="{SITE}/collections/boxing-day-sale">Sale</a></li></ul></div>
<div><h4>RESOURCES</h4><ul>
<li><a href="#forecasts">Storm Watch</a></li>
<li><a href="{SITE}/pages/custom-snowboards-1">Custom Snowboards</a></li>
<li><a href="{SITE}/pages/promotional-snowboards">Corporate Boards</a></li>
<li><a href="{SITE}/pages/contact">Tune Centre</a></li>
<li><a href="{SITE}/pages/contact">Size Charts</a></li></ul></div>
<div><h4>CUSTOMER CARE</h4><ul>
<li><a href="{SITE}/pages/contact">Contact Us</a></li>
<li><a href="{SITE}/pages/contact">Shipping</a></li>
<li><a href="{SITE}/pages/contact">Returns</a></li>
<li><a href="{SITE}/pages/contact">FAQs</a></li>
<li><a href="{SITE}/pages/contact">Terms &amp; Conditions</a></li></ul></div>
<div><h4>STAY CONNECTED</h4>
<p>Subscribe for the latest gear, snow news and Storm Watch updates.</p>
<form class="footform" method="post" action="{SITE}/contact#contact_form">
<input type="email" name="contact[email]" placeholder="Your email address" required aria-label="Email address">
<button class="cta" type="submit">JOIN</button></form></div>
</div>
<div class="copy"><span>© {d.last_updated.year} Flight Snowsports. All Rights Reserved.</span>
<span>{_esc(d.attribution)}</span></div>
</footer>
</body></html>"""
    return body
