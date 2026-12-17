"""Regional LSTM baseline (after Kratzert et al., 2019, for ungauged catchments).

One network is trained across all near-natural training places. It reads monthly climate anomalies from
1981 (rainfall, potential evaporation, temperature, snow, season) together with a description of each
place's climate, and predicts the GRACE storage anomaly; months without GRACE are skipped in the loss.
It learns storage memory itself rather than from fixed half-lives.

Uncertainty has two parts, both estimated without the tested place:
- epistemic: several networks trained from different random starts (a deep ensemble);
- residual: out-of-sample errors of the network at training places, from an inner split, taken from the
  tested place's nearest climate analogues with random sign and time direction.
"""
import os, sys
import numpy as np, pandas as pd, torch
from sklearn.model_selection import GroupKFold

sys.path.insert(0, os.path.dirname(__file__))
import null_model as nm
import analogue as an

torch.set_num_threads(os.cpu_count() or 2)
RNG = np.random.default_rng(2026)
DYN = ["p_a", "pet_a", "t_a", "swe_a", "ms", "mc"]


def sequences(X, U):
    """Per-place arrays: dynamic inputs (T x d), static (s), target (T) with NaN where GRACE is missing."""
    X = X.sort_values(["unit", "ym"]).copy()
    X["t_a"] = X.t2m - X.groupby(["unit", "m"]).t2m.transform("mean")
    D = an.descriptors(U)
    out = {}
    for u, g in X.groupby("unit"):
        out[u] = (g[DYN].values.astype("float32"), D.loc[u].values.astype("float32"),
                  g.y.values.astype("float32"), g.ym.values)
    return out


class Net(torch.nn.Module):
    def __init__(self, nd, ns, h=32):
        super().__init__()
        self.emb = torch.nn.Linear(ns, h)
        self.lstm = torch.nn.LSTM(nd + h, h, batch_first=True)
        self.head = torch.nn.Sequential(torch.nn.Dropout(0.2), torch.nn.Linear(h, 1))

    def forward(self, xd, xs):
        e = torch.tanh(self.emb(xs)).unsqueeze(1).expand(-1, xd.shape[1], -1)
        o, _ = self.lstm(torch.cat([xd, e], -1))
        return self.head(o).squeeze(-1)


class Scaler:
    def __init__(self, seqs):
        D = np.concatenate([s[0] for s in seqs.values()]); S = np.stack([s[1] for s in seqs.values()])
        Y = np.concatenate([s[2] for s in seqs.values()])
        self.dm, self.ds = np.nanmean(D, 0), np.nanstd(D, 0) + 1e-6
        self.sm, self.ss = S.mean(0), S.std(0) + 1e-6
        self.ys = np.nanstd(Y)

    def batch(self, seqs, units):
        xd = np.stack([np.nan_to_num((seqs[u][0] - self.dm) / self.ds) for u in units])
        xs = np.stack([(seqs[u][1] - self.sm) / self.ss for u in units])
        y = np.stack([seqs[u][2] / self.ys for u in units])
        return torch.tensor(xd), torch.tensor(xs), torch.tensor(y)


