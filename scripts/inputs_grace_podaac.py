"""GRACE/GRACE-FO JPL mascons (RL06.3Mv04, CRI filtered) straight from the NASA archive (PO.DAAC),
averaged over the same GRACE places as the Earth Engine export (scripts/export_global.py).

The Earth Engine copy of this product ends in October 2024; the NASA archive is current. The NASA file
holds the whole record on a 0.5-degree grid (longitude 0-360, latitude south to north). It is put on the
export's grid (84N to 81S, -180 to 180), each solution is labelled by the month holding the middle of its
observation window, solutions in the same month are averaged, and each place takes the mean of its cells.

Check, printed and saved: for every month in both records, the difference from the Earth Engine values.
The NASA values replace the Earth Engine ones only if the largest difference is below 0.01 cm, unless
NASA_RECORD=1: from version 1.1 on, the NASA archive is the GRACE record itself (the two copies differ by 0.26
cm on average, most over glaciers and in recent months), and the check is kept as a record of the difference.

Environment: EARTHDATA_USERNAME, EARTHDATA_PASSWORD, DATA (folder with unit_grid.npy and units_tws.parquet),
NASA_RECORD.
"""
import json, os
import numpy as np, pandas as pd

DATA = os.environ.get("DATA", "data")
SHORT = "TELLUS_GRAC-GRFO_MASCON_CRI_GRID_RL06.3_V4"


def main():
    import earthaccess, xarray as xr
    earthaccess.login(strategy="environment")
    found = earthaccess.search_data(short_name=SHORT)
    path = earthaccess.download(found[-1:], os.path.join(DATA, "_podaac"))[0]
    ds = xr.open_dataset(path)
    lwe = ds["lwe_thickness"]
    lon = ((lwe.lon.values + 180) % 360) - 180
    lwe = lwe.assign_coords(lon=lon).sortby("lon").sortby("lat", ascending=False)
    lwe = lwe.sel(lat=slice(84, -81))
    assert lwe.sizes["lat"] == 330 and lwe.sizes["lon"] == 720, lwe.sizes
    # month label from the middle of each solution's window
    if "time_bounds" in ds:
        b = ds["time_bounds"].values
        mid = pd.to_datetime(b[:, 0]) + (pd.to_datetime(b[:, 1]) - pd.to_datetime(b[:, 0])) / 2
    else:
        mid = pd.to_datetime(lwe.time.values)
    labels = np.array([m.strftime("%Y-%m") for m in mid])

    grid = np.load(os.path.join(DATA, "unit_grid.npy"))
    sel = grid >= 0; idx = grid[sel]; n = grid.max() + 1
    rows = []
    for m in sorted(set(labels)):
        a = np.nanmean(np.stack([lwe.isel(time=k).values for k in np.where(labels == m)[0]]), 0)[sel]
        ok = np.isfinite(a)
        num = np.bincount(idx[ok], weights=a[ok], minlength=n); den = np.bincount(idx[ok], minlength=n)
        with np.errstate(invalid="ignore", divide="ignore"):
            rows.append(pd.DataFrame({"unit": np.arange(n), "ym": m, "tws": num / den}))
    new = pd.concat(rows, ignore_index=True)

    old = pd.read_parquet(os.path.join(DATA, "units_tws.parquet"))
    both = old.merge(new, on=["unit", "ym"], suffixes=("_ee", "_nasa")).dropna()
    diff = (both.tws_ee - both.tws_nasa).abs()
    check = {"file": os.path.basename(path), "months_nasa": int(new.ym.nunique()), "first": new.ym.min(),
             "last": new.ym.max(), "months_compared": int(both.ym.nunique()), "max_abs_diff_cm": float(diff.max()),
             "mean_abs_diff_cm": float(diff.mean()),
             "months_only_in_ee": sorted(set(old.ym) - set(new.ym))[:20],
             "months_only_in_nasa": sorted(set(new.ym) - set(old.ym))}
    print(json.dumps(check, indent=1))
    json.dump(check, open(os.path.join(DATA, "podaac_check.json"), "w"), indent=1)
    new.to_parquet(os.path.join(DATA, "units_tws_nasa.parquet"), index=False)
    both.assign(diff=both.tws_nasa - both.tws_ee).to_parquet(os.path.join(DATA, "podaac_vs_ee.parquet"), index=False)
    if check["max_abs_diff_cm"] >= 0.01 and os.environ.get("NASA_RECORD") != "1":
        print("NASA and Earth Engine values differ; units_tws.parquet left unchanged, NASA series saved apart")
        return
    new.to_parquet(os.path.join(DATA, "units_tws.parquet"), index=False)
    print("units_tws.parquet now runs to", new.ym.max())


if __name__ == "__main__":
    main()
