"""Global monthly inputs from Earth Engine, aggregated to GRACE mascons.

GRACE/GRACE-FO JPL mascons (RL06.3Mv04, CRI filtered) are read on their 0.5 degree grid. A mascon is
the set of grid cells that carry the same storage series, so every quantity is averaged over those cells
and the analysis runs on mascons, the resolution GRACE actually resolves.

Climate comes from ERA5-Land monthly means (precipitation, 2 m temperature and its daily extremes, snow
water equivalent) on the same 0.5 degree grid. Static layers describe human water use and other signals
that a climate-only baseline cannot represent: irrigated and rain-fed cropland (GFSAD 1 km), surface water
occurrence (JRC Global Surface Water), population density (GPW v4.11), permanent snow and ice (ESA
WorldCover) and land fraction.
"""
import json, os, time
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np, pandas as pd
import ee

PROJECT = os.environ.get("EE_PROJECT", "mena-drought-risk-mapping")
OUT = "data"
SCALE = 0.5
GRID = {"dimensions": {"width": 720, "height": 330},           # 84N to 81S, Antarctica left out
        "affineTransform": {"scaleX": SCALE, "shearX": 0, "translateX": -180,
                            "shearY": 0, "scaleY": -SCALE, "translateY": 84},
        "crsCode": "EPSG:4326"}


def pixels(img, bands, grid=None):
    for k in range(8):
        try:
            a = ee.data.computePixels({"expression": img.select(bands).unmask(-9999).toFloat(),
                                       "fileFormat": "NUMPY_NDARRAY", "grid": grid or GRID})
            out = np.stack([a[b] for b in bands]).astype("float32")
            out[out == -9999] = np.nan
            return out
        except Exception as e:  # quota and transient errors
            wait = 30 * (k + 1)
            print(f"retry in {wait}s: {str(e)[:120]}", flush=True)
            time.sleep(wait)
    raise RuntimeError("Earth Engine request failed eight times")


def pixels_tiled(img, bands, rows=30, cols=180):
    """Same as pixels(), requested in tiles of rows x cols grid cells (15 x 90 degrees by default), for
    layers whose computation reads fine source data and would exceed per-request memory globally."""
    ny, nx = GRID["dimensions"]["height"], GRID["dimensions"]["width"]
    out = np.full((len(bands), ny, nx), np.nan, "float32")
    for r0 in range(0, ny, rows):
        for c0 in range(0, nx, cols):
            h, w = min(rows, ny - r0), min(cols, nx - c0)
            g = {"dimensions": {"width": w, "height": h},
                 "affineTransform": {**GRID["affineTransform"], "translateX": -180 + c0 * SCALE,
                                     "translateY": 84 - r0 * SCALE},
                 "crsCode": "EPSG:4326"}
            out[:, r0:r0 + h, c0:c0 + w] = pixels(img, bands, grid=g)
    return out


def mean_to_grid(img, fine=False):
    """Area mean of an image on the 0.5 degree grid. Layers mapped at 10-30 m are first read at 0.01 degree
    from Earth Engine's stored overviews (mean for surface-water occurrence, mode for land cover): a global
    reduction from native resolution exceeds what one request may read, and 1 km is far finer than the
    300 km over which GRACE resolves a signal."""
    if fine:
        img = img.reproject(crs="EPSG:4326", crsTransform=[0.01, 0, -180, 0, -0.01, 84])
    return img.reduceResolution(ee.Reducer.mean(), maxPixels=65535).reproject(
        crs="EPSG:4326", crsTransform=[SCALE, 0, -180, 0, -SCALE, 84])


def grace_months():
    col = ee.ImageCollection("NASA/GRACE/MASS_GRIDS_V04/MASCON_CRI").select("lwe_thickness")
    t0 = col.aggregate_array("system:time_start").getInfo()
    t1 = col.aggregate_array("system:time_end").getInfo()
    ids = col.aggregate_array("system:index").getInfo()
    # a solution is labelled by the month that holds the middle of its observation window
    mid = [pd.Timestamp((a + b) / 2, unit="ms").strftime("%Y-%m") for a, b in zip(t0, t1)]
    return col, list(zip(ids, mid))


