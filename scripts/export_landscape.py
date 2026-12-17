"""Landscape descriptors per GRACE mascon: relief and slope (MERIT DEM, Yamazaki et al., 2017) and sand and
clay content at the surface and at 1 m (OpenLandMap, Hengl, 2018). They describe how a landscape stores and
drains water, independent of climate and of human use, and serve to choose analogue places."""
import os
import numpy as np, pandas as pd, ee
from export_global import pixels_tiled, mean_to_grid, PROJECT, OUT

FINE = [0.01, 0, -180, 0, -0.01, 84]


def main():
    import google.auth
    creds, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/earthengine",
                                           "https://www.googleapis.com/auth/cloud-platform"])
    ee.Initialize(creds, project=PROJECT)
    unit = np.load(f"{OUT}/unit_grid.npy")
    dem = ee.Image("MERIT/DEM/v1_0_3").select("dem").reproject(crs="EPSG:4326", crsTransform=FINE)
    layers = {
        "elev": mean_to_grid(dem.rename("elev")),
        "relief": dem.rename("relief").reduceResolution(ee.Reducer.stdDev(), maxPixels=65535)
                     .reproject(crs="EPSG:4326", crsTransform=[0.5, 0, -180, 0, -0.5, 84]),
        "slope": mean_to_grid(ee.Terrain.slope(dem).rename("slope")),
    }
    for name, asset in [("sand", "OpenLandMap/SOL/SOL_SAND-WFRACTION_USDA-3A1A1A_M/v02"),
                        ("clay", "OpenLandMap/SOL/SOL_CLAY-WFRACTION_USDA-3A1A1A_M/v02")]:
        im = ee.Image(asset)
        for band, depth in [("b0", "0"), ("b100", "100")]:
            layers[f"{name}{depth}"] = mean_to_grid(im.select(band).toFloat().rename(f"{name}{depth}"), fine=True)
    out = {}
    sel = unit >= 0
    for n, im in layers.items():
        a = pixels_tiled(im, [n])[0]
        df = pd.DataFrame({"unit": unit[sel], "v": a[sel]}).groupby("unit").v.mean()
        out[n] = df
        print("landscape", n, flush=True)
    pd.DataFrame(out).rename_axis("unit").to_parquet(f"{OUT}/units_landscape.parquet")


if __name__ == "__main__":
    main()
