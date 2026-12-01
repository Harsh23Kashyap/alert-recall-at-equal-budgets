# Claims: study-010

Every sentence and number meant for the site or the email, with its evidence label and where to check it. `claims.json` holds the same entries in machine form; a number shown on the site must be in a claim's display values or in `website/claims-allow.txt`.

## C1

CenAlert's alerts started within 6 days of 136 of 371 community-reported censorship events in 69 countries, against 119 for a plain trailing Z-score: 4.6 percentage points more (95% interval 1.6 to 7.7); the Z-score was given CenAlert's alert count in each country as its budget and reached it in 60 of the 69 (698 alerts against CenAlert's 758).

- Label: clean rerun
- Evidence: `results/extension/summary.json#/countries`, `results/extension/summary.json#/cenalert_hits`, `results/extension/summary.json#/control_hits`, `results/extension/summary.json#/events`, `results/extension/summary.json#/recall_difference`, `results/extension/summary.json#/difference_ci95`, `results/extension/countries.json`, `results/posthoc-descriptive.json#/equal_budget/countries`, `results/extension/summary.json#/control_alerts`, `results/extension/summary.json#/cenalert_alerts`, `results/rerun.json#/matched`
- Display values: 69, 6, 136, 371, 119, 4.6, 95%, 1.6, 7.7, 60, 698, 758

## C2

CenAlert recalled 136 of 371 events (36.7%) and the plain trailing Z-score 119 of 371 (32.1%).

- Label: clean rerun
- Evidence: `results/extension/summary.json#/cenalert_recall`, `results/extension/summary.json#/control_recall`, `results/rerun.json#/matched`
- Display values: 136, 371, 36.7%, 119, 32.1%

## C3

22 events were found only by CenAlert, 5 only by the control, 114 by both and 230 by neither, so the paired difference is (22 - 5) / 371 = 0.0458, with a 95% country-bootstrap interval of 0.0158 to 0.0772 from 10,000 draws.

- Label: clean rerun
- Evidence: `results/extension/summary.json#/cenalert_only`, `results/extension/summary.json#/control_only`, `results/extension/summary.json#/difference_ci95`, `results/extension/summary.json#/boot_draws`, `results/posthoc-descriptive.json#/all`, `results/rerun.json#/matched`
- Display values: 22, 5, 114, 230, 371, 0.0458, 95%, 0.0158, 0.0772, 10,000

## C4

Under the decision rule fixed before the run, the result is "CenAlert higher": 27 discordant events clear the floor of 10, CenAlert's 136 recalled events clear a chance expectation of 14.6 (p = 1/10,001), and the interval's lower bound is above 0.

- Label: clean rerun
- Evidence: `results/extension/summary.json#/decision`, `results/extension/summary.json#/discordant_floor`, `results/extension/summary.json#/cenalert_chance_hits_expected`, `results/extension/summary.json#/cenalert_null_p`, `PROTOCOL.md`, `results/freeze.json`
- Display values: 27, 10, 136, 14.6, 1, 10,001, 0

## C5

The prediction was a gain of at least 6.2 percentage points; the estimate of 4.6 points falls short, though an interval reaching 7.7 does not rule 6.2 out.

- Label: clean rerun
- Evidence: `PROTOCOL.md`, `results/extension/summary.json#/recall_difference`, `results/extension/summary.json#/difference_ci95/1`
- Display values: 6.2, 4.6, 7.7

## C6

Exact McNemar p = 0.0015 on 22 against 5, a test that ignores clustering by country.

- Label: clean rerun
- Evidence: `results/extension/summary.json#/mcnemar_exact_p`
- Display values: 0.0015, 22, 5

## C7

Within 1 day of the event start, CenAlert found 98 of 371 events and the control 91.

- Label: clean rerun
- Evidence: `results/extension/summary.json#/cenalert_hits_1day`, `results/extension/summary.json#/control_hits_1day`
- Display values: 1, 98, 371, 91

## C8

Both detectors placed 15.0% of their alerts within 6 days of a community event (CenAlert 114 of 758, control 105 of 698); this covers every alert against community reports only, unlike the paper's count over 269 selected spikes, where spikes with no community match were also checked by hand.

- Label: clean rerun
- Evidence: `results/extension/summary.json#/cenalert_alerts_near_event`, `results/extension/summary.json#/control_alerts_near_event`, `results/extension/summary.json#/cenalert_alerts`, `results/extension/summary.json#/control_alerts`, `GAP.md`
- Display values: 15.0%, 6, 114, 758, 105, 698, 269

## C9

In 9 of 69 countries the control had fewer qualifying alert runs than CenAlert's count, so it raised 698 alerts in all against CenAlert's 758, 60 fewer.

- Label: clean rerun
- Evidence: `results/extension/countries.json`, `results/extension/summary.json#/control_alerts`, `results/extension/summary.json#/cenalert_alerts`, `results/posthoc-descriptive.json#/shortfall_countries`
- Display values: 9, 69, 698, 758, 60

## C10

In the 60 countries where both detectors raised the same 562 alerts, CenAlert recalled 106 of 322 events and the control 92, a post-hoc count with no test.

- Label: actual local execution
- Evidence: `results/posthoc-descriptive.json#/equal_budget`, `scripts/posthoc_descriptive.py`
- Display values: 60, 562, 106, 322, 92

## C11

Sparse countries (44 countries, 148 events) show a gain of 5.4 points (interval 1.5 to 9.7) and dense countries (25 countries, 223 events) 4.0 points (interval 0.0 to 8.6); the protocol reports the two subsets without testing one against the other.

- Label: clean rerun
- Evidence: `results/extension/summary.json#/sparse_difference`, `results/extension/summary.json#/sparse_difference_ci95`, `results/extension/summary.json#/dense_difference`, `results/extension/summary.json#/dense_difference_ci95`, `results/extension/summary.json#/sparse_countries`, `results/extension/summary.json#/dense_events`
- Display values: 44, 148, 5.4, 1.5, 9.7, 25, 223, 4.0, 0.0, 8.6

## C12

6 of the 22 events found only by CenAlert are in Venezuela; without Venezuela the gain is 3.3 points (16 against 5 of 330 events), a post-hoc count with no test.

- Label: actual local execution
- Evidence: `results/posthoc-descriptive.json#/cenalert_only_by_country/VE`, `results/posthoc-descriptive.json#/without_VE`, `scripts/posthoc_descriptive.py`
- Display values: 6, 22, 3.3, 16, 5, 330

## C13

On a development slice kept out of the evaluation (Azerbaijan, Kazakhstan and Turkmenistan), the replay of the shipped detector gave the paper's Figure 6 spike counts for Azerbaijan (2) and Kazakhstan (20) and 7 of 7 of the authors' top-100 spike dates in these three countries.

- Label: actual local execution
- Evidence: `BASELINE_FIDELITY.md`, `results/baseline-dev/fidelity.json`
- Display values: 6, 2, 20, 7, 100

## C14

A separately written validator recomputed every count and the decision from the raw outputs: 45 of 45 checks passed and 11 of 11 planted corruptions were rejected.

- Label: separately implemented local validation
- Evidence: `results/extension-validation.json#/passed`, `results/extension-validation.json#/checks`, `results/extension-validation.json#/corruption_tests`
- Display values: 45, 11

## C15

A clean rerun in a fresh environment reproduced all 69 spike files and the three result tables byte for byte.

- Label: clean rerun
- Evidence: `results/rerun.json#/matched`, `results/rerun.json#/spike_files_identical`, `results/rerun.json#/json_outputs_byte_identical`
- Display values: 69

## C16

An event counts as found when an alert starts within 6 days of it, scored against the 399 community reports shipped with the artifact (371 of them eligible); the authors' manual entries are left out, and a date match shows timing, not cause.

- Label: locally frozen
- Evidence: `PROTOCOL.md`, `results/freeze.json`, `results/extension-validation.json#/checks`
- Display values: 6, 399, 371

## C17

The control keeps zero days and has no Croston routing, normality switch, winsorizing or imputation, and it picks its alerts with hindsight over 14 years, while CenAlert decides day by day.

- Label: locally frozen
- Evidence: `PROTOCOL.md`, `results/freeze.json`
- Display values: 14

## C18

The paper (IEEE S&P 2026) reports 191 of 269 selected spikes as explainable, 153 of them as censorship events and 68 of those not reported by the community sources; this package did not replay the manual checks behind these totals.

- Label: unrun
- Evidence: `GAP.md`, `SOURCES.md`
- Display values: 2026, 191, 269, 153, 68

## C19

Not run: ablations of the zero-day and winsorizing rules, a sweep of the matching window from 0 to 14 days, an alert-budget curve, a replay of the tuning, and Figure 2, Appendix A.1 and Section 7 of the paper, whose inputs are not shipped.

- Label: unrun
- Evidence: `IDEAS.md`, `PROTOCOL.md`
- Display values: 0, 14, 2, 1, 7

## C20

Both detectors read the artifact's stitched daily Google Trends series for the Virtual Private Network topic, 2011 to 2024 (5,114 days per country), with the authors' selected parameters for 72 countries, minus the 3 development countries.

- Label: locally frozen
- Evidence: `PROTOCOL.md`, `environment/inputs.sha256`, `results/freeze.json`, `results/extension-validation.json#/checks`
- Display values: 2011, 2024, 5,114, 72, 3
