"""Independent check against wells (plan: docs/well_check_plan.md): tests W1-W3 worldwide, Jordan (place 997)
reported separately, and the registered sensitivity runs.

Inputs: grow/grow_attributes.parquet and grow/grow_timeseries.parquet (GROW v1.0, Zenodo 15149480), mena/Jordan (the
Jordan Ministry of Water and Irrigation records in the GGMN dataset v1.0, Zenodo 21392678, converted to CSV), data/unit_grid.npy, outputs/results_v1.1/human_envelopes.parquet and human_events.csv.
Outputs in outputs/well_check/."""
import glob, json, os
import numpy as np, pandas as pd, pyarrow.parquet as pq
from scipy.stats import theilslopes, spearmanr, pearsonr, mannwhitneyu

OUT = "outputs/well_check"; os.makedirs(OUT, exist_ok=True)
Y0, Y1, MINY, JORDAN = 2003, 2024, 8, 997
rng = np.random.default_rng(20261219)
G = np.load("data/unit_grid.npy")
def unit_of(lat, lon):
    """Place id on the 0.5-degree grid; -1 outside it or for missing coordinates."""
    lat, lon = np.asarray(lat, float), np.asarray(lon, float)
    r = np.floor((84 - lat) / 0.5); c = np.floor((lon + 180) / 0.5)
    ok = np.isfinite(r) & np.isfinite(c) & (r >= 0) & (r < G.shape[0]) & (c >= 0) & (c < G.shape[1])
    out = np.full(len(lat), -1)
    out[ok] = G[r[ok].astype(int), c[ok].astype(int)]
    return out

# ---- storage trends per place ----
E = pd.read_parquet("outputs/results_v1.1/human_envelopes.parquet")
E["year"] = E.ym.str[:4].astype(int)
E = E[E.year.between(Y0, Y1)]
ann = E.assign(h=E.obs - E.q50).groupby(["unit", "year"])[["h", "obs"]].mean().reset_index()
sto = {}
for u, g in ann.groupby("unit"):
    g = g.dropna()
    if len(g) >= 15:
        sto[u] = dict(human=theilslopes(g.h, g.year)[0], raw=theilslopes(g.obs, g.year)[0])
places = set(sto)
print("places with storage trends:", len(places))

# ---- wells: GROW (outside Jordan) ----
A = pd.read_parquet("grow/grow_attributes.parquet")
A["unit"] = unit_of(A.latitude.values, A.longitude.values)
A = A[A.unit.isin(places) & (A.unit != JORDAN)]
print("reference_point values:", A.reference_point.value_counts().to_dict())
schema = pq.read_schema("grow/grow_timeseries.parquet")
idc, dc = "GROW_ID", "date"
dep, lev = "groundwater_depth_from_ground_elevation_m", "groundwater_water_level_elevation_m_asl"
T = pq.read_table("grow/grow_timeseries.parquet", columns=[idc, dc, dep, lev],
                  filters=[(idc, "in", list(A.GROW_ID))]).to_pandas()
T["year"] = pd.to_datetime(T[dc], errors="coerce").dt.year
# registered rule: a rise is positive -> minus the depth below ground where it exists, else the level a.s.l.
T["v"] = np.where(T[dep].notna(), -T[dep], T[lev])
T = T[T.year.between(Y0, Y1)].dropna(subset=["v"])
print("values from depth:", int(T[dep].notna().sum()), "| from level:", int((T[dep].isna() & T[lev].notna()).sum()))
W = T.groupby([idc, "year"]).v.median().reset_index().rename(columns={idc: "well"})
W = W.merge(A[["GROW_ID", "unit"]].rename(columns={"GROW_ID": "well"}), on="well")

# ---- wells: Jordan (GGMN) ----
J = pd.read_csv("mena/Jordan/wells.csv")
J["lat"] = pd.to_numeric(J.Latitude, errors="coerce"); J["lon"] = pd.to_numeric(J.Longitude, errors="coerce")
J = J.dropna(subset=["lat", "lon"]); J["unit"] = unit_of(J.lat.values, J.lon.values)
jrows = []
for f in glob.glob("mena/Jordan/monitoring__*.csv"):
    if f.count("__") > 1:
        continue
    m = pd.read_csv(f)
    m = m[m.Parameter.astype(str).str.startswith("Water depth [from the ground surface]")]
    d = pd.to_datetime(m["Date and Time"], errors="coerce", format="mixed"); v = pd.to_numeric(m.Value, errors="coerce")
    ok = d.notna() & v.notna()
    if ok.any():
        jrows.append(pd.DataFrame({"well": "JO-" + m.loc[ok, "ID"].astype(str), "year": d[ok].dt.year, "v": -v[ok]}))
JW = pd.concat(jrows)
JW = JW[JW.year.between(Y0, Y1)].groupby(["well", "year"]).v.median().reset_index()
JW = JW.merge(J.assign(well="JO-" + J.ID.astype(str))[["well", "unit"]], on="well")
JW = JW[JW.unit == JORDAN]

def well_table(W):
    rows = []
    for (u, w), g in W.groupby(["unit", "well"]):
        if g.year.nunique() >= MINY:
            rows.append((u, w, theilslopes(g.v, g.year)[0]))
    return pd.DataFrame(rows, columns=["unit", "well", "slope"])

def index(W, wells):
    X = W[W.well.isin(wells)].copy()
    X["a"] = X.v - X.groupby("well").v.transform("mean")
    return X.groupby(["unit", "year"]).a.median()

