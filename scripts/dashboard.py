"""Self-contained HTML page for the catalogue: where droughts went deeper than the weather explains, the state
of storage now, the record of each place against its natural range, and the largest such droughts."""
import json, os, sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import null_model as nm
from make_basemap import equal_earth
from catalogue import areas

HERE = os.path.dirname(__file__)
SRC = os.environ.get("OUT", "outputs/results")
CAT = os.path.join(SRC, "catalogue")
DST = os.path.join(SRC, "dashboard"); os.makedirs(DST, exist_ok=True)
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
EXAMPLE_REGION, EXAMPLE_LABEL = "California Central Valley", "California's Central Valley"
# map regions for the zoom buttons: lon_min, lon_max, lat_min, lat_max
ZOOMS = [("World", None), ("Middle East and North Africa", (-18, 64, 10, 43)), ("South and Central Asia", (44, 98, 5, 56)),
         ("Europe and Russia", (-12, 100, 40, 72)), ("North America", (-128, -62, 14, 58)), ("South America", (-82, -34, -56, 13)),
         ("Africa south of the Sahara", (-20, 52, -36, 16))]


def r1(v):
    return None if v is None or not np.isfinite(v) else round(float(v), 1)


def r2(v):
    return None if v is None or not np.isfinite(v) else round(float(v), 2)


def roll12(x):
    return pd.Series(x).rolling(12, center=True, min_periods=9).mean().values


def month(ym):
    y, m = str(ym)[:7].split("-")
    return f"{MONTHS[int(m) - 1]} {y}"


def coord(lat, lon):
    return f"{abs(lat):.1f}° {'N' if lat >= 0 else 'S'}, {abs(lon):.1f}° {'E' if lon >= 0 else 'W'}"


def box(b):
    """Projected bounding box of a lon/lat box."""
    lo, la = np.meshgrid(np.linspace(b[0], b[1], 30), np.linspace(b[2], b[3], 30))
    x, y = equal_earth(lo.ravel(), la.ravel())
    return [round(float(x.min()) * 1000), round(float(-y.max()) * 1000), round(float(x.max() - x.min()) * 1000),
            round(float(y.max() - y.min()) * 1000)]


def volume(sig):
    """90% range of the total, from the natural histories (volume_range.py); without them, the sum of each
    drought's own bounds, labelled as such."""
    f = os.path.join(SRC, "volume_range.json")
    if os.path.exists(f):
        v = json.load(open(f))
        return {"km3_lo": round(v["total_km3_90"][0]), "km3_hi": round(v["total_km3_90"][1]), "km3_range": "90% range"}
    return {"km3_lo": round(float(-sig.human_km3_hi.sum())), "km3_hi": round(float(-sig.human_km3_lo.sum())),
            "km3_range": "sum of each drought's 90% bounds"}


def main():
    U = pd.read_parquet(f"{nm.D}/units.parquet")
    U["area_km2"] = areas(U)
    C = pd.read_csv(f"{CAT}/human_deepened_droughts.csv")
    S = pd.read_csv(f"{CAT}/current_state.csv").set_index("mascon")
    env = pd.read_parquet(f"{SRC}/human_envelopes.parquet")
    pn = pd.read_csv(f"{HERE}/place_names.csv").set_index("mascon").fillna("")
    # in the United States, the state as well, since many places there are flagged
    names = pn.apply(lambda r: f"{r.state}, {r.country}" if r.get("state", "") else r.country, axis=1)
    sig = C[C.significantly_deeper]
    places = {}
    for u in sorted(set(S.index) | set(C.mascon)):
        lat, lon = float(U.loc[u, "lat"]), float(U.loc[u, "lon"])
        x, y = equal_earth(lon, lat)
        c = C[C.mascon == u]; s = sig[sig.mascon == u]
        st = S.loc[u] if u in S.index else None
        places[int(u)] = {
            "x": round(float(x) * 1000, 1), "y": round(-float(y) * 1000, 1),
            "name": names.get(u, "") or "Open ocean margin", "at": coord(lat, lon),
            "region": (st.region if st is not None and isinstance(st.region, str) else ""),
            "n": int(len(c)), "nd": int(len(s)), "km3": r2(-s.human_km3.sum()) if len(s) else 0,
            "state": None if st is None else st.state.split()[0],
            "gap_cm": None if st is None else r1(-st.below_natural_low_cm),
            "gap_km3": None if st is None else r2(-st.below_natural_low_km3),
            "area": round(float(U.loc[u, "area_km2"]))}
    series = {}
    for u, g in env.groupby("unit"):
        if int(u) not in places: continue
        g = g.sort_values("ym"); keep = np.arange(len(g)) % 2 == 0
        o = roll12(g.obs.values)
        if "q50_12" in g:
            lo, mid, hi = g.q05_12.values, g.q50_12.values, g.q95_12.values
        else:
            lo, mid, hi = roll12(g.q05.values), roll12(g.q50.values), roll12(g.q95.values)
        t = [float(str(v)[:4]) + (int(str(v)[5:7]) - 0.5) / 12 for v in g.ym.values[keep]]
        series[int(u)] = [[round(a, 3) for a in t], [r1(v) for v in o[keep]], [r1(v) for v in lo[keep]],
                          [r1(v) for v in mid[keep]], [r1(v) for v in hi[keep]]]
    events = []
    for _, e in C.iterrows():
        ym = str(e.drought_minimum)
        events.append([int(e.mascon), float(ym[:4]) + (int(ym[5:7]) - 0.5) / 12, month(ym), bool(e.significantly_deeper),
                       r1(-e.human_cm), r1(-e.human_cm_hi), r1(-e.human_cm_lo),
                       r2(-e.human_km3), r2(-e.human_km3_hi), r2(-e.human_km3_lo)])
    as_of = str(S.as_of.max())
    # the worked example: the largest flagged drought in California's Central Valley, the best-known case
    # of groundwater depletion seen from space; anywhere else only if the current data flag none there
    reg = sig.mascon.map(lambda m: places[int(m)]["region"])
    pool = sig[reg == EXAMPLE_REGION] if (reg == EXAMPLE_REGION).any() else sig
    ex = pool.sort_values("human_km3").iloc[0] if len(pool) else None
    example = None if ex is None else {
        "id": int(ex.mascon),
        "label": EXAMPLE_LABEL if places[int(ex.mascon)]["region"] == EXAMPLE_REGION else places[int(ex.mascon)]["name"], "month": month(ex.drought_minimum),
        "t": float(str(ex.drought_minimum)[:4]) + (int(str(ex.drought_minimum)[5:7]) - 0.5) / 12,
        "obs": r1(-ex.fall_observed_cm), "nat": r1(-ex.fall_natural_cm), "cm": r1(-ex.human_cm),
        "km3": r1(-ex.human_km3), "lo": r1(-ex.human_km3_hi), "hi": r1(-ex.human_km3_lo)}
    zooms = [[n, None if b is None else box(b)] for n, b in ZOOMS]
    data = {"places": places, "series": series, "events": events, "as_of": month(as_of), "example": example,
            "zooms": zooms,
            "first": month(str(env.ym.min())), "last": month(str(env.ym.max())),
            "n_places": int(len(S)), "n_events": int(len(C)), "n_sig": int(len(sig)),
            "n_sig_places": int(sig.mascon.nunique()),
            "km3_sig": round(float(-sig.human_km3.sum())), **volume(sig),
            "n_below": int((S.state == "below natural range").sum()),
            "km3_below": round(float(-S.below_natural_low_km3.sum()))}
    land = open(f"{HERE}/basemap_land.txt").read()
    html = (TEMPLATE.replace("/*DATA*/", json.dumps(data, separators=(",", ":"), ensure_ascii=False))
            .replace("<!--LAND-->", land))
    with open(f"{DST}/index.html", "w") as f:
        f.write(html)
    import shutil
    web = os.environ.get("WEB")
    if web:
        os.makedirs(f"{web}/catalogue", exist_ok=True)
        with open(f"{web}/index.html", "w") as f:
            f.write(html.replace("../catalogue/", "catalogue/"))
        for n in ("human_deepened_droughts.csv", "current_state.csv"):
            shutil.copy(f"{CAT}/{n}", f"{web}/catalogue/{n}")
    print("dashboard:", f"{DST}/index.html", round(len(html) / 1e6, 2), "MB")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Where droughts went deeper than the weather explains</title>
