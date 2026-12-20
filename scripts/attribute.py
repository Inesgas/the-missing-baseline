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
# SAVE_MEMBERS=1 keeps, for every two-year drought window, the human contribution under each of the 200
# natural histories, so that totals over many droughts get their uncertainty from the histories themselves
MEMBERS = [] if os.environ.get("SAVE_MEMBERS") == "1" else None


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
        self.source = np.array([0] * (n // 2) + [1] * (n // 2))          # 0 = LSTM, 1 = analogue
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


def event_stats(x12, t, w=24):
    """Fall from the 12-month level that begins w months before the minimum, and storage regained w months
    after it."""
    pre = np.nanmean(x12[t - w:t - w + 12])
    return x12[t] - pre, x12[t + w] - x12[t]


WINDOWS = (24, 36)


def attribute(u, months, obs, M, after=None, source=None):
    o12 = roll12(obs); m12 = np.array([roll12(m) for m in M]); c12 = np.nanmedian(m12, 0)
    tt = events(c12) if after is None else events(np.where(months > after, c12, np.nan), q=0.2)
    rows = []
    for t in tt:
        for w in WINDOWS:
            if t - w < 0 or t + w >= len(o12): continue
            do, ro = event_stats(o12, t, w)
            if not (np.isfinite(do) and np.isfinite(ro)): continue
            dm, rm = np.array([event_stats(m, t, w) for m in m12]).T
            hd, hr = do - dm, ro - rm
            if MEMBERS is not None and w == 24:
                MEMBERS.append((u, months[t], hd.astype("float32")))
            row = dict(unit=u, event_min=months[t], window=w, drop_obs=do, drop_nat=np.nanmedian(dm),
                       human_drop=np.nanmedian(hd), human_drop_lo=np.nanquantile(hd, .05),
                       human_drop_hi=np.nanquantile(hd, .95),
                       regained_obs=ro, regained_nat=np.nanmedian(rm), human_regained=np.nanmedian(hr),
                       human_regained_lo=np.nanquantile(hr, .05), human_regained_hi=np.nanquantile(hr, .95))
            if source is not None:      # bias diagnosis by half of the ensemble
                for k, name in [(0, "lstm"), (1, "analogue")]:
                    row[f"human_drop_{name}"] = np.nanmedian(hd[source == k])
                    row[f"human_regained_{name}"] = np.nanmedian(hr[source == k])
            rows.append(row)
    return rows


def save_members(path):
    if MEMBERS:
        np.savez_compressed(path, unit=np.array([m[0] for m in MEMBERS]), event_min=np.array([m[1] for m in MEMBERS]),
                            human_drop=np.stack([m[2] for m in MEMBERS]))


def envelope(u, months, obs, M):
    q = np.nanquantile(M, [0.05, 0.5, 0.95], axis=0)
    q12 = np.nanquantile(np.array([roll12(m) for m in M]), [0.05, 0.5, 0.95], axis=0)
    return pd.DataFrame({"unit": u, "ym": months, "obs": obs, "q05": q[0], "q50": q[1], "q95": q[2],
                         "q05_12": q12[0], "q50_12": q12[1], "q95_12": q12[2]})


def main():
    out = os.environ.get("OUT", "outputs/attribution"); os.makedirs(out, exist_ok=True)
    FC, DS, S, U, D, PRE = hybrid.load(pre=True)
    nat = sorted(set.intersection(*[set(u for u in s if U.loc[u, "natural"]) for s in S.values()]))
    # 1. placebo: near-natural places, each scored by a baseline trained without its region
    rows = []
    for f, (a, b) in enumerate(GroupKFold(n_splits=5).split(nat, groups=U.loc[nat, "block"])):
        t0 = time.time()
        H = Hybrid(an.buffered([nat[i] for i in a], [nat[i] for i in b], U), FC, DS, S, U, D, PRE)
        for i in b:
            u = nat[i]; months, obs, M = H.members(u)
            if np.isfinite(obs).sum() >= 150: rows += attribute(u, months, obs, M, source=H.source)
        print("placebo fold", f, round(time.time() - t0), "s", flush=True)
    P = pd.DataFrame(rows); P.to_csv(f"{out}/placebo_events.csv", index=False)
    # 2. human-affected places: baseline from every near-natural place
    U2 = U.copy()
    dry = (U2.P < 300) | (U2.arid < 0.2)
    U2["use"] = U2.irrigated_fp + U2.cropland_fp * dry
    target = [u for u in S[FC[0]] if not U2.loc[u, "natural"] and U2.loc[u, "use"] >= 0.05
              and U2.loc[u, "land"] >= 0.5 and nm.target_screen(U2).loc[u]
              and all(u in S[fc] for fc in FC)]
    H = Hybrid(nat, FC, DS, S, U, D, PRE)
    rows, env = [], []
    for u in target:
        months, obs, M = H.members(u)
        if np.isfinite(obs).sum() >= 150:
            rows += attribute(u, months, obs, M, source=H.source); env.append(envelope(u, months, obs, M))
    pd.concat(env).to_parquet(f"{out}/human_envelopes.parquet")
    A = pd.DataFrame(rows).merge(U2[["lat", "lon", "use", "irrigated_fp"]], left_on="unit", right_index=True)
    A.to_csv(f"{out}/human_events.csv", index=False)
    save_members(f"{out}/human_members.npz")
    cover = lambda d, lo, hi: float(((d[lo] <= 0) & (d[hi] >= 0)).mean())
    P, A = P[P.window == 24], A[A.window == 24]
    print(f"\nplacebo: {len(P)} events at {P.unit.nunique()} near-natural places")
    print(f"  extra drop: median {P.human_drop.median():+.2f} cm, 90% range contains zero {cover(P, 'human_drop_lo', 'human_drop_hi'):.2f}")
    print(f"  regained:   median {P.human_regained.median():+.2f} cm, 90% range contains zero {cover(P, 'human_regained_lo', 'human_regained_hi'):.2f}")
    print(f"\nhuman-affected: {len(A)} events at {A.unit.nunique()} places")


def buffered(km=500.0, folds=10):
    """Human-affected places scored as the placebo is: by baselines trained without any near-natural place
    within `km` of the places scored. Places are split into folds by 10° region; each fold's baseline
    leaves out every near-natural place within `km` of any place in the fold."""
    out = os.environ.get("OUT", "outputs/attribution"); os.makedirs(out, exist_ok=True)
    FC, DS, S, U, D, PRE = hybrid.load(pre=True)
    nat = sorted(set.intersection(*[set(u for u in s if U.loc[u, "natural"]) for s in S.values()]))
    U2 = U.copy(); U2["use"] = U2.irrigated_fp + U2.cropland_fp * ((U2.P < 300) | (U2.arid < 0.2))
    target = [u for u in S[FC[0]] if not U2.loc[u, "natural"] and U2.loc[u, "use"] >= 0.05
              and U2.loc[u, "land"] >= 0.5 and nm.target_screen(U2).loc[u]
              and all(u in S[fc] for fc in FC)]
    rows = []
    for f, (_, b) in enumerate(GroupKFold(n_splits=folds).split(target, groups=U.loc[target, "block"])):
        te = [target[i] for i in b]; tr = an.buffered(nat, te, U, km)
        H = Hybrid(tr, FC, DS, S, U, D, PRE)
        for u in te:
            months, obs, M = H.members(u)
            if np.isfinite(obs).sum() >= 150: rows += attribute(u, months, obs, M, source=H.source)
        print(f"fold {f}: {len(te)} places scored, {len(tr)} of {len(nat)} near-natural places in training", flush=True)
    A = pd.DataFrame(rows).merge(U2[["lat", "lon", "use", "irrigated_fp"]], left_on="unit", right_index=True)
    A.to_csv(f"{out}/buffered_human_events.csv", index=False)
    save_members(f"{out}/buffered_human_members.npz")
    a = A[A.window == 24]
    print(f"human-affected, {km:.0f} km exclusion: {len(a)} droughts at {a.unit.nunique()} places | deeper "
          f"{(a.human_drop_hi < 0).mean():.3f}")


def rainfed(crop=0.3):
    """Second placebo, on farmland without irrigation: places below the 5% threshold for irrigation or dry
    cropland, with at least `crop` of the footprint under rain-fed cropland, scored exactly as human-affected
    places are. The near-natural set excludes cropland, so a rate here close to the human-affected rate would
    point to the land cover of farmland rather than to water taken from storage."""
    out = os.environ.get("OUT", "outputs/attribution"); os.makedirs(out, exist_ok=True)
    FC, DS, S, U, D, PRE = hybrid.load(pre=True)
    nat = sorted(set.intersection(*[set(u for u in s if U.loc[u, "natural"]) for s in S.values()]))
    U2 = U.copy(); U2["use"] = U2.irrigated_fp + U2.cropland_fp * ((U2.P < 300) | (U2.arid < 0.2))
    target = [u for u in S[FC[0]] if not U2.loc[u, "natural"] and U2.loc[u, "use"] < 0.05
              and U2.loc[u, "cropland_fp"] >= crop and U2.loc[u, "land"] >= 0.5 and nm.target_screen(U2).loc[u]
              and all(u in S[fc] for fc in FC)]
    H = Hybrid(nat, FC, DS, S, U, D, PRE)
    rows = []
    for u in target:
        months, obs, M = H.members(u)
        if np.isfinite(obs).sum() >= 150: rows += attribute(u, months, obs, M, source=H.source)
    A = pd.DataFrame(rows).merge(U2[["lat", "lon", "use", "cropland_fp"]], left_on="unit", right_index=True)
    A.to_csv(f"{out}/rainfed_human_events.csv", index=False)
    a = A[A.window == 24]
    print(f"rain-fed cropland: {len(a)} droughts at {a.unit.nunique()} places | deeper {(a.human_drop_hi < 0).mean():.3f}")


def temporal(cutoff="2016-12"):
    """Baselines learn GRACE only up to `cutoff`; droughts whose minimum falls after it are scored."""
    out = os.environ.get("OUT", "outputs/attribution"); os.makedirs(out, exist_ok=True)
    FC, DS, S, U, D, PRE = hybrid.load(pre=True)
    DSm, Sm = mask_after(FC, DS, S, cutoff)
    nat = sorted(set.intersection(*[set(u for u in s if U.loc[u, "natural"]) for s in S.values()]))
    rows = []
    for f, (a, b) in enumerate(GroupKFold(n_splits=5).split(nat, groups=U.loc[nat, "block"])):
        H = Hybrid(an.buffered([nat[i] for i in a], [nat[i] for i in b], U), FC, DSm, Sm, U, D, PRE); H.S = S
        for i in b:
            u = nat[i]; months, obs, M = H.members(u)
            rows += attribute(u, months, obs, M, after=cutoff, source=H.source)
        print("temporal placebo fold", f, flush=True)
    P = pd.DataFrame(rows); P.to_csv(f"{out}/temporal_placebo_events.csv", index=False)
    U2 = U.copy(); U2["use"] = U2.irrigated_fp + U2.cropland_fp * ((U2.P < 300) | (U2.arid < 0.2))
    target = [u for u in S[FC[0]] if not U2.loc[u, "natural"] and U2.loc[u, "use"] >= 0.05
              and U2.loc[u, "land"] >= 0.5 and nm.target_screen(U2).loc[u]
              and all(u in S[fc] for fc in FC)]
    H = Hybrid(nat, FC, DSm, Sm, U, D, PRE); H.S = S
    rows = []
    for u in target:
        months, obs, M = H.members(u); rows += attribute(u, months, obs, M, after=cutoff, source=H.source)
    A = pd.DataFrame(rows).merge(U2[["lat", "lon", "use"]], left_on="unit", right_index=True)
    A.to_csv(f"{out}/temporal_human_events.csv", index=False)
    cover = lambda d, lo, hi: float(((d[lo] <= 0) & (d[hi] >= 0)).mean())
    for name, d in [("placebo", P[P.window == 24]), ("human-affected", A[A.window == 24])]:
        print(f"{name}: {len(d)} droughts after {cutoff} at {d.unit.nunique()} places | deeper "
              f"{(d.human_drop_hi < 0).mean():.3f} | 90% range contains zero {cover(d, 'human_drop_lo', 'human_drop_hi'):.2f}")


def monitor():
    """Monthly update: baseline from every near-natural place, applied to human-affected places only."""
    out = os.environ.get("OUT", "outputs/monitor"); os.makedirs(out, exist_ok=True)
    FC, DS, S, U, D, PRE = hybrid.load(pre=True)
    nat = sorted(set.intersection(*[set(u for u in s if U.loc[u, "natural"]) for s in S.values()]))
    U2 = U.copy(); U2["use"] = U2.irrigated_fp + U2.cropland_fp * ((U2.P < 300) | (U2.arid < 0.2))
    target = [u for u in S[FC[0]] if not U2.loc[u, "natural"] and U2.loc[u, "use"] >= 0.05
              and U2.loc[u, "land"] >= 0.5 and nm.target_screen(U2).loc[u]
              and all(u in S[fc] for fc in FC)]
    H = Hybrid(nat, FC, DS, S, U, D, PRE)
    rows, env = [], []
    for u in target:
        months, obs, M = H.members(u)
        if np.isfinite(obs).sum() >= 150:
            rows += attribute(u, months, obs, M, source=H.source); env.append(envelope(u, months, obs, M))
    pd.DataFrame(rows).merge(U2[["lat", "lon", "use"]], left_on="unit", right_index=True).to_csv(
        f"{out}/human_events.csv", index=False)
    pd.concat(env).to_parquet(f"{out}/human_envelopes.parquet")
    save_members(f"{out}/human_members.npz")
    print("monitor:", len(target), "places", flush=True)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    {"temporal": temporal, "monitor": monitor, "buffered": buffered, "rainfed": rainfed}.get(mode, main)()