S = well_table(W); SJ = well_table(JW)
def place_table(S, min_wells):
    P = S.groupby("unit").agg(wells=("well", "size"), well_trend=("slope", "median")).reset_index()
    P = P[P.wells >= min_wells]
    P["human"] = P.unit.map(lambda u: sto[u]["human"]); P["raw"] = P.unit.map(lambda u: sto[u]["raw"])
    return P

def corr_tests(P, f=spearmanr):
    x, h, r = P.well_trend.values, P.human.values, P.raw.values
    c_h, c_r = f(x, h)[0], f(x, r)[0]
    bh, bd = [], []
    for _ in range(2000):
        i = rng.integers(len(P), size=len(P))
        a, b = f(x[i], h[i])[0], f(x[i], r[i])[0]
        bh.append(a); bd.append(a - b)
    q = lambda v: [float(np.nanquantile(v, 0.05)), float(np.nanquantile(v, 0.95))]
    return {"places": int(len(P)), "wells": int(P.wells.sum()), "corr_human": float(c_h), "corr_human_90": q(bh),
            "corr_raw": float(c_r), "difference": float(c_h - c_r), "difference_90": q(bd),
            "W1_supported": bool(c_h > 0 and q(bh)[0] > 0), "W2_supported": bool(q(bd)[0] > 0)}

P = place_table(S, 20)
res = {"W1_W2": corr_tests(P)}
P.to_csv(f"{OUT}/places.csv", index=False)

# W3: droughts
H = pd.read_csv("outputs/results_v1.1/human_events.csv"); H = H[(H.window == 24) & H.unit.isin(P.unit)]
I = index(W, S[S.unit.isin(P.unit)].well)
d = []
for _, e in H.iterrows():
    y = int(e.event_min[:4])
    if (e.unit, y) in I.index and (e.unit, y - 2) in I.index:
        d.append((e.unit, e.event_min, bool(e.human_drop_hi < 0), float(I[(e.unit, y)] - I[(e.unit, y - 2)])))
D = pd.DataFrame(d, columns=["unit", "event_min", "deepened", "well_change"])
D.to_csv(f"{OUT}/droughts.csv", index=False)
nd = int(D.deepened.sum())
w3 = {"droughts_with_wells": int(len(D)), "deepened": nd,
      "median_change_deepened": float(D[D.deepened].well_change.median()) if nd else None,
      "median_change_other": float(D[~D.deepened].well_change.median()) if len(D) > nd else None}
if nd >= 10 and len(D) > nd:
    p = mannwhitneyu(D[D.deepened].well_change, D[~D.deepened].well_change, alternative="less").pvalue
    w3.update({"p_one_sided": float(p), "W3_supported": bool(p < 0.05)})
else:
    w3["W3_tested"] = False
res["W3"] = w3

# Jordan, place 997
PJ = SJ.groupby("unit").agg(wells=("well", "size"), well_trend=("slope", "median")).reset_index()
jor = {"eligible_wells": int(len(SJ))}
if len(SJ) >= 10:
    sl = SJ.slope.values
    bs = [np.median(sl[rng.integers(len(sl), size=len(sl))]) for _ in range(2000)]
    jor.update({"well_trend_m_per_yr": float(np.median(sl)), "well_trend_90": [float(np.quantile(bs, .05)), float(np.quantile(bs, .95))],
                "human_trend_cm_per_yr": float(sto[JORDAN]["human"]), "raw_trend_cm_per_yr": float(sto[JORDAN]["raw"]),
                "directions_agree_human": bool(np.sign(np.median(sl)) == np.sign(sto[JORDAN]["human"])),
                "directions_agree_raw": bool(np.sign(np.median(sl)) == np.sign(sto[JORDAN]["raw"]))})
    IJ = index(JW, SJ.well)
    HJ = pd.read_csv("outputs/results_v1.1/human_events.csv"); HJ = HJ[(HJ.window == 24) & (HJ.unit == JORDAN)]
    jd = []
    for _, e in HJ.iterrows():
        y = int(e.event_min[:4])
        if (JORDAN, y) in IJ.index and (JORDAN, y - 2) in IJ.index:
            jd.append({"event_min": e.event_min, "deepened": bool(e.human_drop_hi < 0), "human_drop_cm": float(e.human_drop),
                       "well_index_change_m": float(IJ[(JORDAN, y)] - IJ[(JORDAN, y - 2)])})
    jor["droughts"] = jd
    jor["well_index"] = {int(k[1]): round(float(v), 3) for k, v in IJ.items()}
res["Jordan_997"] = jor

# sensitivity
res["sensitivity"] = {"min_10_wells": corr_tests(place_table(S, 10)), "pearson": corr_tests(P, pearsonr)}
W5 = W[W.year.between(2005, 2020)]; S5 = well_table(W5)
sto_all = sto
ann5 = ann[ann.year.between(2005, 2020)]
sto = {u: dict(human=theilslopes(g.dropna().h, g.dropna().year)[0], raw=theilslopes(g.dropna().obs, g.dropna().year)[0])
       for u, g in ann5.groupby("unit") if len(g.dropna()) >= 12}
P5 = place_table(S5[S5.unit.isin(sto)], 20)
res["sensitivity"]["years_2005_2020"] = corr_tests(P5)
json.dump(res, open(f"{OUT}/results.json", "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "Jordan_997"}, indent=1))
print(json.dumps({k: v for k, v in jor.items() if k != "well_index"}, indent=1))
