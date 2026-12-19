"""TerraClimate (rainfall, potential evaporation, snow) for years the Earth Engine copy does not yet hold,
read from the producer's server and averaged over the GRACE places as in the Earth Engine export (scripts/export_global.py).

Earth Engine stores potential evaporation x10 (the baseline multiplies it by 0.1), so it is stored the
same way here. Each 0.5-degree cell is the mean of its valid 1/24-degree pixels; each place is the mean of
its cells weighted by their share of valid pixels (a land weight).

Check: the year CHECK_YEAR is processed too and compared with the stored Earth Engine values. New years
are appended only if the median absolute difference is below 2% of each variable's typical size.

Environment: DATA (unit_grid.npy, units_climate_tc.parquet), YEARS (e.g. "2025"), CHECK_YEAR (e.g. "2024").

MODE=append is for the record rebuilt from the producer (version 1.1 on): each year in YEARS that the record
does not yet hold is added if the producer has released it, with no comparison against Earth Engine. Years
not yet released are skipped.
"""
import json, os, urllib.request
import numpy as np, pandas as pd

DATA = os.environ.get("DATA", "data")
URL = "http://thredds.northwestknowledge.net:8080/thredds/fileServer/TERRACLIMATE_ALL/data/TerraClimate_{v}_{y}.nc"
VARS = {"ppt": "p_tc", "pet": "pet_tc", "swe": "swe_tc"}


def year_table(y, grid):
    import xarray as xr
    sel = grid >= 0; idx = grid[sel]; n = grid.max() + 1
    out = None
    for v, name in VARS.items():
        f = os.path.join(DATA, f"_tc_{v}_{y}.nc")
        if not os.path.exists(f):
            urllib.request.urlretrieve(URL.format(v=v, y=y), f)
        ds = xr.open_dataset(f)          # read one month at a time below; a whole global year does not fit in memory
        a = ds[v]
        a = a.sortby("lat", ascending=False)
        lat, lon = a.lat.values, a.lon.values
        iy = np.floor((84 - lat) / 0.5).astype(int); ix = np.floor((lon + 180) / 0.5).astype(int)
        oky = (iy >= 0) & (iy < 330)
        cellidx = (iy[oky][:, None] * 720 + ix[None]).astype(np.int32)   # 0.5-degree cell of each pixel, once
        rows = []
        for t in range(a.sizes["time"]):
            x = a.isel(time=t).values[oky].astype("float32")
            if v == "pet":
                x = x * 10.0
            good = np.isfinite(x)
            cell = cellidx[good]
            s = np.bincount(cell, weights=x[good], minlength=330 * 720)
            c = np.bincount(cell, minlength=330 * 720).astype(float)
            with np.errstate(invalid="ignore", divide="ignore"):
                mean = (s / c).reshape(330, 720); w = (c / 144.0).reshape(330, 720)
            m, ww = mean[sel], w[sel]; ok = np.isfinite(m) & (ww > 0)
            num = np.bincount(idx[ok], weights=(m * ww)[ok], minlength=n); den = np.bincount(idx[ok], weights=ww[ok], minlength=n)
            with np.errstate(invalid="ignore", divide="ignore"):
                rows.append(pd.DataFrame({"unit": np.arange(n), "ym": f"{y}-{t + 1:02d}", name: num / den}))
        ds.close()
        if os.environ.get("DELETE_AFTER") == "1":
            os.remove(f)
        part = pd.concat(rows, ignore_index=True)
        out = part if out is None else out.merge(part, on=["unit", "ym"])
    return out


def merge_parts():
    import glob
    old = pd.read_parquet(os.path.join(DATA, "units_climate_tc.parquet"))
    return old, pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(os.path.join(DATA, "tc_part_*.parquet")))],
                          ignore_index=True)


def rebuild():
    """Whole record from the producer, one version throughout. The Earth Engine values are compared year by
    year and reported (not used): they appear to come from an earlier version."""
    from concurrent.futures import ThreadPoolExecutor
    grid = np.load(os.path.join(DATA, "unit_grid.npy"))
    old = pd.read_parquet(os.path.join(DATA, "units_climate_tc.parquet"))
    y0, y1 = map(int, os.environ.get("YEARS", "1981 2025").split())
    def fetch(y):
        for v in VARS:
            f = os.path.join(DATA, f"_tc_{v}_{y}.nc")
            if not os.path.exists(f):
                urllib.request.urlretrieve(URL.format(v=v, y=y), f)
        return y
    parts = []
    years = list(range(y0, y1 + 1))
    with ThreadPoolExecutor(1) as ex:                 # download one year ahead, never more (disk space)
        nxt = ex.submit(fetch, years[0])
        for k, y in enumerate(years):
            nxt.result()
            if k + 1 < len(years):
                nxt = ex.submit(fetch, years[k + 1])
            parts.append(year_table(y, grid)); print("TerraClimate", y, flush=True)
    if os.environ.get("PART_ONLY") == "1":            # one block of years, merged by a later job
        pd.concat(parts, ignore_index=True).to_parquet(os.path.join(DATA, f"tc_part_{y0}_{y1}.parquet"), index=False)
        return
    finish(old, pd.concat(parts, ignore_index=True))


