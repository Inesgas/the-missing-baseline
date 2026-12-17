"""A natural baseline for terrestrial water storage, learned from GRACE on near-natural land and tested
before use.

Steps
1. Near-natural mascons: little irrigation, cropland, open water, ice or population within the GRACE
   footprint, and away from the largest earthquake and glacial-rebound signals.
2. A single model, trained across those mascons, predicts monthly storage anomalies from climate alone:
   precipitation, Hargreaves potential evaporation and snow, accumulated with half-lives of 1 to 48
   months, plus the long-term climate of the place. No location, land-use or time input is given.
3. The baseline is an ensemble. Its spread comes from out-of-fold residuals, so it reflects the error the
   model makes on places it has not seen, and residual histories are replaced by IAAFT surrogates, which
   keep their spectrum and so their year-to-year memory. The spread is scaled to each mascon by a model of
   out-of-fold error.
4. Test. Mascons are held out in whole 10 degree blocks. For each, seven properties of the observed record
   (amplitude, deepest and highest one-year anomaly, persistence, low-frequency share, trend and the share
   of the deepest deficit regained two years later) are compared with the ensemble's 5-95% range. A sound
   baseline contains the observation about 90% of the time.
"""
import numpy as np, pandas as pd, json, os
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import GroupKFold

D, O = os.environ.get("DATA", "data"), "outputs"
RNG = np.random.default_rng(2026)
QUAKES = [(3.3, 95.9, 1500), (-36.1, -72.9, 1200), (38.3, 142.4, 1200)]   # 2004 Sumatra, 2010 Maule, 2011 Tohoku
REBOUND = [(60.0, -85.0, 1500), (63.0, 18.0, 1200)]                       # Hudson Bay, Fennoscandia


def gc_km(la1, lo1, la2, lo2):
    la1, lo1, la2, lo2 = map(np.radians, (la1, lo1, la2, lo2))
    return 6371 * np.arccos(np.clip(np.sin(la1) * np.sin(la2) + np.cos(la1) * np.cos(la2) * np.cos(lo1 - lo2), -1, 1))


def ra_mm_day(lat, month):
    """Extraterrestrial radiation (FAO-56, eq. 21) for the middle of the month, as evaporation (mm/day)."""
    J = np.array([15, 46, 74, 105, 135, 166, 196, 227, 258, 288, 319, 349])[month - 1]
    phi = np.radians(lat); dr = 1 + 0.033 * np.cos(2 * np.pi * J / 365)
    dec = 0.409 * np.sin(2 * np.pi * J / 365 - 1.39)
    ws = np.arccos(np.clip(-np.tan(phi) * np.tan(dec), -1, 1))
    ra = 24 * 60 / np.pi * 0.082 * dr * (ws * np.sin(phi) * np.sin(dec) + np.cos(phi) * np.cos(dec) * np.sin(ws))
    return 0.408 * ra


def forcings():
    return ["era5"] + (["tc"] if os.path.exists(f"{D}/units_climate_tc.parquet") else [])


