"""Figures for the project page, drawn from the saved outputs.

1. Where: near-natural places that train the baseline, and farmed and irrigated places shaded by the share
   of their droughts that went significantly deeper than the weather explains.
2. Calibration: share of places inside the natural range, by property, on development and locked regions.
3. Droughts: observed storage against the natural range at three farmed and irrigated places.
4. Farmed and irrigated places against the placebo, by aridity class.
"""
import os, sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

sys.path.insert(0, os.path.dirname(__file__))
import null_model as nm
from review_stats import wilson, REGIONS

SRC = os.environ.get("OUT", "outputs/results")
FIG = os.path.join(SRC, "figures"); os.makedirs(FIG, exist_ok=True)
INK, INK2, GRID, LAND = "#191919", "#666666", "#e6e6e6", "#dcdcdc"
NATURAL, HUMAN = "#257de0", "#f47230"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False})
PROPS = [("amplitude", "Amplitude"), ("depth", "Deepest one-year anomaly"), ("height", "Highest one-year anomaly"),
         ("persistence", "Persistence"), ("recovery", "Share regained after two years"), ("trend", "Trend"),
         ("lowfreq", "Low-frequency share")]


def fig_map(U, H):
    H = H[H.window == 24]
    share = H.groupby("unit").apply(lambda g: (g.human_drop_hi < 0).mean(), include_groups=False)
    fig, ax = plt.subplots(figsize=(10, 4.6))
    land = U[U.land >= 0.5]
    ax.scatter(land.lon, land.lat, s=9, marker="s", c=LAND, linewidths=0, label="Other land: neither near-natural nor farmed and irrigated")
    nat = U[U.natural]
    ax.scatter(nat.lon, nat.lat, s=9, marker="s", c=NATURAL, linewidths=0, label="Near-natural (trains the baseline)")
    cmap = LinearSegmentedColormap.from_list("seq", ["#fde3cf", "#f6a46b", "#e0601f", "#9c3307"])
    hu = U.loc[share.index]
    sc = ax.scatter(hu.lon, hu.lat, s=9, marker="s", c=share.values, cmap=cmap, vmin=0, vmax=1, linewidths=0)
    ax.set_xlim(-180, 180); ax.set_ylim(-58, 80); ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([]); [s.set_visible(False) for s in ax.spines.values()]
    cb = fig.colorbar(sc, ax=ax, orientation="horizontal", fraction=0.04, pad=0.02, aspect=40)
    cb.set_label("Farmed and irrigated places: share of droughts significantly deeper than the weather explains", color=INK)
    cb.outline.set_visible(False)
    ax.legend(loc="lower left", frameon=False, handletextpad=0.3, markerscale=1.6)
    fig.savefig(f"{FIG}/map.png", dpi=200, bbox_inches="tight"); plt.close(fig)


def fig_calibration(dev, fin):
    fig, ax = plt.subplots(figsize=(7, 3.6))
    y = np.arange(len(PROPS))[::-1]
    for k, (p, name) in enumerate(PROPS):
        for E, col, fill, off, lab in [(dev, INK2, "white", 0.15, "Development regions"),
                                        (fin, NATURAL, NATURAL, -0.15, "Locked regions")]:
            e = E[E.metric == p]; n = len(e); kin = int(e.inside.sum())
            lo, hi = wilson(kin, n)
            ax.plot([lo, hi], [y[k] + off] * 2, color=col, lw=2, solid_capstyle="round")
            ax.scatter([kin / n], [y[k] + off], s=36, facecolor=fill, edgecolor=col, lw=1.5, zorder=3,
                       label=lab if k == 0 else None)
    ax.axvline(0.90, color=INK2, lw=1, ls=":"); ax.axvline(0.85, color=HUMAN, lw=1)
    ax.text(0.90, len(PROPS) - 0.35, " nominal 0.90", color=INK2, fontsize=8, va="bottom")
    ax.text(0.85, len(PROPS) - 0.35, "rule 0.85 ", color=HUMAN, fontsize=8, va="bottom", ha="right")
    ax.set_yticks(y); ax.set_yticklabels([n for _, n in PROPS]); ax.set_xlim(0.5, 1.0)
    ax.set_xlabel("Share of places whose observed record lies inside the natural 5–95% range (90% interval)")
    ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.legend(loc="lower left", frameon=False)
    fig.savefig(f"{FIG}/calibration.png", dpi=200, bbox_inches="tight"); plt.close(fig)


