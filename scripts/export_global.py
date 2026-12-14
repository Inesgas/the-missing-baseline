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
import numpy as np, pandas as pd
import ee

PROJECT = os.environ.get("EE_PROJECT", "mena-drought-risk-mapping")
OUT = "data"
SCALE = 0.5
GRID = {"dimensions": {"width": 720, "height": 330},           # 84N to 81S, Antarctica left out
        "affineTransform": {"scaleX": SCALE, "shearX": 0, "translateX": -180,
                            "shearY": 0, "scaleY": -SCALE, "translateY": 84},
        "crsCode": "EPSG:4326"}


def pixels(img, bands):
    for k in range(8):
        try:
            a = ee.data.computePixels({"expression": img.select(bands).unmask(-9999).toFloat(),
                                       "fileFormat": "NUMPY_NDARRAY", "grid": GRID})
            out = np.stack([a[b] for b in bands]).astype("float32")
            out[out == -9999] = np.nan
            return out
        except Exception as e:  # quota and transient errors
            wait = 30 * (k + 1)
            print(f"retry in {wait}s: {str(e)[:120]}", flush=True)
            time.sleep(wait)
    raise RuntimeError("Earth Engine request failed eight times")


def mean_to_grid(img, fine=False):
    """Area mean of an image on the 0.5 degree grid. Very fine layers (10-30 m) go through a 0.01 degree
    step first, because one reduction step can average at most 65,535 pixels."""
    if fine:
        img = img.reduceResolution(ee.Reducer.mean(), maxPixels=65535).reproject(
            crs="EPSG:4326", crsTransform=[0.01, 0, -180, 0, -0.01, 84])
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


def main():
    import google.auth
    creds, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/earthengine",
                                           "https://www.googleapis.com/auth/cloud-platform"])
    ee.Initialize(creds, project=PROJECT)
    os.makedirs(OUT, exist_ok=True)

    # 1. GRACE, one image per month (duplicate months averaged)
    col, months = grace_months()
    stack, labels = [], []
    for idx, ym in months:
        img = ee.Image(col.filter(ee.Filter.eq("system:index", idx)).first())
        stack.append(pixels(img, ["lwe_thickness"])[0]); labels.append(ym)
        print("GRACE", ym, flush=True)
    g = pd.Series(range(len(labels)), index=labels)
    uniq = sorted(set(labels))
    tws = np.stack([np.nanmean([stack[i] for i in np.atleast_1d(g[m])], axis=0) for m in uniq])
    np.savez_compressed(f"{OUT}/grace_grid.npz", tws=tws, months=np.array(uniq, dtype="U7"))

    # 2. Static layers
    gf = ee.Image("USGS/GFSAD1000_V1")
    irr = mean_to_grid(gf.eq(1).Or(gf.eq(2)).rename("irrigated"))
    crop = mean_to_grid(gf.gte(1).And(gf.lte(5)).rename("cropland"))
    jrc = ee.Image("JRC/GSW1_4/GlobalSurfaceWater").select("occurrence").unmask(0)
    water = mean_to_grid(jrc.gt(50).rename("water"), fine=True)
    pop = mean_to_grid(ee.ImageCollection("CIESIN/GPWv411/GPW_Population_Density")
                       .filterDate("2015-01-01", "2016-01-01").first().unmask(0).rename("pop"))
    wc = ee.ImageCollection("ESA/WorldCover/v200").first()
    ice = mean_to_grid(wc.eq(70).rename("ice"), fine=True)
    land = mean_to_grid(wc.neq(80).rename("land"), fine=True)
    static = pixels(irr.addBands([crop, water, pop, ice, land]),
                    ["irrigated", "cropland", "water", "pop", "ice", "land"])
    np.savez_compressed(f"{OUT}/static_grid.npz", data=static,
                        names=np.array(["irrigated", "cropland", "water", "pop", "ice", "land"]))
    print("static layers done", flush=True)

    # 3. Mascons, then ERA5-Land monthly climate from 1981, averaged over each mascon as it arrives.
    # Twenty years before GRACE let the slowest climate memories (half-lives up to ten years) build up.
    from build_units import Units, CLIM
    u = Units(tws, dict(zip(["irrigated", "cropland", "water", "pop", "ice", "land"], static)))
    print(u.n, "mascons over land", flush=True)
    u.table.to_parquet(f"{OUT}/units.parquet"); np.save(f"{OUT}/unit_grid.npy", u.unit)
    u.series(tws, np.array(uniq), ["tws"]).to_parquet(f"{OUT}/units_tws.parquet")
    era = ee.ImageCollection("ECMWF/ERA5_LAND/MONTHLY_AGGR").filterDate("1981-01-01", "2030-01-01")
    bands = ["total_precipitation_sum", "temperature_2m", "temperature_2m_min", "temperature_2m_max",
             "snow_depth_water_equivalent"]
    ids = era.aggregate_array("system:index").getInfo()
    parts = []
    for i in ids:
        img = ee.Image(era.filter(ee.Filter.eq("system:index", i)).first())
        arr = pixels(mean_to_grid(img.select(bands)), bands)
        parts.append(u.series(arr[None], [f"{i[:4]}-{i[4:6]}"], CLIM))
        print("ERA5-Land", i, flush=True)
    pd.concat(parts, ignore_index=True).to_parquet(f"{OUT}/units_climate.parquet")


if __name__ == "__main__":
    main()