def finish(old, new):
    # places with no valid producer pixel at all (far-north Greenland, small sub-Antarctic islands) are left
    # out rather than kept as empty rows: the baseline then treats them as lacking this forcing
    empty = new.groupby("unit").p_tc.transform(lambda x: x.isna().all()) | \
        new.groupby("unit").pet_tc.transform(lambda x: x.fillna(0).eq(0).all())   # ice-sheet interiors: PET zero throughout
    print("places without TerraClimate values:", sorted(new.loc[empty, "unit"].unique()))
    new = new[~empty]
    cmp = new.merge(old, on=["unit", "ym"], suffixes=("_new", "_ee")).dropna()
    cmp["year"] = cmp.ym.str[:4]
    rep = {}
    for name in VARS.values():
        g = cmp.groupby("year").apply(lambda d: pd.Series({"ratio": d[name + "_new"].sum() / max(d[name + "_ee"].sum(), 1e-9),
                                                         "corr": d[[name + "_new", name + "_ee"]].corr().iloc[0, 1]}))
        rep[name] = g.round(3).to_dict(orient="index")
    json.dump(rep, open(os.path.join(DATA, "terraclimate_vs_ee.json"), "w"), indent=1)
    new.to_parquet(os.path.join(DATA, "units_climate_tc.parquet"), index=False)
    print("TerraClimate rebuilt", new.ym.min(), "to", new.ym.max())


def main():
    grid = np.load(os.path.join(DATA, "unit_grid.npy"))
    old = pd.read_parquet(os.path.join(DATA, "units_climate_tc.parquet"))
    cy = os.environ.get("CHECK_YEAR", "2024")
    chk = year_table(cy, grid).merge(old, on=["unit", "ym"], suffixes=("_new", "_ee")).dropna()
    report = {}
    for name in VARS.values():
        d = (chk[name + "_new"] - chk[name + "_ee"]).abs()
        size = chk[name + "_ee"].abs().median()
        report[name] = {"median_abs_diff": float(d.median()), "p95_abs_diff": float(d.quantile(0.95)),
                        "typical_value": float(size), "ok": bool(d.median() < 0.02 * max(size, 1e-6))}
    # diagnostics: month alignment and annual totals
    for name in VARS.values():
        a = chk.pivot(index="unit", columns="ym", values=name + "_new"); b = chk.pivot(index="unit", columns="ym", values=name + "_ee")
        for lag in (-1, 0, 1):
            x = a.iloc[:, max(lag, 0):a.shape[1] + min(lag, 0)].values.ravel()
            y = b.iloc[:, max(-lag, 0):b.shape[1] + min(-lag, 0)].values.ravel()
            ok = np.isfinite(x) & np.isfinite(y)
            report[name][f"corr_lag{lag}"] = float(np.corrcoef(x[ok], y[ok])[0, 1])
        ann = pd.DataFrame({"new": a.sum(1), "ee": b.sum(1)}).dropna()
        report[name]["annual_ratio_median"] = float((ann.new / ann.ee.replace(0, np.nan)).median())
        report[name]["annual_corr"] = float(ann.corr().iloc[0, 1])
    print(json.dumps(report, indent=1))
    json.dump(report, open(os.path.join(DATA, "terraclimate_check.json"), "w"), indent=1)
    if not all(r["ok"] for r in report.values()):
        raise SystemExit("TerraClimate from the producer does not match the Earth Engine values; nothing appended")
    new = pd.concat([year_table(y, grid) for y in os.environ.get("YEARS", "2025").split()], ignore_index=True)
    new = new.dropna(subset=list(VARS.values()), how="all")
    keep = old[~old.ym.isin(new.ym)]
    pd.concat([keep, new], ignore_index=True).sort_values(["unit", "ym"]).to_parquet(
        os.path.join(DATA, "units_climate_tc.parquet"), index=False)
    print("TerraClimate now runs to", new.ym.max())


def append():
    grid = np.load(os.path.join(DATA, "unit_grid.npy"))
    old = pd.read_parquet(os.path.join(DATA, "units_climate_tc.parquet"))
    have = set(old.ym.str[:4])
    todo = []
    for y in os.environ.get("YEARS", "").split():
        if y in have:
            continue
        try:
            urllib.request.urlopen(urllib.request.Request(URL.format(v="ppt", y=y), method="HEAD"), timeout=60)
            todo.append(y)
        except Exception:
            print("TerraClimate", y, "not released yet")
    if not todo:
        print("TerraClimate record unchanged, runs to", old.ym.max())
        return
    new = pd.concat([year_table(y, grid) for y in todo], ignore_index=True)
    new = new[new.unit.isin(old.unit.unique())].dropna(subset=list(VARS.values()), how="all")
    pd.concat([old[~old.ym.isin(new.ym)], new], ignore_index=True).sort_values(["unit", "ym"]).to_parquet(
        os.path.join(DATA, "units_climate_tc.parquet"), index=False)
    print("TerraClimate now runs to", new.ym.max())


if __name__ == "__main__":
    mode = os.environ.get("MODE")
    if mode == "append":
        append()
    elif mode == "rebuild":
        rebuild()
    elif mode == "merge":
        finish(*merge_parts())
    else:
        main()