def design(forcing="era5", start="2002-01"):
    """forcing: 'era5' (ERA5-Land rainfall and snow, Hargreaves evaporation) or 'tc' (TerraClimate
    rainfall, Penman-Monteith evaporation and snow). Mean temperature comes from ERA5-Land in both."""
    U = pd.read_parquet(f"{D}/units.parquet")
    C = pd.read_parquet(f"{D}/units_climate.parquet"); T = pd.read_parquet(f"{D}/units_tws.parquet")
    C["m"] = C.ym.str[5:7].astype(int)
    C = C.merge(U[["lat"]], left_on="unit", right_index=True)
    days = pd.to_datetime(C.ym + "-01").dt.days_in_month
    tmean, tmin, tmax = C.t2m - 273.15, C.tmin - 273.15, C.tmax - 273.15
    C["pet"] = 0.0023 * ra_mm_day(C.lat, C.m) * (tmean + 17.8) * np.sqrt(np.clip(tmax - tmin, 0, None)) * days
    C["p"] = C.p * 1000                 # ERA5-Land MONTHLY_AGGR total_precipitation_sum: monthly total, metres
    C["swe"] = C.swe * 1000
    if forcing == "tc":
        tc = pd.read_parquet(f"{D}/units_climate_tc.parquet")
        C = C.drop(columns=["p", "pet", "swe"]).merge(tc, on=["unit", "ym"], how="inner")
        C["p"], C["pet"], C["swe"] = C.p_tc, C.pet_tc * 0.1, C.swe_tc     # TerraClimate pet is stored x10
    C = C.sort_values(["unit", "ym"])
    feats = []
    for v in ["p", "pet"]:
        C[v + "_a"] = C[v] - C.groupby(["unit", "m"])[v].transform("mean")
        for h in (1, 3, 6, 12, 24, 48, 96, 120):
            n = f"{v}_ew{h}"
            C[n] = C.groupby("unit")[v + "_a"].transform(lambda x: x.ewm(halflife=h, min_periods=12).mean() * h)
            feats.append(n)
    C["swe_a"] = C.swe - C.groupby(["unit", "m"]).swe.transform("mean"); feats.append("swe_a")
    S = C.groupby("unit").agg(P=("p", "mean"), PET=("pet", "mean"), Tm=("t2m", "mean"), SW=("swe", "mean"))
    S["P"] *= 12; S["PET"] *= 12; S["arid"] = S.P / S.PET
    # Climate descriptors follow the standard aridity index (UNEP): annual rainfall over Penman-Monteith
    # potential evaporation, both from TerraClimate where available. The Hargreaves estimate above, from
    # ERA5-Land monthly temperature extremes, runs about 30% high and is used only as a model input.
    tcp = f"{D}/units_climate_tc.parquet"
    if os.path.exists(tcp):
        tc = pd.read_parquet(tcp).groupby("unit").agg(P_tc=("p_tc", "mean"), PET_tc=("pet_tc", "mean"))
        tc = tc.reindex(S.index)
        ok = tc.P_tc.notna() & tc.PET_tc.gt(0)
        S.loc[ok, "P"] = tc.P_tc[ok] * 12
        S.loc[ok, "arid"] = (tc.P_tc / (tc.PET_tc * 0.1))[ok]
    C = C.merge(S[["P", "arid", "Tm", "SW"]], left_on="unit", right_index=True)
    C["ms"], C["mc"] = np.sin(2 * np.pi * C.m / 12), np.cos(2 * np.pi * C.m / 12)
    feats += ["P", "arid", "Tm", "SW", "ms", "mc"]
    T["m"] = T.ym.str[5:7].astype(int)
    T["y"] = T.tws - T.groupby(["unit", "m"]).tws.transform("mean")
    X = C.merge(T[["unit", "ym", "y"]], on=["unit", "ym"], how="left").dropna(subset=feats)
    X = X[X.ym >= start]
    # near-natural selection
    U = U.join(S)
    # Cropland where rain cannot sustain a crop (under 300 mm a year, or aridity index under 0.2) is taken
    # to be irrigated, since GFSAD misses many groundwater-fed fields in drylands.
    dry = (U.P < 300) | (U.arid < 0.2)
    irr_eff = U.irrigated_fp + U.cropland_fp * dry
    far = np.ones(len(U), bool)
    for la, lo, r in QUAKES + REBOUND:
        far &= gc_km(U.lat.values, U.lon.values, la, lo) > r
    # glaciers lose mass fast enough to leak into GRACE several hundred km away: ice is screened at 500 km
    d = gc_km(U.lat.values[:, None], U.lon.values[:, None], U.lat.values[None], U.lon.values[None])
    W = (d <= 500) * (U.cells * U.land).values[None]
    U["ice_500"] = (W * U.ice.values[None]).sum(1) / W.sum(1)
    U["natural"] = (irr_eff < 0.01) & (U.cropland_fp < 0.05) & (U.water_fp < 0.02) & (U.ice_500 < 0.005) & \
                   (U.pop_fp < 25) & far & (U.lat.abs() < 70) & (U.land >= 0.5)
    U["block"] = (np.floor(U.lat / 10)).astype(int).astype(str) + "_" + (np.floor(U.lon / 10)).astype(int).astype(str)
    X = X.merge(U[["natural", "block", "lon"]], left_on="unit", right_index=True)
    return X, U, feats


def target_screen(U):
    """Places whose storage record water use could explain. A mascon is left out when open water covers
    more than 10% of it or of its 300 km footprint (inland seas, large lakes, coasts and islands, wetland
    deltas), or when glacier ice covers more than 0.5% of that footprint: those signals are outside what
    the baseline represents. (Training places are screened more strictly, for ice within 500 km.)"""
    return (U.water < 0.10) & (U.water_fp < 0.10) & (U.ice_fp < 0.005)


def gbm():
    return HistGradientBoostingRegressor(max_iter=500, learning_rate=0.04, max_leaf_nodes=31,
                                         min_samples_leaf=300, l2_regularization=1.0)