<meta name="description" content="Droughts on farmed and irrigated land that went deeper than the weather explains, measured from satellite gravity against a natural baseline. Dr. Ines Gasmi.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Public+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
:root{--bg:#eef2f3;--card:#fff;--ink:#0f2a37;--ink2:#4f6370;--ink3:#7c8d97;--rule:#d6dfe3;--land:#dbe2e5;
--loss:#b4471b;--loss-soft:rgba(180,71,27,.22);--use:#d9a877;--within:#9aa8b0;--above:#2f78b5;
--band:#cfe2ee;--mid:#5f8fb0;--obs:#0f2a37;--focus:#0f2a37}
@media (prefers-color-scheme:dark){:root{--bg:#0e1a21;--card:#14242d;--ink:#e6eef2;--ink2:#a9bac4;--ink3:#7f939e;--rule:#26404d;
--land:#1f333d;--loss:#ec7a45;--loss-soft:rgba(236,122,69,.28);--use:#b88a5e;--within:#6d808b;--above:#5ea3dc;
--band:#1e4259;--mid:#7fb0d3;--obs:#eef4f7;--focus:#e6eef2}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Public Sans",system-ui,-apple-system,"Segoe UI",sans-serif;
font-variant-numeric:tabular-nums}
.wrap{max-width:1180px;margin:0 auto;padding:0 28px}
header{padding:40px 0 10px}
h1{font-size:clamp(30px,4.2vw,46px);line-height:1.08;font-weight:700;letter-spacing:-.02em;margin:0 0 14px;max-width:18ch}
.lede{font-size:18px;color:var(--ink2);max-width:64ch;margin:0}
h2.sec{font-size:24px;line-height:1.2;margin:44px 0 6px;font-weight:700}
.sub{color:var(--ink2);margin:0 0 16px;max-width:70ch}
.card{background:var(--card);border:1px solid var(--rule);border-radius:10px;padding:18px 20px}
button{font:inherit}
.pill{font-size:15px;font-weight:600;padding:8px 14px;border-radius:999px;border:1px solid var(--rule);background:var(--card);
color:var(--ink2);cursor:pointer}
.pill[aria-pressed=true]{background:var(--ink);border-color:var(--ink);color:var(--bg)}
.pill.small{font-size:13.5px;padding:5px 11px}
button:focus-visible,#marks circle:focus-visible,input:focus-visible{outline:2px solid var(--focus);outline-offset:2px}

/* worked example */
.explain{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:26px;align-items:center}
#ex{width:100%;height:300px;display:block}
.steps{min-height:230px;display:flex;flex-direction:column}
.stepno{font-size:14px;color:var(--ink3);margin:0 0 6px}
.steptext{font-size:18.5px;line-height:1.5;margin:0;flex:1}
.steptext b{font-weight:700}
.nav{display:flex;gap:8px;align-items:center;margin-top:16px}
.nav .dots{display:flex;gap:6px;margin-left:auto}
.nav .dots i{width:8px;height:8px;border-radius:50%;background:var(--rule);display:block}
.nav .dots i.on{background:var(--ink)}
.go{background:var(--ink);color:var(--bg);border:0;border-radius:999px;padding:9px 18px;font-weight:600;cursor:pointer}
.back{background:none;border:1px solid var(--rule);color:var(--ink);border-radius:999px;padding:8px 16px;font-weight:600;cursor:pointer}
.back[disabled]{opacity:.35;cursor:default}
svg text{fill:var(--ink3);font-size:11.5px}
svg .lbl{fill:var(--ink);font-size:12.5px;font-weight:600}
svg .lbl.loss{fill:var(--loss)}
.fade{animation:fade .7s ease both}
@keyframes fade{from{opacity:0}to{opacity:1}}

/* map */
.views{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 12px}
.stage{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:20px;align-items:start}
.mapcard{padding:12px 12px 14px;position:relative}
.zooms{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 8px}
#map{width:100%;height:auto;display:block;border-radius:6px}
#map .land{fill:var(--land)}
#marks circle{cursor:pointer;stroke:var(--card)}
#marks circle.sel{stroke:var(--ink)}
.key{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:14px;color:var(--ink2);padding:8px 4px 0}
.key span{display:inline-flex;align-items:center;gap:7px}.key i{display:inline-block;border-radius:50%}
.keynote{font-size:13.5px;color:var(--ink3);padding:4px 4px 0;margin:0}
.timebar{display:none;align-items:center;gap:12px;padding:10px 4px 0}
.timebar.on{display:flex}
.timebar input{flex:1;accent-color:var(--loss)}
.timebar .when{font-weight:700;min-width:78px}
.play{width:38px;height:38px;border-radius:50%;border:0;background:var(--ink);color:var(--bg);cursor:pointer;font-size:15px}
.tally{font-size:14.5px;color:var(--ink2);padding:6px 4px 0;margin:0;min-height:22px}
#tip{position:absolute;pointer-events:none;background:var(--ink);color:var(--bg);font-size:13.5px;line-height:1.35;
padding:7px 10px;border-radius:6px;max-width:250px;opacity:0;transition:opacity .12s;z-index:2}
.place h3{font-size:22px;line-height:1.2;margin:0;font-weight:700}
.place .at{font-size:14px;color:var(--ink3);margin:2px 0 10px}
.place p{margin:0 0 8px}
#chart{width:100%;height:230px;display:block;margin-top:4px}
.chartkey{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:13px;color:var(--ink2);margin-top:4px}
.chartkey span{display:inline-flex;align-items:center;gap:6px}
.dlist{list-style:none;margin:12px 0 0;padding:10px 0 0;border-top:1px solid var(--rule);font-size:14.5px}
.dlist li{display:grid;grid-template-columns:82px 1fr auto;gap:10px;padding:4px 0;align-items:baseline}
.dlist .d{color:var(--ink3)}.dlist .v{font-weight:600}
.tag{font-size:12.5px;padding:1px 8px;border-radius:999px;background:var(--bg);color:var(--ink2);justify-self:start}
.tag.deep{background:var(--loss);color:#fff}

/* ranked list */
.rank{list-style:none;margin:0;padding:0}
.rank button{all:unset;box-sizing:border-box;display:grid;grid-template-columns:minmax(0,1.3fr) 92px minmax(0,2fr) 92px;gap:14px;
align-items:center;width:100%;padding:9px 10px;border-radius:8px;cursor:pointer}
.rank button:hover,.rank button.sel{background:var(--bg)}
.rank .nm{font-weight:600;line-height:1.25}.rank .nm small{display:block;font-weight:400;color:var(--ink3);font-size:13px}
.rank .when{color:var(--ink2);font-size:14.5px}.rank .val{text-align:right;font-weight:600}
.bar{position:relative;height:14px}
.bar .rg{position:absolute;top:6px;height:2px;background:var(--loss);opacity:.45}
.bar .b{position:absolute;top:1px;height:12px;background:var(--loss);border-radius:0 4px 4px 0;transform-origin:left;
transition:transform .6s ease}
.rank.pre .bar .b{transform:scaleX(0)}
.rankhead{display:grid;grid-template-columns:minmax(0,1.3fr) 92px minmax(0,2fr) 92px;gap:14px;padding:0 10px 6px;
font-size:13px;color:var(--ink3);border-bottom:1px solid var(--rule);margin-bottom:4px}
.rankhead span:last-child{text-align:right}
.more{margin-top:10px;background:none;border:1px solid var(--rule);color:var(--ink);padding:8px 14px;border-radius:999px;
cursor:pointer;font-weight:600}
.about{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:26px;margin:44px 0 0;padding:26px 0 0;border-top:1px solid var(--rule)}
.about h4{margin:0 0 6px;font-size:16px}.about p{margin:0;color:var(--ink2);font-size:15px}
footer{padding:30px 0 40px;color:var(--ink3);font-size:14px}
a{color:var(--above)}
@media(max-width:900px){.explain,.stage{grid-template-columns:1fr}.about{grid-template-columns:1fr}.steps{min-height:0}
.rank button,.rankhead{grid-template-columns:minmax(0,1fr) 74px 70px}.rank .bar,.rankhead .bh{display:none}#ex{height:240px}}
@media (prefers-reduced-motion:reduce){.fade{animation:none}.bar .b{transition:none}}
</style></head><body>
<div class="wrap">
<header>
<h1>Where droughts went deeper than the weather explains</h1>
<p class="lede">Satellites weigh the water stored on land. A baseline learned from land that people barely use shows
how far storage would have fallen in the same weather. On farmed and irrigated land, some droughts went deeper than
that. The extra loss is human influence: water taken by pumping, diversions and reservoirs, and, the evidence
shows, the way farmland itself holds and loses water.</p>
</header>

<section aria-labelledby="h-ex">
<h2 class="sec" id="h-ex">How to read the results, with one drought</h2>
<div class="card explain">
<svg id="ex" role="img" aria-label="Worked example: storage at one place against its natural range"></svg>
<div class="steps">
<p class="stepno" id="stepno"></p>
<p class="steptext" id="steptext" aria-live="polite"></p>
<div class="nav"><button class="back" id="back" type="button">Back</button><button class="go" id="next" type="button">Next</button>
<span class="dots" id="dots"></span></div>
</div>
</div>
</section>

<section aria-labelledby="h-map">
<h2 class="sec" id="h-map">Every place, worldwide</h2>
<p class="sub" id="summary"></p>
<div class="views" role="group" aria-label="Map view">
<button class="pill" type="button" data-view="loss" aria-pressed="true">Droughts deeper than the weather explains</button>
<button class="pill" type="button" data-view="time" aria-pressed="false">Storage over time</button>
</div>
<div class="stage">
<div class="card mapcard">
<div class="zooms" id="zooms" role="group" aria-label="Zoom to a region"></div>
<svg id="map" role="img" aria-label="World map of farmed and irrigated places"><path class="land" d="<!--LAND-->"/><g id="marks"></g></svg>
<div id="tip"></div>
<div class="timebar" id="timebar"><button class="play" id="play" type="button" aria-label="Play">▶</button>
<input type="range" id="slider" min="0" max="1" value="1" aria-label="Month"><span class="when" id="when"></span></div>
<p class="tally" id="tally"></p>
<div class="key" id="key"></div>
<p class="keynote" id="keynote"></p>
</div>
<div class="card place" aria-live="polite">
<h3 id="pname"></h3><div class="at" id="pat"></div>
<p id="pstory"></p>
<svg id="chart" role="img" aria-label="Water stored at this place against its natural range"></svg>
<div class="chartkey">
<span><svg width="22" height="10"><rect width="22" height="10" rx="2" fill="var(--band)"/></svg>Natural range</span>
<span><svg width="22" height="10"><line x1="0" y1="5" x2="22" y2="5" stroke="var(--obs)" stroke-width="2.2"/></svg>Measured</span>
<span><svg width="22" height="10"><rect width="22" height="10" rx="2" fill="var(--loss-soft)"/></svg>Lost beyond the natural fall</span>
</div>
<ul class="dlist" id="dlist"></ul>
</div>
</div>
</section>

<section aria-labelledby="h-rank">
<h2 class="sec" id="h-rank">The largest droughts deeper than the weather explains</h2>
<p class="sub">Water lost beyond the natural fall for the same weather. The thin line is the 90% range. Select a
drought to see its place.</p>
<div class="rankhead"><span>Place</span><span>Lowest point</span><span class="bh">Extra water lost</span><span>km³</span></div>
<ul class="rank pre" id="rank"></ul>
<button class="more" id="more" type="button"></button>
</section>

<section class="about">
<div><h4>What is measured</h4><p>GRACE and GRACE-FO satellites measure changes in Earth's gravity, which show how much
water the land holds, in blocks about 300 km across. The record shown runs from <span id="first"></span> to
<span id="last"></span>.</p></div>
<div><h4>How the natural range is found</h4><p>A model learned only on near-natural land gives the range of storage
each place would show under its observed weather. It was accepted only after passing tests on regions locked away
before it was built.</p></div>
<div><h4>What a flag means, and what it does not</h4><p>A drought is flagged only if even the low end of its
uncertainty range is deeper than natural. Near-natural places are flagged 2% of the time; farmed and irrigated
places 11%. Rain-fed farmland without irrigation is flagged as often, so a flag shows human influence, not water
use alone. Most flags are on mid-latitude farmland, where no natural land is left to learn from; the clearest
cases are where heavy irrigation is documented, as in Iran and the Tigris–Euphrates.</p></div>
</section>

<footer>
<p>The Missing Baseline, Dr. Ines Gasmi. Data: NASA JPL GRACE/GRACE-FO mascons, TerraClimate, ERA5-Land; map from
Natural Earth. Full catalogue: <a href="../catalogue/human_deepened_droughts.csv">droughts (CSV)</a>,
<a href="../catalogue/current_state.csv">storage now (CSV)</a>.
Method and results: <a href="https://github.com/Inesgas/the-missing-baseline">github.com/Inesgas/the-missing-baseline</a>.
Cite as <a href="https://doi.org/10.5281/zenodo.25345027">doi:10.5281/zenodo.25345027</a>. Text and figures CC BY 4.0.</p>
</footer>
</div>
<script>
const D=/*DATA*/;
const NS="http://www.w3.org/2000/svg",P=D.places,ids=Object.keys(P).map(Number);
const $=s=>document.querySelector(s),el=(t,a)=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);return e};
const RM=matchMedia("(prefers-reduced-motion: reduce)").matches;
const fmt=(v,d=1)=>v==null?"–":(Math.abs(v)<10&&d?v.toFixed(d):Math.round(v).toLocaleString("en"));
const MON=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const mlabel=t=>{const y=Math.floor(t);return MON[Math.min(11,Math.floor((t-y)*12))]+" "+y};
const ease=x=>x<.5?2*x*x:1-Math.pow(-2*x+2,2)/2;
function tween(ms,f,done){if(RM){f(1);done&&done();return}const t0=performance.now();
 (function fr(n){const k=Math.min(1,(n-t0)/ms);f(ease(k));k<1?requestAnimationFrame(fr):done&&done()})(t0)}
const deepOf=i=>D.events.filter(e=>e[0]===i&&e[3]);

// one chart routine for the worked example and the place panel
function chart(sv,i,o){sv.innerHTML="";const S=D.series[i];if(!S)return;
 const W=sv.clientWidth||460,H=sv.clientHeight||240,m={l:36,r:10,t:16,b:24};sv.setAttribute("viewBox",`0 0 ${W} ${H}`);
 const [t,ob,lo,mid,hi]=S,x0=o.x0??t[0],x1=o.x1??t[t.length-1];
 const inx=k=>t[k]>=x0-.3&&t[k]<=x1+.3;
 const vals=[];t.forEach((v,k)=>{if(inx(k))[ob[k],lo[k],hi[k]].forEach(z=>z!=null&&vals.push(z))});
 let y0=Math.min(...vals),y1=Math.max(...vals);const pad=(y1-y0)*.08;y0-=pad;y1+=pad;
 const X=v=>m.l+(v-x0)/(x1-x0)*(W-m.l-m.r),Y=v=>m.t+(y1-v)/(y1-y0)*(H-m.t-m.b);
 const clip=el("clipPath",{id:sv.id+"c"});clip.appendChild(el("rect",{x:m.l,y:0,width:W-m.l-m.r,height:H}));sv.appendChild(clip);
 const g=el("g",{"clip-path":`url(#${sv.id}c)`});
 const span=y1-y0,step=span>120?40:span>60?20:span>24?10:5;
 for(let v=Math.ceil(y0/step)*step;v<=y1;v+=step){sv.appendChild(el("line",{x1:m.l,x2:W-m.r,y1:Y(v),y2:Y(v),stroke:"var(--rule)","stroke-width":v===0?1.2:.6}));
  const tx=el("text",{x:m.l-6,y:Y(v)+4,"text-anchor":"end"});tx.textContent=v;sv.appendChild(tx)}
 const ys=(x1-x0)>12?4:(x1-x0)>5?2:1;
 for(let yr=Math.ceil(x0/ys)*ys;yr<=x1;yr+=ys){const tx=el("text",{x:X(yr),y:H-6,"text-anchor":"middle"});tx.textContent=yr;sv.appendChild(tx)}
 sv.appendChild(g);
 const seg=(arr)=>{let d="",on=false;t.forEach((v,k)=>{if(arr[k]==null){on=false;return}d+=(on?"L":"M")+X(v).toFixed(1)+","+Y(arr[k]).toFixed(1);on=true});return d};
 if(o.band){let up="",dn="";t.forEach((v,k)=>{if(lo[k]!=null&&hi[k]!=null)up+=(up?"L":"M")+X(v).toFixed(1)+","+Y(hi[k]).toFixed(1)});
  for(let k=t.length-1;k>=0;k--)if(lo[k]!=null&&hi[k]!=null)dn+="L"+X(t[k]).toFixed(1)+","+Y(lo[k]).toFixed(1);
  const b=el("path",{d:up+dn+"Z",fill:"var(--band)"});if(o.fadeBand)b.classList.add("fade");g.appendChild(b);
  const md=el("path",{d:seg(mid),fill:"none",stroke:"var(--mid)","stroke-width":1,"stroke-dasharray":"3 3"});if(o.fadeBand)md.classList.add("fade");g.appendChild(md)}
 // water taken in each deepened drought: between the natural median and the measured line, around the lowest point
 const shades=o.shade===true?deepOf(i).map(e=>e[1]):(o.shade||[]);
 for(const tm of shades){let a=null,b=null;t.forEach((v,k)=>{if(Math.abs(v-tm)<=1.6&&ob[k]!=null&&mid[k]!=null&&ob[k]<mid[k]){a=a??k;b=k}});
  if(a==null)continue;let d="";for(let k=a;k<=b;k++)if(ob[k]!=null)d+=(d?"L":"M")+X(t[k]).toFixed(1)+","+Y(ob[k]).toFixed(1);
  for(let k=b;k>=a;k--)if(mid[k]!=null)d+="L"+X(t[k]).toFixed(1)+","+Y(mid[k]).toFixed(1);
  const p=el("path",{d:d+"Z",fill:"var(--loss-soft)"});if(o.fadeShade)p.classList.add("fade");g.appendChild(p)}
 if(o.obs!==false){const p=el("path",{d:seg(ob),fill:"none",stroke:"var(--obs)","stroke-width":2.3,"stroke-linejoin":"round"});g.appendChild(p);
  if(o.drawObs&&!RM){const L=p.getTotalLength();p.style.strokeDasharray=L;p.style.strokeDashoffset=L;p.getBoundingClientRect();
   p.style.transition="stroke-dashoffset 1.6s ease";p.style.strokeDashoffset=0}}
 if(o.dots)for(const e of deepOf(i)){let k=0,b=1e9;t.forEach((v,j)=>{if(ob[j]!=null&&Math.abs(v-e[1])<b){b=Math.abs(v-e[1]);k=j}});
  g.appendChild(el("circle",{cx:X(t[k]),cy:Y(ob[k]),r:5,fill:"var(--loss)",stroke:"var(--card)","stroke-width":1.5}))}
 if(o.dotAt!=null){let k=0,b=1e9;t.forEach((v,j)=>{if(ob[j]!=null&&Math.abs(v-o.dotAt)<b){b=Math.abs(v-o.dotAt);k=j}});
  g.appendChild(el("circle",{cx:X(t[k]),cy:Y(ob[k]),r:5.5,fill:"var(--loss)",stroke:"var(--card)","stroke-width":1.5,class:"fade"}))}
 if(o.labels)for(const [txt,tm,arr,cls,dy] of o.labels){let k=0,b=1e9;t.forEach((v,j)=>{if(arr[j]!=null&&Math.abs(v-tm)<b){b=Math.abs(v-tm);k=j}});
  const right=X(t[k])>W*.6,tx=el("text",{x:X(t[k])+(right?-8:8),y:Y(arr[k])+(dy||0),"text-anchor":right?"end":"start",class:"lbl "+(cls||"")});
  tx.textContent=txt;tx.classList.add("fade");sv.appendChild(tx)}
 if(o.hover){const hl=el("line",{y1:m.t,y2:H-m.b,stroke:"var(--ink3)","stroke-width":.8,opacity:0}),lab=el("text",{y:m.t-3,opacity:0,"font-size":"12"});
  sv.appendChild(hl);sv.appendChild(lab);
  sv.onmousemove=ev=>{const r=sv.getBoundingClientRect(),px=(ev.clientX-r.left)*W/r.width;let k=0,b=1e9;
   t.forEach((v,j)=>{const d=Math.abs(X(v)-px);if(d<b){b=d;k=j}});if(ob[k]==null)return;
   hl.setAttribute("x1",X(t[k]));hl.setAttribute("x2",X(t[k]));hl.setAttribute("opacity",1);
   lab.textContent=`${mlabel(t[k])}: measured ${fmt(ob[k])} cm, natural ${fmt(lo[k])} to ${fmt(hi[k])}`;
   const right=X(t[k])>W*.55;lab.setAttribute("x",X(t[k])+(right?-6:6));lab.setAttribute("text-anchor",right?"end":"start");lab.setAttribute("opacity",1)};
  sv.onmouseleave=()=>{hl.setAttribute("opacity",0);lab.setAttribute("opacity",0)}}}

// worked example
const E=D.example;let step=0;
const STEPS=E?[
 ()=>`This is one place in <b>${E.label}</b> (${P[E.id].at}), where irrigation draws heavily on rivers and groundwater. The dark line is the water stored there,
  as measured by the satellites: twelve-month averages, in centimetres of water spread over about ${(Math.round(P[E.id].area/1000)*1000).toLocaleString("en")} km².`,
 ()=>`The blue band is the <b>natural range</b>: where storage would have moved under the same rain, heat and snow, without people.
  It comes from a model that learned only from places where people use little water.`,
 ()=>`Then came a drought, at its worst around <b>${E.month}</b>. Under that weather alone, storage would have fallen about <b>${fmt(E.nat)} cm</b>.
  It actually fell <b>${fmt(E.obs)} cm</b>.`,
 ()=>`The difference, <b>${fmt(E.cm)} cm</b>, is the part the weather does not explain: here, most likely water taken for irrigation. Over this place that is about <b>${fmt(E.km3)} km³</b>
  (90% range ${fmt(E.lo)} to ${fmt(E.hi)}), the volume of some ${Math.round(E.km3*0.4).toLocaleString("en")} million Olympic swimming pools.`,
 ()=>`Every circle on the map below is a place like this one, tested the same way. ${D.n_sig} of ${D.n_events} droughts on farmed and irrigated land went deeper than the weather explains.`
]:[];
function showStep(prev){const sv=$("#ex"),i=E.id,S=D.series[i],t=S[0],T0=t[0],T1=t[t.length-1];
 const z0=Math.max(T0,E.t-4),z1=Math.min(T1,E.t+3);
 $("#stepno").textContent=`Step ${step+1} of ${STEPS.length}`;$("#steptext").innerHTML=STEPS[step]();
 $("#back").disabled=step===0;$("#next").textContent=step===STEPS.length-1?"Explore the map":"Next";
 $("#dots").innerHTML=STEPS.map((_,k)=>`<i class="${k===step?"on":""}"></i>`).join("");
 const base={band:step>=1,hover:false};
 if(step===0)chart(sv,i,{...base,drawObs:prev!==1});
 else if(step===1)chart(sv,i,{...base,fadeBand:prev===0});
 else if(step===2){const from=prev===1?[T0,T1]:[z0,z1];
  tween(900,k=>chart(sv,i,{...base,x0:from[0]+(z0-from[0])*k,x1:from[1]+(z1-from[1])*k}),
   ()=>chart(sv,i,{...base,x0:z0,x1:z1,labels:[[`Drought at its worst, ${E.month}`,E.t,S[1],"",28]],dotAt:E.t}))}
 else if(step===3)chart(sv,i,{...base,x0:z0,x1:z1,shade:[E.t],fadeShade:true,labels:[[`${fmt(E.cm)} cm beyond the natural fall`,E.t,S[1],"loss",28]],dotAt:E.t});
 else{tween(900,k=>chart(sv,i,{...base,x0:z0+(T0-z0)*k,x1:z1+(T1-z1)*k,shade:true}),()=>chart(sv,i,{...base,shade:true,dots:true}))}}
if(E){$("#next").onclick=()=>{if(step<STEPS.length-1){const p=step;step++;showStep(p)}else{pick(E.id);$("#h-map").scrollIntoView({behavior:RM?"auto":"smooth"})}};
 $("#back").onclick=()=>{if(step>0){const p=step;step--;showStep(p)}};}

// map
const FULL=[-2740,-1320,5480,2370];let vb=[...FULL],view="loss",sel=null;
const ASP=FULL[2]/FULL[3];
function fitBox(b){if(!b)return[...FULL];let [x,y,w,h]=b;const padw=w*.08,padh=h*.08;x-=padw;y-=padh;w+=2*padw;h+=2*padh;
 if(w/h>ASP){const nh=w/ASP;y-=(nh-h)/2;h=nh}else{const nw=h*ASP;x-=(nw-w)/2;w=nw}return[x,y,w,h]}
const svgMap=$("#map");svgMap.setAttribute("viewBox",FULL.join(" "));
const maxK=Math.max(...ids.map(i=>P[i].km3||0));
// timeline for "storage over time"
const TL=D.series[ids.find(i=>D.series[i])][0];const tIndex={};
for(const i of ids){const S=D.series[i];if(!S)continue;const m={};S[0].forEach((v,k)=>m[v.toFixed(3)]=k);tIndex[i]=m}
let tk=TL.length-1;
function stateAt(i,k){const S=D.series[i];if(!S)return null;const j=tIndex[i][TL[k].toFixed(3)];if(j==null)return null;
 const o=S[1][j],lo=S[2][j],hi=S[4][j];if(o==null||lo==null||hi==null)return null;
 if(o<lo)return{s:"below",km3:(lo-o)*1e-5*P[i].area};if(o>hi)return{s:"above"};return{s:"within"}}
// months with measurements; in a gap (between missions, or a missing month) the map holds the last measured month
const HAS=TL.map((_,k)=>ids.filter(i=>stateAt(i,k)).length>ids.length*.5);
const effK=k=>{while(k>0&&!HAS[k])k--;return k};
// last month with a value at most places
for(let k=TL.length-1;k>0;k--){let n=0;for(const i of ids)if(stateAt(i,k))n++;if(n>ids.length*.8){tk=k;break}}
const maxT=Math.max(...TL.map((_,k)=>Math.max(0,...ids.map(i=>{const s=stateAt(i,k);return s&&s.km3||0}))));
function style(i){const p=P[i];
 if(view==="loss")return p.nd?{r:18+72*Math.sqrt(p.km3/maxK),f:"var(--loss)",o:.85}:{r:10,f:"var(--use)",o:.95};
 const s=stateAt(i,effK(tk));if(!s)return{r:0,f:"none",o:0};
 if(s.s==="below")return{r:16+70*Math.sqrt(s.km3/maxT),f:"var(--loss)",o:.85};
 if(s.s==="above")return{r:10,f:"var(--above)",o:.9};return{r:9,f:"var(--within)",o:.7}}
const dots={};
function scaleK(){return vb[2]/FULL[2]}
function paint(){const k=Math.pow(scaleK(),.55);
 for(const i of ids){const c=dots[i],s=style(i);c.setAttribute("r",s.r*k);c.setAttribute("fill",s.f);c.setAttribute("fill-opacity",s.o);
  c.setAttribute("stroke-width",(i===sel?9:4)*k)}}
function build(){const g=$("#marks");g.innerHTML="";
 const order=[...ids].sort((a,b)=>(P[b].km3||0)-(P[a].km3||0));
 for(const i of order){const p=P[i],c=el("circle",{cx:p.x,cy:p.y,tabindex:0,role:"button","aria-label":`${p.name}, ${p.at}`});
  c.addEventListener("click",()=>pick(i));c.addEventListener("keydown",e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();pick(i)}});
  c.addEventListener("mousemove",e=>tip(e,i));c.addEventListener("mouseleave",()=>$("#tip").style.opacity=0);g.appendChild(c);dots[i]=c}}