def train(seqs, units, seed, epochs=400, lr=3e-3, init=None, batch=None):
    """Train on GRACE (seqs[u][2]). With init=(net, scaler) from pre-training, the network starts from those
    weights and keeps that input scaling (fine-tuning); only the target scale is taken from GRACE."""
    torch.manual_seed(seed)
    import copy
    sc = Scaler({u: seqs[u] for u in units})
    if init is not None:
        net0, sc0 = init
        sc.dm, sc.ds, sc.sm, sc.ss = sc0.dm, sc0.ds, sc0.sm, sc0.ss
        net = copy.deepcopy(net0)
    xd, xs, y = sc.batch(seqs, units)
    m = torch.isfinite(y); y = torch.nan_to_num(y)
    if init is None:
        net = Net(xd.shape[-1], xs.shape[-1])
    opt = torch.optim.Adam(net.parameters(), lr=lr, weight_decay=1e-4)
    bs = batch or max(16, len(units) // 2)
    for ep in range(epochs):
        net.train(); opt.zero_grad()
        idx = torch.randperm(len(units))[:bs]                                # mini-batch of places
        p = net(xd[idx], xs[idx]); loss = ((p - y[idx]) ** 2)[m[idx]].mean()
        loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
    net.eval()
    return net, sc


def pretrain_targets(seqs):
    """Replace each sequence's target with the land-model storage anomaly (soil water + snow, cm)."""
    P = pd.read_parquet(f"{nm.D}/units_pretrain.parquet")
    P["st"] = (P.soil_mm + P.snow_mm) / 10.0
    P["m"] = P.ym.str[5:7]
    P["st"] = P.st - P.groupby(["unit", "m"]).st.transform("mean")
    P = P.set_index(["unit", "ym"]).st
    out = {}
    for u, (d, st, y, ym) in seqs.items():
        t = P.reindex(pd.MultiIndex.from_arrays([np.full(len(ym), u), ym])).values.astype("float32")
        if np.isfinite(t).sum() > 0.8 * len(t):
            out[u] = (d, st, t, ym)
    return out


def pretrain(seqs, seed=0, epochs=1500):
    """One network per climate record, trained on natural land-model storage at every land mascon."""
    pre = pretrain_targets(seqs)
    return train(pre, sorted(pre), seed=seed, epochs=epochs, batch=128)


def predict(model, seqs, units):
    net, sc = model
    xd, xs, _ = sc.batch(seqs, units)
    with torch.no_grad():
        return {u: v * sc.ys for u, v in zip(units, net(xd, xs).numpy())}


class DeepBaseline:
    def __init__(self, seqs, units, blocks, n_nets=3, inner=3, init=None):
        kw = dict(init=init, epochs=200, lr=1e-3) if init is not None else {}
        self.models = [train(seqs, units, seed=s, **kw) for s in range(n_nets)]
        # out-of-sample residuals at training places, from an inner split by block
        self.res = {}
        units = np.array(units)
        for a, b in GroupKFold(n_splits=inner).split(units, groups=blocks.loc[units].values):
            P = predict(train(seqs, list(units[a]), seed=100, **kw), seqs, list(units[b]))
            for u in units[b]:
                r = pd.Series(seqs[u][2] - P[u]).interpolate(limit_area="inside").values
                r = r[np.isfinite(r)]                  # only months with observations
                self.res[u] = r - r.mean()

    def members(self, seqs, u, cand, n):
        preds = [predict(m, seqs, [u])[u] for m in self.models]
        js = [j for j in cand if j in self.res]
        out = []
        for _ in range(n):
            r = self.res[js[RNG.integers(len(js))]].copy()
            if RNG.random() < 0.5: r = r[::-1]
            if RNG.random() < 0.5: r = -r
            out.append(preds[RNG.integers(len(preds))] + np.resize(r, len(preds[0])))
        return out, np.mean(preds, 0)


def evaluate(seqs_by_fc, base_by_fc, test_u, Dtr, D, gr_start, k=30, n=200):
    rows = []
    for u in test_u:
        mem, centre = [], []
        cand = list(an.analogues(Dtr, D.loc[u], k))
        for fc, B in base_by_fc.items():
            m, c = B.members(seqs_by_fc[fc], u, cand, n // len(base_by_fc)); mem += m; centre.append(c)
        ym = seqs_by_fc[next(iter(seqs_by_fc))][u][3]; sel = ym >= gr_start
        obs = seqs_by_fc[next(iter(seqs_by_fc))][u][2][sel]; mask = np.isfinite(obs)
        if mask.sum() < 150: continue
        M = pd.DataFrame([nm.metrics(np.where(mask, x[sel], np.nan)) for x in mem])
        mo = nm.metrics(np.where(mask, obs, np.nan)); pred = np.mean(centre, 0)[sel]
        r = np.corrcoef(obs[mask], pred[mask])[0, 1]
        for key, v in mo.items():
            if not np.isfinite(v) or M[key].notna().sum() < 0.8 * len(M): continue
            lo, hi = M[key].quantile([0.05, 0.95])
            rows.append(dict(unit=u, metric=key, obs=v, lo=lo, hi=hi, inside=bool(lo <= v <= hi),
                             pit=float((M[key].dropna() < v).mean()), r=r,
                             var_ratio=pred[mask].std() / obs[mask].std()))
    return pd.DataFrame(rows)


def load():
    FC = nm.forcings()
    Xs, U = {}, None
    for fc in FC:
        Xs[fc], U, _ = nm.design(fc, start="1981-01")
    # the climate records cover slightly different months; keep the months every record has, per place
    common = set.intersection(*[set(zip(X.unit, X.ym)) for X in Xs.values()])
    S = {}
    for fc, X in Xs.items():
        keep = pd.Series([k in common for k in zip(X.unit, X.ym)], index=X.index)
        S[fc] = sequences(X[keep], U)
    return FC, S, U


if __name__ == "__main__":
    import time
    mode = sys.argv[1] if len(sys.argv) > 1 else "dev"
    use_pre = len(sys.argv) > 2 and sys.argv[2] == "pretrained"
    FC, S, U = load()
    PRE = {}
    if use_pre:
        for fc in FC:
            t0 = time.time(); PRE[fc] = pretrain(S[fc]); print("pretrained", fc, round(time.time() - t0), "s", flush=True)
    nat = sorted(set.intersection(*[set(u for u in s if U.loc[u, "natural"]) for s in S.values()]))
    L = an.locked_blocks()
    dev = [u for u in nat if U.loc[u, "block"] not in L] if mode != "synthetic" else nat
    D = an.descriptors(U)
    res = []
    for f, (a, b) in enumerate(GroupKFold(n_splits=5).split(dev, groups=U.loc[dev, "block"])):
        t0 = time.time()
        tr = [dev[i] for i in a]; te = [dev[i] for i in b]
        B = {fc: DeepBaseline(S[fc], tr, U.block, init=PRE.get(fc)) for fc in FC}
        res.append(evaluate(S, B, te, D.loc[tr], D, "2002-01").assign(fold=f))
        print("fold", f, round(time.time() - t0), "s", flush=True)
    E = pd.concat(res); Sm = nm.summarise(E)
    print(mode, "LSTM", "pre-trained" if use_pre else "", "| places tested:", E.unit.nunique()); print(Sm.round(2))
    print("median r", round(E.drop_duplicates("unit").r.median(), 2))
    out = os.environ.get("OUT")
    if out:
        os.makedirs(out, exist_ok=True); E.to_csv(f"{out}/deep_{mode}{'_pre' if use_pre else ''}.csv", index=False)
