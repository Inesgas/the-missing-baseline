"""Analogue-response baseline.

The climate-only model of null_model.py reproduces how deep droughts go but not slow change at places it has
not seen: observed records are more persistent, and their trends wider, than its ensemble allows. The
missing uncertainty is how a landscape stores and releases water, which differs from place to place and is
not known where the baseline is applied.

This baseline carries that uncertainty explicitly.
1. Every near-natural training place gets its own linear response to climate: storage anomaly regressed on
   rainfall and evaporation anomalies accumulated with half-lives of 1 to 120 months, snow, and season. The
   coefficients describe that place's sensitivity and memory.
2. At a place being tested, the response is unknown. Each ensemble member borrows the whole response of one
   near-natural analogue (nearest in climate and, where available, landscape descriptors) and applies it to
   the tested place's own climate.
3. The member also carries a transfer error: how far a training place's real record departs from what one
   of its own analogues' responses predicts there. This is measured, not modelled, and is exactly the error
   made when a borrowed response stands in for an unknown one. Sign and time direction are randomised.
4. Members are shared between the two climate records (ERA5-Land, TerraClimate).
"""
import json, os, sys
import numpy as np, pandas as pd
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold

sys.path.insert(0, os.path.dirname(__file__))
import null_model as nm

RNG = np.random.default_rng(2026)
DESCR = ["logP", "arid", "Tm", "logSW"]


def linear_feats(feats):
    return [f for f in feats if f not in ("P", "arid", "Tm", "SW")]


def descriptors(U, extra=()):
    D = pd.DataFrame(index=U.index)
    D["logP"] = np.log10(U.P.clip(lower=1)); D["arid"] = np.log10(U.arid.clip(lower=1e-3))
    D["Tm"] = U.Tm; D["logSW"] = np.log10(1 + U.SW.clip(lower=0))
    for c in extra:
        D[c] = U[c]
    return D


class Responses:
    """Per-place linear responses on a common feature scaling."""
    def __init__(self, X, lin, alpha=10.0):
        tr = X.dropna(subset=["y"])
        self.lin = lin
        self.mu, self.sd = tr[lin].mean(), tr[lin].std().replace(0, 1)
        self.coef, self.icpt, self.res, self.Z, self.y = {}, {}, {}, {}, {}
        for u, g in X.groupby("unit"):
            g = g.sort_values("ym"); ok = g.y.notna()
            if ok.sum() < 150: continue
            Z = ((g[lin] - self.mu) / self.sd).values
            m = Ridge(alpha=alpha).fit(Z[ok.values], g.y[ok].values)
            self.coef[u], self.icpt[u] = m.coef_, m.intercept_
            # interpolate only across gaps inside the record; months after the last observation stay NaN
            self.Z[u], self.y[u] = Z, pd.Series(g.y.values).interpolate(limit_area="inside").values
            r = pd.Series(g.y.values - (Z @ m.coef_ + m.intercept_)).interpolate(limit_direction="both").values
            self.res[u] = r - r.mean()

    def transfer_error(self, j, i):
        """Error at training place j when place i's response stands in for j's own."""
        e = self.y[j] - (self.Z[j] @ self.coef[i] + self.icpt[i])
        e = e[np.isfinite(e)]                       # only months with observations
        return e - e.mean()

    def predict(self, u, g):
        return ((g[self.lin] - self.mu) / self.sd).values @ self.coef[u] + self.icpt[u]


def analogues(Dtr, d, k):
    s = Dtr.std().replace(0, 1)
    dist = np.sqrt((((Dtr - d) / s) ** 2).sum(axis=1))
    return dist.nsmallest(k).index.values