function legend(){$("#key").innerHTML=view==="loss"
 ?`<span><i style="width:16px;height:16px;background:var(--loss)"></i>At least one drought deeper than the weather explains; size shows the extra water lost</span>
   <span><i style="width:10px;height:10px;background:var(--use)"></i>Farmed or irrigated, no drought clearly deeper</span>`
 :`<span><i style="width:16px;height:16px;background:var(--loss)"></i>Below natural range; size shows the shortfall</span>
   <span><i style="width:10px;height:10px;background:var(--within)"></i>Within</span><span><i style="width:10px;height:10px;background:var(--above)"></i>Above</span>`;
 $("#keynote").textContent=view==="loss"?`${D.n_places} farmed or irrigated places; ${D.n_sig_places} had at least one drought deeper than the weather explains. Select a circle for its story.`
 :"Twelve-month average storage against the natural range for the same weather. Press play to watch the record.";
 $("#timebar").classList.toggle("on",view==="time");tally()}
function tally(){if(view!=="time"){$("#tally").textContent="";return}let n=0,v=0;const k=effK(tk);
 for(const i of ids){const s=stateAt(i,k);if(s&&s.s==="below"){n++;v+=s.km3}}
 $("#when").textContent=mlabel(TL[tk]);$("#slider").value=tk;
 $("#tally").innerHTML=(k!==tk?`No satellite measurement for ${mlabel(TL[tk])}; showing ${mlabel(TL[k])}. `:"")+
  `<b>${n}</b> places below their natural range, together <b>${fmt(v)} km³</b> short.`}
