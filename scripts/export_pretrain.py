"""Natural storage from a land model, for pre-training.

ERA5-Land's land model (HTESSEL) carries no irrigation, pumping or reservoirs, so its soil water and snow
respond to climate alone, everywhere. Monthly soil water in the four layers (0-7, 7-28, 28-100 and
100-289 cm) plus snow water equivalent, per GRACE mascon over all land, 1981 onwards, gives a large record
of natural storage dynamics on which a network can learn before it is fine-tuned on GRACE at near-natural
places. Shallow storage only: groundwater below 2.9 m and surface water are not in it, which is why it
is used for pre-training and not as the baseline itself.
"""
import numpy as np, pandas as pd, ee
from export_global import pixels, mean_to_grid, monthly, PROJECT, OUT

LAYERS = [("volumetric_soil_water_layer_1", 0.07), ("volumetric_soil_water_layer_2", 0.21),
          ("volumetric_soil_water_layer_3", 0.72), ("volumetric_soil_water_layer_4", 1.89)]


def main():
    import google.auth
    creds, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/earthengine",
                                           "https://www.googleapis.com/auth/cloud-platform"])
    ee.Initialize(creds, project=PROJECT)
    unit = np.load(f"{OUT}/unit_grid.npy"); sel = unit >= 0; n = unit.max() + 1
    era = ee.ImageCollection("ECMWF/ERA5_LAND/MONTHLY_AGGR").filterDate("1981-01-01", "2030-01-01")
    ids = era.aggregate_array("system:index").getInfo()

    def storage(im, i):
        sw = im.select(LAYERS[0][0]).multiply(1000 * LAYERS[0][1])            # mm of water in 2.89 m
        for b, d in LAYERS[1:]:
            sw = sw.add(im.select(b).multiply(1000 * d))
        img = sw.rename("soil").addBands(im.select("snow_depth_water_equivalent").multiply(1000).rename("snow"))
        a = pixels(mean_to_grid(img), ["soil", "snow"])
        out = {"unit": np.arange(n), "ym": f"{i[:4]}-{i[4:6]}"}
        for k, nm_ in enumerate(["soil_mm", "snow_mm"]):
            v = a[k][sel]; ok = np.isfinite(v)
            out[nm_] = np.bincount(unit[sel][ok], weights=v[ok], minlength=n) / \
                       np.maximum(np.bincount(unit[sel][ok], minlength=n), 1)
        return pd.DataFrame(out)

    parts = monthly(era, ids, storage, "ERA5-Land storage")
    pd.concat(parts, ignore_index=True).to_parquet(f"{OUT}/units_pretrain.parquet")


if __name__ == "__main__":
    main()
