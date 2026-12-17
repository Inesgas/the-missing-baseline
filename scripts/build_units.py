"""Group the 0.5 degree grid into GRACE mascons and average every input over each mascon.

Cells whose storage series are identical belong to one mascon. Inputs are land-weighted means. Human-use
descriptors are also computed over each mascon's GRACE footprint (every mascon centre within 300 km),
because GRACE spreads a local signal over roughly that distance.
"""
import numpy as np, pandas as pd

SCALE, TOP = 0.5, 84
STATIC = ["irrigated", "cropland", "water", "pop", "ice"]
CLIM = ["p", "t2m", "tmin", "tmax", "swe"]


class Units:
    def __init__(self, tws, st):
        ny, nx = tws.shape[1:]
        lat = TOP - SCALE * (np.arange(ny) + 0.5); lon = -180 + SCALE * (np.arange(nx) + 0.5)
        LAT, LON = np.meshgrid(lat, lon, indexing="ij")
        land = np.nan_to_num(st["land"])
        ok = (np.isfinite(tws).sum(0) > 0.8 * len(tws)) & (land > 0.05)
        key, unit = {}, -np.ones((ny, nx), int)
        for (i, j) in zip(*np.where(ok)):
            unit[i, j] = key.setdefault(np.round(tws[:, i, j], 2).tobytes(), len(key))
        self.n, self.unit = len(key), unit
        self.sel = unit >= 0; self.idx = unit[self.sel]; self.w = land[self.sel]
        self.den = np.bincount(self.idx, weights=self.w, minlength=self.n)
        U = pd.DataFrame({"lat": self.mean(LAT), "lon": self.mean(LON),
                          "cells": np.bincount(self.idx, minlength=self.n)})
        U["land"] = self.den / U.cells
        for k in STATIC:
            U[k] = self.mean(st[k])
        la, lo = np.radians(U.lat.values), np.radians(U.lon.values)
        d = 6371 * np.arccos(np.clip(np.sin(la)[:, None] * np.sin(la)[None] +
                                     np.cos(la)[:, None] * np.cos(la)[None] * np.cos(lo[:, None] - lo[None]), -1, 1))
        W = (d <= 300) * (U.cells.values * U.land.values)[None]
        for k in STATIC:
            U[k + "_fp"] = (W * U[k].values[None]).sum(1) / W.sum(1)
        U.index.name = "unit"; self.table = U

    def mean(self, field):
        f = field[self.sel]; good = np.isfinite(f)
        num = np.bincount(self.idx[good], weights=(f * self.w)[good], minlength=self.n)
        den = np.bincount(self.idx[good], weights=self.w[good], minlength=self.n)
        with np.errstate(invalid="ignore", divide="ignore"):
            return num / den

    def series(self, stack, months, names):
        """stack: (time, band, y, x) or (time, y, x) -> long table of unit means."""
        rows = []
        for t, m in enumerate(months):
            r = {"unit": np.arange(self.n), "ym": m}
            for b, nm in enumerate(names):
                r[nm] = self.mean(stack[t] if stack.ndim == 3 else stack[t, b])
            rows.append(pd.DataFrame(r))
        return pd.concat(rows, ignore_index=True)


def main(D="data"):
    """For the synthetic test, where all grids are on disk."""
    g = np.load(f"{D}/grace_grid.npz"); s = np.load(f"{D}/static_grid.npz"); st = dict(zip(s["names"], s["data"]))
    u = Units(g["tws"], st); print(u.n, "mascons over land")
    e = np.load(f"{D}/era5land_grid.npz")
    u.table.to_parquet(f"{D}/units.parquet")
    u.series(g["tws"], g["months"], ["tws"]).to_parquet(f"{D}/units_tws.parquet")
    u.series(e["data"], e["months"], CLIM).to_parquet(f"{D}/units_climate.parquet")
    np.save(f"{D}/unit_grid.npy", u.unit)
    import os
    if os.path.exists(f"{D}/pretrain_grid.npz"):          # synthetic world only
        pg = np.load(f"{D}/pretrain_grid.npz")
        pt = u.series(pg["store"], pg["months"], ["soil_mm"]); pt["snow_mm"] = 0.0
        pt.to_parquet(f"{D}/units_pretrain.parquet")


if __name__ == "__main__":
    import sys
    main(sys.argv[1] if len(sys.argv) > 1 else "data")
