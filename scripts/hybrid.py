"""Hybrid baseline: members shared between the regional LSTM and the analogue-response ensemble.

The two capture different parts of natural storage behaviour at an unseen place. The LSTM, trained on all
near-natural places at once, reproduces the size and timing of droughts and recoveries. The analogue
ensemble, which borrows whole responses from similar places, reproduces how uncertain slow change is. Each
member comes from one or the other, so the natural range reflects both.
"""
import os, sys, time
import numpy as np, pandas as pd
from sklearn.model_selection import GroupKFold

sys.path.insert(0, os.path.dirname(__file__))
import null_model as nm, analogue as an, deep

RNG = np.random.default_rng(7)


def analogue_members(DS, resp, Dtr, D, u, months, k=30, n=100):
    cand = [j for j in an.analogues(Dtr, D.loc[u], k + 1) if j != u][:k]
    mem = []
    for fc, R in resp.items():
        X = DS[fc][0]
        g = X[X.unit == u].set_index("ym").reindex(months).reset_index()
        if g[R.lin].isna().any().any(): continue
        js = [j for j in cand if j in R.coef]
        preds = {j: R.predict(j, g) for j in js}
        for _ in range(n // len(resp)):
            i = js[RNG.integers(len(js))]; j = js[RNG.integers(len(js))]
            while j == i and len(js) > 1: j = js[RNG.integers(len(js))]
            r = np.resize(R.transfer_error(j, i), len(months))
            if RNG.random() < 0.5: r = r[::-1]
            if RNG.random() < 0.5: r = -r
            mem.append(preds[i] + r)
    return mem


def score(u, obs, members):
    mask = np.isfinite(obs)
    M = pd.DataFrame([nm.metrics(np.where(mask, x, np.nan)) for x in members])
    mo = nm.metrics(np.where(mask, obs, np.nan))
    rows = []
    for key, v in mo.items():
        if not np.isfinite(v) or M[key].notna().sum() < 0.8 * len(M): continue
        lo, hi = M[key].quantile([0.05, 0.95])
        rows.append(dict(unit=u, metric=key, obs=v, lo=lo, hi=hi, inside=bool(lo <= v <= hi),
                         pit=float((M[key].dropna() < v).mean())))
    return rows


def run(train_u, test_u, FC, DS, S, U, D, PRE, share=0.5, n=200):
    resp = {fc: an.Responses(DS[fc][0][DS[fc][0].unit.isin(train_u)], an.linear_feats(DS[fc][2])) for fc in FC}
    B = {fc: deep.DeepBaseline(S[fc], list(train_u), U.block, init=PRE.get(fc)) for fc in FC}
    Dtr = D.loc[sorted(train_u)]
    out = {"hybrid": [], "lstm": [], "analogue": []}
    for u in test_u:
        ym = S[FC[0]][u][3]; sel = ym >= "2002-01"; months = ym[sel]
        obs = S[FC[0]][u][2][sel]
        if np.isfinite(obs).sum() < 150: continue
        cand = list(an.analogues(Dtr, D.loc[u], 30))
        lstm = []
        for fc in FC:
            m, _ = B[fc].members(S[fc], u, cand, n // len(FC)); lstm += [x[sel] for x in m]
        ana = analogue_members(DS, resp, Dtr, D, u, months, n=n)
        k = int(round(share * n))
        mix = [lstm[i] for i in RNG.choice(len(lstm), n - k, replace=False)] + \
              [ana[i] for i in RNG.choice(len(ana), k, replace=False)]
        out["hybrid"] += score(u, obs, mix); out["lstm"] += score(u, obs, lstm); out["analogue"] += score(u, obs, ana)
    return {k: pd.DataFrame(v) for k, v in out.items()}


def load(pre=False):
    FC = nm.forcings()
    DS = {fc: nm.design(fc) for fc in FC}
    _, S, U = deep.load()
    D = an.descriptors(U)
    PRE = {}
    if pre:
        for fc in FC:
            PRE[fc] = deep.pretrain(S[fc])
    return FC, DS, S, U, D, PRE


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "dev"
    pre = len(sys.argv) > 2 and sys.argv[2] == "pretrained"
    FC, DS, S, U, D, PRE = load(pre)
    nat = sorted(set.intersection(*[set(u for u in s if U.loc[u, "natural"]) for s in S.values()]))
    L = an.locked_blocks()
    dev = [u for u in nat if U.loc[u, "block"] not in L]
    fin = [u for u in nat if U.loc[u, "block"] in L]
    os.makedirs(os.environ.get("OUT", "outputs"), exist_ok=True)
    res = {"hybrid": [], "lstm": [], "analogue": []}
    if mode == "dev":
        for f, (a, b) in enumerate(GroupKFold(n_splits=5).split(dev, groups=U.loc[dev, "block"])):
            t0 = time.time()
            te = [dev[i] for i in b]
            r = run(an.buffered([dev[i] for i in a], te, U), te, FC, DS, S, U, D, PRE)
            for k in res: res[k].append(r[k].assign(fold=f))
            print("fold", f, round(time.time() - t0), "s", flush=True)
    elif mode == "synthetic":
        # synthetic world: every near-natural place tested by region with the buffer; power on pumped places
        for f, (a, b) in enumerate(GroupKFold(n_splits=5).split(nat, groups=U.loc[nat, "block"])):
            te = [nat[i] for i in b]
            r = run(an.buffered([nat[i] for i in a], te, U), te, FC, DS, S, U, D, PRE)
            for k in res: res[k].append(r[k].assign(fold=f))
            print("fold", f, flush=True)
        pumped = [u for u in S[FC[0]] if not U.loc[u, "natural"] and U.loc[u, "irrigated"] > 0]
        r = run(nat, pumped, FC, DS, S, U, D, PRE)
        H = r["hybrid"]; H.to_csv(f"{os.environ.get('OUT', 'outputs')}/hybrid_synthetic_pumped.csv", index=False)
        print("\npumped places (hybrid):", H.unit.nunique()); print(nm.summarise(H).round(2))
    elif mode == "final":
        # one run: trained on every development place, scored once on the locked regions; the same
        # baseline is applied to places with heavy irrigation within the GRACE footprint (power)
        irr = [u for u in S[FC[0]] if not U.loc[u, "natural"] and U.loc[u, "irrigated_fp"] >= 0.10
               and U.loc[u, "land"] >= 0.5 and all(u in S[fc] for fc in FC)]
        r = run(an.buffered(dev, fin, U), fin + irr, FC, DS, S, U, D, PRE)
        for k in res: res[k].append(r[k][r[k].unit.isin(fin)])
        for k, v in r.items():
            v[v.unit.isin(irr)].to_csv(f"{os.environ.get('OUT', 'outputs')}/{k}_irrigated.csv", index=False)
        H = r["hybrid"][r["hybrid"].unit.isin(irr)]
        print("\nirrigated places (hybrid):", H.unit.nunique()); print(nm.summarise(H).round(2))
    out = os.environ.get("OUT", "outputs")
    os.makedirs(out, exist_ok=True)
    for k, v in res.items():
        E = pd.concat(v); E.to_csv(f"{out}/{k}_{mode}{'_pre' if pre else ''}.csv", index=False)
        print(f"\n{k} ({mode}{', pre-trained LSTM' if pre else ''}) | places tested: {E.unit.nunique()}")
        print(nm.summarise(E).round(2))