def static_layers():
    gf = ee.Image("USGS/GFSAD1000_V1")
    irr = mean_to_grid(gf.eq(1).Or(gf.eq(2)).rename("irrigated"))
    crop = mean_to_grid(gf.gte(1).And(gf.lte(5)).rename("cropland"))
    # mean surface-water occurrence 1984-2021 as a fraction: the share of area x time under open water
    water = mean_to_grid(ee.Image("JRC/GSW1_4/GlobalSurfaceWater").select("occurrence").unmask(0)
                         .divide(100).rename("water"), fine=True)
    pop = mean_to_grid(ee.ImageCollection("CIESIN/GPWv411/GPW_Population_Density")
                       .filterDate("2015-01-01", "2016-01-01").first().unmask(0).rename("pop"))
    wc = ee.ImageCollection("ESA/WorldCover/v200").first().unmask(80)
    wc1 = wc.reproject(crs="EPSG:4326", crsTransform=[0.01, 0, -180, 0, -0.01, 84])
    ice = mean_to_grid(wc1.eq(70).rename("ice"))
    land = mean_to_grid(wc1.neq(80).rename("land"))
    names = ["irrigated", "cropland", "water", "pop", "ice", "land"]
    out = {}
    for n, im in zip(names, [irr, crop, water, pop, ice, land]):   # one layer per request keeps each small
        out[n] = pixels_tiled(im, [n])[0]
        print("static", n, flush=True)
    return names, np.stack([out[n] for n in names])


def monthly(col, ids, fn, label, workers=4):
    """Fetch one image per month, several at a time, in order."""
    def get(i):
        return fn(ee.Image(col.filter(ee.Filter.eq("system:index", i)).first()), i)
    res = [None] * len(ids)
    with ThreadPoolExecutor(workers) as ex:
        futs = {ex.submit(get, i): k for k, i in enumerate(ids)}
        for n, f in enumerate(as_completed(futs), 1):
            res[futs[f]] = f.result()
            if n % 12 == 0 or n == len(ids):
                print(label, n, "of", len(ids), flush=True)
    return res


def main():
    import google.auth
    creds, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/earthengine",
                                           "https://www.googleapis.com/auth/cloud-platform"])
    ee.Initialize(creds, project=PROJECT)
    os.makedirs(OUT, exist_ok=True)

    # 1. Static layers first: quick, and a fault here shows before the long downloads
    names, static = static_layers()
    np.savez_compressed(f"{OUT}/static_grid.npz", data=static, names=np.array(names))

    # 2. GRACE, one image per month (two solutions centred in the same month are averaged)
    col, months = grace_months()
    stack = monthly(col, [i for i, _ in months], lambda im, i: pixels(im, ["lwe_thickness"])[0], "GRACE")
    labels = [m for _, m in months]
    uniq = sorted(set(labels))
    tws = np.stack([np.nanmean([stack[k] for k, l in enumerate(labels) if l == m], axis=0) for m in uniq])
    np.savez_compressed(f"{OUT}/grace_grid.npz", tws=tws, months=np.array(uniq, dtype="U7"))

    # 3. Mascons, then ERA5-Land monthly climate from 1981, averaged over each mascon.
    # Twenty years before GRACE let the slowest climate memories (half-lives up to ten years) build up.
    from build_units import Units, CLIM
    u = Units(tws, dict(zip(names, static)))
    print(u.n, "mascons over land", flush=True)
    u.table.to_parquet(f"{OUT}/units.parquet"); np.save(f"{OUT}/unit_grid.npy", u.unit)
    u.series(tws, np.array(uniq), ["tws"]).to_parquet(f"{OUT}/units_tws.parquet")
    era = ee.ImageCollection("ECMWF/ERA5_LAND/MONTHLY_AGGR").filterDate("1981-01-01", "2030-01-01")
    bands = ["total_precipitation_sum", "temperature_2m", "temperature_2m_min", "temperature_2m_max",
             "snow_depth_water_equivalent"]
    ids = era.aggregate_array("system:index").getInfo()
    parts = monthly(era, ids, lambda im, i: u.series(pixels(mean_to_grid(im.select(bands)), bands)[None],
                                                      [f"{i[:4]}-{i[4:6]}"], CLIM), "ERA5-Land")
    pd.concat(parts, ignore_index=True).to_parquet(f"{OUT}/units_climate.parquet")

    # 4. TerraClimate (Abatzoglou et al., 2018): a second, independent forcing. Its monthly anomalies are
    # anchored to station-based climatologies and its potential evaporation is Penman-Monteith, so it
    # tests whether a failure comes from the baseline or from drift in one rainfall product.
    tc = ee.ImageCollection("IDAHO_EPSCOR/TERRACLIMATE").filterDate("1981-01-01", "2030-01-01")
    tb = ["pr", "pet", "swe"]
    ids = tc.aggregate_array("system:index").getInfo()
    parts = monthly(tc, ids, lambda im, i: u.series(pixels(mean_to_grid(im.select(tb).toFloat()), tb)[None],
                                                     [f"{i[:4]}-{i[4:6]}"], ["p_tc", "pet_tc", "swe_tc"]),
                    "TerraClimate")
    pd.concat(parts, ignore_index=True).to_parquet(f"{OUT}/units_climate_tc.parquet")


if __name__ == "__main__":
    main()
