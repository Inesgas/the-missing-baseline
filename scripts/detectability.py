"""How long must a groundwater policy be observed from space before its effect on storage can be seen?

For every farmed and irrigated place that passes the attribution screen (the places of
catalogue/current_state.csv), the departure of observed 12-month storage from its natural median for
the same weather (outputs/results/human_envelopes.parquet) is the noise that a policy effect has to rise
above. Two measures:

1. Five-year windows, from the data. At each start month 2005-2019 the effect is the linear trend of the
   departure over the five years after a one-year lag minus the trend over the five years before (at
   least 36 months each). A change d is detected at a start if the effect there plus d exceeds the 95th
   percentile of the effects at every start more than two years away. The minimum detectable effect
   (MDE) is the smallest d detected at 80% of starts.
2. Years of observations needed, for any change: the trend-detection relation for autocorrelated noise
   (Weatherhead et al., 1998), n = [3.3 sigma / |omega| * sqrt((1 + phi) / (1 - phi))]^(2/3), with sigma
   and phi the standard deviation and lag-1 autocorrelation of the monthly departure after removing its
   linear trend (90% power at the 5% level). Checked against measure 1 at five years.

The change of interest is the end of depletion: a change equal to the place's own human-caused trend
(2002-2024), at places where that trend is negative.

Writes outputs/results/detectability.csv and outputs/results/figures/detectability.png.
Environment: DATA (unit_grid.npy, units.parquet).
"""
import os
import numpy as np, pandas as pd

D_ = os.environ.get("DATA", "data")
RES = os.environ.get("OUT", "outputs/results")
DELTAS = np.round(np.arange(0, 15.01, 0.1), 2)


def roll12(x):
    return pd.Series(x).rolling(12, center=True, min_periods=9).mean().to_numpy(copy=True)


def slope(y, lo, hi, mm):
    lo, hi = max(lo, 0), min(hi, len(y))
    t = np.arange(lo, hi) / 12.0; v = y[lo:hi]; ok = np.isfinite(v)
    return np.polyfit(t[ok], v[ok], 1)[0] if ok.sum() >= mm else np.nan


def mde_five_years(D, starts):
    e = {s: slope(D, s + 12, s + 72, 36) - slope(D, s - 60, s, 36) for s in starts}
    e = {s: v for s, v in e.items() if np.isfinite(v)}
    S = list(e)
    if len(S) < 30:
        return np.nan
    thr = {s: np.percentile([e[t] for t in S if abs(t - s) > 24], 95) for s in S}
    for d in DELTAS:
        if np.mean([e[s] + d > thr[s] for s in S]) >= 0.8:
            return float(d)
    return np.inf


def years_needed(Dm, change, z=3.3):
    t = np.arange(len(Dm)); ok = np.isfinite(Dm)
    if ok.sum() < 120 or not change > 0:
        return np.nan, np.nan, np.nan
    r = Dm[ok] - np.polyval(np.polyfit(t[ok], Dm[ok], 1), t[ok])
    s = pd.Series(np.full(len(Dm), np.nan)); s[ok] = r
    phi = float(s.autocorr(1)); sd = float(np.std(r))
    return float((z * sd / change * np.sqrt((1 + phi) / (1 - phi))) ** (2 / 3)), sd, phi


