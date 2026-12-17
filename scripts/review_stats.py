"""Robustness of the attribution statistics.

1. Spatial dependence. GRACE spreads signals over about 300 km, so droughts at neighbouring mascons are not
   independent. Rates are compared by resampling whole 10-degree regions (block bootstrap).
2. Climate mix. Human-affected places are mostly drier than near-natural ones. Rates are compared within
   aridity classes, and the human rate is re-weighted to the placebo's aridity mix.
3. Small regions. Regional shares carry Wilson 90% intervals.
"""
import os, sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import null_model as nm

RNG = np.random.default_rng(5)
REGIONS = {  # non-overlapping boxes: lat_min, lat_max, lon_min, lon_max
    "Tigris–Euphrates (Iraq, Syria)": (30, 38, 38, 45.5),
    "Iran": (25, 40, 45.5, 63),
    "Arabian Peninsula": (12, 29.9, 34.5, 60),
    "Northwest India and Pakistan": (24, 34, 66, 79),
    "Indo-Gangetic plain (east)": (21, 28, 79, 92),
    "North China Plain": (33, 41, 112, 121),
    "Central Asia (Aral basin)": (36, 47, 56, 75),
    "High Plains (Ogallala)": (31, 43, -105, -96),
    "California Central Valley": (34, 41, -123, -117),
    "Murray–Darling": (-38, -25, 139, 153),
    "Mexico": (15, 32, -117, -94),
    "Nile Valley and Delta": (22, 32, 29, 34),
    "Maghreb": (27, 37.5, -10, 12),
}


def wilson(k, n, z=1.645):
    if n == 0: return (np.nan, np.nan)
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def block_of(lat, lon):
    return (np.floor(lat / 10)).astype(int).astype(str) + "_" + (np.floor(lon / 10)).astype(int).astype(str)


def boot_diff(H, P, col, n=4000):
    """Difference in the share of events flagged (human minus placebo), resampling 10-degree regions."""
    hb, pb = H.groupby("block"), P.groupby("block")
    hk, pk = list(hb.groups), list(pb.groups)
    hs = {b: (g[col].sum(), len(g)) for b, g in hb}; ps = {b: (g[col].sum(), len(g)) for b, g in pb}
    out = []
    for _ in range(n):
        a = [hs[k] for k in RNG.choice(hk, len(hk))]; b = [ps[k] for k in RNG.choice(pk, len(pk))]
        out.append(sum(x for x, _ in a) / sum(y for _, y in a) - sum(x for x, _ in b) / sum(y for _, y in b))
    out = np.array(out)
    return np.quantile(out, [0.05, 0.5, 0.95]), float((out <= 0).mean())


