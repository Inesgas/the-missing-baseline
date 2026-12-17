"""Self-contained HTML page for the catalogue: map of current state, record of each place against its
natural range, and the largest droughts deepened by water use."""
import json, os, sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import null_model as nm

SRC = os.environ.get("OUT", "outputs/results")
CAT = os.path.join(SRC, "catalogue")
DST = os.path.join(SRC, "dashboard"); os.makedirs(DST, exist_ok=True)


def r1(v):
    return None if v is None or not np.isfinite(v) else round(float(v), 1)


def roll12(x):
    return pd.Series(x).rolling(12, center=True, min_periods=9).mean().values


def main():
    U = pd.read_parquet(f"{nm.D}/units.parquet")
    X, Uf, _ = nm.design("era5")
    C = pd.read_csv(f"{CAT}/human_deepened_droughts.csv")
    S = pd.read_csv(f"{CAT}/current_state.csv").set_index("mascon")
    env = pd.read_parquet(f"{SRC}/human_envelopes.parquet")
    land = U[U.land >= 0.5]
    cells = []
    for u, row in land.iterrows():
        kind = "natural" if Uf.loc[u, "natural"] else ("human" if u in S.index else "other")
        st = S.loc[u] if u in S.index else None
        cells.append([int(u), round(row.lat, 2), round(row.lon, 2), kind,
                      None if st is None else st.state.split()[0],
                      None if st is None else r1(st.below_natural_low_km3)])
    series = {}
    for u, g in env.groupby("unit"):
        g = g.sort_values("ym"); keep = np.arange(len(g)) % 3 == 0
        o = roll12(g.obs.values)
        if "q50_12" in g:
            lo, mid, hi = g.q05_12.values, g.q50_12.values, g.q95_12.values
        else:
            lo, mid, hi = roll12(g.q05.values), roll12(g.q50.values), roll12(g.q95.values)
        series[int(u)] = {"t": list(g.ym.values[keep]), "o": [r1(v) for v in o[keep]],
                          "lo": [r1(v) for v in lo[keep]], "mid": [r1(v) for v in mid[keep]], "hi": [r1(v) for v in hi[keep]]}
    C["region"] = [r if isinstance(r, str) and r else f"{la:.1f}°, {lo:.1f}°" for r, la, lo in zip(C.region, C.lat, C.lon)]
    ev = C[["event", "mascon", "region", "drought_minimum", "fall_observed_cm", "fall_natural_cm", "human_cm",
            "human_cm_lo", "human_cm_hi", "human_km3", "significantly_deeper"]].copy()
    data = {"cells": cells, "series": series, "events": ev.where(pd.notna(ev), None).values.tolist(),
            "as_of": str(S.as_of.max()), "n_places": int(len(S)), "n_events": int(len(C)),
            "n_sig": int(C.significantly_deeper.sum()),
            "km3_sig": round(float(-C[C.significantly_deeper].human_km3.sum()), 1),
            "n_below": int((S.state == "below natural range").sum())}
    html = TEMPLATE.replace("/*DATA*/", json.dumps(data, separators=(",", ":")))
    with open(f"{DST}/index.html", "w") as f:
        f.write(html)
    # web copy (GitHub Pages serves the docs folder), with the catalogue beside it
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
<title>Droughts deepened by water use and management</title>
<style>
:root{--paper:#f3f5f4;--ink:#17232b;--ink2:#5a6870;--rule:#d5dbd8;--land:#d9dedb;--natural:#9cc3ec;
--within:#c9d3cf;--above:#7fb2e5;--human:#f47230;--deep:#9c3307;--sel:#17232b}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);
font:15px/1.5 "Source Sans 3","Segoe UI",system-ui,sans-serif}
header{padding:28px 32px 8px;max-width:1240px;margin:0 auto}
h1{font:600 30px/1.15 "Source Serif 4",Georgia,serif;margin:0 0 6px;letter-spacing:-.01em}
.lede{color:var(--ink2);max-width:72ch;margin:0}
.facts{display:flex;gap:36px;flex-wrap:wrap;margin:18px 0 6px}
.fact b{display:block;font:600 26px/1 "Source Serif 4",Georgia,serif}.fact span{color:var(--ink2);font-size:13px}
main{max-width:1240px;margin:0 auto;padding:8px 32px 40px;display:grid;grid-template-columns:1.55fr 1fr;gap:28px}
@media(max-width:900px){main{grid-template-columns:1fr}}
.panel{background:#fff;border:1px solid var(--rule);border-radius:6px;padding:16px 18px}
h2{font:600 17px/1.3 "Source Serif 4",Georgia,serif;margin:0 0 8px}
#map{width:100%;height:auto;display:block}#map rect{cursor:pointer}#map rect:focus{outline:none}
#map rect.sel{stroke:var(--sel);stroke-width:1.2}
.legend{display:flex;flex-wrap:wrap;gap:14px;font-size:13px;color:var(--ink2);margin-top:8px}
.legend i{display:inline-block;width:11px;height:11px;margin-right:5px;vertical-align:-1px;border-radius:2px}
#chart{width:100%;height:220px}.muted{color:var(--ink2);font-size:13px}
table{width:100%;border-collapse:collapse;font-size:13.5px}th,td{padding:6px 6px;border-bottom:1px solid var(--rule);text-align:left}
th{font-weight:600;cursor:pointer;white-space:nowrap}td.n{text-align:right;font-variant-numeric:tabular-nums}
tr.click{cursor:pointer}tr.click:hover{background:#f6f8f7}
.full{grid-column:1/-1}a{color:#1d5fae}
footer{max-width:1240px;margin:0 auto;padding:0 32px 32px;color:var(--ink2);font-size:13px}
</style></head><body>
<header>
<h1>Droughts deepened by water use</h1>
<p class="lede">Satellite gravity (GRACE and GRACE-FO) measures how much water the land holds. A baseline learned on
near-natural land gives the range storage would have followed in the same weather without water use. Where storage
falls below that range in a drought, the difference is water removed by people: pumping, diversions and reservoir operation.</p>
<div class="facts" id="facts"></div>
</header>
<main>
<section class="panel"><h2>Storage now, against its natural range</h2>
<svg id="map" viewBox="-180 -80 360 140" role="img" aria-label="Map of GRACE mascons by current storage state"></svg>
<div class="legend"><span><i style="background:var(--deep)"></i>Below natural range</span>
<span><i style="background:var(--within)"></i>Within natural range</span>
<span><i style="background:var(--above)"></i>Above natural range</span>
<span><i style="background:var(--natural)"></i>Near-natural, trains the baseline</span>
<span><i style="background:var(--land)"></i>Other land</span></div></section>
<section class="panel"><h2 id="ptitle">Select a place on the map</h2>
<svg id="chart" role="img" aria-label="Observed storage against natural range"></svg>
<p class="muted" id="pnote">Twelve-month mean storage anomaly, cm of water. The band is the natural 5–95% range for the
observed weather; the line is observed storage.</p><div id="pevents"></div></section>
<section class="panel full"><h2>Largest droughts deepened by water use</h2>
<p class="muted">Human contribution to the fall in storage during each drought, with its 90% range. Droughts are dated
from the natural baseline. Download the full catalogue:
<a href="../catalogue/human_deepened_droughts.csv">droughts</a> ·
<a href="../catalogue/current_state.csv">current state</a>.</p>
<table id="tab"><thead><tr><th data-k="3">Drought minimum</th><th data-k="2">Region</th>
<th data-k="4" class="n">Observed fall, cm</th><th data-k="5" class="n">Natural fall, cm</th>
<th data-k="6" class="n">Water use, cm</th><th class="n">90% range</th><th data-k="9" class="n">Water use, km³</th></tr></thead><tbody></tbody></table>
</section></main>
<footer>The Missing Baseline · Dr. Ines Gasmi · GRACE/GRACE-FO JPL mascons, ERA5-Land, TerraClimate. Results describe
regions of about 300 km, the scale GRACE resolves.</footer>
<script>
const D=/*DATA*/;
const $=s=>document.querySelector(s),NS="http://www.w3.org/2000/svg";
$("#facts").innerHTML=[[D.n_places,"human-affected places monitored"],[D.n_sig+" of "+D.n_events,"droughts made significantly deeper"],
[D.km3_sig+" km³","extra water lost in those droughts"],[D.n_below,"places below their natural range, "+D.as_of]]
.map(f=>`<div class="fact"><b>${f[0]}</b><span>${f[1]}</span></div>`).join("");
const map=$("#map"),col={natural:"var(--natural)",other:"var(--land)"};
const kmax=Math.max(1,...D.cells.map(c=>c[5]?-c[5]:0));
function fill(c){if(c[3]!=="human")return col[c[3]];if(c[4]==="below"){const a=0.45+0.55*Math.min(1,-c[5]/kmax);
return `color-mix(in srgb, var(--deep) ${Math.round(a*100)}%, var(--human))`}return c[4]==="above"?"var(--above)":"var(--within)"}
let sel=null;
D.cells.forEach(c=>{const r=document.createElementNS(NS,"rect");r.setAttribute("x",c[2]-1.4);r.setAttribute("y",-c[1]-1.4);
r.setAttribute("width",2.8);r.setAttribute("height",2.8);r.setAttribute("rx",.4);r.setAttribute("fill",fill(c));
r.setAttribute("tabindex",c[3]==="human"?0:-1);const t=document.createElementNS(NS,"title");
t.textContent=c[3]==="human"?`${c[1]}°, ${c[2]}° · ${c[4]} natural range`:c[3]==="natural"?"Near-natural":"Other land";r.appendChild(t);
if(c[3]==="human"){r.addEventListener("click",()=>show(c[0],r));r.addEventListener("keydown",e=>{if(e.key==="Enter")show(c[0],r)})}
map.appendChild(r)});
function show(u,rect){if(sel)sel.classList.remove("sel");if(rect){rect.classList.add("sel");sel=rect}
const s=D.series[u],c=D.cells.find(x=>x[0]===u);$("#ptitle").textContent=`Mascon ${u} · ${c[1]}°, ${c[2]}°`;draw(s);
const ev=D.events.filter(e=>e[1]===u);$("#pevents").innerHTML=ev.length?"<table><tr><th>Drought minimum</th><th class='n'>Water use, cm</th><th class='n'>90% range</th></tr>"+
ev.map(e=>`<tr><td>${e[3]}</td><td class="n">${fmt(-e[6])}</td><td class="n">${fmt(-e[8])} to ${fmt(-e[7])}</td></tr>`).join("")+"</table>":""}
function fmt(v){return v==null?"–":(Math.round(v*10)/10).toFixed(1)}
function draw(s){const g=$("#chart");g.innerHTML="";const W=g.clientWidth||520,H=220,m={l:36,r:8,t:8,b:22};
const n=s.t.length,vals=[...s.lo,...s.hi,...s.o].filter(v=>v!=null),y0=Math.min(...vals),y1=Math.max(...vals);
const X=i=>m.l+(W-m.l-m.r)*i/(n-1),Y=v=>m.t+(H-m.t-m.b)*(1-(v-y0)/(y1-y0||1));g.setAttribute("viewBox",`0 0 ${W} ${H}`);
const path=(a,b)=>{let d="",up=[],dn=[];a.forEach((v,i)=>{if(v!=null&&b[i]!=null){up.push(`${X(i)},${Y(v)}`);dn.unshift(`${X(i)},${Y(b[i])}`)}});return "M"+up.join("L")+"L"+dn.join("L")+"Z"};
const line=a=>{let d="",on=false;a.forEach((v,i)=>{if(v==null){on=false;return}d+=(on?"L":"M")+X(i)+","+Y(v);on=true});return d};
const el=(t,at)=>{const e=document.createElementNS(NS,t);for(const k in at)e.setAttribute(k,at[k]);g.appendChild(e);return e};
[y0,(y0+y1)/2,y1].forEach(v=>{el("line",{x1:m.l,x2:W-m.r,y1:Y(v),y2:Y(v),stroke:"#e3e8e6"});const t=el("text",{x:m.l-5,y:Y(v)+4,"text-anchor":"end","font-size":11,fill:"#5a6870"});t.textContent=Math.round(v)});
for(let i=0;i<n;i+=Math.ceil(n/6)){const t=el("text",{x:X(i),y:H-5,"text-anchor":"middle","font-size":11,fill:"#5a6870"});t.textContent=s.t[i].slice(0,4)}
el("path",{d:path(s.hi,s.lo),fill:"#257de0","fill-opacity":.18});el("path",{d:line(s.mid),stroke:"#257de0","stroke-width":1.5,"stroke-dasharray":"4 3",fill:"none"});
el("path",{d:line(s.o),stroke:"#17232b","stroke-width":2,fill:"none"})}
const rows=D.events.filter(e=>e[10]).sort((a,b)=>a[6]-b[6]);let key=6,asc=true;
function table(){const tb=$("#tab tbody");tb.innerHTML=rows.slice(0,40).map(e=>`<tr class="click" data-u="${e[1]}"><td>${e[3]}</td><td>${e[2]||"–"}</td>
<td class="n">${fmt(-e[4])}</td><td class="n">${fmt(-e[5])}</td><td class="n">${fmt(-e[6])}</td><td class="n">${fmt(-e[8])} to ${fmt(-e[7])}</td><td class="n">${fmt(-e[9])}</td></tr>`).join("");
tb.querySelectorAll("tr").forEach(tr=>tr.addEventListener("click",()=>{const u=+tr.dataset.u;const r=[...map.children].find((x,i)=>D.cells[i][0]===u);show(u,r);window.scrollTo({top:0,behavior:"smooth"})}))}
document.querySelectorAll("#tab th[data-k]").forEach(th=>th.addEventListener("click",()=>{const k=+th.dataset.k;asc=k===key?!asc:true;key=k;
rows.sort((a,b)=>{const x=a[k],y=b[k];return (x>y?1:x<y?-1:0)*(asc?1:-1)});table()}));table();
if(rows.length){const u=rows[0][1];show(u,[...map.children].find((x,i)=>D.cells[i][0]===u))}
</script></body></html>"""

if __name__ == "__main__":
    main()
