# The Missing Baseline

**Attributing drought water losses with satellite gravity**

Dr. Ines Gasmi · د. إيناس القاسمي

When a drought ends, some regions get their water back and others do not. GRACE and GRACE-FO have measured
these losses since 2002, but a measured loss cannot be split between the drought and the pumping that
continued through it without knowing how storage would have behaved in the same weather with no water
taken out. Global model ensembles were recently tested as that reference and failed in about four basins
out of five (Rateb, Scanlon and Buzzanga, 2026). Studies that link drought recovery to irrigation and
groundwater use therefore remain associations (Xu et al., 2026), and the suggestion that pumping lengthens
recovery is still untested (Hauswirth et al., 2026).

This project builds that reference from observation. A single model learns how terrestrial water storage
responds to rainfall, evaporative demand and snow on land where people take very little water, and it is
then tested before any use: on near-natural regions it has never seen, its ensemble must contain the
observed record for each property that matters in a drought, about nine times in ten. Only a baseline that
passes is used to measure how much deeper a drought went, and how much less water came back, where
irrigation and pumping are heavy.

## Design

**Unit of analysis.** JPL RL06.3 mascons (Wiese et al., 2023), the scale GRACE resolves, rather than the
0.5° grid on which they are distributed.

**Near-natural land.** Little irrigated land, cropland, open water, ice or population within 300 km of the
mascon, the distance over which GRACE spreads a local signal. Cropland in places with under 250 mm of rain
a year counts as irrigated, since it cannot be farmed otherwise. Mascons near the 2004 Sumatra, 2010 Maule
and 2011 Tohoku earthquakes and over the main regions of glacial rebound are left out.

**Climate memory.** ERA5-Land precipitation, potential evaporation (Hargreaves) and snow water equivalent
(Muñoz-Sabater et al., 2021), as anomalies accumulated with half-lives from one month to ten years. The
record starts in 1981, so the slowest memories are fully built up by the time GRACE begins. The model is
given no location, land-use or calendar-year input, so it cannot learn a trend except through climate.

**Uncertainty that matches the test.** The baseline is an ensemble with three sources of spread, all taken
from places the model did not train on:
- how strongly a place's storage follows climate (an out-of-fold gain for each training place);
- the size of the remaining error, predicted from climate, with its own uncertainty;
- the shape of that error in time, from iterative amplitude-adjusted Fourier surrogates (Schreiber and
  Schmitz, 1996) of mirrored residual series, which keep its year-to-year memory.

**Test.** Near-natural mascons are held out in whole 10° blocks. Seven properties of each observed record
are compared with the ensemble's 5–95% range: amplitude, deepest and highest one-year anomaly,
year-to-year persistence, share of low-frequency variance, trend, and the share of the deepest deficit
regained two years later. These follow the properties on which Rateb et al. (2026) judged model ensembles,
with recovery added because it is the quantity at issue. The baseline is used for attribution only if
every property is contained at least 85% of the time.

## Where the method stands

**Synthetic check.** The full chain was first run on a synthetic world in which storage follows a known
water balance and pumping in dry years is added in some places. This checks that the test can pass when it
should and fail when it should.

| Property | Natural places held out: inside 5–95% | Pumped places: below the range |
|---|---|---|
| Amplitude | 0.92 | 0.01 (0.85 above) |
| Deepest one-year anomaly | 0.83 | 0.81 |
| Highest one-year anomaly | 0.90 | 0.01 |
| Persistence | 0.86 | 0.06 (0.83 above) |
| Low-frequency share | 0.89 | 0.08 (0.61 above) |
| Trend | 0.92 | 0.92 |
| Share regained after two years | 0.87 | 0.36 |

Three earlier versions failed this check, and each failure pointed to a specific fault:
- Residuals were added back as if independent of the prediction, which understated slow variability.
- The Fourier surrogates lost long-period power at the ends of the record.
- A single error size per place ignored how uncertain that size is.

**Observed GRACE, global.** The baseline was then built from 2,407 land mascons, of which 198 meet the
near-natural criteria and have both climate records. Each was tested from a model that had not seen its
10° block. The ensemble combines two independent climate records: ERA5-Land and TerraClimate (Abatzoglou
et al., 2018).

