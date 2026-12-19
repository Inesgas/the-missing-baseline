"""Total water removed by water use in droughts that were significantly deepened, with a 90% range for the
total itself.

Each drought's human contribution is known under each of the 200 natural histories of its place. A total
is drawn by taking one history per place, the same history for all droughts of that place, and adding the
volumes; places are drawn independently, and 20,000 draws give the range. Summing each drought's own 5% and
95% bounds instead treats every drought as erring in the same direction at once; that sum is reported
beside it as the widest possible range.

Usage: python scripts/volume_range.py <results folder> [prefix]
Writes <prefix>volume_range.json in the results folder.
"""
import json, os, sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import null_model as nm
from catalogue import areas


def main(src, prefix=""):
    E = pd.read_csv(f"{src}/{prefix}human_events.csv")
    E = E[(E.window == 24) & (E.human_drop_hi < 0)]
    Z = np.load(f"{src}/{prefix}human_members.npz", allow_pickle=True)
    key = {(int(u), str(m)): i for i, (u, m) in enumerate(zip(Z["unit"], Z["event_min"]))}
    U = pd.read_parquet(f"{nm.D}/units.parquet"); A = areas(U)
    rows = [key.get((int(r.unit), str(r.event_min))) for r in E.itertuples()]
    if any(i is None for i in rows):
        raise SystemExit("members missing for some droughts")
    km3 = np.stack([Z["human_drop"][i] for i in rows]) * E.unit.map(A).values[:, None] * 1e-5   # cm x km2 -> km3
    places = E.unit.values; uniq = np.unique(places)
    rng = np.random.default_rng(7); n = km3.shape[1]; draws = 20000
    pick = rng.integers(0, n, size=(draws, len(uniq)))
    col = {u: j for j, u in enumerate(uniq)}
    tot = np.zeros(draws)
    for r, u in enumerate(places):
        tot += km3[r, pick[:, col[u]]]
    out = {"droughts": int(len(E)), "places": int(len(uniq)),
           "total_km3_sum_of_medians": round(float(-np.nanmedian(km3, 1).sum()), 1),
           "total_km3_median": round(float(-np.nanmedian(tot)), 1),
           "total_km3_90": [round(float(-np.nanquantile(tot, .95)), 1), round(float(-np.nanquantile(tot, .05)), 1)],
           "total_km3_90_sum_of_bounds": [round(float(-np.nanquantile(km3, .95, axis=1).sum()), 1),
                                          round(float(-np.nanquantile(km3, .05, axis=1).sum()), 1)]}
    json.dump(out, open(f"{src}/{prefix}volume_range.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "")
