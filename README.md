# The Missing Baseline

**A tested natural reference for attributing drought water losses with satellite gravity**

Dr. Ines Gasmi · د. إيناس القاسمي

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25345027.svg)](https://doi.org/10.5281/zenodo.25345027)
&nbsp;[Live dashboard](https://inesgas.github.io/the-missing-baseline/)
&nbsp;·&nbsp;[Drought catalogue](outputs/results/catalogue/human_deepened_droughts.csv)
&nbsp;·&nbsp;[How to cite](#citation)

Satellite gravity measures how much water the land has lost. It cannot say how much of that loss people
caused. This project turns GRACE and GRACE-FO from a record of loss into a measure of human
responsibility for it: drought by drought, across the world's irrigated regions, with a measured false-positive
rate, from observations alone, and updated every month.

The method learns how terrestrial water storage behaves without human water use, from near-natural land
worldwide, and predicts that natural behaviour for the same weather at places it has never seen. It is
accepted only after passing calibration tests on regions locked away before any method existed, and only
after a placebo on near-natural land shows that it finds human effects at or below the rate expected by
chance.

![Storage against its natural range: near-natural places that train the baseline, and the share of droughts deepened by water use at human-affected places](outputs/results/figures/map.png)

## Principal results

1. **Water use is detected in drought at three times the rate found on natural land.** Of 492 droughts at 277
   human-affected places (2002–2024), 9.8% fell significantly deeper than any natural outcome for the same
   weather. On near-natural land the same test flags 3.1%, below its nominal 5% false-positive rate. The
   difference is +6.7 percentage points (90% range +2.9 to +10.5), with whole 10° regions resampled.
2. **Where water use deepens a drought, it causes most of the loss.** In those 48 droughts, observed
   storage fell by a median 10.5 cm against 3.3 cm expected from the weather. Water use accounts for a
   median 67% of the water lost (interquartile range 59–75%), about 366 km³ in total (90% range 101–646). These figures
   are conditional on detection; over all 492 droughts the median human contribution is −1.47 cm, against
   −0.07 cm in the placebo.
3. **The result is not an artefact of climate or of fitting.** It holds within every aridity class (arid
   10.5% against 0.8%; semi-arid 10.5% against 0%; humid 8.7% against 5.3%) and out of sample: baselines
   that never saw GRACE after 2016 flag 10.8% of later droughts, against 2.6% in the placebo (+8.1 points,
   90% range +3.5 to +13.0).
4. **Hydrogeology, not irrigated area, decides the outcome.** Deepening concentrates where dry-climate
   irrigation draws on slowly recharging aquifers: the Tigris–Euphrates (3 of 4 droughts), Iran (4 of 9)
   and northwest India (5 of 18). Where recharge replaces what is pumped, it is absent: the eastern
   Indo-Gangetic plain, the Nile, Mexico. The rate barely changes between 5% and 20% irrigated cover.
5. **The deficit persists.** In August 2024, 21 places were still below their natural range for the
   weather they received, including about 72 km³ in Iran and 65 km³ in northwest India and Pakistan.
6. **Verifying a groundwater policy from space takes most places one to two decades.** Measured against
   the same natural range, ending depletion would become detectable after a median of 17.5 years of
   observation at the 154 places where water use is depleting storage, and within ten years at only 28 of
   them. Over the five-year windows typical of policy reviews, it would be detectable at two.
7. **The result holds on new data, and independent wells follow it.** Rebuilt on NASA's current GRACE
   release and on TerraClimate read from its producer, with records to December 2025, the baseline again
   passes five of seven calibration tests on the locked regions. Of 548 droughts at human-affected places,
   10.6% fell significantly deeper, against 2.3% in the placebo (+8.2 points, 90% range +4.1 to +12.5).
   Across 100 places with open well records (62,099 wells), water tables follow the human-caused storage
   trend (Spearman 0.25, 90% range 0.10 to 0.42), but not more closely than raw storage does, and droughts
   flagged as deepened do not show clearly larger well declines. At the place spanning southern Syria and
   north-east Jordan, 34 wells of Jordan's Ministry of Water and Irrigation fall by a median 0.41 m a year
   where the baseline attributes 0.54 cm a year of storage loss to water use.

## What is estimated

For a drought at place *i*, the human contribution is the difference between the observed fall in
12-month mean storage and the fall the same place would have shown in the same weather without water use:

$$\Delta S^{\mathrm{human}}_{i} = \Delta S^{\mathrm{obs}}_{i} - \Delta S^{\mathrm{nat}}_{i}, \qquad \Delta S^{\mathrm{nat}}_{i} \sim \{\Delta S^{(k)}_{i}\}_{k=1}^{200}$$

where each of the 200 members is a natural history for that place, driven by its observed climate. A
drought counts as deepened by water use when the observed fall exceeds 95% of the natural falls, a
one-sided test with a nominal false-positive rate of 5%. Droughts are dated from the natural ensemble,
not from the observations, so a deep observed loss cannot select its own event.

## A detector with a measured error rate

| Property | How it is measured | Result |
|---|---|---|
| False-positive rate | Placebo on 258 droughts at near-natural places, each scored by a baseline trained without its region and without places within 500 km | 3.1% (nominal 5%) |
| False-positive rate on unseen years | Placebo with baselines trained to 2016, scored after | 2.6% |
| Power | Synthetic world with known pumping and spatially correlated errors | Pumped places fall below the natural trend in 100% of cases and below the natural drought depth in 79% |
| Calibration | Seven drought-relevant properties on 53 places in regions locked before development | Five of seven within the 85% rule; the two misses widen the natural range, which lowers power and does not raise false positives |

## Contribution

Near-natural references are established for river-flow drought at catchment scale, and human signals have
been read from GRACE against climate reconstructions trained on all land, irrigated land included. As far
as the literature search found, this is the first natural reference for stored water that is:
- learned only from near-natural land, worldwide, and transferred to unseen places with the uncertainty
  of that transfer built into the ensemble;
- accepted only after passing calibration tests on regions locked in advance;
- used to attribute water loss drought by drought, globally, with a placebo that fixes its false-positive
  rate;
- published as an open catalogue of every drought, updated monthly;
- used to estimate, for every human-affected place, how long a policy must be observed before its effect
  on storage can be detected.

## Implications

- **Drought plans can separate the hazard from its management.** A drought's water loss is split into the
  part the weather explains and the part it does not, place by place, from observations.
- **Groundwater drawn during drought needs managing as a quantity.** Where water use is detected, it
  causes about two-thirds of the storage a drought removes, more than the weather itself.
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
4. **Attribution.** At human-affected places, each drought's observed fall is compared with its natural
   range.
5. **A placebo.** The same procedure runs on near-natural land, where it should find nothing.
6. **A catalogue.** Every drought, with the water removed by people and its uncertainty, is published and
   updated monthly.

**Unit of analysis.** JPL RL06.3 mascons (Wiese et al., 2023), the scale GRACE resolves, rather than the
0.5° grid on which they are distributed.

**Near-natural land.** A mascon counts as near-natural when, within 300 km (the distance over which GRACE
spreads a local signal), there is little irrigation, cropland, open water, permanent ice (screened at
500 km, since glaciers lose mass fast) or population, and the mascon is at least half land. Cropland
where rain cannot sustain a crop counts as irrigated: under 300 mm a year, or an aridity index under 0.2
(rainfall over Penman–Monteith evaporation, TerraClimate). Mascons near the 2004 Sumatra, 2010 Maule and
2011 Tōhoku earthquakes, and over the main regions of glacial rebound, are left out. 198 places qualify.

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

**The baseline passes five of seven tests on regions it was never tuned on. The two it misses both make
human effects harder to detect, not easier.**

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

**Test design.**
- 30% of 10° regions were fixed by a hash of their names and committed before the baseline methods
  existed. Development used the other 70%, with five-fold cross-validation by region.
- No training place lies within 500 km of a tested place.
- A synthetic world with spatially correlated, persistent errors, in which 30% of places are pumped in
  dry years, checks that the test can tell the difference. Pumped places fall below the natural trend
  range in every case and below the natural drought depth in 79%.

**What the two misses mean.** On the locked regions, observed amplitude falls below the natural range in
21% of places and observed droughts are shallower than it in 19%. The natural range is therefore slightly
too wide and too deep, which makes a drought harder to flag as deepened by water use. The placebo below
confirms that false flags stay rare. The rule set in advance is not met in full, and the attribution is
presented with that limitation.

**Why a hybrid.** Each method failed on its own in a way the other did not. A climate-only model of
gradient-boosted trees, with uncertainty from out-of-fold errors and Fourier surrogates (Schreiber and
Schmitz, 1996), missed slow change. The analogue responses captured slow change but overstated amplitude.
The LSTM captured drought depth and recovery but not slow change, and on its own is poorly calibrated on
the synthetic world (drought depth 0.56). The hybrid combines the two that complement each other.

**Corrections before the final run.** Review found that ERA5-Land rainfall had been read as daily rather
than monthly totals, which disabled the rule removing dry cropland from the near-natural set, and that a
Hargreaves aridity index ran about 30% high. Both were fixed, the near-natural set fell from 227 to 198
places, and the locked regions were scored again with no setting tuned in between.

**Detection at known depletion hotspots.** Medians across mascons with heavy irrigation in their
footprint:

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

## Attribution: how much deeper droughts went because of water use

### Method

**Places.** The baseline, trained on every near-natural place, is applied to human-affected places:
mascons where irrigation, or cropland too dry for rain-fed farming, covers at least 5% of the GRACE
footprint. Places whose record water use could not explain are left out: open water over more than 10% of
the mascon or its footprint (inland seas, large lakes, coasts, wetland deltas), and glacier ice over more
than 0.5% of the footprint.

**Droughts.** Droughts are dated from the natural baseline, not from the observations, so the observed
record cannot choose its own events: the driest climate-driven episodes, up to three per place and at
least three years apart. For each drought, the fall from the level two years before the minimum, and the
storage regained two years after it, are compared between the observed record and all 200 natural
histories. The human contribution is the difference, with a 90% range from the spread of natural
histories.

**Placebo.** The same procedure runs at 169 near-natural places (258 droughts), each scored by a baseline
trained without its region and without places within 500 km. It finds no effect: a median of −0.07 cm,
with the 90% range containing zero in 96% of droughts.

### Results

| | Human-affected (492 droughts, 277 places) | Placebo (258 droughts, 169 places) |
|---|---|---|
| Drought significantly deeper | 9.8% | 3.1% |
| Significantly less regained | 2.6% | 1.2% |
| Median human contribution to the fall, all droughts | −1.47 cm | −0.07 cm |
| Median human contribution, deepened droughts | −7.0 cm | |
| Median share of the observed fall caused by water use, deepened droughts | 67% (interquartile 59–75%) | |

**Spatial dependence.** Neighbouring mascons share one GRACE signal, so differences are tested by
resampling whole 10° regions: +6.7 points for deeper droughts (90% range +2.9 to +10.5), and +1.5 points
for reduced recovery (−0.3 to +3.1), which is not significant.

**Climate.** Human-affected places are drier than near-natural ones, so rates are compared within UNEP
aridity classes. Re-weighted to the placebo's climate mix, the human-affected rate is 9.6%.

| Aridity class (UNEP) | Human-affected | Placebo |
|---|---|---|
| Hyper-arid and arid | 10.5% (95 droughts) | 0.8% (118) |
| Semi-arid and dry sub-humid | 10.5% (191) | 0.0% (9) |
| Humid | 8.7% (206) | 5.3% (131) |

![Human-affected against placebo, by aridity class](outputs/results/figures/by_climate.png)

**Regions.** Shares rest on few droughts, so each carries a Wilson 90% range.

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

Baselines that learned GRACE only to December 2016 were scored on droughts whose minimum fell after it:
10.8% of 157 droughts deepened at human-affected places, against 2.6% of 114 in the placebo. The
difference is +8.1 points (90% range +3.5 to +13.0, resampling regions). The 2021–2022 drought was made
deeper at 3 of 7 places in Iran, 1 of 2 in the Tigris–Euphrates and 1 of 2 in the North China Plain.

### Sensitivity

- **Irrigation threshold.** At 5%, 10% and 20% irrigation or dry cropland, the share of deeper droughts is
  9.8%, 8.9% and 11.6%. It does not rise steadily with irrigated area.
- **Three-year windows.** Measured from three years before the minimum, the difference almost vanishes
  (5.4% against 4.6%). The human effect is clear within about two years of a drought's minimum; over
  longer windows the baseline's weaker slow variability widens the natural range.
- **Recovery.** The placebo shows that the analogue half of the ensemble under-predicts natural recovery
  (median +0.9 cm; +2.1 cm in humid and +3.6 cm in semi-arid places), so no recovery claim is made.

### Interpretation

Deepening concentrates where dry-climate irrigation draws on groundwater: Iraq, Iran, northwest India and
the High Plains. Surface-water and recharge-dominated systems show little or none: the Nile, the eastern
Indo-Gangetic plain, Mexico, the Murray–Darling. The share of deeper droughts barely changes with
irrigated area. What matters is how much water is drawn from storage while the drought lasts.

## Catalogue and monitoring

**Every drought at every human-affected place, from 2002 to the latest GRACE month, with the human
contribution and its uncertainty, rebuilt each month.** As far as could be found, no other open record
does this. The operational groundwater drought monitor in use today (University of Nebraska) represents
neither surface water nor human water use (Herbert and Döll, 2025).

- [`human_deepened_droughts.csv`](outputs/results/catalogue/human_deepened_droughts.csv): for each
  drought, the observed and natural fall, the human contribution in cm and km³ with its 90% range,
  whether the drought is significantly deeper, and the region, aridity class and irrigated share.
- [`current_state.csv`](outputs/results/catalogue/current_state.csv): for each place, the latest 12-month
  storage against the natural range for the same weather.
- [The dashboard](https://inesgas.github.io/the-missing-baseline/) maps the current state and shows each
  place's record against its natural range.

| Catalogue, 2002–2024 | |
|---|---|
| Human-affected places | 277 |
| Droughts | 492 |
| Significantly deeper | 48 |
| Water removed in those 48 droughts, beyond the natural fall | about 366 km³ (90% range 101–646) |
| Places below their natural range, August 2024 | 21 |
| Largest gaps below the natural range, August 2024 | Iran, about 72 km³; northwest India and Pakistan, about 65 km³ |

Volumes are the human contribution in cm multiplied by each mascon's land area. Because GRACE spreads
signal between neighbouring mascons, regional sums are indications, not exact budgets.

## How long before a policy shows from space

**A satellite can confirm that a groundwater policy worked only once its effect rises above the natural
variability of storage, and at most places that takes far longer than a policy cycle.** The departure of
observed storage from its natural range for the same weather is the noise any policy effect must exceed.
It is measured here at the 308 human-affected places that pass the attribution screen, in two ways:

- **Five-year windows, from the data.** At every start month from 2005 to 2019, the effect is the change
  in the departure's trend between the five years before and the five years after a one-year lag. A
  trend change counts as detected if it exceeds 95% of the changes found at start dates more than two
  years away, and the minimum detectable effect is the smallest change detected at 80% of start dates.
- **Years of observation needed, for any change.** The trend-detection relation for autocorrelated noise
  (Weatherhead et al., 1998), fitted to each place's monthly departure. At five years it ranks places as
  the data do (rank correlation 0.76) and agrees in size (median ratio 1.11).

![Years of observation needed before ending depletion becomes detectable](outputs/results/figures/detectability.png)

| | Median | Middle half |
|---|---|---|
| Smallest trend change detectable in five-year windows | 2.9 cm per year | 1.8–5.2 |
| Years needed to detect a change of 1 cm per year | 9.8 | 7.6–13.3 |
| Years needed to detect the end of depletion, at the 154 depleting places | 17.5 | 11.6–30.7 |

| Country (depleting places, where five or more) | Median years to detect the end of depletion | Fastest place |
|---|---|---|
| Iran (9) | 8.7 | 6.2 |
| Kazakhstan (9) | 10.7 | 6.6 |
| Mexico (5) | 13.4 | 10.5 |
| India (8) | 13.8 | 4.7 |
| China (17) | 15.4 | 6.9 |
| Russia (12) | 22.9 | 14.7 |
| United States (23) | 25.0 | 5.4 |
| Argentina (6) | 26.3 | 18.5 |
| Pakistan (5) | 32.9 | 10.6 |
| Brazil (6) | 37.7 | 15.9 |

Where depletion is fast and the natural range is narrow, as in Iran, northwest India and parts of
northern China, a policy's effect could be confirmed within a decade. Where depletion is slow against a
variable climate, as across much of the United States, Argentina and Brazil, it could not be confirmed within the 24 years the
satellite record now spans. The end of depletion is the largest effect a policy can have short of
recharge; smaller effects take longer, and halving the effect lengthens the time needed by about 60%.

For monitoring, reporting and verification of groundwater programmes, this sets a condition that comes
before any claim: the time needed to see the expected effect, at that place, should be computed when the
programme is designed. Per-place values are in
[`detectability.csv`](outputs/results/detectability.csv).

## Version 1.1: the result on new data to December 2025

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

Both versions pass five of seven properties. Drought depth, which v1.0 missed, now passes; the new miss
is on wet extremes, where observed peaks fall below the natural range at 13% of places. That widens the
range on the wet side and does not make droughts easier to flag. Development places: 148 (v1.0: 145).

| Attribution, two-year windows | v1.0 (to 2024) | v1.1 (to 2025) |
|---|---|---|
| Human-affected droughts | 492 | 548 |
| Significantly deeper | 9.8% | 10.6% |
| Placebo, significantly deeper | 3.1% | 2.3% |
| Difference, 90% range (10° regions resampled) | +6.7 (+2.9 to +10.5) | +8.2 (+4.1 to +12.5) |
| Significantly less regained | 2.6% | 4.0% |
| Median human contribution, all droughts | −1.47 cm | −1.24 cm |
| Median human contribution, deepened droughts | −7.0 cm | −6.7 cm |
| Three-year windows, deeper: human against placebo | 5.4% against 4.6% | 9.0% against 3.8% |

The longer record adds 56 droughts. The detection rate rises slightly, the placebo rate falls, and the
three-year windows now separate human-affected from near-natural droughts clearly, which v1.0 could not.
Results: `outputs/results_v1.1/`. The figures and the monthly catalogue above remain those of v1.0.

## Independent check against wells

**If the baseline splits storage correctly, wells should follow its human-caused remainder.** This was
tested against open well records under a plan written before any water level was opened
(`docs/well_check_plan.md`): 2003–2024, wells with at least eight annual values, places with at least
20 such wells, each well's Theil–Sen trend, and the median trend per place.

| Test | Result | Verdict |
|---|---|---|
| W1: well trends follow the human-caused storage trend (100 places, 62,099 wells) | Spearman 0.25 (90% range 0.10 to 0.42) | Supported |
| W2: they follow it more closely than raw storage | Raw storage 0.40; difference −0.15 (−0.21 to −0.08) | Not supported |
| W3: droughts deepened by water use show larger well declines | −0.41 m against −0.30 m (17 against 137 droughts); p = 0.33 | Not supported |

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
year: the place it marks as drawn down by water use is one where independent wells show a steady fall.
The storage trend covers the whole place, Syrian side included, while the wells sample only the Jordanian
part, so the two agree in direction but are not the same quantity. The one drought at this place
(minimum December 2021) was not significantly deepened, and the well index rose 0.67 m over it.

![Annual well index, Jordanian wells at place 997](outputs/well_check/jordan_997_well_index.png)

Results: `outputs/well_check/`. Well records: GROW (Bäthge et al., 2026) and the Global Groundwater
Monitoring Network dataset (IGRAC, 2026), both under CC BY 4.0.

## Drought, groundwater and adaptation governance

**Drought plans should treat groundwater drawn during drought as a managed quantity, not as a reserve
used without limit.** The deepening found here is storage taken out while a drought is under way. It is
largest where dry-climate irrigation turns to aquifers once surface water fails.

**Drought management.** The Integrated Drought Management Programme (WMO and GWP) rests on three pillars,
and the baseline adds a groundwater measure to each:
- **Monitoring and early warning:** observed storage against the natural range for the same climate,
  updated as GRACE-FO data arrive.
- **Vulnerability and impact assessment:** the share of each drought's storage loss that climate does
  not explain.
- **Mitigation and response:** drought stages that trigger limits on pumping when that share grows,
  rather than when rainfall alone is low.

**Aquifer type, more than irrigated area, shapes the response.** In Bangladesh, dry-season pumping draws
in monsoon recharge (the "Bengal Water Machine"; Shamsudduha et al., 2022), and drought deepening does
not appear. Irrigation in a dry climate over a slowly recharging aquifer deepens drought. The results
indicate, though from few events per class, that policies targeting irrigated hectares alone would miss
this distinction.

**Climate attribution and water-use attribution belong together.** World Weather Attribution (2023) found
that climate change made the 2020–2023 drought in Iraq, Syria and Iran more intense, mainly through heat.
This analysis finds that water use deepened the storage loss in parts of the same region. Adaptation
plans that treat the drought as purely climatic, or purely managerial, address only half of it.

**Reporting under the Paris Agreement.** The UAE Framework for Global Climate Resilience (decision
2/CMA.5) sets a target of significantly reducing climate-induced water scarcity. Among the Belém
Adaptation Indicators adopted at CMA 7 (2025), indicator 9a(a) measures water stress "accounting for
relevant climate hazard intensity and/or frequency", and 9a(d) the share of basins under adaptation plans.
A baseline that separates the climate hazard from water use is a direct, observation-based input to
9a(a), in national adaptation plans and transparency reports alike.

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

**"Water use" is broader than pumping.** At human-affected places, the attribution includes reservoir
operation and transfers between basins as well as abstraction. The results describe water management as
a whole, not the conduct of any one group of users.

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

- **The decision rule is not fully met.** On the locked regions, amplitude (0.77) and drought depth (0.81)
  fall short of 0.85, both in the conservative direction.
- **Decadal trends are not attributed.** The analysis uses changes within droughts, over two years, and
  the effect weakens over three-year windows.
- **No claim is made about recovery.** The baseline under-predicts natural recovery.
- **"Water use" includes all water management:** pumping, diversions and reservoir operation.
- **The irrigation map is static,** around 2010, so irrigation that started later is missed.
- **Wells confirm the direction, not the precision.** Well trends follow the human-caused storage trend
  across places, but not more closely than raw storage, and deepened droughts are not clearly visible in
  well records.
- **Resolution is coarse.** GRACE resolves about 300 km. Results describe regions, not wells or
  districts, are not a basis for licensing individual abstractions, and adding volumes over neighbouring
  mascons can count part of a signal twice.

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

Version 1.1 replaces two of these inputs and adds well records for the independent check:

| Dataset | Source | Use |
|---|---|---|
| GRACE/GRACE-FO JPL mascons RL06.3Mv04, CRI filtered, release GRCTellus.JPL.200204_202610 | NASA PO.DAAC (`TELLUS_GRAC-GRFO_MASCON_CRI_GRID_RL06.3_V4`) | Storage anomalies to October 2026 |
| TerraClimate, 1981–2025 (Abatzoglou et al., 2018) | Producer's server (Northwest Knowledge Network) | Second climate record, rebuilt from one version |
| GROW v1.0 (Bäthge et al., 2026), CC BY 4.0 | Zenodo, doi:10.5281/zenodo.15149480 | Well records outside Jordan |
| Global Groundwater Monitoring Network dataset v1.0 (IGRAC, 2026), records of the Jordan Ministry of Water and Irrigation, CC BY 4.0 | doi:10.58154/6Z0Y-DA34 | Well records in Jordan |

Mascon-level inputs derived from these are kept with the project, so every result can be recomputed
without Earth Engine. Those of version 1.1 are kept separately, with the comparisons against the Earth Engine
copies. GRACE data are provided by NASA JPL through the MEaSUREs program. ERA5-Land contains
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