def oof_residuals(X, feats, k=4):
    """Out-of-fold residuals within a training set, blocked in space."""
    out = []
    for a, b in GroupKFold(n_splits=k).split(X, groups=X.block):
        tr, te = X.iloc[a].dropna(subset=["y"]), X.iloc[b].dropna(subset=["y"]).copy()
        te["f"] = gbm().fit(tr[feats], tr.y).predict(te[feats])
        out.append(te[["unit", "ym", "y", "f", "P", "arid"]])
    R = pd.concat(out)
    # How strongly a place's storage follows climate is itself uncertain. Each training place gets its own
    # out-of-fold gain (least-squares slope of y on f); the spread of these gains within an aridity class is
    # what an unseen place may have. Residuals are taken after each place's own gain, so the two sources of
    # error are not counted twice.
    R["cls"] = cls_of(R.arid)
    gain = R.groupby("unit").apply(lambda g: (g.f * g.y).sum() / (g.f ** 2).sum(), include_groups=False)
    gain = gain.clip(0, 3)
    R["r"] = R.y - R.unit.map(gain) * R.f
    gains = {c: gain[R.drop_duplicates("unit").set_index("unit").cls.reindex(gain.index) == c].values
             for c in range(4)}
    return R, gains


def cls_of(arid):
    return np.digitize(np.asarray(arid), [0.2, 0.5, 1.0])


def iaaft(x, n_iter=50):
    """Iterative amplitude-adjusted Fourier surrogate: same spectrum and values, random phases.
    The series is mirrored first so that it joins smoothly end to end; otherwise the jump between its last
    and first values leaks power from long to short periods and the surrogates lose memory. A window of the
    original length is then taken at random from the doubled surrogate."""
    n = len(x); x = np.concatenate([x, x[::-1]])
    amp, srt = np.abs(np.fft.rfft(x)), np.sort(x)
    y = RNG.permutation(x)
    for _ in range(n_iter):
        Y = np.fft.rfft(y); y = np.fft.irfft(amp * np.exp(1j * np.angle(Y)), len(x))
        y = srt[np.argsort(np.argsort(y))]
    k = RNG.integers(n)
    return y[k:k + n] if k + n <= 2 * n else np.concatenate([y[k:], y[:k + n - 2 * n]])


def surrogate_pool(R, per=20):
    pool = {}
    for u, g in R.groupby("unit"):
        r = g.sort_values("ym").r.interpolate(limit_direction="both").values
        if len(r) < 120 or not np.isfinite(r).all(): continue
        cls = int(cls_of(g.arid.iloc[0])); sd = r.std()
        pool.setdefault(cls, []).extend([s / sd for s in (iaaft(r) for _ in range(per))])
    return pool