function tip(e,i){const p=P[i],t=$("#tip"),box=$(".mapcard").getBoundingClientRect();let s;
 if(view==="loss")s=p.nd?`${p.nd} of ${p.n} droughts deeper than natural; ${fmt(p.km3)} km³ extra lost`:`${p.n} droughts, none clearly deeper`;
 else{const kk=effK(tk),st=stateAt(i,kk);s=!st?"No value this month":st.s==="below"?`${fmt(st.km3)} km³ below natural range in ${mlabel(TL[kk])}`:st.s==="above"?"Above natural range":"Within natural range"}
 t.innerHTML=`<b>${p.name}</b><br>${s}`;t.style.opacity=1;
 t.style.left=Math.min(e.clientX-box.left+14,box.width-260)+"px";t.style.top=(e.clientY-box.top+14)+"px"}
document.querySelectorAll("[data-view]").forEach(b=>b.addEventListener("click",()=>{view=b.dataset.view;stop();
 document.querySelectorAll("[data-view]").forEach(o=>o.setAttribute("aria-pressed",o===b));legend();paint()}));
// zoom buttons
$("#zooms").innerHTML=D.zooms.map((z,k)=>`<button class="pill small" type="button" data-z="${k}" aria-pressed="${k===0}">${z[0]}</button>`).join("");
document.querySelectorAll("[data-z]").forEach(b=>b.addEventListener("click",()=>{const to=fitBox(D.zooms[+b.dataset.z][1]),from=[...vb];
 document.querySelectorAll("[data-z]").forEach(o=>o.setAttribute("aria-pressed",o===b));
 tween(800,k=>{vb=from.map((v,j)=>v+(to[j]-v)*k);svgMap.setAttribute("viewBox",vb.join(" "));paint()})}));
