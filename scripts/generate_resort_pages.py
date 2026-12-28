#!/usr/bin/env python3
"""Generate page templates, subnav snippet, SEO list from resorts.json + resort_links.json.
Links verified 28 Dec 2026 from official sites (see resort_links.json notes).
"""
import json, os
ROOT=os.path.expanduser('~/workspace/flight-storm-watch/build')
resorts=json.load(open(f'{ROOT}/app/resorts.json'))
links={r['slug']:r for r in json.load(open(f'{ROOT}/app/resort_links.json'))['resorts']}
COUNTRY={'AU':'Australia','NZ':'New Zealand','JP':'Japan','CA':'Canada'}
# Dark/black logos invisible on black Official tile -> white version via CSS (audited 28 Dec 2026)
LOGO_INVERT={'coronet-peak','hakuba','madarao','mount-hotham','mt-hutt','nozawa-onsen','revelstoke','shiga-kogen','the-remarkables','tomamu','zao-onsen'}
out=[]
for r in resorts:
    l=links[r['slug']]
    out.append({**l,'name':r['name'],'country':r['country'],'region':r['region'],
      'page_handle':f"stormwatch-{r['slug']}",'verified':'2026-12-28'})
json.dump({'verified':'2026-12-28','note':'Official-site URLs verified via search/open; null=unverified. Link-out only.',
 'resorts':out},open(f'{ROOT}/app/resort_links.json','w'),indent=1)
os.makedirs(f'{ROOT}/shopify/templates',exist_ok=True)
os.makedirs(f'{ROOT}/shopify/snippets',exist_ok=True)
seo=[]
for r,l in zip(resorts,out):
    settings={'json_url':'','demo_mode':True,'resort_slug':r['slug'],'resort_name':r['name'],
      'country_label':COUNTRY[r['country']],'region_label':f"{r['region']}, {COUNTRY[r['country']]}",
      'gear_label':'SHOP TRAVEL ESSENTIALS →','gear_link':'shopify://collections/travel-essentials'}
    for k,sk in [('webcam','webcam_url'),('snow_report','snow_report_url'),('trail_map','trail_map_url'),('official','official_url')]:
        if l[k]: settings[sk]=l[k]
    if r['slug'] in LOGO_INVERT: settings['logo_invert']=True
    tpl={'sections':{'main':{'type':'flight-stormwatch-resort','settings':settings}},'order':['main']}
    json.dump(tpl,open(f"{ROOT}/shopify/templates/page.stormwatch-{r['slug']}.json",'w'),indent=1)
    seo.append({'handle':l['page_handle'],'title':f"{r['name']} Snow Forecast",
      'seo_title':f"{r['name']} Snow Forecast — 7-Day Outlook, Powder Index & Webcams | Flight Stormwatch",
      'meta_description':f"{r['name']} 7-day snow forecast, Flight Powder Index, best day to ride, official webcams, snow report and trail map links. Updated twice daily by Flight Snowsports Perth."})
json.dump(seo,open(f'{ROOT}/shopify/resort-pages-seo.json','w'),indent=1)
# Subnav snippet
def dropdown(label,items,cls=''):
    lis=''.join(f'<li><a href="{h}">{n}</a></li>' for n,h in items)
    return f'<details class="fsw-subnav-drop {cls}"><summary>{label} ▾</summary><ul>{lis}</ul></details>'
def resort_items(cc): return [(r['name'],f"/pages/stormwatch-{r['slug']}") for r in resorts if r['country']==cc]
def ext_items(key): return [(l['name'],l[key]) for l in out if l[key]]
all_items=[]
for cc in ['JP','CA','AU','NZ']:
    all_items.append((f"— {COUNTRY[cc]} —",'#'))
    all_items+=resort_items(cc)
html=f'''{{% comment %}} Flight Stormwatch subnav (28 Dec 2026). Below breadcrumbs, above hero.
Season-aware via store month (Perth): Nov-Apr Japan/Canada, May-Oct AU/NZ.
Webcams/Snow Reports dropdowns link OFFICIAL resort pages (verified 28 Dec 2026). {{% endcomment %}}
{{% assign fsw_month = 'now' | date: '%m' | plus: 0 %}}
<nav class="fsw-subnav" aria-label="Stormwatch">
 <a class="fsw-subnav-brand" href="/pages/storm-watch">STORMWATCH</a>
 <a href="/pages/storm-watch">Overview</a>
 {{% if fsw_month >= 11 or fsw_month <= 4 %}}
 {dropdown('Japan Resorts',resort_items('JP'))}
 {dropdown('Canada Resorts',resort_items('CA'))}
 {{% else %}}
 {dropdown('Australia Resorts',resort_items('AU'))}
 {dropdown('NZ Resorts',resort_items('NZ'))}
 {{% endif %}}
 {dropdown('All Resorts',all_items,'fsw-subnav-wide')}
 {dropdown('Webcams',ext_items('webcam'),'fsw-subnav-wide')}
 {dropdown('Snow Reports',ext_items('snow_report'),'fsw-subnav-wide')}
 <a href="/pages/storm-watch#fsw-signup">Monday Outlook</a>
</nav>
<style>
.fsw-subnav{{position:sticky;top:0;z-index:30;display:flex;gap:4px;align-items:center;background:#07182e;border-bottom:2px solid #f26a1b;padding:8px 16px;overflow-x:auto;white-space:nowrap;font-family:Jost,system-ui,sans-serif;scrollbar-width:none}}
.fsw-subnav::-webkit-scrollbar{{display:none}}
.fsw-subnav a,.fsw-subnav summary{{color:#eef4fb;text-decoration:none;font-weight:600;font-size:14px;letter-spacing:.4px;padding:8px 12px;border-radius:8px;cursor:pointer;list-style:none}}
.fsw-subnav a:hover,.fsw-subnav summary:hover{{background:#0e2a4a;color:#fff}}
.fsw-subnav-brand{{color:#f26a1b!important;font-weight:800;letter-spacing:1.5px}}
.fsw-subnav-drop{{position:relative}}
.fsw-subnav-drop ul{{position:absolute;left:0;top:calc(100% + 6px);background:#081a30;border:1px solid #1d3a5f;border-radius:12px;padding:8px;margin:0;list-style:none;min-width:220px;max-height:60vh;overflow:auto;box-shadow:0 18px 40px rgba(0,0,0,.5);z-index:40}}
.fsw-subnav-drop li a{{display:block;padding:7px 10px;font-weight:500}}
.fsw-subnav-wide ul{{min-width:260px}}
@media(max-width:640px){{.fsw-subnav{{padding:6px 8px}}.fsw-subnav a,.fsw-subnav summary{{font-size:13px;padding:7px 9px}}}}
</style>
'''
# Subnav snippet is hand-maintained after 28 Dec 2026 (breadcrumb hide +
# dropdown portal fix: overflow-x:auto clipped absolute menus). Never
# overwrite an existing snippet from this generator.
_subnav=f'{ROOT}/shopify/snippets/fsw-subnav.liquid'
if os.path.exists(_subnav):
    print('subnav exists - left untouched (hand-maintained)')
else:
    open(_subnav,'w').write(html)
total=sum(1 for l in out for k in ['official','snow_report','webcam','trail_map'] if l[k])
print(f"resorts={len(out)} links_verified={total}/{len(out)*4} nulls={len(out)*4-total}")
print([ (l['slug'],k) for l in out for k in ['official','snow_report','webcam','trail_map'] if not l[k]])