| Property | Inside 5–95% | Below | Above |
|---|---|---|---|
| Amplitude | 0.86 | 0.06 | 0.07 |
| Deepest one-year anomaly | 0.89 | 0.06 | 0.05 |
| Highest one-year anomaly | 0.88 | 0.03 | 0.08 |
| Share regained after two years | 0.83 | 0.08 | 0.02 |
| Low-frequency share | 0.73 | 0.02 | 0.23 |
| Persistence | 0.70 | 0.01 | 0.28 |
| Trend | 0.56 | 0.20 | 0.23 |

Median correlation with the observed record is 0.67.

The baseline reproduces the size of droughts and wet spells. It does not yet reproduce slow change.
Observed records are more persistent than the baseline allows, and their trends fall outside its range
on both sides. Near-natural storage therefore varies over years and decades in ways that climate alone,
as these records describe it, does not explain at an unseen place. By the decision rule set in advance,
no attribution is made yet.

The first global run also showed that land-use maps alone do not identify near-natural land:
- Central Iran and New Mexico passed the original criteria despite well-documented groundwater depletion.
- Coastal mascons carried ocean signal.
- Mascons within 500 km of glaciers carried ice loss.

The criteria were tightened accordingly: dryland cropland counts as irrigated, mascons must be at least
half land, and glaciers are screened at 500 km.

## Data

GRACE and GRACE-FO JPL mascons RL06.3Mv04, CRI filtered (Wiese et al., 2023); ERA5-Land monthly means
(Muñoz-Sabater et al., 2021); TerraClimate (Abatzoglou et al., 2018); GFSAD 1 km crop extent and irrigation (Teluguntla et al., 2016); JRC Global
Surface Water (Pekel et al., 2016); GPW v4.11 population density (CIESIN, 2018); ESA WorldCover 2021
(Zanaga et al., 2022). All are read through Google Earth Engine.

GRACE data are provided by NASA JPL through the MEaSUREs program. ERA5-Land contains modified Copernicus
Climate Change Service information.

## References

- CIESIN (2018). Gridded Population of the World, Version 4.11. NASA SEDAC.
- Hargreaves, G. H. and Samani, Z. A. (1985). Reference crop evapotranspiration from temperature.
  *Applied Engineering in Agriculture* 1, 96–99.
- Hauswirth, S. M. et al. (2026). *Environmental Research: Water* 2, 045002.
- Abatzoglou, J. T. et al. (2018). TerraClimate, a high-resolution global dataset of monthly climate and
  climatic water balance from 1958–2015. *Scientific Data* 5, 170191.
- Humphrey, V. and Gudmundsson, L. (2019). GRACE-REC: a reconstruction of climate-driven water storage
  changes over the last century. *Earth System Science Data* 11, 1153–1170.
- Muñoz-Sabater, J. et al. (2021). ERA5-Land: a state-of-the-art global reanalysis dataset for land
  applications. *Earth System Science Data* 13, 4349–4383.
- Pekel, J.-F. et al. (2016). High-resolution mapping of global surface water and its long-term changes.
  *Nature* 540, 418–422.
- Rateb, A., Scanlon, B. R. and Buzzanga, B. (2026). *Communications Earth & Environment*.
- Schreiber, T. and Schmitz, A. (1996). Improved surrogate data for nonlinearity tests.
  *Physical Review Letters* 77, 635–638.
- Teluguntla, P. et al. (2016). Global Food Security-support Analysis Data at 1 km (GFSAD1KCM). NASA
  LP DAAC.
- Wiese, D. N. et al. (2023). JPL GRACE and GRACE-FO Mascon Ocean, Ice, and Hydrology Equivalent Water
  Height RL06.3Mv04. PO.DAAC.
- Xu et al. (2026). *National Science Review*, nwag624.
- Zanaga, D. et al. (2022). ESA WorldCover 10 m 2021 v200.

## Licence and citation

Text and figures: CC BY 4.0. Code: MIT. Please cite as given in `CITATION.cff`.

Dr. Ines Gasmi works on climate adaptation and resilience, drought management and agricultural science,
and on turning satellite and climate data into evidence for policy.
