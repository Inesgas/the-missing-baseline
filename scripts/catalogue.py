"""Catalogue of droughts deepened by water use, and the current state of storage against the natural range.

Built from the attribution outputs: every drought at every human-affected mascon, with the observed and
natural fall in storage, the human contribution and its 90% range, in centimetres of water and in cubic
kilometres. The status table gives, for each place, the latest 12-month storage against the natural range
for the same climate.
"""
import os, sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import null_model as nm
from review_stats import REGIONS

SRC = os.environ.get("OUT", "outputs/results")
CAT = os.path.join(SRC, "catalogue"); os.makedirs(CAT, exist_ok=True)
CELL_KM2 = (111.32 * 0.5) ** 2          # a 0.5 degree cell at the equator


def areas(U):
    """Land area of each mascon, km2."""
    return U.cells * CELL_KM2 * np.cos(np.radians(U.lat)) * U.land


def region_of(lat, lon):
    for k, (a, b, c, d) in REGIONS.items():
        if a <= lat <= b and c <= lon <= d:
            return k
    return ""


def roll12(x):
    return pd.Series(x).rolling(12, center=True, min_periods=9).mean().values


def main():
    U = pd.read_parquet(f"{nm.D}/units.parquet")
    X, Uf, _ = nm.design("era5")
    U = U.join(Uf[["arid", "natural"]]); U["area_km2"] = areas(U)
    ac = pd.cut(U.arid, [0, 0.05, 0.2, 0.5, 0.65, 100],
                labels=["hyper-arid", "arid", "semi-arid", "dry sub-humid", "humid"])
    E = pd.read_csv(f"{SRC}/human_events.csv")
    if "window" not in E: E["window"] = 24
    E = E[(E.window == 24) & E.unit.isin(Uf.index[nm.target_screen(Uf)])].copy()
    if "lat" not in E: E[["lat", "lon"]] = U.loc[E.unit, ["lat", "lon"]].values
    if "use" not in E: E["use"] = np.nan
    a = U.loc[E.unit, "area_km2"].values
    km3 = lambda cm: cm * 1e-5 * a
    C = pd.DataFrame({
        "mascon": E.unit.values, "lat": E.lat.round(2).values, "lon": E.lon.round(2).values,
        "region": [region_of(la, lo) for la, lo in zip(E.lat, E.lon)],
        "aridity": ac.reindex(E.unit).astype(str).values,
        "irrigated_or_dry_cropland_share": E.use.round(3).values,
        "drought_minimum": E.event_min.values,
        "fall_observed_cm": E.drop_obs.round(2).values, "fall_natural_cm": E.drop_nat.round(2).values,
        "human_cm": E.human_drop.round(2).values,
        "human_cm_lo": E.human_drop_lo.round(2).values, "human_cm_hi": E.human_drop_hi.round(2).values,
        "human_km3": km3(E.human_drop.values).round(3),
        "human_km3_lo": km3(E.human_drop_lo.values).round(3), "human_km3_hi": km3(E.human_drop_hi.values).round(3),
        "significantly_deeper": (E.human_drop_hi < 0).values,
        "regained_observed_cm": E.regained_obs.round(2).values, "regained_natural_cm": E.regained_nat.round(2).values,
        "human_regained_cm": E.human_regained.round(2).values,
        "significantly_less_regained": (E.human_regained_hi < 0).values,
    }).sort_values(["drought_minimum", "mascon"])
    C.insert(0, "event", [f"D{m:05d}-{d}" for m, d in zip(C.mascon, C.drought_minimum)])
    C.to_csv(f"{CAT}/human_deepened_droughts.csv", index=False)

    # current state: latest 12-month storage against the natural range
    env = pd.read_parquet(f"{SRC}/human_envelopes.parquet")
    env = env[env.unit.isin(Uf.index[nm.target_screen(Uf)])]
    rows = []
    for u, g in env.groupby("unit"):
        g = g.sort_values("ym")
        o12 = roll12(g.obs.values)
        if {"q05_12", "q50_12", "q95_12"} <= set(g.columns):
            lo, mid, hi = g.q05_12.values, g.q50_12.values, g.q95_12.values
        else:   # older outputs: 12-month means of the monthly quantiles
            lo, mid, hi = roll12(g.q05.values), roll12(g.q50.values), roll12(g.q95.values)
        ok = np.where(np.isfinite(o12) & np.isfinite(mid))[0]
        if not len(ok): continue
        t = ok[-1]
        state = "below natural range" if o12[t] < lo[t] else "above natural range" if o12[t] > hi[t] else "within natural range"
        gap = min(0.0, o12[t] - lo[t])
        rows.append(dict(mascon=u, lat=round(U.loc[u, "lat"], 2), lon=round(U.loc[u, "lon"], 2),
                         region=region_of(U.loc[u, "lat"], U.loc[u, "lon"]), as_of=g.ym.values[t],
                         storage_cm=round(o12[t], 2), natural_low_cm=round(lo[t], 2),
                         natural_median_cm=round(mid[t], 2), natural_high_cm=round(hi[t], 2), state=state,
                         below_natural_low_cm=round(gap, 2),
                         below_natural_low_km3=round(gap * 1e-5 * U.loc[u, "area_km2"], 3)))
    S = pd.DataFrame(rows); S.to_csv(f"{CAT}/current_state.csv", index=False)

    sig = C[C.significantly_deeper]
    print(f"catalogue: {len(C)} droughts at {C.mascon.nunique()} places; {len(sig)} significantly deeper")
    print(f"human contribution where significant: total {sig.human_km3.sum():.1f} km3 "
          f"(90% range {sig.human_km3_hi.sum():.1f} to {sig.human_km3_lo.sum():.1f})")
    print(f"current state ({S.as_of.max() if len(S) else '-'}):", S.state.value_counts().to_dict())
    print(S[S.state == "below natural range"].groupby("region").below_natural_low_km3.sum().round(2).sort_values().head(10))


if __name__ == "__main__":
    main()