def metrics(x):
    x = pd.Series(x).dropna().reset_index(drop=True)
    a = x.rolling(12, min_periods=9).mean()
    yr = x.groupby(x.index // 12).mean()
    t = np.arange(len(x)) / 120.0
    i = int(a.idxmin())
    # share of the deepest one-year deficit regained 24 months later; undefined near the end of the record
    rec = (a.iloc[i + 24] - a.iloc[i]) / -a.iloc[i] if i + 24 < len(a) and a.iloc[i] < 0 else np.nan
    return dict(amplitude=x.std(), depth=a.min(), height=a.max(), persistence=yr.autocorr(1),
                lowfreq=x.rolling(24, min_periods=18).mean().var() / x.var(),
                trend=np.polyfit(t, x.values, 1)[0], recovery=rec)


class Baseline:
    """One forcing's baseline: a climate model with its gains, error size and error shape, all estimated
    out of fold on the training places."""
    def __init__(self, train, feats):
        self.feats = feats
        R, self.gains = oof_residuals(train, feats)
        tr = train.dropna(subset=["y"])
        self.model = gbm().fit(tr[feats], tr.y)
        self.scale, self.pool = ScaleModel(R), surrogate_pool(R)

    def members(self, g, n):
        """n ensemble series for one place (rows of g in time order)."""
        cls = int(cls_of(g.arid.iloc[0]))
        f = self.model.predict(g[self.feats])
        G = self.gains.get(cls); G = G if G is not None and len(G) >= 10 else np.concatenate(list(self.gains.values()))
        P = self.pool.get(cls) or sum(self.pool.values(), [])
        gk, sds = RNG.choice(G, n), self.scale.draw(g.iloc[[0]], n)
        return [gk[k] * f + sds[k] * np.resize(P[RNG.integers(len(P))], len(f)) for k in range(n)], np.median(G) * f


def evaluate(tests, baselines, n=200):
    """tests: {forcing: rows to test}; baselines: {forcing: Baseline}. Members are shared equally between
    forcings, so disagreement between rainfall products widens the natural range."""
    rows = []
    first = next(iter(tests))
    for u, g0 in tests[first].groupby("unit"):
        g0 = g0.sort_values("ym"); months = g0.ym.values; obs = g0.y.values; mask = np.isfinite(obs)
        if mask.sum() < 150: continue
        mem, centre = [], []
        k = len(baselines)
        for fc, b in baselines.items():
            g = tests[fc][tests[fc].unit == u].set_index("ym").reindex(months)
            if g[b.feats].isna().any().any(): continue
            m, c = b.members(g.reset_index(), n // k)
            mem += m; centre.append(c)
        if not mem: continue
        M = pd.DataFrame([metrics(np.where(mask, x, np.nan)) for x in mem])
        mo = metrics(np.where(mask, obs, np.nan)); pred = np.mean(centre, axis=0)
        r = np.corrcoef(obs[mask], pred[mask])[0, 1]
        for key, v in mo.items():
            if not np.isfinite(v) or M[key].notna().sum() < 0.8 * len(M): continue
            lo, hi = M[key].quantile([0.05, 0.95])
            rows.append(dict(unit=u, metric=key, obs=v, lo=lo, hi=hi, inside=bool(lo <= v <= hi),
                             pit=float((M[key].dropna() < v).mean()), r=r,
                             var_ratio=pred[mask].std() / obs[mask].std()))
    return pd.DataFrame(rows)


class ScaleModel:
    """Size of the baseline error at a place it has not seen, as a distribution rather than a single value.
    log(sd) is predicted from mean rainfall and aridity; the spread of out-of-fold errors in log(sd) gives
    how uncertain that prediction is, and each ensemble member draws its own sd from it."""
    def __init__(self, R):
        s = R.groupby("unit").agg(sd=("r", "std"), P=("P", "first"), arid=("arid", "first"),
                                  lat=("unit", "first")).dropna()
        s["g"] = np.arange(len(s)) % 5
        mk = lambda: HistGradientBoostingRegressor(max_iter=200, min_samples_leaf=20)
        err = []
        for g in range(5):
            a, b = s[s.g != g], s[s.g == g]
            err.append(np.log(b.sd) - mk().fit(a[["P", "arid"]], np.log(a.sd)).predict(b[["P", "arid"]]))
        self.sigma = float(np.std(np.concatenate(err)))
        self.m = mk().fit(s[["P", "arid"]], np.log(s.sd))

    def draw(self, row, n):
        return np.exp(self.m.predict(row[["P", "arid"]])[0] + self.sigma * RNG.standard_normal(n))


def summarise(E):
    S = E.groupby("metric").agg(inside=("inside", "mean"), below=("pit", lambda p: (p < .05).mean()),
                                above=("pit", lambda p: (p > .95).mean()))
    S.loc["all seven", "inside"] = E.groupby("unit").inside.all().mean()
    return S


def main():
    os.makedirs(O, exist_ok=True)
    FC = forcings()
    DS = {fc: design(fc) for fc in FC}
    X, U, _ = DS[FC[0]]
    N = {fc: d[0][d[0].natural] for fc, d in DS.items()}
    units = sorted(set.intersection(*[set(n.unit) for n in N.values()]))
    N = {fc: n[n.unit.isin(units)] for fc, n in N.items()}
    print("forcings:", FC, "| mascons:", len(U), "near-natural:", int(U.natural.sum()), "with data:", len(units))
    blocks = U.loc[units, "block"]
    res = []
    for f, (a, b) in enumerate(GroupKFold(n_splits=5).split(units, groups=blocks)):
        tr_u, te_u = set(np.array(units)[a]), set(np.array(units)[b])
        B = {fc: Baseline(N[fc][N[fc].unit.isin(tr_u)], DS[fc][2]) for fc in FC}
        T = {fc: N[fc][N[fc].unit.isin(te_u)] for fc in FC}
        res.append(evaluate(T, B).assign(fold=f))
        print("fold", f, "done", flush=True)
    E = pd.concat(res); E.to_csv(f"{O}/baseline_test.csv", index=False)
    summary = summarise(E); summary.round(3).to_csv(f"{O}/baseline_test_summary.csv")
    skill = E.drop_duplicates("unit")[["r", "var_ratio"]].median()
    json.dump({"forcings": FC, "units_tested": int(E.unit.nunique()), "median_r": round(float(skill.r), 3),
               "median_variance_ratio": round(float(skill.var_ratio), 3)}, open(f"{O}/baseline_skill.json", "w"), indent=1)
    U.to_parquet(f"{O}/units_selection.parquet")
    # Baseline from all near-natural places, applied to places with substantial irrigation in the footprint.
    B = {fc: Baseline(N[fc], DS[fc][2]) for fc in FC}
    hu = U.index[(~U.natural) & (U.irrigated_fp >= 0.10) & (U.land >= 0.5)]
    T = {fc: DS[fc][0][DS[fc][0].unit.isin(hu)] for fc in FC}
    EH = evaluate(T, B)
    if len(EH):
        EH.to_csv(f"{O}/baseline_irrigated.csv", index=False)
        print("irrigated places:", EH.unit.nunique()); print(summarise(EH).round(2))
    print(summary.round(2)); print(skill.round(2))


if __name__ == "__main__":
    main()