def main():
    E = pd.read_parquet(f"{RES}/human_envelopes.parquet")
    # the places that pass the attribution screen (open water, ice, land share), as in the catalogue
    keep = set(pd.read_csv(f"{RES}/catalogue/current_state.csv").mascon)
    E = E[E.unit.isin(keep)]
    U = pd.read_parquet(f"{D_}/units.parquet")
    months = pd.period_range("2002-01", "2024-12", freq="M").astype(str)
    starts = [months.get_loc(p) for p in pd.period_range("2005-01", "2019-12", freq="M").astype(str)]
    rows = []
    for u, g in E.groupby("unit"):
        g = g.set_index("ym").reindex(months)
        o = roll12(g.obs.values); o[np.isnan(g.obs.values)] = np.nan
        D = o - roll12(g.q50.values)
        trend = slope(D, 0, len(D), 120)
        n1, sd, phi = years_needed(g.obs.values - g.q50.values, 1.0)
        nend = years_needed(g.obs.values - g.q50.values, -trend)[0] if trend < 0 else np.nan
        rows.append({"unit": u, "lat": U.loc[u, "lat"], "lon": U.loc[u, "lon"], "human_trend_cm_yr": trend,
                     "mde_five_years_cm_yr": mde_five_years(D, starts), "noise_sd_cm": sd, "noise_lag1": phi,
                     "years_for_1cm_yr": n1, "years_to_see_end_of_depletion": nend})
    R = pd.DataFrame(rows)
    R["mde_formula_five_years"] = 3.3 * R.noise_sd_cm * np.sqrt((1 + R.noise_lag1) / (1 - R.noise_lag1)) / 5 ** 1.5
    R.round(4).to_csv(f"{RES}/detectability.csv", index=False)
    v = R.replace(np.inf, np.nan).dropna(subset=["mde_five_years_cm_yr"])
    dep = R.dropna(subset=["years_to_see_end_of_depletion"])
    print("places", len(R), "| rank correlation formula vs data at five years",
          round(v[["mde_formula_five_years", "mde_five_years_cm_yr"]].corr("spearman").iloc[0, 1], 2),
          "| median ratio", round((v.mde_five_years_cm_yr / v.mde_formula_five_years).median(), 2))
    print("five-year MDE quartiles", R.mde_five_years_cm_yr.replace(np.inf, np.nan).quantile([.25, .5, .75]).round(1).tolist())
    print("years for 1 cm/yr", R.years_for_1cm_yr.quantile([.25, .5, .75]).round(1).tolist())
    print("depleting", len(dep), "| years to see end of depletion", dep.years_to_see_end_of_depletion.quantile([.25, .5, .75]).round(1).tolist(),
          "| within 10 years", int((dep.years_to_see_end_of_depletion <= 10).sum()),
          "| visible in five-year windows", int((dep.mde_five_years_cm_yr < -dep.human_trend_cm_yr).sum()))
    figure(dep)


def figure(Y):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap
    g = np.load(f"{D_}/unit_grid.npy")
    bins = [0, 10, 20, 40, np.inf]; labels = ["10 years or less", "10 to 20", "20 to 40", "more than 40"]
    cols = ["#08306b", "#2171b5", "#6baed6", "#c6dbef"]
    Y = Y.assign(k=pd.cut(Y.years_to_see_end_of_depletion, bins, labels=False))
    fig, ax = plt.subplots(figsize=(11, 5.4), dpi=200)
    ax.imshow(np.where(g >= 0, 1.0, np.nan), extent=[-180, 180, -81, 84], cmap=ListedColormap(["#e4e4e0"]),
              interpolation="nearest", zorder=0)
    for k in (3, 2, 1, 0):
        q = Y[Y.k == k]
        ax.scatter(q.lon, q.lat, s=26, c=cols[k], edgecolors="white", linewidths=0.6, zorder=5 - k,
                   label=f"{labels[k]} ({len(q)})")
    ax.set_xlim(-130, 150); ax.set_ylim(-45, 62); ax.set_aspect("equal"); ax.axis("off")
    h, l = ax.get_legend_handles_labels()
    ax.legend(h[::-1], l[::-1], loc="lower left", frameon=False, fontsize=8.5,
              title="Years of observation needed (places)", title_fontsize=8.5, alignment="left")
    ax.set_title("How long a groundwater policy must be observed from space before ending depletion is detectable",
                 loc="left", fontsize=11, pad=8)
    ax.text(0.0, -0.02, f"{len(Y)} places where storage is falling faster than natural (about 300 km each). Median "
            f"{Y.years_to_see_end_of_depletion.median():.1f} years. Noise: departure of observed storage from its "
            "natural range for the same weather.", fontsize=7.5, color="#555", transform=ax.transAxes, va="top")
    fig.savefig(f"{RES}/figures/detectability.png", bbox_inches="tight", facecolor="white")


if __name__ == "__main__":
    main()