def fig_events(H, env):
    H = H[(H.window == 24) & (H.human_drop_hi < 0)]
    picks = []
    for region in ["Tigris–Euphrates (Iraq, Syria)", "Iran", "Northwest India and Pakistan"]:
        a, b, c, d = REGIONS[region]
        h = H[H.lat.between(a, b) & H.lon.between(c, d)]
        if len(h): picks.append((region, h.sort_values("human_drop").iloc[0]))
    if not picks: return
    fig, axes = plt.subplots(len(picks), 1, figsize=(8, 2.4 * len(picks)), sharex=True)
    axes = np.atleast_1d(axes)
    for ax, (region, ev) in zip(axes, picks):
        e = env[env.unit == ev.unit].copy(); t = pd.to_datetime(e.ym + "-01")
        sm = lambda v: pd.Series(v).rolling(12, center=True, min_periods=9).mean().values
        ax.fill_between(t, sm(e.q05), sm(e.q95), color=NATURAL, alpha=0.18, lw=0, label="Natural range, 5–95%")
        ax.plot(t, sm(e.q50), color=NATURAL, lw=1.5, ls="--", label="Natural median")
        ax.plot(t, sm(e.obs), color=INK, lw=2, label="Observed (GRACE)")
        tm = pd.Timestamp(ev.event_min + "-01")
        ax.axvspan(tm - pd.DateOffset(months=24), tm + pd.DateOffset(months=24), color=HUMAN, alpha=0.08, lw=0)
        ax.set_title(f"{region}: drought minimum {tm:%B %Y}; {-ev.human_drop:.1f} cm beyond a natural "
                     f"fall of {-ev.drop_nat:.1f} cm", loc="left", fontsize=9, color=INK)
        ax.set_ylabel("Storage anomaly, cm\n(12-month mean)"); ax.grid(axis="y", color=GRID, lw=0.8)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 1.03))
    fig.savefig(f"{FIG}/droughts.png", dpi=200, bbox_inches="tight"); plt.close(fig)


def fig_climate(H, P, ar):
    H, P = H[H.window == 24].copy(), P[P.window == 24].copy()
    labels = ["hyper-arid and arid", "semi-arid and dry sub-humid", "humid"]
    cls = lambda u: pd.cut(ar.reindex(u).values, [0, 0.2, 0.65, 100], labels=labels)
    H["c"], P["c"] = cls(H.unit), cls(P.unit)
    fig, ax = plt.subplots(figsize=(7, 2.8))
    x = np.arange(len(labels))
    for D, col, off, lab in [(P, NATURAL, -0.12, "Placebo: near-natural places"), (H, HUMAN, 0.12, "Farmed and irrigated places")]:
        first = True
        for i, c in enumerate(labels):
            d = D[D.c == c]; n = len(d); k = int((d.human_drop_hi < 0).sum())
            if n == 0: continue
            lo, hi = wilson(k, n)
            ax.plot([i + off] * 2, [lo, hi], color=col, lw=2, solid_capstyle="round")
            ax.scatter([i + off], [k / n], s=36, color=col, zorder=3, label=lab if first else None); first = False
            ax.text(i + off, hi + 0.01, f"n={n}", ha="center", fontsize=7, color=INK2)
    ax.legend(frameon=False, loc="upper left")
    ax.set_xticks(x); ax.set_xticklabels([c.capitalize() for c in labels])
    ax.set_xlabel("Aridity class (UNEP: rainfall over potential evaporation)")
    ax.set_ylabel("Share of droughts\nsignificantly deeper"); ax.set_ylim(0, None)
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
    fig.savefig(f"{FIG}/by_climate.png", dpi=200, bbox_inches="tight"); plt.close(fig)


def main():
    U = pd.read_parquet(f"{nm.D}/units.parquet")
    X, Uf, _ = nm.design("era5")
    U = U.join(Uf[["natural", "arid"]])
    H = pd.read_csv(f"{SRC}/human_events.csv"); P = pd.read_csv(f"{SRC}/placebo_events.csv")
    H = H[H.unit.isin(Uf.index[nm.target_screen(Uf)])]
    for d in (H, P):
        if "window" not in d: d["window"] = 24
        if "lat" not in d: d[["lat", "lon"]] = U.loc[d.unit, ["lat", "lon"]].values
    fig_map(U, H)
    fig_calibration(pd.read_csv(f"{SRC}/hybrid_dev_pre.csv"), pd.read_csv(f"{SRC}/hybrid_final_pre.csv"))
    if os.path.exists(f"{SRC}/human_envelopes.parquet"):
        fig_events(H, pd.read_parquet(f"{SRC}/human_envelopes.parquet"))
    fig_climate(H, P, Uf.arid)
    print("figures:", sorted(os.listdir(FIG)))


if __name__ == "__main__":
    main()