// time controls
$("#slider").max=TL.length-1;
$("#slider").addEventListener("input",e=>{tk=+e.target.value;stop();paint();tally()});
let timer=null;function stop(){if(timer){clearInterval(timer);timer=null;$("#play").textContent="▶";$("#play").setAttribute("aria-label","Play")}}
$("#play").addEventListener("click",()=>{if(timer){stop();return}if(tk>=TL.length-1)tk=0;
 $("#play").textContent="❚❚";$("#play").setAttribute("aria-label","Pause");
 timer=setInterval(()=>{tk++;if(tk>=TL.length-1){tk=TL.length-1;stop()}paint();tally()},RM?400:140)});

// place panel
function pick(i){sel=i;Object.values(dots).forEach(c=>c.classList.remove("sel"));dots[i]&&dots[i].classList.add("sel");paint();
 const p=P[i];$("#pname").textContent=p.name;$("#pat").textContent=p.at+(p.region&&p.region!==p.name?`, ${p.region}`:"");
 const ev=deepOf(i).sort((a,b)=>b[7]-a[7]);
 let s=p.n===0?"No drought in the record.":p.nd===0?`${p.n} drought${p.n>1?"s":""} since ${D.first.slice(-4)}; none fell clearly deeper than the weather explains.`
  :`${p.n} drought${p.n>1?"s":""} since ${D.first.slice(-4)}, ${p.nd} deeper than the weather explains, losing about <b>${fmt(p.km3)} km³</b> beyond the natural fall.`;
 if(p.state==="below")s+=` In ${D.as_of}, storage was ${fmt(p.gap_cm)} cm below the natural range.`;
 else if(p.state==="above")s+=` In ${D.as_of}, storage was above the natural range.`;else if(p.state)s+=` In ${D.as_of}, storage was within the natural range.`;
 $("#pstory").innerHTML=s;chart($("#chart"),i,{band:true,shade:true,dots:true,hover:true});
 const all=D.events.filter(e=>e[0]===i).sort((a,b)=>a[1]-b[1]);
 $("#dlist").innerHTML=all.length?all.map(e=>`<li><span class="d">${e[2]}</span><span class="tag ${e[3]?"deep":""}">${e[3]?"Deeper than natural":"Within natural variation"}</span>
  <span class="v">${e[3]?fmt(e[7])+" km³":e[4]>=0?fmt(e[4])+" cm extra":fmt(-e[4])+" cm less"}</span></li>`).join(""):"";
 document.querySelectorAll(".rank button").forEach(b=>b.classList.toggle("sel",+b.dataset.id===i))}