def main(src, prefix=""):
    H0 = pd.read_csv(f"{src}/{prefix}human_events.csv"); P0 = pd.read_csv(f"{src}/{prefix}placebo_events.csv")
    if "window" not in H0: H0["window"] = 24; P0["window"] = 24
    H, P = H0[H0.window == 24].copy(), P0[P0.window == 24].copy()
    _, Us, _ = nm.design("era5"); keep = set(Us.index[nm.target_screen(Us)])
    H0 = H0[H0.unit.isin(keep)]; H = H[H.unit.isin(keep)]
    U = pd.read_parquet(f"{nm.D}/units.parquet")
    C = pd.read_parquet(f"{nm.D}/units_climate.parquet")
    for d in (H, P):
        if "lat" not in d: d[["lat", "lon"]] = U.loc[d.unit, ["lat", "lon"]].values
        d["block"] = block_of(d.lat, d.lon)
        d["deeper"] = d.human_drop_hi < 0; d["less_back"] = d.human_regained_hi < 0
    # aridity class from ERA5-Land rainfall and Hargreaves evaporation, as in the baseline
    X, Uf, _ = nm.design("era5")
    ar = Uf.arid
    # UNEP aridity classes (rainfall over Penman-Monteith potential evaporation)
    cls = lambda s: pd.cut(s, [0, 0.2, 0.65, 100], labels=["hyper-arid and arid", "semi-arid and dry sub-humid", "humid"])
    H["climate"] = cls(ar.reindex(H.unit).values); P["climate"] = cls(ar.reindex(P.unit).values)
    print(f"{len(H)} human-affected droughts in {H.block.nunique()} regions; {len(P)} placebo droughts in {P.block.nunique()} regions\n")
    for col, name in [("deeper", "significantly deeper"), ("less_back", "significantly less regained")]:
        q, p = boot_diff(H, P, col)
        print(f"{name}: human {H[col].mean():.3f}, placebo {P[col].mean():.3f}; difference {q[1]:+.3f} "
              f"(90% block-bootstrap range {q[0]:+.3f} to {q[2]:+.3f}); share of resamples <= 0: {p:.3f}")
    print("\nby climate (share significantly deeper):")
    t = pd.DataFrame({"human": H.groupby("climate", observed=False).deeper.mean(),
                      "human n": H.groupby("climate", observed=False).size(),
                      "placebo": P.groupby("climate", observed=False).deeper.mean(),
                      "placebo n": P.groupby("climate", observed=False).size()})
    print(t.round(3))
    w = P.climate.value_counts(normalize=True)
    hm = H.groupby("climate", observed=False).deeper.mean()
    print(f"human rate re-weighted to the placebo's climate mix: {(hm * w).sum():.3f}")
    print("\nregions (non-overlapping boxes):")
    rows = []
    for k, (a, b, c, d) in REGIONS.items():
        h = H[H.lat.between(a, b) & H.lon.between(c, d)]
        n, kd, kr = len(h), int(h.deeper.sum()), int(h.less_back.sum())
        lo, hi = wilson(kd, n)
        rows.append(dict(region=k, places=h.unit.nunique(), droughts=n, deeper=kd,
                         share=round(kd / n, 2) if n else np.nan, range90=f"{lo:.2f}–{hi:.2f}" if n else "",
                         less_regained=kr, median_extra_cm=round(h.human_drop.median(), 1) if n else np.nan))
    R = pd.DataFrame(rows); print(R.to_string(index=False))
    # sensitivity: three-year windows
    H3, P3 = H0[H0.window == 36], P0[P0.window == 36]
    if len(H3) and len(P3):
        print(f"\nthree-year window: deeper human {(H3.human_drop_hi < 0).mean():.3f} ({len(H3)} droughts), "
              f"placebo {(P3.human_drop_hi < 0).mean():.3f} ({len(P3)}); less regained human "
              f"{(H3.human_regained_hi < 0).mean():.3f}, placebo {(P3.human_regained_hi < 0).mean():.3f}")
    # sensitivity: intensity of water use
    if "use" in H:
        print("\nby share of the footprint irrigated or in dry cropland:")
        for th in (0.05, 0.10, 0.20):
            h = H[H.use >= th]
            print(f"  >= {th:.0%}: {len(h)} droughts at {h.unit.nunique()} places, deeper {h.deeper.mean():.3f}, "
                  f"median extra fall over all droughts {h.human_drop.median():+.2f} cm")
    # effect over all droughts, not only significant ones
    print(f"\nmedian human contribution to the fall, all human-affected droughts: {H.human_drop.median():+.2f} cm "
          f"(placebo {P.human_drop.median():+.2f}); significant ones only: {H[H.deeper].human_drop.median():+.2f} cm")
    # recovery: which half of the ensemble is biased
    if "human_regained_lstm" in P:
        print("\nplacebo, median observed minus natural (cm) by half of the ensemble:")
        print(P.groupby("climate", observed=False)[["human_drop_lstm", "human_drop_analogue",
              "human_regained_lstm", "human_regained_analogue"]].median().round(2).to_string())
        print("  all:", P[["human_drop_lstm", "human_drop_analogue", "human_regained_lstm",
                         "human_regained_analogue"]].median().round(2).to_dict())
    out = os.environ.get("OUT")
    if out: R.to_csv(f"{out}/{prefix}regions.csv", index=False); t.to_csv(f"{out}/{prefix}by_climate.csv")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "")