def evaluate(tests, resp, Dtr, Dte, k=30, n=200):
    rows = []
    first = next(iter(tests))
    for u, g0 in tests[first].groupby("unit"):
        g0 = g0.sort_values("ym"); months = g0.ym.values; obs = g0.y.values; mask = np.isfinite(obs)
        if mask.sum() < 150: continue
        cand = [j for j in analogues(Dtr, Dte.loc[u], k + 1) if j != u][:k]
        mem, centre = [], []
        for fc, R in resp.items():
            g = tests[fc][tests[fc].unit == u].set_index("ym").reindex(months).reset_index()
            if g[R.lin].isna().any().any(): continue
            js = [j for j in cand if j in R.coef]
            if not js: continue
            preds = {j: R.predict(j, g) for j in js}
            centre.append(np.mean(list(preds.values()), axis=0))
            for _ in range(n // len(resp)):
                i = js[RNG.integers(len(js))]                      # response borrowed for this member
                j = js[RNG.integers(len(js))]                      # place where its transfer error is measured
                while j == i and len(js) > 1: j = js[RNG.integers(len(js))]
                r = np.resize(R.transfer_error(j, i), len(months))
                if RNG.random() < 0.5: r = r[::-1]
                if RNG.random() < 0.5: r = -r
                mem.append(preds[i] + r)
        if not mem: continue
        M = pd.DataFrame([nm.metrics(np.where(mask, x, np.nan)) for x in mem])
        mo = nm.metrics(np.where(mask, obs, np.nan)); pred = np.mean(centre, axis=0)
        r = np.corrcoef(obs[mask], pred[mask])[0, 1]
        for key, v in mo.items():
            if not np.isfinite(v) or M[key].notna().sum() < 0.8 * len(M): continue
            lo, hi = M[key].quantile([0.05, 0.95])
            rows.append(dict(unit=u, metric=key, obs=v, lo=lo, hi=hi, inside=bool(lo <= v <= hi),
                             pit=float((M[key].dropna() < v).mean()), r=r,
                             var_ratio=pred[mask].std() / obs[mask].std()))
    return pd.DataFrame(rows)


def load(extra=()):
    FC = nm.forcings()
    DS = {fc: nm.design(fc) for fc in FC}
    X, U, feats = DS[FC[0]]
    if extra:
        U = U.join(pd.read_parquet(f"{nm.D}/units_landscape.parquet")[list(extra)])
    return FC, DS, U, linear_feats(feats)


def crossval(units, FC, DS, U, lin, extra=(), k=30, folds=5):
    D = descriptors(U, extra)
    res = []
    blocks = U.loc[units, "block"]
    for f, (a, b) in enumerate(GroupKFold(n_splits=folds).split(units, groups=blocks)):
        tr_u, te_u = set(np.array(units)[a]), set(np.array(units)[b])
        resp = {fc: Responses(DS[fc][0][DS[fc][0].unit.isin(tr_u)], lin) for fc in FC}
        T = {fc: DS[fc][0][DS[fc][0].unit.isin(te_u)] for fc in FC}
        res.append(evaluate(T, resp, D.loc[sorted(tr_u)], D, k=k).assign(fold=f))
    return pd.concat(res)


def holdout(train_u, test_u, FC, DS, U, lin, extra=(), k=30):
    D = descriptors(U, extra)
    resp = {fc: Responses(DS[fc][0][DS[fc][0].unit.isin(train_u)], lin) for fc in FC}
    T = {fc: DS[fc][0][DS[fc][0].unit.isin(test_u)] for fc in FC}
    return evaluate(T, resp, D.loc[sorted(train_u)], D, k=k)


def buffered(train_u, test_u, U, km=500.0):
    """Training places farther than `km` from every tested place. GRACE spreads a signal over about 300 km,
    so a training place closer than this shares part of the tested place's record."""
    tr = np.array(sorted(train_u)); te = np.array(sorted(test_u))
    if len(te) == 0: return list(tr)
    d = nm.gc_km(U.loc[tr, "lat"].values[:, None], U.loc[tr, "lon"].values[:, None],
                 U.loc[te, "lat"].values[None], U.loc[te, "lon"].values[None])
    return list(tr[d.min(1) > km])


def natural_units(DS, U):
    sets = [set(d[0][d[0].natural].unit) for d in DS.values()]
    return sorted(set.intersection(*sets))


def locked_blocks():
    p = os.path.join(os.path.dirname(__file__), "locked_test_blocks.json")
    return set(json.load(open(p))["blocks"]) if os.path.exists(p) else set()


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "dev"
    extra = tuple(sys.argv[2].split(",")) if len(sys.argv) > 2 and sys.argv[2] else ()
    FC, DS, U, lin = load(extra)
    nat = natural_units(DS, U)
    locked = locked_blocks()
    dev = [u for u in nat if U.loc[u, "block"] not in locked]
    fin = [u for u in nat if U.loc[u, "block"] in locked]
    if mode == "dev":
        E = crossval(dev, FC, DS, U, lin, extra)
    elif mode == "synthetic":
        E = crossval(nat, FC, DS, U, lin, extra)
    elif mode == "final":
        E = holdout(dev, fin, FC, DS, U, lin, extra)
    S = nm.summarise(E)
    print(mode, "forcings", FC, "extra", extra, "| places tested:", E.unit.nunique())
    print(S.round(2))
    print("median r", round(E.drop_duplicates("unit").r.median(), 2))
    out = os.environ.get("OUT")
    if out:
        os.makedirs(out, exist_ok=True)
        E.to_csv(f"{out}/analogue_{mode}.csv", index=False); S.round(3).to_csv(f"{out}/analogue_{mode}_summary.csv")
