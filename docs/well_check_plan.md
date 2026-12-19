# Plan: independent check against wells (worldwide, with Jordan reported separately)

Dr. Ines Gasmi, 19 December 2026. Written and dated before any water-level value in the well records below
was opened. Only counts of wells per place and their first and last years had been examined.

## 1. Question

The Missing Baseline splits GRACE storage into a natural part, learned from near-natural places under the
same weather, and a human-caused remainder. If that split is right, independent well records should
follow the human-caused remainder: where it falls, water tables should fall, and the droughts it says
water use deepened should show larger well declines.

## 2. Literature (OpenAlex, title and abstract, 19 December 2026)

GRACE has often been compared with wells at single sites, including in Jordan (Amman-Zarqa basin, 2015;
Jordan-wide comparison, Hydrogeology Journal, 2016) and Morocco (2025). Felfelani et al. (2017) separated
natural and human-induced storage change with hydrological models. No study was found that checks a
weather-conditioned natural-baseline attribution against independent wells across many places in a
registered test. Searches: GRACE with wells and attribution (153 records), GRACE with natural variability
or counterfactuals and wells (70), GRACE and Jordan groundwater (7), multi-place GRACE-well trend
agreement (210).

## 3. Data

- **Storage.** The Missing Baseline (method as in v1.0, commit 06878fd) on the inputs of v1.1:
  `outputs/results_v1.1/human_envelopes.parquet` (monthly observed storage `obs` and natural median `q50`)
  and `outputs/results_v1.1/human_events.csv` (two-year windows).
- **Wells outside Jordan.** GROW v1.0 (Baethge et al. 2026, Scientific Data, doi:10.1038/s41597-026-06966-1;
  Zenodo 15149480), CC BY 4.0.
- **Wells in Jordan.** IGRAC Global Groundwater Monitoring Network dataset v1.0 (doi:10.58154/6Z0Y-DA34;
  Zenodo 21392678), contribution of the Ministry of Water and Irrigation, CC BY 4.0. Palestinian records
  in the same dataset fall mainly in place 996, which is not among the screened places, and are not used.
- **Places.** The human-affected places of the screened set that have envelopes in v1.1.

## 4. Measures

- **Years.** Calendar years 2003 to 2024.
- **Well values.** For each well, the annual median water level, expressed so that a rise is positive
  (minus the depth below ground, or the level above sea level). A well enters if it has at least 8 annual
  values in 2003-2024. Wells are assigned to places by the 0.5-degree place grid.
- **Place well trend.** The median over a place's wells of each well's Theil-Sen slope (metres per year).
  A place enters the worldwide test if it has at least 20 eligible wells.
- **Human-caused storage trend.** Theil-Sen slope of the annual mean of `obs − q50` (centimetres per year).
- **Raw storage trend.** Theil-Sen slope of the annual mean of `obs`.
- **Well index.** For each place, the annual median over its wells of each well's value minus that well's
  own 2003-2024 mean.

## 5. Tests (worldwide, Jordan excluded)

**W1 (primary).** Spearman correlation across places between the place well trend and the human-caused
storage trend. Supported if it is positive and its 90% interval (2,000 resamples of places) is above zero.

**W2 (secondary): does the natural baseline add information?** The difference between the W1 correlation
and the same correlation computed with the raw storage trend. Supported if the 90% interval of the
difference (same resamples) is above zero.

**W3 (secondary): deepened droughts.** For each drought in `human_events.csv` (two-year windows) at an
entered place, the change in the well index from two years before the year of its minimum to that year.
Droughts whose human contribution is significantly negative (`human_drop_hi < 0`) are compared with the
rest: supported if their well-index change is lower (one-sided Mann-Whitney test, p < 0.05). If fewer than
10 deepened droughts have well data, W3 is reported but not tested.

## 6. Jordan (place 997), reported separately

- The same measures, with places entered at 10 or more eligible wells.
- Reported: the place well trend with a 90% interval from resampling wells (2,000 times), the human-caused
  and raw storage trends, and whether their directions agree.
- The well-index change for each drought at place 997, marked deepened or not.
- No pass or fail: one place cannot test the method, but it shows how the attribution reads against MENA
  records.

## 7. Sensitivity (reported, never used to change a verdict)

Places entered at 10 or more wells; Pearson in place of Spearman; years 2005-2020.

## 8. Reporting

Every result is reported whatever its direction. Any published use of the well records cites GROW and the
GGMN dataset as their licences require.

**Implementation note, 19 December 2026.** The first run contained a coding error, not a change of plan:
wells whose original record is a level above sea level (11,698 in GROW) were not handled as section 4
requires. The code was corrected to apply the rule as written (minus the depth where a depth exists,
otherwise the level above sea level) and run again. The first run's results are kept in
`outputs/well_check/results_first_run.json` and both runs are reported.
