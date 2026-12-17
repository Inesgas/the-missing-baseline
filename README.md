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

## Related work and what this project adds

**Climate-driven reconstructions of GRACE.** These reconstructions learn storage from climate and are
trained on GRACE everywhere, irrigated land included:
- GRACE-REC (Humphrey and Gudmundsson, 2019);
- GTWS-MLrec (Yin et al., 2023);
- GRAiCE, an LSTM (Palazzoli, Ceola and Gentine, 2025);
- DeepRec (Gentner et al., 2026).

Their authors note that they overestimate storage where water is pumped. Part of the human signal is
therefore learned as climate.

**Human signals as the gap between GRACE and a climate reconstruction.** Several regional studies have
done this, mainly for river basins in China. Rodell's group attributes global storage trends to human
and climate drivers (O'Neill, Rodell and Loomis, 2026).

**Human amplification of drought:**
- shown in a global hydrological model for streamflow (Wada et al., 2013);
- across US aquifers (Scanlon et al., 2021);
- for a single event in the Po Plain (preprint egusphere-2026-4113);
- indicated qualitatively for North Africa (Communications Earth & Environment, 2026).

**The baseline problem.** Rateb, Scanlon and Buzzanga (2026) showed that climate-model large ensembles
fail as a natural reference in about four basins of five.

**Methods borrowed and credited:**
- the regional LSTM for places without observations (Kratzert et al., 2019);
- transfer of responses between similar catchments (Oudin et al., 2008);
- pre-training on model output before fitting to observations, here on ERA5-Land soil water and snow;
- calibration tests on properties that matter in a drought, following Rateb et al. (2026).

**What is new here:**
1. **A natural baseline learned only on near-natural land, worldwide.** The human signal at irrigated
   places cannot leak into it.
2. **Uncertainty about how an unseen landscape stores and releases water, built into the ensemble.**
   Members borrow the responses of similar places, together with measured transfer errors, and are
   combined with a pre-trained regional LSTM.
3. **A baseline that must pass calibration tests on regions locked before development.** This happens
   before any attribution, with the test regions committed in advance.
4. **Observation-based, event-by-event attribution of drought depth and recovery across the globe.**
   Drought dates come from the baseline, not from the observations, and a placebo on natural land shows
   that the method finds no effect where there should be none.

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

**The baseline now passes six of seven tests on regions it was never tuned on.** It fails on one: the
share of variance at periods beyond two years. By the rule set in advance, that is not yet a full pass.

### How the baseline reached this point

1. **Climate-only model (version 1).** Gradient-boosted trees from climate memory, with uncertainty from
   out-of-fold error.
   - On a synthetic world with a known water balance, every property was calibrated (0.83–0.92).
   - On observed GRACE at 198 near-natural mascons, the size of droughts passed (0.86–0.89).
   - Slow change did not: persistence 0.70, low-frequency share 0.73, trend 0.56.
   - A second climate record (TerraClimate) and stricter near-natural criteria changed little.
2. **Analogue responses.** Each near-natural place has its own linear response to climate, with memories
   from 1 to 120 months.
   - At an unseen place, each member borrows the response of a similar place.
   - It adds a measured transfer error: how far a training place departs from what a look-alike's
     response predicts there.
   - This captured slow change (trend 0.98, persistence 0.88) but overstated amplitude.
   - Choosing analogues by relief, slope and soil texture did not improve on climate alone.
3. **Regional LSTM.** One network across all near-natural places, after Kratzert et al. (2019).
   - It was pre-trained on natural soil water and snow from the ERA5-Land land model at every land mascon,
     1981–2026: 1.3 million place-months, with no irrigation or pumping in the model.
   - It was then fine-tuned on GRACE at near-natural places.
   - It captured drought depth and recovery (0.95, 0.94) but not slow change.
   - Pre-training alone made little difference.
4. **Hybrid.** Half the ensemble members come from the LSTM, half from the analogue responses. Each
   covers the other's failures.

### Test design

- 30% of 10° regions were fixed by a hash of their names, and committed, before versions 2–4 existed.
- All development used the other 70%, with five-fold cross-validation by region.
- The hybrid was then scored once on the locked regions.

### Results

| Property | Development (145 places) | Locked test (53 places) |
|---|---|---|
| Amplitude | 0.95 | 0.91 |
| Deepest one-year anomaly | 0.97 | 0.94 |
| Highest one-year anomaly | 0.98 | 0.96 |
| Persistence | 0.88 | 0.92 |
| Share regained after two years | 0.88 | 0.94 |
| Trend | 0.94 | 0.94 |
| Low-frequency share | 0.88 | **0.79** |
| All seven at once | 0.76 | 0.70 |

Share of places whose observed record falls inside the baseline's 5–95% range. A calibrated
baseline gives about 0.90 for each property.

### Detection at known depletion hotspots

The same baseline, trained on every development place, was applied to mascons with heavy irrigation in
their footprint.

| Region | Observed trend | Natural range centre | Trend below natural range |
|---|---|---|---|
| Northwest India | −48.7 cm per decade | +2.5 | 3 of 3 mascons |
| North China Plain | −16.6 cm per decade | −0.9 | 4 of 4 |
| High Plains | −5.4 cm per decade | −2.1 | 1 of 4 |
| Nile Delta | −2.1 cm per decade | −1.8 | 0 of 1 |
| Bangladesh | −2.4 cm per decade | −4.5 | 0 of 2 |

These agree with independent studies:
- Northwest India and the North China Plain are among the best-documented cases of groundwater depletion.
- In Bangladesh, monsoon recharge largely replaces what is pumped.

In Northwest India, droughts are also deeper than the natural range allows.

## Attribution: how much deeper droughts went because of water use

**Water use made 11% of droughts in irrigated regions significantly deeper, against 4% in the placebo.
Where it did, it more than doubled the natural fall in storage.** Evidence that water use slowed recovery
is weaker and limited to a few dry regions.

### Method

The hybrid baseline, trained on every near-natural place, was applied to 380 mascons where irrigation,
or cropland in places too dry for rain-fed farming, covers at least 5% of the GRACE footprint.

Droughts were dated from the natural baseline, not from the observations: the driest climate-driven
episodes, up to three per place and at least three years apart. For each one, two quantities were
compared between the observed record and all 200 natural histories:
- the fall in storage from the pre-drought level to the minimum;
- the storage regained in the two years after it.

The human contribution is the difference, with a 90% range from the spread of natural histories.

### Placebo

The same procedure at 167 near-natural places, each scored by a baseline trained without its region,
found no human effect: 263 droughts, median −0.2 cm on the fall and +0.3 cm on recovery. The 90% ranges
contained zero 94% and 92% of the time.

### Results

| | Human-affected (671 droughts, 380 places) | Placebo (263 droughts, 167 places) |
|---|---|---|
| Drought significantly deeper | 11.3% | 3.8% |
| Drought significantly shallower | 1.8% | 2.3% |
| Significantly less regained | 5.1% | 0.8% |
| Significantly more regained | 6.0% | 6.8% |

Deeper droughts occur far more often than chance allows (76 of 671; p < 10⁻¹⁰ against 5%). Where the
effect is significant, water use added a median 7.5 cm to a natural fall of 3.2 cm.

| Region | Places | Droughts | Significantly deeper | Significantly less regained |
|---|---|---|---|---|
| Tigris–Euphrates | 4 | 6 | 50% | 33% |
| Iran | 8 | 10 | 50% | 30% |
| Northwest India | 11 | 20 | 40% | 20% |
| North China Plain | 5 | 9 | 22% | 0% |
| Central Asia (Aral basin) | 8 | 14 | 21% | 0% |
| Arabian Peninsula | 4 | 5 | 20% | 40% |
| High Plains (Ogallala) | 6 | 12 | 8% | 17% |
| Indo-Gangetic plain (east) | 7 | 13 | 8% | 8% |
| Murray–Darling | 8 | 11 | 0% | 0% |
| Mexico | 9 | 15 | 0% | 0% |
| Nile Valley and Delta | 3 | 3 | 0% | 0% |

### Interpretation

Human deepening of drought is concentrated where irrigation draws on groundwater in dry climates:
Iraq, Iran, northwest India, the North China Plain and Central Asia.

It is not explained by the extent of irrigation alone:
- The share of deeper droughts barely rises with irrigated area.
- Surface-water and recharge-dominated systems show no deepening: the Nile, the eastern Indo-Gangetic
  plain, the Murray–Darling.

What matters is how much water is drawn from storage during drought, not how much land is irrigated.

The recovery test is less symmetric in the placebo:
- Natural places regain more than the baseline in 6.8% of droughts.
- They regain less in only 0.8%.

The 5.1% of droughts with less regained is therefore clearly above the placebo, but below a nominal 5%
expectation. It is reported for the dry regions where it concentrates (Arabian Peninsula, Tigris–Euphrates,
Iran), not as a general finding.

### Check on unseen years

The whole procedure was repeated with baselines that learned GRACE only to December 2016. They were then
scored on droughts whose minimum fell after it, years the baseline never saw.

| | Human-affected (226 droughts, 216 places) | Placebo (116 droughts, 109 places) |
|---|---|---|
| Drought significantly deeper | 8.4% | 2.6% |
| 90% range contains zero | 0.90 | 0.95 |

The placebo stays calibrated on unseen years. Human-affected places still show deeper droughts about
three times as often (one-sided Fisher test, p = 0.027). Where the effect is significant, water use added
a median 6.3 cm to a natural fall of 3.3 cm.

By region, on unseen years:
- **Iraq and Iran:** the 2021–2022 drought was made deeper (2 of 4 events in the Tigris–Euphrates, 3 of 8 in Iran).
- **North China Plain:** no deepening after 2016, consistent with the reduction of groundwater pumping
  after the South-to-North Water Diversion began deliveries.

### Limits

- **Slow variability.** The baseline's low-frequency share failed the locked test (0.79). Attribution
  therefore uses within-drought changes over two to four years, not decadal trends.
- **Resolution.** At about 300 km, GRACE cannot separate neighbouring basins.

### First global version: what failed and why

The first global run also showed that land-use maps alone do not identify near-natural land:
- Central Iran and New Mexico passed the original criteria despite documented groundwater depletion.
- Coastal mascons carried ocean signal.
- Mascons within 500 km of glaciers carried ice loss.

Dryland cropland now counts as irrigated, mascons must be at least half land, and glaciers are screened
at 500 km.

## Data

GRACE and GRACE-FO JPL mascons RL06.3Mv04, CRI filtered (Wiese et al., 2023); ERA5-Land monthly means
(Muñoz-Sabater et al., 2021); TerraClimate (Abatzoglou et al., 2018); GFSAD 1 km crop extent and irrigation (Teluguntla et al., 2016); JRC Global
Surface Water (Pekel et al., 2016); GPW v4.11 population density (CIESIN, 2018); ESA WorldCover 2021
(Zanaga et al., 2022); MERIT DEM (Yamazaki et al., 2017); OpenLandMap soil texture (Hengl, 2018). All are read through Google Earth Engine.

GRACE data are provided by NASA JPL through the MEaSUREs program. ERA5-Land contains modified Copernicus
Climate Change Service information.

## References

- Abatzoglou, J. T. et al. (2018). TerraClimate, a high-resolution global dataset of monthly climate and
  climatic water balance from 1958–2015. *Scientific Data* 5, 170191.
- CIESIN (2018). Gridded Population of the World, Version 4.11. NASA SEDAC.
- Gentner, L. et al. (2026). DeepRec: global terrestrial water storage reconstruction since 1941 using a
  spatiotemporal-aware deep learning model. *Journal of Geophysical Research: Machine Learning and
  Computation*.
- Hargreaves, G. H. and Samani, Z. A. (1985). Reference crop evapotranspiration from temperature.
  *Applied Engineering in Agriculture* 1, 96–99.
- Hauswirth, S. M. et al. (2026). *Environmental Research: Water* 2, 045002.
- Hengl, T. (2018). Sand and clay content in % (kg/kg) at 6 standard depths. OpenLandMap, Zenodo.
- Humphrey, V. and Gudmundsson, L. (2019). GRACE-REC: a reconstruction of climate-driven water storage
  changes over the last century. *Earth System Science Data* 11, 1153–1170.
- Kratzert, F. et al. (2019). Toward improved predictions in ungauged basins: exploiting the power of
  machine learning. *Water Resources Research* 55, 11344–11354.
- Muñoz-Sabater, J. et al. (2021). ERA5-Land: a state-of-the-art global reanalysis dataset for land
  applications. *Earth System Science Data* 13, 4349–4383.
- O'Neill, M. M., Rodell, M. and Loomis, B. D. (2026). Spatially refined satellite gravimetry captures
  human signatures in global terrestrial water storage trends. *Proceedings of the National Academy of
  Sciences*.
- Oudin, L. et al. (2008). Spatial proximity, physical similarity, regression and ungaged catchments: a
  comparison of regionalization approaches. *Water Resources Research* 44, W03413.
- Palazzoli, I., Ceola, S. and Gentine, P. (2025). GRAiCE: reconstructing terrestrial water storage
  anomalies with recurrent neural networks. *Scientific Data* 12, 146.
- Pekel, J.-F. et al. (2016). High-resolution mapping of global surface water and its long-term changes.
  *Nature* 540, 418–422.
- Rateb, A., Scanlon, B. R. and Buzzanga, B. (2026). *Communications Earth & Environment*.
- Rodell, M., Velicogna, I. and Famiglietti, J. S. (2009). Satellite-based estimates of groundwater
  depletion in India. *Nature* 460, 999–1002.
- Scanlon, B. R. et al. (2021). Effects of climate and irrigation on GRACE-based estimates of water
  storage changes in major US aquifers. *Environmental Research Letters*, doi:10.1088/1748-9326/ac16ff.
- Schreiber, T. and Schmitz, A. (1996). Improved surrogate data for nonlinearity tests.
  *Physical Review Letters* 77, 635–638.
- Teluguntla, P. et al. (2016). Global Food Security-support Analysis Data at 1 km (GFSAD1KCM). NASA
  LP DAAC.
- Wada, Y. et al. (2013). Human water consumption intensifies hydrological drought worldwide.
  *Environmental Research Letters* 8, 034036.
- Wiese, D. N. et al. (2023). JPL GRACE and GRACE-FO Mascon Ocean, Ice, and Hydrology Equivalent Water
  Height RL06.3Mv04. PO.DAAC.
- Xu et al. (2026). *National Science Review*, nwag624.
- Yamazaki, D. et al. (2017). A high-accuracy map of global terrain elevations. *Geophysical Research
  Letters* 44, 5844–5853.
- Yin, J. et al. (2023). GTWS-MLrec: global terrestrial water storage reconstruction by machine learning.
  *Earth System Science Data*.
- Zanaga, D. et al. (2022). ESA WorldCover 10 m 2021 v200.

## Licence and citation

Text and figures: CC BY 4.0. Code: MIT. Please cite as given in `CITATION.cff`.

Dr. Ines Gasmi works on climate adaptation and resilience, drought management and agricultural science,
and on turning satellite and climate data into evidence for policy.
