"""Synthetic world with the same file layout as the export, for checking the pipeline end to end.
Storage follows a bucket model driven by rainfall and evaporation. Observation error is spatially
correlated (a 300 km Gaussian kernel, as GRACE spreads signal) and persistent (AR(1), 0.6 per month), and
30% of places lose water to pumping in dry years, which a sound baseline must not absorb. The bucket
storage is also written as a natural land-model record for pre-training."""
import numpy as np, pandas as pd, os, sys
rng = np.random.default_rng(1)
D = sys.argv[1] if len(sys.argv) > 1 else "data"; os.makedirs(D, exist_ok=True)
ny, nx = 330, 720
months = pd.period_range("2002-04", "2024-12", freq="M").astype(str).values
cm = pd.period_range("1981-01", "2024-12", freq="M").astype(str).values
lat = 84 - 0.5 * (np.arange(ny) + .5)
land = np.zeros((ny, nx)); land[40:300:1, ::] = 0
for i0 in range(40, 300, 6):            # 6x6 cell mascons on a coarse sub-sampled set of land boxes
    for j0 in range(0, 720, 6):
        if rng.random() < 0.10: land[i0:i0+6, j0:j0+6] = 1
units = [(i, j) for i in range(40, 300, 6) for j in range(0, 720, 6) if land[i, j] == 1]
T = len(cm); clim = np.full((T, 5, ny, nx), np.nan, "float32"); tws = np.full((len(months), ny, nx), np.nan, "float32")
irr = np.zeros((ny, nx), "float32")
off = len(cm) - len(months)
# spatially correlated, persistent observation error
cent = np.array([(84 - 0.5 * (i + 3), -180 + 0.5 * (j + 3)) for i, j in units])
la, lo = np.radians(cent[:, 0]), np.radians(cent[:, 1])
dist = 6371 * np.arccos(np.clip(np.sin(la)[:, None] * np.sin(la)[None] + np.cos(la)[:, None] * np.cos(la)[None] *
                                np.cos(lo[:, None] - lo[None]), -1, 1))
W = np.exp(-dist ** 2 / (2 * 300.0 ** 2)); W /= np.sqrt((W ** 2).sum(1, keepdims=True))
E = W @ rng.normal(0, 1, (len(units), len(months)))
for t_ in range(1, len(months)): E[:, t_] += 0.6 * E[:, t_ - 1]
E /= E.std(1, keepdims=True)
store = np.full((T, ny, nx), np.nan, "float32")
for b, (i, j) in enumerate(units):
    base = rng.uniform(0.0005, 0.006)
    season = 1 + 0.6 * np.sin(2 * np.pi * (np.arange(T) % 12) / 12 + rng.uniform(0, 6))
    dry = np.repeat(rng.normal(0, 0.25, T // 12 + 1), 12)[:T]
    p = np.clip(base * season * (1 + dry + rng.normal(0, .3, T)), 0, None)
    t = 288 + 10 * np.sin(2 * np.pi * (np.arange(T) % 12) / 12) + rng.normal(0, 1, T)
    days = 30.4
    pm = p * 1000 * days; et = np.clip(60 + (t - 288) * 4, 5, None)
    S = np.zeros(T); s = 0
    for k in range(T):
        s = s + pm[k] - min(et[k], pm[k] + 0.03 * max(s, 0)) - 0.02 * s; S[k] = s
    store[:, i:i+6, j:j+6] = S[:, None, None]                      # natural storage, mm
    pumped = rng.random() < 0.3
    if pumped:
        irr[i:i+6, j:j+6] = 0.3
        S = S - np.cumsum(np.where(dry < 0, 15, 0))
    tws[:, i:i+6, j:j+6] = (S[off:] / 10 + E[b])[:, None, None]
    clim[:, 0, i:i+6, j:j+6] = p[:, None, None]; clim[:, 1, i:i+6, j:j+6] = t[:, None, None]
    clim[:, 2, i:i+6, j:j+6] = (t - 6)[:, None, None]; clim[:, 3, i:i+6, j:j+6] = (t + 6)[:, None, None]
    clim[:, 4, i:i+6, j:j+6] = 0
static = np.stack([irr, irr, np.zeros_like(irr), np.full_like(irr, 5), np.zeros_like(irr), land.astype("float32")])
np.savez_compressed(f"{D}/grace_grid.npz", tws=tws, months=months.astype("U7"))
np.savez_compressed(f"{D}/static_grid.npz", data=static, names=np.array(["irrigated", "cropland", "water", "pop", "ice", "land"]))
np.savez_compressed(f"{D}/era5land_grid.npz", data=clim, months=cm.astype("U7"), bands=np.array(
    ["total_precipitation_sum", "temperature_2m", "temperature_2m_min", "temperature_2m_max", "snow_depth_water_equivalent"]))
np.savez_compressed(f"{D}/pretrain_grid.npz", store=store, months=cm.astype("U7"))
print(len(units), "synthetic mascons")
