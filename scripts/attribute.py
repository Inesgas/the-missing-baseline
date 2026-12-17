"""Event-level attribution of drought depth and recovery to human water use.

Droughts are dated from the natural baseline, not from the observations: the driest climate-driven
episodes of each place (up to three, at least 36 months apart), where the ensemble median of the 12-month
mean storage reaches a minimum in the lowest fifth of its record. For each event:

  drop      = 12-month mean storage at the minimum  - mean over the 12 months that begin 24 months before it
  regained  = 12-month mean storage 24 months after the minimum - storage at the minimum

are computed for the observed record and for every ensemble member. The human contribution is the
observed value minus the natural (member) value; its 90% range comes from the spread of members.

The same procedure on near-natural places held out from training is a placebo: it should find no human
contribution, with the 90% range containing zero about nine times in ten.
"""
import os, sys, time
import numpy as np, pandas as pd
from sklearn.model_selection import GroupKFold

sys.path.insert(0, os.path.dirname(__file__))
import null_model as nm, analogue as an, deep, hybrid

RNG = np.random.default_rng(11)


def mask_after(FC, DS, S, cutoff):
    """Copies of the inputs in which GRACE after `cutoff` is hidden from training."""
    DS2 = {}
    for fc in FC:
        X, U, f = DS[fc]; X = X.copy(); X.loc[X.ym > cutoff, "y"] = np.nan; DS2[fc] = (X, U, f)
    S2 = {fc: {u: (d, st, np.where(ym > cutoff, np.nan, y).astype("float32"), ym)
               for u, (d, st, y, ym) in S[fc].items()} for fc in FC}
    return DS2, S2


