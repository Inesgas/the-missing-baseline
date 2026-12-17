# The Missing Baseline

**A tested natural reference for attributing drought water losses with satellite gravity**

Dr. Ines Gasmi · د. إيناس القاسمي

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25345027.svg)](https://doi.org/10.5281/zenodo.25345027)

When a drought ends, some regions get their water back and others do not. GRACE and GRACE-FO have measured
these losses since 2002, but a measured loss cannot be split between the drought and the pumping that
continued through it without knowing how storage would have behaved in the same weather with no water
taken out. Global model ensembles were recently tested as that reference and failed in about four basins
out of five (Rateb, Scanlon and Buzzanga, 2026). Studies that link drought recovery to irrigation and
groundwater use therefore remain associations (Xu et al., 2026), and the suggestion that pumping lengthens
recovery is still untested (Hauswirth et al., 2026).

This project builds that reference from observation. A baseline learned on land where people take very
little water gives, for any place and month, the range storage would have followed in the same weather.
The baseline is tested on regions locked before development, and its attribution on near-natural land,
where it should find nothing. It then measures how much deeper each drought went where water is used.

**Findings, 2002–2024.**
- Water use made 9.8% of droughts at human-affected places significantly deeper, against 3.1% on
  near-natural land. Where it did, it added a median 7.0 cm of water to the fall.
- The effect concentrates where dry-climate irrigation draws on groundwater: Iraq, Iran, northwest India.
  It is absent where recharge replaces what is pumped.
- In unseen years (after 2016), the result holds: 10.8% against 2.6%.

**The catalogue.** Every drought at 277 human-affected places, with the water removed by people in cm
and km³ and its uncertainty, is published here as an open record and updated monthly.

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

**A natural reference for drought.** Using a near-natural reference to measure human influence on
drought is established at catchment scale for river flow:
- an observation and modelling framework that separates drought from human water scarcity (Van Loon
  and Van Lanen, 2013);
- paired near-natural and human-influenced catchments (Van Loon et al., 2019);
- upstream–downstream comparison (Rangecroft et al., 2019);
- streamflow droughts aggravated by human activities despite management (Van Loon et al., 2022).

For stored water, a model trained on a basin with minimal human intervention has been used to separate
human and climate-driven decline across the Indus (Arshad et al., 2024).

**Human amplification of drought:**
- shown in a global hydrological model for streamflow (Wada et al., 2013);
- across US aquifers (Scanlon et al., 2021);
- for a single event in the Po Plain (preprint egusphere-2026-4113);
- with GRACE and a land-cover counterfactual for 12 Middle Eastern basins (Alruzuq, preprint, SSRN
  6675824);
- as a trend in Asian closed basins (Li et al., 2026);
- indicated qualitatively for North Africa (Communications Earth & Environment, 2026).

Learning the mismatch between GRACE and a process model is explored by Sun et al. (2019). Herbert and
Döll (2025) set out how groundwater drought should be assessed where aquifers are being depleted.

**The baseline problem.** Rateb, Scanlon and Buzzanga (2026) showed that climate-model large ensembles
fail as a natural reference in about four basins of five.

**Methods borrowed and credited:**
- the regional LSTM for places without observations (Kratzert et al., 2019);
- transfer of responses between similar catchments (Oudin et al., 2008);
- pre-training on model output before fitting to observations, here on ERA5-Land soil water and snow;
- calibration tests on properties that matter in a drought, following Rateb et al. (2026).

**What is new here.** The project takes the near-natural reference established for river flow at
catchment scale and builds it for stored water, worldwide:
1. **A natural baseline learned from near-natural land across the globe, not from one basin.** It is
   transferred to places it has never seen, with the uncertainty of that transfer measured.
2. **Uncertainty about how an unseen landscape stores and releases water, built into the ensemble.**
   Members borrow the responses of similar places, together with measured transfer errors, and are
   combined with a pre-trained regional LSTM.
3. **A baseline that must pass calibration tests on regions locked before development.** This happens
   before any attribution, with a buffer of 500 km around every tested place.
4. **Attribution drought by drought, across the globe, from observations.** Drought dates come from the
   baseline, not from the observations, and a placebo on natural land shows that the method finds no
   effect where there should be none.

The literature search covered Google Scholar, publisher sites and preprint servers (December 2026).
Scopus and Web of Science were not accessible.

## Design

**Unit of analysis.** JPL RL06.3 mascons (Wiese et al., 2023), the scale GRACE resolves, rather than the
0.5° grid on which they are distributed.

**Near-natural land.** A mascon counts as near-natural when, within 300 km (the distance over which GRACE
spreads a local signal), there is little:
- irrigation, cropland or open water;
- permanent ice (screened at 500 km, since glaciers lose mass fast);
- population.

The mascon must also be at least half land. Cropland where rain cannot sustain a crop counts as
irrigated: under 300 mm a year, or an aridity index under 0.2 (rainfall over Penman–Monteith
evaporation, TerraClimate). Mascons near the 2004 Sumatra, 2010 Maule and 2011 Tōhoku earthquakes, and
over the main regions of glacial rebound, are left out.

**Baseline.** An ensemble of 200 possible natural histories for each place, half from each of two
methods:
- **Analogue responses.**
  - Each near-natural place has its own linear response to climate: rainfall, evaporation and snow
    anomalies accumulated with half-lives of 1 to 120 months.
  - At an unseen place, a member borrows the response of one of its 30 closest climate analogues and
    applies it to that place's own climate.
  - The member adds a transfer error measured at training places: how far one place's record departs
    from what an analogue's response predicts there.
- **Regional LSTM** (after Kratzert et al., 2019).
  - One network for all near-natural places reads monthly climate from 1981, together with a
    description of each place's climate.
  - It is pre-trained on natural soil water and snow from the ERA5-Land land model at every land mascon,
    then fine-tuned on GRACE.
  - Its spread comes from several independently trained networks, plus out-of-sample errors from
    climate analogues.

Both methods run on two independent climate records, ERA5-Land and TerraClimate. No method is given
location, land use or calendar year, so neither can learn a trend except through climate.

**Test.** Seven properties of each observed record are compared with the ensemble's 5–95% range:
- amplitude;
- the deepest and the highest one-year anomaly;
- year-to-year persistence;
- the share of variance at periods beyond two years;
- trend;
- the share of the deepest deficit regained two years later.

These follow the properties on which Rateb et al. (2026) judged model ensembles, with recovery added.
Places are held out in whole 10° regions, and no training place lies within 500 km of a tested place.
The baseline is used for attribution only if each property is contained at least 85% of the time.

## Where the method stands

**The baseline passes five of the seven tests on regions it was never tuned on. It fails two, both in the
direction that makes detecting human effects harder.**

### How the baseline was developed

1. **Climate-only model.**
   - Gradient-boosted trees on climate memory, with uncertainty from out-of-fold error and Fourier
     surrogates (Schreiber and Schmitz, 1996).
   - It was calibrated on a synthetic world but failed on slow change in observations.
2. **Analogue responses.** Each near-natural place has its own response to climate. At an unseen place,
   members borrow the responses of similar places, together with measured transfer errors. This captured
   slow change but overstated amplitude.
3. **Regional LSTM, pre-trained on land-model storage.** It captured drought depth and recovery but not
   slow change.
4. **Hybrid of 2 and 3.** This is the baseline used here.

Two errors found in review were corrected before the final tests:
- ERA5-Land rainfall had been read as daily rather than monthly totals, which disabled the rule that
  removes dry cropland from the near-natural set.
- The aridity index had used Hargreaves evaporation from monthly temperature extremes, about 30% too
  high.

The near-natural set fell from 227 to 198 places. The locked regions were scored a second time after
these corrections; no setting was tuned in between.

### Test design

- 30% of 10° regions were fixed by a hash of their names and committed before methods 2–4 existed.
- Development used the other 70%, with five-fold cross-validation by region.
- No training place lies within 500 km of a tested place.
- The hybrid was also tested on a synthetic world with spatially correlated, persistent errors, where
  30% of places are pumped in dry years.

### Results

![Share of places inside the natural range, by property](outputs/results/figures/calibration.png)

| Property | Synthetic world (334 places) | Development (145) | Locked regions (53) |
|---|---|---|---|
| Amplitude | 0.90 | 0.82 | **0.77** |
| Deepest one-year anomaly | 0.85 | 0.86 | **0.81** |
| Highest one-year anomaly | 0.86 | 0.86 | 0.89 |
| Persistence | 0.96 | 0.86 | 0.89 |
| Low-frequency share | 0.95 | 0.83 | 0.89 |
| Share regained after two years | 0.89 | 0.81 | 1.00 |
| Trend | 0.99 | 0.97 | 0.89 |

Share of places whose observed record lies inside the baseline's 5–95% range; about 0.90 is expected.
With 53 places, each locked figure carries a standard error of about 0.04.

On the synthetic world, pumped places fall below the natural trend range in every case and below the
natural drought depth in 79%.

On the locked regions, amplitude and drought depth miss the 0.85 rule:
- Observed amplitude falls below the natural range in 21% of places.
- Observed droughts are shallower than the natural range in 19%.

The natural range is therefore slightly too wide and too deep. This makes a drought harder to flag as
deepened by water use, not easier, and the placebo below confirms that false flags stay rare. The rule
set in advance is not met in full, and the attribution that follows is presented with that limitation.

Of the two halves, the LSTM alone is poorly calibrated on the synthetic world (drought depth 0.56). The
analogue half carries the calibration; the LSTM improves drought depth and recovery on observed data.

### Detection at known depletion hotspots

| Region | Mascons | Observed trend, cm per decade | Natural range centre | Trend below natural range |
|---|---|---|---|---|
| Northwest India and Pakistan | 6 | −13.3 | +2.3 | 4 of 6 |
| North China Plain | 4 | −14.5 | −3.0 | 2 of 4 |
| Iran | 1 | −43.6 | −3.3 | 1 of 1 |
| High Plains (Ogallala) | 4 | −5.4 | −0.6 | 1 of 4 |
| Indo-Gangetic plain (east) | 5 | −2.5 | +2.5 | 1 of 5 |
| Murray–Darling | 6 | +4.9 | +0.4 | 0 of 6 |

Medians across mascons with heavy irrigation in their footprint. The pattern agrees with independent
studies:
- northwest India (Rodell et al., 2009) and the North China Plain are among the best-documented cases of
  depletion;
- in Bangladesh and the eastern Indo-Gangetic plain, monsoon recharge largely replaces what is pumped
  (Shamsudduha et al., 2022).

## Attribution: how much deeper droughts went because of water use

**Water use made 9.8% of droughts at human-affected places significantly deeper, against 3.1% on
near-natural land. Where it did, it added a median 7.0 cm of water to the fall.** Evidence that water
use slowed recovery is not significant.

![Where: near-natural places and the share of droughts deepened by water use](outputs/results/figures/map.png)

### Method

**Places.** The hybrid baseline, trained on every near-natural place, was applied to the human-affected
places: mascons where irrigation, or cropland too dry for rain-fed farming, covers at least 5% of the
GRACE footprint. Places whose record water use could not explain are left out:
- open water over more than 10% of the mascon or its footprint (inland seas, large lakes, coasts,
  wetland deltas);
- glacier ice over more than 0.5% of the footprint.

**Droughts.** Droughts were dated from the natural baseline, not from the observations: the driest
climate-driven episodes, up to three per place and at least three years apart. For each drought, two
quantities were compared between the observed record and all 200 natural histories:
- the fall from the level two years before the minimum;
- the storage regained two years after it.

The human contribution is the difference, with a 90% range from the spread of natural histories.

### Placebo

The same procedure was run at 169 near-natural places (258 droughts), each scored by a baseline trained
without its region and without places within 500 km. It found no effect: a median of −0.07 cm, with the
90% range containing zero in 96% of droughts.

### Results

| | Human-affected (492 droughts, 277 places) | Placebo (258 droughts, 169 places) |
|---|---|---|
| Drought significantly deeper | 9.8% | 3.1% |
| Significantly less regained | 2.6% | 1.2% |
| Median human contribution to the fall, all droughts | −1.47 cm | −0.07 cm |

**Statistical robustness:**
- **Spatial dependence.** Resampling whole 10° regions, the difference in deeper droughts is +6.7
  points (90% range +2.9 to +10.5). For recovery it is +1.5 points (−0.3 to +3.1), not significant.
- **Climate.** The difference holds within aridity classes:

| Aridity class (UNEP) | Human-affected | Placebo |
|---|---|---|
| Hyper-arid and arid | 10.5% (95 droughts) | 0.8% (118) |
| Semi-arid and dry sub-humid | 10.5% (191) | 0.0% (9) |
| Humid | 8.7% (206) | 5.3% (131) |

Re-weighted to the placebo's climate mix, the human-affected rate is 9.6%.

**Sensitivity:**
- **Irrigation threshold.** At thresholds of 5%, 10% and 20% irrigation or dry cropland, the share of
  deeper droughts is 9.8%, 8.9% and 11.6%. It does not rise steadily with irrigated area.
- **Three-year windows.** Measured from three years before the minimum, the difference almost vanishes
  (5.4% against 4.6%). The human effect is clear within about two years of a drought's minimum. Over
  longer windows, the baseline's weaker slow variability widens the natural range.
- **Recovery.** The placebo shows that the analogue half of the ensemble under-predicts natural recovery
  (median +0.9 cm; +2.1 cm in humid and +3.6 cm in semi-arid places). This is why no recovery claim is
  made.

![Human-affected against placebo, by aridity class](outputs/results/figures/by_climate.png)

| Region | Places | Droughts | Significantly deeper | 90% range |
|---|---|---|---|---|
| Tigris–Euphrates (Iraq, Syria) | 2 | 4 | 3 | 36–94% |
| Iran | 8 | 9 | 4 | 22–70% |
| Northwest India and Pakistan | 10 | 18 | 5 | 14–47% |
| California Central Valley | 1 | 2 | 1 | 12–88% |
| North China Plain | 2 | 5 | 1 | 5–56% |
| High Plains (Ogallala) | 5 | 10 | 2 | 7–46% |
| Central Asia (Aral basin) | 7 | 13 | 2 | 5–37% |
| Arabian Peninsula | 4 | 7 | 1 | 3–45% |
| Murray–Darling | 10 | 18 | 1 | 1–21% |
| Indo-Gangetic plain (east) | 5 | 10 | 0 | 0–21% |
| Mexico | 7 | 11 | 0 | 0–20% |
| Nile Valley and Delta | 3 | 3 | 0 | 0–47% |

![Droughts against the natural range](outputs/results/figures/droughts.png)

### Check on unseen years

The procedure was repeated with baselines that learned GRACE only to December 2016, and scored on
droughts whose minimum fell after it.

| | Human-affected (157 droughts) | Placebo (114 droughts) |
|---|---|---|
| Drought significantly deeper | 10.8% | 2.6% |

The difference is +8.1 points (90% range +3.5 to +13.0, resampling regions). In those years, the
2021–2022 drought was made deeper at:
- 3 of 7 places in Iran;
- 1 of 2 in the Tigris–Euphrates;
- 1 of 2 in the North China Plain.

### Interpretation

Deepening concentrates where dry-climate irrigation draws on groundwater: Iraq, Iran, northwest India
and the High Plains. Surface-water and recharge-dominated systems show little or none: the Nile, the
eastern Indo-Gangetic plain, Mexico, the Murray–Darling. The share of deeper droughts barely changes
with irrigated area. What matters is how much water is drawn from storage during drought.

### Limits

- **The decision rule is not fully met.** On the locked regions, amplitude (0.77) and drought depth (0.81)
  fall short of 0.85. Both errors are in the conservative direction.
- **Decadal trends are not attributed.** The analysis uses changes within droughts, over two years.
- **The effect weakens over three-year windows.**
- **"Water use" includes all water management:** pumping, diversions and reservoir operation.
- **The irrigation map is static,** around 2010.
- **Resolution is coarse.** GRACE resolves about 300 km, so results describe regions, and adding volumes
  over neighbouring mascons can count part of a signal twice.

## A catalogue of droughts deepened by water use

**Every drought at every human-affected place, 2002 to the latest GRACE month, with the human
contribution and its uncertainty, updated monthly.** As far as could be found, no other open record
does this. The operational groundwater drought monitor in use today (University of Nebraska) represents
neither surface water nor human water use (Herbert and Döll, 2025).

- [`human_deepened_droughts.csv`](outputs/results/catalogue/human_deepened_droughts.csv) lists, for each
  drought:
  - the observed and natural fall;
  - the human contribution in cm and km³, with its 90% range;
  - whether the drought is significantly deeper;
  - the region, aridity class and irrigated share.
- [`current_state.csv`](outputs/results/catalogue/current_state.csv) gives, for each place, the latest
  12-month storage against the natural range for the same weather.
- The dashboard (`docs/index.html`) maps the current state and shows each place's record against its
  natural range.

| Catalogue, 2002–2024 | |
|---|---|
| Human-affected places | 277 |
| Droughts | 492 |
| Significantly deeper | 48 |
| Water removed in those 48 droughts, beyond the natural fall | about 370 km³ (90% range 100–650) |
| Places below their natural range, August 2024 | 21 |
| Largest gaps below the natural range, August 2024 | Iran, about 72 km³; northwest India and Pakistan, about 65 km³ |

Volumes are the human contribution in cm multiplied by each mascon's land area. Because GRACE spreads
signal between neighbouring mascons, regional sums are indications, not exact budgets. The catalogue is
rebuilt each month from the latest GRACE-FO, ERA5-Land and TerraClimate data.

## Drought, groundwater and adaptation governance

**Drought plans should treat groundwater drawn during drought as a managed quantity, not as a reserve
used without limit.** The deepening found here is storage taken out while a drought is under way. It is
largest where dry-climate irrigation turns to aquifers once surface water fails.

**Drought management.** The Integrated Drought Management Programme (WMO and GWP) rests on three pillars:
monitoring and early warning, vulnerability and impact assessment, and mitigation and response. The
baseline adds a groundwater measure to each:
- **Monitoring and early warning:** observed storage against the natural range for the same climate,
  updated as GRACE-FO data arrive.
- **Vulnerability and impact assessment:** the share of each drought's storage loss that climate does
  not explain.
- **Mitigation and response:** drought stages that trigger limits on pumping when that share grows,
  rather than when rainfall alone is low.

**Aquifer type, more than irrigated area, shapes the response.** Where pumping is offset by recharge,
drought deepening does not appear. In Bangladesh, dry-season pumping draws in monsoon recharge (the
"Bengal Water Machine"; Shamsudduha et al., 2022). Irrigation in a dry climate over a slowly recharging
aquifer deepens drought. The results indicate, though from few events per class, that policies targeting
irrigated hectares alone would miss this distinction.

**Climate attribution and water-use attribution belong together.** World Weather Attribution (2023) found
that climate change made the 2020–2023 drought in Iraq, Syria and Iran more intense, mainly through heat.
The analysis here finds that water use deepened the storage loss in parts of the same region. Adaptation
plans that treat the drought as purely climatic, or purely managerial, address only half of it.

**Reporting under the Paris Agreement.** The UAE Framework for Global Climate Resilience (decision
2/CMA.5) sets a target of significantly reducing climate-induced water scarcity. Among the Belém
Adaptation Indicators adopted at CMA 7 (2025), indicator 9a(a) measures water stress "accounting for
relevant climate hazard intensity and/or frequency", and 9a(d) the share of basins under adaptation plans.
A baseline that separates the climate hazard from water use is a direct, observation-based input to 9a(a),
in national adaptation plans and transparency reports alike.

**Shared basins.** The Tigris–Euphrates is shared by several countries. Evidence that water use deepens
storage loss in drought, measured the same way on every side of a border, can support the basin plans
counted under indicator 9a(d) without depending on any one country's data.

**Programmes already under way.** India's Atal Bhujal Yojana (since 2020, with World Bank support)
manages groundwater with communities in seven states, including Haryana and Rajasthan. The programme
works village by village, and GRACE resolves about 300 km. The baseline can follow drought-time drawdown
across the states where it operates, not in the villages themselves.

**Global processes.** The parties to the UNCCD did not agree a global drought framework at COP17 in
Ulaanbaatar (2026). Observation-based evidence on how much of a drought's water loss is human may help
that discussion move from hazard to management.

**Pumping in drought is also how farmers cope.** In a drought, groundwater often keeps crops and
livestock alive. Limits on drought-time pumping without alternatives move the harm from aquifers to
livelihoods and food security. Drought-stage limits need to come with:
- drought reserves set aside in wet years;
- managed aquifer recharge;
- conjunctive use of surface water and groundwater;
- support for the farmers affected.

This is where the evidence meets adaptation finance and the UAE Framework targets on water (9a) and
food (9b).

**"Water use" is broader than pumping.** At human-affected places, the attribution includes reservoir
operation and transfers between basins as well as abstraction. The results describe water management
as a whole, not the conduct of any one group of users.

**Limits for policy use.** GRACE resolves about 300 km. The results describe regions, not wells or
districts, and are not a basis for licensing individual abstractions. Regional shares rest on few events
and carry wide ranges.

## Data

All inputs were read through Google Earth Engine in December 2026.

| Dataset | Earth Engine collection | Use |
|---|---|---|
| GRACE/GRACE-FO JPL mascons RL06.3Mv04, CRI filtered (Wiese et al., 2023) | `NASA/GRACE/MASS_GRIDS_V04/MASCON_CRI` | Storage anomalies, April 2002 to the latest month |
| ERA5-Land monthly aggregates (Muñoz-Sabater et al., 2021) | `ECMWF/ERA5_LAND/MONTHLY_AGGR` | Rainfall, temperature, snow, soil water (pre-training), from 1981 |
| TerraClimate (Abatzoglou et al., 2018) | `IDAHO_EPSCOR/TERRACLIMATE` | Second climate record; aridity index |
| GFSAD 1 km crop extent and irrigation (Teluguntla et al., 2016) | `USGS/GFSAD1000_V1` | Near-natural criteria, human-affected places |
| JRC Global Surface Water v1.4 (Pekel et al., 2016) | `JRC/GSW1_4/GlobalSurfaceWater` | Lakes, wetlands and reservoirs |
| GPW v4.11 population density (CIESIN, 2018) | `CIESIN/GPWv411/GPW_Population_Density` | Near-natural criteria |
| ESA WorldCover 2021 (Zanaga et al., 2022) | `ESA/WorldCover/v200` | Land fraction, permanent ice |
| MERIT DEM (Yamazaki et al., 2017) | `MERIT/DEM/v1_0_3` | Relief and slope, tested as analogue descriptors |
| OpenLandMap sand and clay (Hengl, 2018) | `OpenLandMap/SOL/...v02` | Soil texture, tested as analogue descriptors |

Mascon-level inputs derived from these are kept with the project, so every result can be recomputed
without Earth Engine.

GRACE data are provided by NASA JPL through the MEaSUREs program. ERA5-Land contains modified Copernicus
Climate Change Service information.

## References

- Abatzoglou, J. T. et al. (2018). TerraClimate, a high-resolution global dataset of monthly climate and
  climatic water balance from 1958–2015. *Scientific Data* 5, 170191.
- CIESIN (2018). Gridded Population of the World, Version 4.11. NASA SEDAC.
- Alruzuq, A. Quantifying land-use amplification of hydrological drought using GRACE and explainable
  machine learning across Middle Eastern basins. Preprint, SSRN 6675824.
- Arshad, A. et al. (2024). Downscaled-GRACE data reveal anthropogenic and climate-induced water storage
  decline across the Indus Basin. *Water Resources Research*.
- Gentner, L. et al. (2026). DeepRec: global terrestrial water storage reconstruction since 1941 using a
  spatiotemporal-aware deep learning model. *Journal of Geophysical Research: Machine Learning and
  Computation*.
- Hargreaves, G. H. and Samani, Z. A. (1985). Reference crop evapotranspiration from temperature.
  *Applied Engineering in Agriculture* 1, 96–99.
- Hauswirth, S. M. et al. (2026). *Environmental Research: Water* 2, 045002.
- Herbert, C. and Döll, P. (2025). Assessing groundwater drought hazard in groundwater depletion regions:
  recommendations for large-scale drought early warning systems. *Water Resources Research*.
- Hengl, T. (2018). Sand and clay content in % (kg/kg) at 6 standard depths. OpenLandMap, Zenodo.
- Humphrey, V. and Gudmundsson, L. (2019). GRACE-REC: a reconstruction of climate-driven water storage
  changes over the last century. *Earth System Science Data* 11, 1153–1170.
- IISD (2026). Earth Negotiations Bulletin: summary of the seventeenth session of the UNCCD Conference of
  the Parties (COP17), Ulaanbaatar.
- Kratzert, F. et al. (2019). Toward improved predictions in ungauged basins: exploiting the power of
  machine learning. *Water Resources Research* 55, 11344–11354.
- Li, Y. et al. (2026). Human water demand exacerbates climate-driven terrestrial water storage loss in
  Asian endorheic basins. *The Innovation*.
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
- Rangecroft, S. et al. (2019). An observation-based method to quantify the human influence on
  hydrological drought: upstream–downstream comparison. *Hydrological Sciences Journal*.
- Rateb, A., Scanlon, B. R. and Buzzanga, B. (2026). *Communications Earth & Environment*.
- Rodell, M., Velicogna, I. and Famiglietti, J. S. (2009). Satellite-based estimates of groundwater
  depletion in India. *Nature* 460, 999–1002.
- Scanlon, B. R. et al. (2021). Effects of climate and irrigation on GRACE-based estimates of water
  storage changes in major US aquifers. *Environmental Research Letters*, doi:10.1088/1748-9326/ac16ff.
- Shamsudduha, M. et al. (2022). The Bengal Water Machine: quantified freshwater capture in Bangladesh.
  *Science* 377, 1315–1319.
- Schreiber, T. and Schmitz, A. (1996). Improved surrogate data for nonlinearity tests.
  *Physical Review Letters* 77, 635–638.
- Sun, A. Y. et al. (2019). Combining physically based modeling and deep learning for fusing GRACE
  satellite data: can we learn from mismatch? *Water Resources Research*.
- Teluguntla, P. et al. (2016). Global Food Security-support Analysis Data at 1 km (GFSAD1KCM). NASA
  LP DAAC.
- Van Loon, A. F. and Van Lanen, H. A. J. (2013). Making the distinction between water scarcity and
  drought using an observation-modeling framework. *Water Resources Research*.
- Van Loon, A. F. et al. (2019). Using paired catchments to quantify the human influence on hydrological
  droughts. *Hydrology and Earth System Sciences*.
- Van Loon, A. F. et al. (2022). Streamflow droughts aggravated by human activities despite management.
  *Environmental Research Letters*.
- Wada, Y. et al. (2013). Human water consumption intensifies hydrological drought worldwide.
  *Environmental Research Letters* 8, 034036.
- Wiese, D. N. et al. (2023). JPL GRACE and GRACE-FO Mascon Ocean, Ice, and Hydrology Equivalent Water
  Height RL06.3Mv04. PO.DAAC.
- Xu et al. (2026). *National Science Review*, nwag624.
- WMO and GWP. Integrated Drought Management Programme (IDMP): the three pillars of integrated drought
  management.
- World Weather Attribution (2023). Human-induced climate change compounded by socio-economic water
  stressors increased severity of drought in Syria, Iraq and Iran.
- Yamazaki, D. et al. (2017). A high-accuracy map of global terrain elevations. *Geophysical Research
  Letters* 44, 5844–5853.
- Yin, J. et al. (2023). GTWS-MLrec: global terrestrial water storage reconstruction by machine learning.
  *Earth System Science Data*.
- UNFCCC. Decision 2/CMA.5, Global goal on adaptation; Belém Adaptation Indicators (CMA 7, 2025).
- Zanaga, D. et al. (2022). ESA WorldCover 10 m 2021 v200.

## Licence and citation

Text and figures: CC BY 4.0. Code: MIT.

Gasmi, I. (2026). *The Missing Baseline: a tested natural reference for attributing drought water losses with
satellite gravity* (v1.0.0). Zenodo. https://doi.org/10.5281/zenodo.25345027

Dr. Ines Gasmi works on climate adaptation and resilience, drought management and agricultural science,
and on turning satellite and climate data into evidence for policy.