// ranked list
const RANKED=D.events.filter(e=>e[3]).sort((a,b)=>b[7]-a[7]);let shown=12;const maxB=Math.max(...RANKED.map(e=>e[9]||e[7]));
function rank(){const ul=$("#rank");ul.innerHTML="";
 for(const e of RANKED.slice(0,shown)){const p=P[e[0]],li=document.createElement("li"),b=document.createElement("button");
  b.type="button";b.dataset.id=e[0];if(e[0]===sel)b.classList.add("sel");
  b.innerHTML=`<span class="nm">${p.name}<small>${p.at}</small></span><span class="when">${e[2]}</span>
   <span class="bar"><span class="rg" style="left:${100*e[8]/maxB}%;width:${100*(e[9]-e[8])/maxB}%"></span><span class="b" style="width:${100*e[7]/maxB}%"></span></span>
   <span class="val">${fmt(e[7])}</span>`;
  b.addEventListener("click",()=>{pick(e[0]);$("#h-map").scrollIntoView({behavior:RM?"auto":"smooth"})});li.appendChild(b);ul.appendChild(li)}
 const mb=$("#more");mb.style.display=RANKED.length>12?"":"none";mb.textContent=shown<RANKED.length?`Show all ${RANKED.length}`:"Show fewer"}
$("#more").addEventListener("click",()=>{shown=shown<RANKED.length?RANKED.length:12;rank();$("#rank").classList.remove("pre")});
new IntersectionObserver((en,ob)=>{if(en[0].isIntersecting){$("#rank").classList.remove("pre");ob.disconnect()}},{threshold:.2}).observe($("#rank"));

$("#summary").innerHTML=`From ${D.first} to ${D.last}, <b>${D.n_sig} of ${D.n_events} droughts</b> on farmed and irrigated land fell
significantly deeper than the weather explains, losing about <b>${D.km3_sig.toLocaleString("en")} km³</b> beyond the natural fall
(${D.km3_range} ${D.km3_lo} to ${D.km3_hi.toLocaleString("en")} km³).`;
$("#first").textContent=D.first;$("#last").textContent=D.last;
build();legend();rank();pick(E?E.id:(RANKED.length?RANKED[0][0]:ids[0]));if(E)showStep(-1);
let rs;addEventListener("resize",()=>{clearTimeout(rs);rs=setTimeout(()=>{sel!=null&&pick(sel);E&&showStep(step)},200)});
</script></body></html>"""


if __name__ == "__main__":
    main()
