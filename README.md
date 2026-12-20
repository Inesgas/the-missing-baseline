# The Missing Baseline

**A tested natural reference for attributing drought water losses with satellite gravity**

Dr. Ines Gasmi · د. إيناس القاسمي

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25345027.svg)](https://doi.org/10.5281/zenodo.25345027)
&nbsp;[Live dashboard](https://inesgas.github.io/the-missing-baseline/)
&nbsp;·&nbsp;[Drought catalogue](docs/catalogue/human_deepened_droughts.csv)
&nbsp;·&nbsp;[How to cite](#citation)

Satellite gravity measures how much water the land has lost. It cannot say how much of that loss the weather
explains. This project gives GRACE and GRACE-FO a natural reference: for every drought on farmed and irrigated
land worldwide, the fall in stored water that the same weather would have produced without people, with a
measured false-positive rate, from observations alone.

The reference learns how terrestrial water storage behaves on near-natural land and predicts that behaviour
for the same weather at places it has never seen. It is accepted only after passing calibration tests on
regions locked away before any method existed, and only after a placebo on near-natural land shows that it
flags droughts at or below the rate expected by chance. A second placebo, on rain-fed farmland, shows what a
flag can and cannot be read as.

![Storage against its natural range: near-natural places that train the baseline, and the share of droughts deeper than the weather explains at farmed and irrigated places](outputs/results_v1.1/figures/map.png)

## Principal results

Version 1.1, records from 2002 to December 2025. Version 1.0 (to 2024) is kept for comparison under
[Changes from version 1.0](#changes-from-version-10).

1. **On farmed and irrigated land, droughts go deeper than the weather explains four times as often as on
   natural land.** Of 548 droughts at 291 places, 10.6% fell significantly deeper than any natural outcome
   for the same weather, against 2.3% of 257 droughts on near-natural land, below the test's nominal 5%. The
   difference is +8.2 percentage points (90% range +4.1 to +12.5, whole 10° regions resampled). It holds
   when no near-natural place within 500 km helps predict a scored place (11.8%), and on years the baseline
   never saw: baselines that learned GRACE only to 2016 flag 14.9% of later droughts, against 2.4%.
2. **The signal is human, but not specific to water use.** Rain-fed farmland with no meaningful irrigation
   is flagged as often (10.3% of 234 droughts), while places where irrigation covers a fifth or more of the
   footprint are flagged at only 3.4%. Most flags fall on mid-latitude farmland, from the Volga and Ukraine
   to the US Midwest (15.8%, against 4.4% elsewhere), where no natural land is left to train on and the
   baseline extrapolates. A flag shows that a drought on human-modified land went deeper than natural; it
   does not by itself show that water was pumped.
3. **Where heavy irrigation is documented, the result is consistent with it.** Iran (6 of 17 droughts),
   the Tigris–Euphrates (2 of 4), California's Central Valley (2 of 2), northwest India and Pakistan (3 of
   19) and the High Plains (2 of 12) all show deeper droughts. Systems where recharge or surface water
   replaces what is used show none: the eastern Indo-Gangetic plain, the Nile, Mexico, the Murray–Darling.
4. **The flagged droughts lost about 460 km³ beyond the natural fall.** In those 58 droughts observed
   storage fell by a median 11.0 cm, against 3.7 cm expected from the weather. The total is about 460 km³
   (90% range 412–506 km³, places treated as independent). Because droughts are selected for being deep,
   the share of each loss not explained by the weather (median 65%) overstates the typical case.
5. **Deficits persist.** In October 2025, 38 of 304 places were below their natural range for the weather
   they received, including about 84 km³ in Iran and 63 km³ in northwest India and Pakistan.
6. **Verifying a groundwater policy from space takes most places one to two decades.** Ending depletion
   would become detectable after a median of 16.9 years of observation at the 157 places where storage is
   falling faster than natural, within ten years at 27 of them, and over the five-year windows of policy
   reviews at two.
7. **Independent wells follow the direction, not the precision.** Across 100 places with open well records
   (62,099 wells), water tables follow the human-caused storage trend (Spearman 0.25, 90% range 0.10 to
   0.42), but not more closely than raw storage does, and flagged droughts do not show clearly larger well
   declines. At the place spanning southern Syria and north-east Jordan, 34 wells of Jordan's Ministry of
   Water and Irrigation fall by a median 0.41 m a year where the baseline attributes 0.54 cm a year of
   storage loss to human influence.

## What is estimated

For a drought at place *i*, the human contribution is the difference between the observed fall in
12-month mean storage and the fall the same place would have shown in the same weather without people:

$$\Delta S^{\mathrm{human}}_{i} = \Delta S^{\mathrm{obs}}_{i} - \Delta S^{\mathrm{nat}}_{i}, \qquad \Delta S^{\mathrm{nat}}_{i} \sim \{\Delta S^{(k)}_{i}\}_{k=1}^{200}$$

where each of the 200 members is a natural history for that place, driven by its observed climate. A
drought counts as deeper than natural when the observed fall exceeds 95% of the natural falls, a one-sided
test with a nominal false-positive rate of 5%. Droughts are dated from the natural ensemble, not from the
observations, so a deep observed loss cannot select its own event.

"Human" here means everything the natural reference leaves out: abstraction, diversions and reservoir
operation, and also the land cover and management of farmland. The second placebo shows that the last of
these is not negligible.

## A detector with a measured error rate

| Property | How it is measured | Result |
|---|---|---|
| False-positive rate | Placebo on 257 droughts at near-natural places, each scored by a baseline trained without its region and without places within 500 km | 2.3% (nominal 5%) |
| False-positive rate on unseen years | Placebo with baselines trained to 2016, scored after | 2.4% |
| Specificity to water use | Second placebo on 234 droughts on rain-fed farmland without irrigation | 10.3%: not specific |
| Power | Synthetic world with known pumping and spatially correlated errors | Pumped places fall below the natural trend in 100% of cases and below the natural drought depth in 79% |
| Calibration | Seven drought-relevant properties on 53 places in regions locked before development | Five of seven within the 85% rule (six of seven in a repeat run); the misses widen the natural range |

## Contribution

Near-natural references are established for river-flow drought at catchment scale, and human signals have
been read from GRACE against climate reconstructions trained on all land, irrigated land included. As far
as the literature search found, this is the first natural reference for stored water that is:
- learned only from near-natural land, worldwide, and transferred to unseen places with the uncertainty
  of that transfer built into the ensemble;
- accepted only after passing calibration tests on regions locked in advance;
- used to test every drought on farmed and irrigated land, globally, against two placebos: one that fixes
  its false-positive rate and one that shows what its flags can be read as;
- published as an open catalogue of every drought;
- used to estimate, for every farmed and irrigated place, how long a policy must be observed before its
  effect on storage can be detected.

## Implications

- **Drought plans can separate the hazard from human influence.** A drought's water loss is split into the
  part the weather explains and the part it does not, place by place, from observations.
- **Telling water use from land use needs a farmland reference.** On mid-latitude farmland the part the
  weather does not explain appears with or without irrigation. Attributing it to abstraction requires
  comparing irrigated land with rain-fed farmland under the same weather, not with natural land alone.
- **Satellite verification of groundwater policy needs planning in decades.** At most places the effect of
  ending depletion would take one to two decades of observation to confirm; verification commitments
  should be set by place, before a programme starts.
- **Adaptation reporting gains an observational input.** The baseline measures water stress "accounting
  for relevant climate hazard intensity", the wording of Belém Adaptation Indicator 9a(a) under the global
  goal on adaptation.

## The problem

When a drought ends, some regions get their water back and others do not. GRACE and GRACE-FO have measured
these losses since 2002, but a measured loss cannot be split between the drought and the pumping that
continued through it without a natural reference. Climate-model large ensembles were recently tested as
that reference and failed in about four basins out of five (Rateb, Scanlon and Buzzanga, 2026). A study
of 468 severe droughts found that persistent storage deficits are associated with dry climates and
intensive water use (Xu et al., 2026), and whether pumping slows groundwater recovery has so far been
studied in models (Hauswirth et al., 2026). Neither can yet say how much of a given drought people caused.

## Approach

1. **Near-natural land.** Places where people take very little water are selected worldwide.
2. **A natural baseline.** An ensemble learned on those places gives, for any place and month, the range
   storage would have followed in the same weather.
3. **A locked test.** The baseline is scored on regions set aside before any method existed.
4. **Attribution.** At farmed and irrigated places, each drought's observed fall is compared with its
   natural range.
5. **Two placebos.** The same procedure runs on near-natural land, where it should find nothing, and on
   rain-fed farmland, which shows whether a flag can be read as water use.
6. **A catalogue.** Every drought, with the water lost beyond the natural fall and its uncertainty, is
   published, and the record is extended as new data arrive.

**Unit of analysis.** JPL RL06.3 mascons (Wiese et al., 2023), the scale GRACE resolves, rather than the
0.5° grid on which they are distributed.

**Near-natural land.** A mascon counts as near-natural when, within 300 km (the distance over which GRACE
spreads a local signal), there is little irrigation, cropland, open water, permanent ice (screened at
500 km, since glaciers lose mass fast) or population, and the mascon is at least half land. Cropland
where rain cannot sustain a crop counts as irrigated: under 300 mm a year, or an aridity index under 0.2
(rainfall over Penman–Monteith evaporation, TerraClimate). Mascons near the 2004 Sumatra, 2010 Maule and
2011 Tōhoku earthquakes, and over the main regions of glacial rebound, are left out. In version 1.1, 201
places qualify. They lie mostly in deserts, the tropics, the boreal north and Australia; temperate farming
regions have almost none, which is why results there rest on extrapolation.

**Baseline.** An ensemble of 200 possible natural histories for each place, half from each of two
methods:
- **Analogue responses.** Each near-natural place has its own linear response to climate: rainfall,
  evaporation and snow anomalies accumulated with half-lives of 1 to 120 months. At an unseen place, a
  member borrows the response of one of its 30 closest climate analogues, applies it to that place's own
  climate, and adds a transfer error measured at training places.
- **Regional LSTM** (after Kratzert et al., 2019). One network for all near-natural places reads monthly
  climate from 1981 with a description of each place's climate. It is pre-trained on natural soil water
  and snow from ERA5-Land at every land mascon (1.3 million place-months), then fine-tuned on GRACE.

Both methods run on two independent climate records, ERA5-Land and TerraClimate. No method is given
location, land use or calendar year, so neither can learn a trend except through climate.

**Test.** Seven properties of each observed record are compared with the ensemble's 5–95% range:
amplitude; the deepest and the highest one-year anomaly; year-to-year persistence; the share of variance
at periods beyond two years; trend; and the share of the deepest deficit regained two years later. These
follow the properties on which Rateb et al. (2026) judged model ensembles, with recovery added. The
baseline is used for attribution only if each property is contained at least 85% of the time.

## Validation

**The baseline passes five of seven tests on regions it was never tuned on, six of seven in a repeat
run. The misses widen the natural range, which makes droughts harder to flag, not easier.**

![Share of places inside the natural range, by property](outputs/results_v1.1/figures/calibration.png)

| Property | Synthetic world (334 places) | Development (148) | Locked regions (53) | Locked, repeat run |
|---|---|---|---|---|
| Amplitude | 0.90 | 0.82 | **0.75** | **0.75** |
| Deepest one-year anomaly | 0.85 | 0.82 | 0.87 | 0.85 |
| Highest one-year anomaly | 0.86 | 0.91 | **0.81** | 0.85 |
| Persistence | 0.96 | 0.84 | 0.87 | 0.87 |
| Low-frequency share | 0.95 | 0.82 | 0.85 | 0.89 |
| Share regained after two years | 0.89 | 0.92 | 0.90 | 0.95 |
| Trend | 0.99 | 0.95 | 0.87 | 0.87 |

Share of places whose observed record lies inside the baseline's 5–95% range; about 0.90 is expected.
With 53 places, each locked figure carries a standard error of about 0.04. The network is trained on
processors whose arithmetic is not exactly repeatable, so two runs of the same code on the same data
differ slightly; the repeat run is reported beside the registered one.

**Test design.**
- 30% of 10° regions were fixed by a hash of their names and committed before the baseline methods
  existed. Development used the other 70%, with five-fold cross-validation by region.
- No training place lies within 500 km of a tested place.
- A synthetic world with spatially correlated, persistent errors, in which 30% of places are pumped in
  dry years, checks that the test can tell the difference. Pumped places fall below the natural trend
  range in every case and below the natural drought depth in 79%.

**What the misses mean.** On the locked regions, observed amplitude falls below the natural range at a
quarter of places, and observed wet peaks fall below it at 13% (in the registered run). The natural range
is too wide, which makes a drought harder to flag as deeper than natural; the placebo confirms that false
flags stay rare on near-natural land. The rule set in advance is not met in full, and results are
presented with that limitation.

**Why a hybrid.** Each method failed on its own in a way the other did not. A climate-only model of
gradient-boosted trees, with uncertainty from out-of-fold errors and Fourier surrogates (Schreiber and
Schmitz, 1996), missed slow change. The analogue responses captured slow change but overstated amplitude.
The LSTM captured drought depth and recovery but not slow change, and on its own is poorly calibrated on
the synthetic world (drought depth 0.56). The hybrid combines the two that complement each other.

**Corrections before the final run.** Review found that ERA5-Land rainfall had been read as daily rather
than monthly totals, which disabled the rule removing dry cropland from the near-natural set, and that a
Hargreaves aridity index ran about 30% high. Both were fixed before version 1.0, the near-natural set fell
from 227 to 198 places, and the locked regions were scored again with no setting tuned in between.

**Detection at known depletion hotspots (version 1.0).** Medians across mascons with heavy irrigation in
their footprint:

| Region | Mascons | Observed trend, cm per decade | Natural range centre | Trend below natural range |
|---|---|---|---|---|
| Northwest India and Pakistan | 6 | −13.3 | +2.3 | 4 of 6 |
| North China Plain | 4 | −14.5 | −3.0 | 2 of 4 |
| Iran | 1 | −43.6 | −3.3 | 1 of 1 |
| High Plains (Ogallala) | 4 | −5.4 | −0.6 | 1 of 4 |
| Indo-Gangetic plain (east) | 5 | −2.5 | +2.5 | 1 of 5 |
| Murray–Darling | 6 | +4.9 | +0.4 | 0 of 6 |

The pattern agrees with independent studies: northwest India (Rodell et al., 2009) and the North China
Plain are among the best-documented cases of depletion, while in Bangladesh and the eastern Indo-Gangetic
plain monsoon recharge largely replaces what is pumped (Shamsudduha et al., 2022).

## Attribution: droughts deeper than the weather explains

### Method

**Places.** The baseline, trained on every near-natural place, is applied to farmed and irrigated places:
mascons where irrigation, or cropland too dry for rain-fed farming, covers at least 5% of the GRACE
footprint. Places whose record people's influence could not explain are left out: open water over more
than 10% of the mascon or its footprint (inland seas, large lakes, coasts, wetland deltas), and glacier ice
over more than 0.5% of the footprint. 304 places pass this screen; 291 have at least one drought with two
years of record on each side.

**Droughts.** Droughts are dated from the natural baseline, not from the observations, so the observed
record cannot choose its own events: the driest climate-driven episodes, up to three per place and at
least three years apart. For each drought, the fall from the level two years before the minimum, and the
storage regained two years after it, are compared between the observed record and all 200 natural
histories. The human contribution is the difference, with a 90% range from the spread of natural
histories.

**First placebo, near-natural land.** The same procedure runs at 175 near-natural places (257 droughts),
each scored by a baseline trained without its region and without places within 500 km. It finds no
effect: a median of −0.23 cm, with the 90% range containing zero in 97% of droughts.

**Second placebo, rain-fed farmland.** The same procedure, with the same baseline as the farmed and
irrigated places, runs at 122 places where irrigation and dry cropland stay below the 5% threshold but
rain-fed cropland covers at least 30% of the footprint. This test was added after the version 1.1 results
showed most flags on humid farmland, and is reported as such.

### Results

| | Farmed and irrigated (548 droughts, 291 places) | Near-natural placebo (257, 175) | Rain-fed farmland (234, 122) |
|---|---|---|---|
| Drought significantly deeper | 10.6% | 2.3% | 10.3% |
| Significantly less regained | 4.0% | 0.0% | 3.8% |
| Median human contribution to the fall, all droughts | −1.24 cm | −0.23 cm | |
| Median human contribution, flagged droughts | −6.7 cm | | |
| Median share of the observed fall not explained by the weather, flagged droughts | 65% (interquartile 55–74%) | | |

**Spatial dependence.** Neighbouring mascons share one GRACE signal, so differences are tested by
resampling whole 10° regions: +8.2 points for deeper droughts (90% range +4.1 to +12.5) against the
near-natural placebo, and +7.9 points (+3.0 to +13.5) for rain-fed farmland against the same placebo.

**Where the flags fall.**

| Group | Droughts | Significantly deeper |
|---|---|---|
| Farmed and irrigated, mid-latitudes (35–62°) | 297 | 15.8% |
| Farmed and irrigated, elsewhere | 251 | 4.4% |
| Rain-fed farmland, mid-latitudes | 95 | 20.0% |
| Rain-fed farmland, elsewhere | 139 | 3.6% |
| Near-natural, mid-latitudes | 42 | 2.4% |
| Irrigation under 5% of the footprint (dry cropland qualifies) | 76 | 7.9% |
| Irrigation 5–10% | 212 | 13.2% |
| Irrigation 10–20% | 171 | 12.3% |
| Irrigation 20% or more | 89 | 3.4% |

Flags rise with farmland at mid-latitudes and fall where irrigation is heaviest. Near-natural places at
the same latitudes are rarely flagged, including in the heat droughts of 2010, 2012, 2021 and 2022 (none
of 15). Two explanations remain open: farmland stores and releases water differently from natural land in
a hot, dry summer, or the baseline, which has no temperate natural land to learn from, under-predicts
droughts there. Either way, a flag on mid-latitude farmland should not be read as abstraction.

**Climate.** Rates within UNEP aridity classes. The semi-arid placebo rests on 15 droughts and does not
support a comparison on its own.

| Aridity class (UNEP) | Farmed and irrigated | Near-natural placebo |
|---|---|---|
| Hyper-arid and arid | 8.1% (86 droughts) | 0.0% (116) |
| Semi-arid and dry sub-humid | 8.4% (190) | 6.7% (15) |
| Humid | 12.9% (272) | 4.0% (126) |

![Farmed and irrigated places against the placebo, by aridity class](outputs/results_v1.1/figures/by_climate.png)

**Regions.** Shares rest on few droughts, so each carries a Wilson 90% range.

| Region | Places | Droughts | Significantly deeper | 90% range |
|---|---|---|---|---|
| Tigris–Euphrates (Iraq, Syria) | 2 | 4 | 2 | 18–82% |
| Iran | 11 | 17 | 6 | 19–55% |
| Arabian Peninsula | 4 | 6 | 2 | 12–65% |
| California Central Valley | 1 | 2 | 2 | 42–100% |
| High Plains (Ogallala) | 6 | 12 | 2 | 6–40% |
| Northwest India and Pakistan | 10 | 19 | 3 | 6–34% |
| North China Plain | 3 | 4 | 0 | 0–40% |
| Central Asia (Aral basin) | 10 | 14 | 0 | 0–16% |
| Indo-Gangetic plain (east) | 5 | 10 | 0 | 0–21% |
| Murray–Darling | 10 | 14 | 0 | 0–16% |
| Mexico | 8 | 18 | 0 | 0–13% |
| Maghreb | 5 | 7 | 0 | 0–28% |
| Nile Valley and Delta | 2 | 2 | 0 | 0–58% |

![Droughts against the natural range](outputs/results_v1.1/figures/droughts.png)

### Check on unseen years

Baselines that learned GRACE only to December 2016 were scored on droughts whose minimum fell after it:
14.9% of 221 droughts were flagged at farmed and irrigated places, against 2.4% of 127 in the placebo. The
difference is +12.6 points (90% range +7.1 to +18.3, resampling regions). Iran accounts for 6 of the 33
flags, with 6 of its 11 droughts after 2016 flagged; Russia for 10 and the United States for 6, the same
mid-latitude pattern as above.

### Sensitivity

- **Neighbours left out.** Scoring every farmed and irrigated place with baselines that exclude all
  near-natural places within 500 km, as the placebo does, gives 11.8% (552 droughts), against 2.3%. Close
  neighbours were not inflating the result.
- **Repeat run.** The same code on the same data gives 10.5% against 2.8%; 99% of matched droughts get the
  same verdict.
- **Irrigation threshold.** At 5%, 10% and 20% irrigation or dry cropland, the share of deeper droughts is
  10.6%, 8.6% and 5.3%. It falls as irrigation rises.
- **Three-year windows.** Measured from three years before the minimum, 9.0% against 3.8%.
- **Recovery.** The near-natural placebo shows that the analogue half of the ensemble under-predicts
  natural recovery in humid and semi-arid places, so no recovery claim is made, although farmed and
  irrigated places regain significantly less in 4.0% of droughts against none in the placebo.
- **Volumes.** Summing each drought's own 5% and 95% bounds, as version 1.0 did, gives 153–770 km³; that
  treats every drought as erring in the same direction at once and overstates the uncertainty of the total.

### Interpretation

The reference does what it was built to do: on land people barely use it flags droughts at below the
nominal rate, on years and places it never saw. On farmed and irrigated land it finds droughts that went
deeper than the weather explains, four times as often. What it cannot yet do is say how much of that is
water taken from storage. In the dry subtropics, where irrigation dominates and is documented, the flags
match the known depletion hotspots. On mid-latitude farmland they appear with or without irrigation, and
the next step is a second reference built from rain-fed farmland, against which irrigated places can be
tested for water use alone.

## Catalogue and monitoring

**Every drought at every farmed and irrigated place, from 2002 to December 2025, with the human
contribution and its uncertainty.** As far as could be found, no other open record does this. The
operational groundwater drought monitor in use today (University of Nebraska) represents neither surface
water nor human water use (Herbert and Döll, 2025).

- [`human_deepened_droughts.csv`](docs/catalogue/human_deepened_droughts.csv): for each drought, the
  observed and natural fall, the human contribution in cm and km³ with its 90% range, whether the drought
  is significantly deeper, and the region, aridity class and irrigated share.
- [`current_state.csv`](docs/catalogue/current_state.csv): for each place, the latest 12-month storage
  against the natural range for the same weather.
- [The dashboard](https://inesgas.github.io/the-missing-baseline/) walks through one drought step by step,
  maps every place, replays the record month by month and shows each place's droughts against its natural
  range.

| Catalogue, 2002–2025 | |
|---|---|
| Farmed and irrigated places | 304 (291 with a drought in the record) |
| Droughts | 548 |
| Significantly deeper | 58 |
| Water lost in those droughts, beyond the natural fall | about 460 km³ (90% range 412–506) |
| Places below their natural range, October 2025 | 38 |
| Largest gaps below the natural range, October 2025 | Iran, about 84 km³; northwest India and Pakistan, about 63 km³ |

The catalogue is rebuilt every month with the latest GRACE/GRACE-FO data from NASA, and the
dashboard shows the latest rebuild. Each rebuild trains the baseline again, and that training is not
exactly repeatable, so its counts can differ from the figures on this page by a drought or two and a
few km³. Because the baseline
also needs TerraClimate, which its producer releases once a year, the record extends by a year when that
release appears; until then the monthly rebuild changes nothing. Volumes are the human contribution in cm
multiplied by each mascon's land area. GRACE spreads signal between neighbouring mascons, so regional sums
are indications, not exact budgets, and the 90% range of a total treats places as independent.

## How long before a policy shows from space

**A satellite can confirm that a groundwater policy worked only once its effect rises above the natural
variability of storage, and at most places that takes far longer than a policy cycle.** The departure of
observed storage from its natural range for the same weather is the noise any policy effect must exceed.
It is measured here at all 304 farmed and irrigated places, in two ways:

- **Five-year windows, from the data.** At every start month from 2005 to 2019, the effect is the change
  in the departure's trend between the five years before and the five years after a one-year lag. A
  trend change counts as detected if it exceeds 95% of the changes found at start dates more than two
  years away, and the minimum detectable effect is the smallest change detected at 80% of start dates.
- **Years of observation needed, for any change.** The trend-detection relation for autocorrelated noise
  (Weatherhead et al., 1998), fitted to each place's monthly departure. At five years it ranks places as
  the data do (rank correlation 0.77) and agrees in size (median ratio 1.12).

![Years of observation needed before ending depletion becomes detectable](outputs/results_v1.1/figures/detectability.png)

| | Median | Middle half |
|---|---|---|
| Smallest trend change detectable in five-year windows | 3.1 cm per year | 1.9–5.1 |
| Years needed to detect a change of 1 cm per year | 9.9 | 8.0–13.3 |
| Years needed to detect the end of depletion, at the 157 depleting places | 16.9 | 12.2–35.4 |

| Country (depleting places, where five or more) | Median years to detect the end of depletion | Fastest place |
|---|---|---|
| Iran (9) | 8.8 | 5.5 |
| Mexico (5) | 12.2 | 9.5 |
| Russia (15) | 18.5 | 12.5 |
| United States (20) | 20.3 | 5.4 |
| China (19) | 21.3 | 8.1 |
| India (13) | 21.5 | 4.9 |
| Kazakhstan (11) | 22.2 | 7.8 |
| Argentina (6) | 31.8 | 18.3 |
| Brazil (6) | 40.1 | 16.5 |

Where depletion is fast and the natural range is narrow, as in Iran and parts of northwest India, a
policy's effect could be confirmed within a decade. Where depletion is slow against a variable climate, as
across much of the United States, Argentina and Brazil, it could not be confirmed within the 24 years the
satellite record now spans. The end of depletion is the largest effect a policy can have short of
recharge; smaller effects take longer, and halving the effect lengthens the time needed by about 60%.
"Depleting" here means storage falling faster than the natural range, which on mid-latitude farmland
includes the land-use effect described above.

For monitoring, reporting and verification of groundwater programmes, this sets a condition that comes
before any claim: the time needed to see the expected effect, at that place, should be computed when the
programme is designed. Per-place values are in
[`detectability.csv`](outputs/results_v1.1/detectability.csv).

## Changes from version 1.0

**The method was not changed. The inputs were: GRACE/GRACE-FO from NASA's archive instead of the Earth
Engine copy, and TerraClimate rebuilt from its producer for 1981–2025.** The Earth Engine copies end in
October 2024 (GRACE) and December 2024 (TerraClimate). NASA's release GRCTellus.JPL.200204_202610 differs
from the Earth Engine copy by 0.26 cm on average, with the largest differences over glaciers and in recent
months. TerraClimate from the producer is 11–19% wetter and has 6–8% lower potential evaporation than the
Earth Engine copy in every year, so the whole record was rebuilt from one version rather than joined.
Fifteen places without TerraClimate pixels and one ice-sheet place were removed.

| Property, locked regions (53 places) | v1.0 | v1.1 |
|---|---|---|
| Amplitude | 0.77 | 0.75 |
| Deepest one-year anomaly | 0.81 | **0.87** |
| Highest one-year anomaly | 0.89 | **0.81** |
| Low-frequency share | 0.89 | 0.85 |
| Persistence | 0.89 | 0.87 |
| Share regained after two years | 1.00 | 0.90 |
| Trend | 0.89 | 0.87 |
| All seven at once | 0.55 | 0.55 |

| Attribution, two-year windows | v1.0 (to 2024) | v1.1 (to 2025) |
|---|---|---|
| Droughts at farmed and irrigated places | 492 | 548 |
| Significantly deeper | 9.8% | 10.6% |
| Placebo, significantly deeper | 3.1% | 2.3% |
| Difference, 90% range (10° regions resampled) | +6.7 (+2.9 to +10.5) | +8.2 (+4.1 to +12.5) |
| Flagged droughts in humid places | 18 of 48 | 35 of 58 |
| Unseen years after 2016, flagged against placebo | 10.8% against 2.6% | 14.9% against 2.4% |
| Three-year windows, flagged against placebo | 5.4% against 4.6% | 9.0% against 3.8% |
| Places in the catalogue and detectability analysis | 277 and 308 | 304 |

The longer record adds 56 droughts. More flags fall on humid mid-latitude farmland in version 1.1, where
the same droughts (the Volga in 2010, the US Midwest in 2012) are dated earlier and found deeper. Version
1.0 results remain in `outputs/results/`; version 1.1 results, with every check described here, are in
`outputs/results_v1.1/` and are produced by `.github/workflows/review_v1_1.yml`.

## Independent check against wells

**If the baseline splits storage correctly, wells should follow its human-caused remainder.** This was
tested against open well records under a plan written before any water level was opened
(`docs/well_check_plan.md`): 2003–2024, wells with at least eight annual values, places with at least
20 such wells, each well's Theil–Sen trend, and the median trend per place.

| Test | Result | Verdict |
|---|---|---|
| W1: well trends follow the human-caused storage trend (100 places, 62,099 wells) | Spearman 0.25 (90% range 0.10 to 0.42) | Supported |
| W2: they follow it more closely than raw storage | Raw storage 0.40; difference −0.15 (−0.21 to −0.08) | Not supported |
| W3: flagged droughts show larger well declines | −0.41 m against −0.30 m (17 against 137 droughts); p = 0.33 | Not supported |

W1 holds in every registered variant: places with 10 or more wells (0.27), Pearson (0.39) and 2005–2020
(0.41). W2 was a test a correct attribution could fail: wells respond to weather as well as to pumping,
and their trends correlate 0.51 with the natural part of the storage trend. Holding the natural part
fixed, the human-caused part still relates to the wells (partial Spearman 0.20, 90% range 0.02 to 0.38);
this was computed after the registered tests and is reported as exploratory. One coding error, in the
sign of wells recorded as levels above sea level, was found after the first run and corrected; that run
gave the same verdicts (W1: 0.27) and is kept in `outputs/well_check/results_first_run.json`.

**Jordan, reported separately.** Place 997 is centred in southern Syria (33.0° N, 37.75° E) and includes
north-east Jordan; all open records there are Jordanian, and 34 wells of Jordan's Ministry of Water and
Irrigation have at least eight annual values. The water
table fell by a median 0.41 m a year (90% range 0.20 to 0.87, resampling wells), about 7 m from 2003 to
2024. The baseline puts the human-caused storage trend at −0.54 cm a year and the raw trend at −1.02 cm a
year: the place it marks as drawn down by people is one where independent wells show a steady fall.
The storage trend covers the whole place, Syrian side included, while the wells sample only the Jordanian
part, so the two agree in direction but are not the same quantity. The one drought at this place
(minimum December 2021) was not significantly deeper than natural, and the well index rose 0.67 m over it.

![Annual well index, Jordanian wells at place 997](outputs/well_check/jordan_997_well_index.png)

Results: `outputs/well_check/`. Well records: GROW (Bäthge et al., 2026) and the Global Groundwater
Monitoring Network dataset (IGRAC, 2026), both under CC BY 4.0.

## Drought, groundwater and adaptation governance

**Drought plans should treat groundwater drawn during drought as a managed quantity, not as a reserve
used without limit.** Where heavy irrigation is documented, as in Iran and the Tigris–Euphrates, the loss
found here beyond the natural fall is storage taken out while a drought is under way. Elsewhere, and on
mid-latitude farmland in particular, it also reflects how farmland holds and loses water, so the measure
below is of human influence as a whole until a farmland reference separates the two.

**Drought management.** The Integrated Drought Management Programme (WMO and GWP) rests on three pillars,
and the baseline adds a groundwater measure to each:
- **Monitoring and early warning:** observed storage against the natural range for the same climate,
  updated as GRACE-FO data arrive.
- **Vulnerability and impact assessment:** the share of each drought's storage loss that climate does
  not explain.
- **Mitigation and response:** drought stages that trigger limits on pumping when that share grows,
  rather than when rainfall alone is low, where the share is known to come from pumping.

**Irrigated area alone does not predict the response.** In Bangladesh, dry-season pumping draws in
monsoon recharge (the "Bengal Water Machine"; Shamsudduha et al., 2022), and no deeper droughts appear.
Places where irrigation covers a fifth or more of the footprint are flagged less often than places with
little irrigation. Policies targeting irrigated hectares alone would miss where storage is actually lost,
though the results rest on few events per class.

**Climate attribution and water-use attribution belong together.** World Weather Attribution (2023) found
that climate change made the 2020–2023 drought in Iraq, Syria and Iran more intense, mainly through heat.
This analysis finds that storage in parts of the same region fell further than the weather explains, in
a region where irrigation is heavy and documented. Adaptation plans that treat the drought as purely
climatic, or purely managerial, address only half of it.

**Reporting under the Paris Agreement.** The UAE Framework for Global Climate Resilience (decision
2/CMA.5) sets a target of significantly reducing climate-induced water scarcity. Among the Belém
Adaptation Indicators adopted at CMA 7 (2025), indicator 9a(a) measures water stress "accounting for
relevant climate hazard intensity and/or frequency", and 9a(d) the share of basins under adaptation plans.
A baseline that separates the climate hazard from human influence is a direct, observation-based input
to 9a(a), in national adaptation plans and transparency reports alike.

**Shared basins.** The Tigris–Euphrates is shared by several countries. Evidence measured the same way on
every side of a border can support the basin plans counted under indicator 9a(d) without depending on any
one country's data.

**Programmes already under way.** India's Atal Bhujal Yojana (since 2020, with World Bank support)
manages groundwater with communities in seven states, including Haryana and Rajasthan. It works village by
village, while GRACE resolves about 300 km, so the baseline can follow drought-time drawdown across the
states where it operates, not in the villages themselves.

**Global processes.** The parties to the UNCCD did not agree a global drought framework at COP17 in
Ulaanbaatar (2026). Observation-based evidence on how much of a drought's water loss is human may help
that discussion move from hazard to management.

**Pumping in drought is also how farmers cope.** In a drought, groundwater often keeps crops and
livestock alive. Limits on drought-time pumping without alternatives move the harm from aquifers to
livelihoods and food security. Drought-stage limits need to come with drought reserves set aside in wet
years, managed aquifer recharge, conjunctive use of surface water and groundwater, and support for the
farmers affected. This is where the evidence meets adaptation finance and the UAE Framework targets on
water (9a) and food (9b).

**"Human influence" is broader than pumping.** At farmed and irrigated places, the part the weather does
not explain includes reservoir operation and transfers between basins as well as abstraction, and the
way farmland itself holds and loses water. The results describe the human footprint as a whole, not the
conduct of any one group of users.

## Related work and contribution

**Climate-driven reconstructions of GRACE** learn storage from climate and are trained on GRACE
everywhere, irrigated land included: GRACE-REC (Humphrey and Gudmundsson, 2019), GTWS-MLrec (Yin et al.,
2023), GRAiCE (Palazzoli, Ceola and Gentine, 2025) and DeepRec (Gentner et al., 2026). Their authors note
that they overestimate storage where water is pumped, so part of the human signal is learned as climate.
Learning the mismatch between GRACE and a process model is explored by Sun et al. (2019), and Rodell's
group attributes global storage trends to human and climate drivers (O'Neill, Rodell and Loomis, 2026).

**A natural reference for drought** is established at catchment scale for river flow: an
observation-modelling framework separating drought from water scarcity (Van Loon and Van Lanen, 2013),
paired catchments (Van Loon et al., 2019), upstream–downstream comparison (Rangecroft et al., 2019), and
streamflow droughts aggravated by human activities despite management (Van Loon et al., 2022). For stored
water, a model trained on a basin with minimal human intervention separates human and climate-driven
decline across the Indus (Arshad et al., 2024).

**Human amplification of drought** has been shown in a global hydrological model for streamflow (Wada et
al., 2013), across US aquifers (Scanlon et al., 2021), for a single event in the Po Plain (EGUsphere
preprint, 2026), with GRACE and a land-cover counterfactual for 12 Middle Eastern basins (Alruzuq,
preprint), as a trend in Asian closed basins (Li et al., 2026), and across North Africa, where
Tunisia's groundwater fell sharply after 2010 while rainfall stayed stable (Rahimpour et al., 2026).
Herbert and Döll (2025) set out how groundwater drought should be assessed where aquifers are being
depleted, using storage from a model run without water use. The nearest use of GRACE against such a
natural model run is a preregistered study of when vegetation losses occur on groundwater-irrigated
cropland (Shahbazi, 2026), which takes its natural reference from a land-surface model rather than
learning it from observations.

**Policy effects seen from GRACE** have been estimated with trend breaks, interrupted time series and
difference-in-differences, most recently for Saudi Arabia's 2016–2018 agricultural reforms (Frontiers in
Environmental Science, 2026), and the time of emergence of climate signals in water storage has been
studied globally. No estimate was found of how long a policy must be observed before its effect, measured
against a natural reference, becomes detectable.

**Methods borrowed and credited:** the regional LSTM for places without observations (Kratzert et al.,
2019); transfer of responses between similar catchments (Oudin et al., 2008); pre-training on land-model
output before fitting to observations; and calibration tests on drought-relevant properties (Rateb et al.,
2026).

The contribution of this project relative to this work is set out under [Contribution](#contribution).

The literature search (December 2026) covered Google Scholar, publisher sites and preprint servers,
and a title-and-abstract search of OpenAlex, which indexes most records held in Scopus and Web of
Science; those two databases were not searched directly.

## Limits

- **A flag shows human influence, not water use alone.** Rain-fed farmland without irrigation is flagged as
  often as irrigated land. Abstraction can be named as the cause only where it is independently
  documented, until a reference built from rain-fed farmland separates the two.
- **Temperate farming regions have no natural land to learn from.** Most flags fall on mid-latitude
  farmland, where the baseline extrapolates from other climates and the near-natural placebo cannot
  measure its error.
- **The decision rule is not fully met.** On the locked regions, amplitude (0.75) and wet peaks (0.81) fall
  short of 0.85 in the registered run, and amplitude alone in the repeat run, all in the conservative
  direction.
- **Runs are not exactly repeatable.** Network training differs slightly between runs; a repeat changes
  the headline rate from 10.6% to 10.5% and the placebo from 2.3% to 2.8%.
- **The second placebo was added after the results.** It was designed once most flags were seen to fall on
  humid farmland, and is reported as a diagnostic, not a registered test.
- **Decadal trends are not attributed.** The analysis uses changes within droughts, over two years.
- **No claim is made about recovery.** The baseline under-predicts natural recovery.
- **The irrigation map is static,** around 2010, so irrigation that started later is missed.
- **Wells confirm the direction, not the precision.** Well trends follow the human-caused storage trend
  across places, but not more closely than raw storage, and flagged droughts are not clearly visible in
  well records.
- **Resolution is coarse.** GRACE resolves about 300 km. Results describe regions, not wells or
  districts, are not a basis for licensing individual abstractions, and adding volumes over neighbouring
  mascons can count part of a signal twice.

## Data

Version 1.0 read all inputs through Google Earth Engine in December 2026:

| Dataset | Earth Engine collection | Use |
|---|---|---|
| GRACE/GRACE-FO JPL mascons RL06.3Mv04, CRI filtered (Wiese et al., 2023) | `NASA/GRACE/MASS_GRIDS_V04/MASCON_CRI` | Storage anomalies, April 2002 to the latest month |
| ERA5-Land monthly aggregates (Muñoz-Sabater et al., 2021) | `ECMWF/ERA5_LAND/MONTHLY_AGGR` | Rainfall, temperature, snow, soil water (pre-training), from 1981 |
| TerraClimate (Abatzoglou et al., 2018) | `IDAHO_EPSCOR/TERRACLIMATE` | Second climate record; aridity index |
| GFSAD 1 km crop extent and irrigation (Teluguntla et al., 2016) | `USGS/GFSAD1000_V1` | Near-natural criteria, farmed and irrigated places, rain-fed farmland |
| JRC Global Surface Water v1.4 (Pekel et al., 2016) | `JRC/GSW1_4/GlobalSurfaceWater` | Lakes, wetlands and reservoirs |
| GPW v4.11 population density (CIESIN, 2018) | `CIESIN/GPWv411/GPW_Population_Density` | Near-natural criteria |
| ESA WorldCover 2021 (Zanaga et al., 2022) | `ESA/WorldCover/v200` | Land fraction, permanent ice |
| MERIT DEM (Yamazaki et al., 2017) | `MERIT/DEM/v1_0_3` | Relief and slope, tested as analogue descriptors |
| OpenLandMap sand and clay (Hengl, 2018) | `OpenLandMap/SOL/...v02` | Soil texture, tested as analogue descriptors |

Version 1.1 replaces two of these inputs, keeps the rest, and adds well records for the independent check:

| Dataset | Source | Use |
|---|---|---|
| GRACE/GRACE-FO JPL mascons RL06.3Mv04, CRI filtered, release GRCTellus.JPL.200204_202610 | NASA PO.DAAC (`TELLUS_GRAC-GRFO_MASCON_CRI_GRID_RL06.3_V4`) | Storage anomalies to October 2026 |
| TerraClimate, 1981–2025 (Abatzoglou et al., 2018) | Producer's server (Northwest Knowledge Network) | Second climate record, rebuilt from one version |
| GROW v1.0 (Bäthge et al., 2026), CC BY 4.0 | Zenodo, doi:10.5281/zenodo.15149480 | Well records outside Jordan |
| Global Groundwater Monitoring Network dataset v1.0 (IGRAC, 2026), records of the Jordan Ministry of Water and Irrigation, CC BY 4.0 | doi:10.58154/6Z0Y-DA34 | Well records in Jordan |

Mascon-level inputs derived from these are kept with the project, so every result can be recomputed
without Earth Engine. Those of version 1.1 are kept separately, with the comparisons against the Earth Engine
copies. The monthly rebuild reads GRACE/GRACE-FO from NASA's archive and TerraClimate from its producer. GRACE data are provided by NASA JPL through the MEaSUREs program. ERA5-Land contains
modified Copernicus Climate Change Service information.

## References

- Abatzoglou, J. T. et al. (2018). TerraClimate, a high-resolution global dataset of monthly climate and
  climatic water balance from 1958–2015. *Scientific Data* 5, 170191.
- Alruzuq, A. Quantifying land-use amplification of hydrological drought using GRACE and explainable
  machine learning across Middle Eastern basins. Preprint, SSRN 6675824.
- Antecedent groundwater depletion amplifies hydrological drought severity (2026). *EGUsphere* preprint,
  egusphere-2026-4113.
- Arshad, A. et al. (2024). Downscaled-GRACE data reveal anthropogenic and climate-induced water storage
  decline across the Indus Basin. *Water Resources Research*.
- Bäthge, A., Ruz Vargas, C., Lischeid, G. et al. (2026). A global-scale time series dataset for groundwater
  studies within the Earth system. *Scientific Data* 13, 401. doi:10.1038/s41597-026-06966-1.
- CIESIN (2018). Gridded Population of the World, Version 4.11. NASA SEDAC.
- Gentner, L. et al. (2026). DeepRec: global terrestrial water storage reconstruction since 1941 using a
  spatiotemporal-aware deep learning model. *Journal of Geophysical Research: Machine Learning and
  Computation*.
- Hargreaves, G. H. and Samani, Z. A. (1985). Reference crop evapotranspiration from temperature.
  *Applied Engineering in Agriculture* 1, 96–99.
- Hauswirth, S. M. et al. (2026). Patterns and drivers of global groundwater drought recovery.
  *Environmental Research: Water* 2, 045002. doi:10.1088/3033-4942/aea63d.
- Hengl, T. (2018). Sand and clay content in % (kg/kg) at 6 standard depths. OpenLandMap, Zenodo.
- Herbert, C. and Döll, P. (2025). Assessing groundwater drought hazard in groundwater depletion regions:
  recommendations for large-scale drought early warning systems. *Water Resources Research*.
- Humphrey, V. and Gudmundsson, L. (2019). GRACE-REC: a reconstruction of climate-driven water storage
  changes over the last century. *Earth System Science Data* 11, 1153–1170.
- Hybrid hydroinformatic assessment of groundwater-storage depletion in Saudi Arabia (2002–2024):
  integrating GRACE/GRACE-FO gravimetry, land-surface modeling, and dependence-aware machine learning
  (2026). *Frontiers in Environmental Science*. doi:10.3389/fenvs.2026.1975725.
- IGRAC (2026). Global Groundwater Monitoring Network (GGMN) dataset, version 1.0. International Groundwater
  Resources Assessment Centre. doi:10.58154/6z0y-da34.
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
- Rahimpour, M., Ouarda, T. B. M. J., Gargouri-Ellouze, E. et al. (2026). Spatiotemporal variations in
  hydrometeorological drought across North Africa and indications of anthropogenic amplification.
  *Communications Earth & Environment*. doi:10.1038/s43247-026-03807-2.
- Rangecroft, S. et al. (2019). An observation-based method to quantify the human influence on
  hydrological drought: upstream–downstream comparison. *Hydrological Sciences Journal*.
- Rateb, A., Scanlon, B. R. and Buzzanga, B. (2026). Structural deficits in large ensembles limit
  detection and attribution of terrestrial water storage. *Communications Earth & Environment*.
  doi:10.1038/s43247-026-03772-w.
- Rodell, M., Velicogna, I. and Famiglietti, J. S. (2009). Satellite-based estimates of groundwater
  depletion in India. *Nature* 460, 999–1002.
- Scanlon, B. R. et al. (2021). Effects of climate and irrigation on GRACE-based estimates of water
  storage changes in major US aquifers. *Environmental Research Letters*, doi:10.1088/1748-9326/ac16ff.
- Schreiber, T. and Schmitz, A. (1996). Improved surrogate data for nonlinearity tests.
  *Physical Review Letters* 77, 635–638.
- Shahbazi, A. (2026). GRACE–CLSM storage residual trends and the timing of drought-related vegetation
  losses on groundwater-irrigated cropland: a global preregistered analysis. OSF Preprints,
  doi:10.17605/osf.io/m652w.
- Shamsudduha, M. et al. (2022). The Bengal Water Machine: quantified freshwater capture in Bangladesh.
  *Science* 377, 1315–1319.
- Sun, A. Y. et al. (2019). Combining physically based modeling and deep learning for fusing GRACE
  satellite data: can we learn from mismatch? *Water Resources Research*.
- Teluguntla, P. et al. (2016). Global Food Security-support Analysis Data at 1 km (GFSAD1KCM). NASA
  LP DAAC.
- UNFCCC. Decision 2/CMA.5, Global goal on adaptation; Belém Adaptation Indicators (CMA 7, 2025).
- Van Loon, A. F. and Van Lanen, H. A. J. (2013). Making the distinction between water scarcity and
  drought using an observation-modeling framework. *Water Resources Research*.
- Van Loon, A. F. et al. (2019). Using paired catchments to quantify the human influence on hydrological
  droughts. *Hydrology and Earth System Sciences*.
- Van Loon, A. F. et al. (2022). Streamflow droughts aggravated by human activities despite management.
  *Environmental Research Letters*.
- Wada, Y. et al. (2013). Human water consumption intensifies hydrological drought worldwide.
  *Environmental Research Letters* 8, 034036.
- Weatherhead, E. C. et al. (1998). Factors affecting the detection of trends: statistical considerations
  and applications to environmental data. *Journal of Geophysical Research* 103(D14), 17149–17161.
- Wiese, D. N. et al. (2023). JPL GRACE and GRACE-FO Mascon Ocean, Ice, and Hydrology Equivalent Water
  Height RL06.3Mv04. PO.DAAC.
- WMO and GWP. Integrated Drought Management Programme (IDMP): the three pillars of integrated drought
  management.
- World Weather Attribution (2023). Human-induced climate change compounded by socio-economic water
  stressors increased severity of drought in Syria, Iraq and Iran.
- Xu, Z. et al. (2026). *National Science Review*, nwag624. doi:10.1093/nsr/nwag624.
- Yamazaki, D. et al. (2017). A high-accuracy map of global terrain elevations. *Geophysical Research
  Letters* 44, 5844–5853.
- Yin, J. et al. (2023). GTWS-MLrec: global terrestrial water storage reconstruction by machine learning.
  *Earth System Science Data*.
- Zanaga, D. et al. (2022). ESA WorldCover 10 m 2021 v200.

## Citation

Gasmi, I. (2026). *The Missing Baseline: a tested natural reference for attributing drought water losses
with satellite gravity* (v1.1.0). Zenodo. https://doi.org/10.5281/zenodo.25345027

The DOI above always resolves to the latest version. ORCID: [0000-0003-4095-4071](https://orcid.org/0000-0003-4095-4071)

Text and figures: CC BY 4.0. Code: MIT.

Dr. Ines Gasmi works on climate adaptation and resilience, drought management and agricultural science,
and on turning satellite and climate data into evidence for policy.