class Hybrid:
    def __init__(self, train_u, FC, DS, S, U, D, PRE):
        self.FC, self.DS, self.S, self.D = FC, DS, S, D
        self.resp = {fc: an.Responses(DS[fc][0][DS[fc][0].unit.isin(train_u)], an.linear_feats(DS[fc][2]))
                     for fc in FC}
        self.B = {fc: deep.DeepBaseline(S[fc], list(train_u), U.block, init=PRE.get(fc)) for fc in FC}
        self.Dtr = D.loc[sorted(train_u)]

    def members(self, u, n=200):
        ym = self.S[self.FC[0]][u][3]; sel = ym >= "2002-01"; months = ym[sel]
        obs = self.S[self.FC[0]][u][2][sel]
        cand = list(an.analogues(self.Dtr, self.D.loc[u], 30))
        lstm = []
        for fc in self.FC:
            m, _ = self.B[fc].members(self.S[fc], u, cand, n // len(self.FC)); lstm += [x[sel] for x in m]
        ana = hybrid.analogue_members(self.DS, self.resp, self.Dtr, self.D, u, months, n=n)
        mix = [lstm[i] for i in RNG.choice(len(lstm), n // 2, replace=False)] + \
              [ana[i] for i in RNG.choice(len(ana), n // 2, replace=False)]
        return months, obs, np.array(mix)


def roll12(x):
    return pd.Series(x).rolling(12, center=True, min_periods=9).mean().values


def events(centre12, k=3, gap=36, q=0.2):
    thr = np.nanquantile(centre12, q)
    order = np.argsort(np.nan_to_num(centre12, nan=np.inf))
    chosen = []
    for t in order:
        if not np.isfinite(centre12[t]) or centre12[t] > thr: break
        if t < 24 or t + 24 >= len(centre12): continue
        if all(abs(t - c) >= gap for c in chosen):
            chosen.append(t)
        if len(chosen) == k: break
    return sorted(chosen)


def event_stats(x12, t):
    pre = np.nanmean(x12[t - 24:t - 12])
    return x12[t] - pre, x12[t + 24] - x12[t]


def attribute(u, months, obs, M, after=None):
    o12 = roll12(obs); m12 = np.array([roll12(m) for m in M]); c12 = np.nanmedian(m12, 0)
    rows = []
    tt = events(c12) if after is None else \
        events(np.where(months > after, c12, np.nan), q=0.2)
    for t in tt:
        do, ro = event_stats(o12, t)
        if not (np.isfinite(do) and np.isfinite(ro)): continue
        dm, rm = np.array([event_stats(m, t) for m in m12]).T
        hd, hr = do - dm, ro - rm
        rows.append(dict(unit=u, event_min=months[t], drop_obs=do, drop_nat=np.nanmedian(dm),
                         human_drop=np.nanmedian(hd), human_drop_lo=np.nanquantile(hd, .05),
                         human_drop_hi=np.nanquantile(hd, .95),
                         regained_obs=ro, regained_nat=np.nanmedian(rm), human_regained=np.nanmedian(hr),
                         human_regained_lo=np.nanquantile(hr, .05), human_regained_hi=np.nanquantile(hr, .95)))
    return rows


def main():
    out = os.environ.get("OUT", "outputs/attribution"); os.makedirs(out, exist_ok=True)
    FC, DS, S, U, D, PRE = hybrid.load(pre=True)
    nat = sorted(set.intersection(*[set(u for u in s if U.loc[u, "natural"]) for s in S.values()]))
    # 1. placebo: near-natural places, each scored by a baseline trained without its region
    rows = []
    for f, (a, b) in enumerate(GroupKFold(n_splits=5).split(nat, groups=U.loc[nat, "block"])):
        t0 = time.time()
        H = Hybrid([nat[i] for i in a], FC, DS, S, U, D, PRE)
        for i in b:
            u = nat[i]; months, obs, M = H.members(u)
            if np.isfinite(obs).sum() >= 150: rows += attribute(u, months, obs, M)
        print("placebo fold", f, round(time.time() - t0), "s", flush=True)
    P = pd.DataFrame(rows); P.to_csv(f"{out}/placebo_events.csv", index=False)
    # 2. human-affected places: baseline from every near-natural place
    U2 = U.copy()
    dry = (U2.P < 300) | (U2.arid < 0.2)
    U2["use"] = U2.irrigated_fp + U2.cropland_fp * dry
    target = [u for u in S[FC[0]] if not U2.loc[u, "natural"] and U2.loc[u, "use"] >= 0.05
              and U2.loc[u, "land"] >= 0.5 and all(u in S[fc] for fc in FC)]
    H = Hybrid(nat, FC, DS, S, U, D, PRE)
    rows = []
    for u in target:
        months, obs, M = H.members(u)
        if np.isfinite(obs).sum() >= 150: rows += attribute(u, months, obs, M)
    A = pd.DataFrame(rows).merge(U2[["lat", "lon", "use", "irrigated_fp"]], left_on="unit", right_index=True)
    A.to_csv(f"{out}/human_events.csv", index=False)
    cover = lambda d, lo, hi: float(((d[lo] <= 0) & (d[hi] >= 0)).mean())
    print(f"\nplacebo: {len(P)} events at {P.unit.nunique()} near-natural places")
    print(f"  extra drop: median {P.human_drop.median():+.2f} cm, 90% range contains zero {cover(P, 'human_drop_lo', 'human_drop_hi'):.2f}")
    print(f"  regained:   median {P.human_regained.median():+.2f} cm, 90% range contains zero {cover(P, 'human_regained_lo', 'human_regained_hi'):.2f}")
    print(f"\nhuman-affected: {len(A)} events at {A.unit.nunique()} places")


def temporal(cutoff="2016-12"):
    """Baselines learn GRACE only up to `cutoff`; droughts whose minimum falls after it are scored."""
    out = os.environ.get("OUT", "outputs/attribution"); os.makedirs(out, exist_ok=True)
    FC, DS, S, U, D, PRE = hybrid.load(pre=True)
    DSm, Sm = mask_after(FC, DS, S, cutoff)
    nat = sorted(set.intersection(*[set(u for u in s if U.loc[u, "natural"]) for s in S.values()]))
    rows = []
    for f, (a, b) in enumerate(GroupKFold(n_splits=5).split(nat, groups=U.loc[nat, "block"])):
        H = Hybrid([nat[i] for i in a], FC, DSm, Sm, U, D, PRE); H.S = S
        for i in b:
            u = nat[i]; months, obs, M = H.members(u)
            rows += attribute(u, months, obs, M, after=cutoff)
        print("temporal placebo fold", f, flush=True)
    P = pd.DataFrame(rows); P.to_csv(f"{out}/temporal_placebo_events.csv", index=False)
    U2 = U.copy(); U2["use"] = U2.irrigated_fp + U2.cropland_fp * ((U2.P < 300) | (U2.arid < 0.2))
    target = [u for u in S[FC[0]] if not U2.loc[u, "natural"] and U2.loc[u, "use"] >= 0.05
              and U2.loc[u, "land"] >= 0.5 and all(u in S[fc] for fc in FC)]
    H = Hybrid(nat, FC, DSm, Sm, U, D, PRE); H.S = S
    rows = []
    for u in target:
        months, obs, M = H.members(u); rows += attribute(u, months, obs, M, after=cutoff)
    A = pd.DataFrame(rows).merge(U2[["lat", "lon", "use"]], left_on="unit", right_index=True)
    A.to_csv(f"{out}/temporal_human_events.csv", index=False)
    cover = lambda d, lo, hi: float(((d[lo] <= 0) & (d[hi] >= 0)).mean())
    for name, d in [("placebo", P), ("human-affected", A)]:
        print(f"{name}: {len(d)} droughts after {cutoff} at {d.unit.nunique()} places | deeper "
              f"{(d.human_drop_hi < 0).mean():.3f} | 90% range contains zero {cover(d, 'human_drop_lo', 'human_drop_hi'):.2f}")


if __name__ == "__main__":
    temporal() if len(sys.argv) > 1 and sys.argv[1] == "temporal" else main()
