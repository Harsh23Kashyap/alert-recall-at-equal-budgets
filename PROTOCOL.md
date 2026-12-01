# PROTOCOL: equal-budget event recall of CenAlert against a plain trailing Z-score

## Status at registration

UNRUN; locally frozen. Registered 2026-12-01 before any detector, control or recall computation on the evaluation cohort. The seal (`results/freeze.json`) hashes this file, the runner, the code it imports, the tests, the lockfiles and the input hash list. Only the development slice (AZ, KZ, TM) has been run (BASELINE_FIDELITY.md, `results/power-check-dev.json`, `results/exposure-ledger.md`).

## Question

When CenAlert and a plain trailing Z-score raise the same number of alerts in each country, which one has an alert start within 6 days of more independently reported censorship events?

## Hypothesis

CenAlert keeps only non-zero days in its window, sends sparse windows to Croston's method and rescales the window after each spike. A plain trailing Z-score that keeps zeros scores the first non-zero day after a run of zeros as infinite or very large and lets a long rise lift its own baseline. If CenAlert's steps work as designed, it spends its alerts on event-driven rises.

Prediction: CenAlert's community-event recall exceeds the control's by at least 6.2 percentage points (the projected minimum detectable difference), with a 95% interval above 0, and the difference is larger in sparse countries (zero share at least 0.5) than in dense ones.

## Data

All from censoredplanet/cenalert-paper at 0d15bb2f4959da60e15be30906d2ba6a85779eeb (GPL-3.0), tarball sha256 20bf28da04a52bd3af52b40ce2884e236c5c3c9d4c39d5a13c396e86ab9129d0, per-file sha256 in `environment/inputs.sha256` (222 files):

- `series/012t0g/<CC>.csv`: stitched daily Google Trends interest for the <Virtual Private Network> topic, 2011-01-01 to 2024-12-31, 5,114 days per country.
- `parameters/chebyshev_selected/<CC>.json`: the authors' selected parameters [window, z, k, min_residual, efficiency]; window rounded with `round()` as `cenalert/run.py` does.
- `events/custom/Community.csv`: 399 community-reported events (Access Now, Internet Society Pulse, OONI, NetBlocks), one row per distinct country and start date. The authors' manual entries (sources `CenAlert` and `Other`) are not in this file and are not used for the endpoint.
- `cenalert/lib/detection.py`: the detector, imported unchanged.

## Evaluation cohort

Rule, fixed now: every country with a shipped selected-parameter file (72, excluding the stray `data.json`), minus the development slice AZ, KZ and TM. That gives 69 countries. ER, KP, LR and ME have no parameters and are out.

Eligible events: Community.csv rows of a cohort country whose start date lies between the series date at index w (the country's rounded window, the first day either detector scores) and 2024-12-31, inclusive. Counted before the seal without running any method: 371 events, at least one in each of the 69 countries; 44 sparse countries hold 148 events and 25 dense countries hold 223.

Development slice used before the seal: AZ, KZ, TM (22 eligible events). Their results are not pooled with the cohort.

## Methods

- CenAlert arm: `ChebyshevInequality(*params).run(series)` then `.anomalies()` from the shipped `detection.py`, once per country in its own subprocess (`src/cenrecall/detect_one.py`), with one gzip receipt per country. Every spike counts as an alert, including those from the Croston branch. An alert's date is its start date.
- Control arm (`src/cenrecall/plain.py`): see Control.
- Recall (`src/cenrecall/recall.py`): an event is recalled by an arm when some alert start s of that arm in the same country has |s - e| <= 6 days, e being the event start. This is the paper's matching window (Section 4.2), applied in the other direction: from events to alerts.
- Runner: `scripts/run_extension.py` checks the seal and the input hashes, refuses to overwrite `results/extension/` or `results/extension-run.json`, runs the 69 countries in `inputs.cohort()` order (alphabetical), then writes `summary.json`, `countries.json` and `events.json` and finally `results/extension-run.json`.

## Control

The strongest equally informed control I can run on the same inputs: a plain trailing Z-score.

- z[t] = (x[t] - mean(x[t-w..t-1])) / std(x[t-w..t-1]), population std, zero days kept, w equal to the country's tuned CenAlert window. A flat window gives +inf when x[t] is above its mean and 0 otherwise.
- Alert runs: maximal runs of days with z >= the country's tuned z parameter.
- Budget: keep the N runs with the highest peak z, where N is CenAlert's alert count for that country; ties go to the higher peak value, then the earlier start. If fewer than N runs exist, all are kept and the shortfall is reported.
- Equal information: same series, same tuned window and threshold, same alert count. The control also gets one advantage CenAlert lacks: it picks its N alerts with hindsight over the whole 14 years, where CenAlert decides online. A CenAlert win is therefore conservative; a control win must be read with this advantage in mind.

## Primary endpoint

D = (events recalled only by CenAlert - events recalled only by the control) / eligible events, the paired difference in community-event recall, pooled over the cohort. The denominator is 371 when no country fails.

Numerical target for "CenAlert higher": the 95% interval excludes 0; the hypothesis predicts D >= 0.062.

## Analysis plan

- Independent unit: the country. Events are the measured items and are paired across the two arms; they cluster within countries (shared series, shared alerts).
- Interval: 95% percentile interval for D from 10,000 bootstrap draws that resample the 69 countries with replacement, recomputing D from summed counts each time.
- Seeds: one `numpy.random.default_rng(20261201)` generator, used in this order: the bootstrap for D, the CenAlert rotation draws, the control rotation draws, the sparse-subset bootstrap, the dense-subset bootstrap.
- Minimum detectable effect and sample size: from the development slice, 2 of 22 events were discordant (rate 0.091). With 371 events, two-sided alpha 0.05, power 0.8 and an assumed design effect of 2 for clustering, the projected minimum detectable difference is 6.2 percentage points (4.4 without clustering). The discordance rate from 22 events is uncertain (2 of 22); a higher rate in the cohort widens the interval.
- Discordant-pair floor: fewer than 10 discordant events in total makes the result inconclusive.
- Chance floor: for each arm, every rotation of its alert starts inside the country's scoring period (all offsets from 0 to the period length minus 1, keeping count and spacing) gives a recalled count; the pooled null draws one rotation per country, 10,000 times. If CenAlert's observed recalled count is not above its null with p < 0.05 (p = (1 + number of draws at or above the observed count) / 10,001), the primary result is inconclusive, because date matching against these lists would not carry enough information to rank detectors.
- Equivalence margin for a tie: plus or minus 0.07. A tie is declared when the whole interval lies strictly inside it.
- Decision rule, applied in this order by `recall.decide`: rotation floor not passed, inconclusive; fewer than 10 discordant events, inconclusive; interval lower bound above 0, CenAlert higher; upper bound below 0, control higher; interval inside plus or minus 0.07, tie; anything else, inconclusive.
- Exact McNemar test on the discordant counts is reported as a secondary check that ignores clustering.
- Design change made before the seal, after the development slice: the provisional margin was 0.05. The projected interval half-width at 371 events is about 0.043 under a design effect of 2, so a 0.05 margin could be met only by a point estimate within about 0.007 of zero. The margin was raised to 0.07, just above the projected minimum detectable difference. This changes only the split between "tie" and "inconclusive"; the rules for either arm being higher are unchanged.

## Secondary measures

All reported whatever the primary result:

- Recall of each arm (recalled events / 371) and the McNemar p-value.
- Expected recalled events under rotation for each arm, the 95th percentile of each pooled null, and each arm's null p-value.
- Recall within 1 day of the event start for each arm.
- Alerts within 6 days of any community event, per arm, out of the matched alert total (a precision proxy that ignores the authors' manual entries).
- D separately for sparse countries (zero share of scored days at least 0.5; 44 countries, 148 events) and dense countries (25, 223), each with its own country bootstrap interval. The hypothesis predicts a larger D in the sparse subset; the subsets are reported, not tested against each other.
- Per-country table: window, z, zero share, alert counts for both arms, events, hits.

## Costs

Projected, not measured: 5 to 12 minutes of wall time for 69 detector subprocesses on this laptop (4 to 10 s each on the development slice after the first), seconds for the rotations and bootstrap, under 50 MB of outputs. Run through `prt heavy`. No network access is needed once the inputs are extracted.

## Rerun tolerance

The detector, the control and every random draw are deterministic given the seed and the pinned environment. A clean rerun in a new directory must give byte-identical spike files for all 69 countries, identical integer counts (events, hits, discordant counts, alert counts), and floating-point summary values equal to within 1e-9. Any other difference is a non-match and is reported beside the affected numbers.

## Failure handling

- A country whose detector subprocess exits non-zero or times out (3,600 s) keeps its receipt and is listed in `failed_countries`; the analysis then runs on the remaining countries and the decision string says how many were left out.
- More than 5 failed countries: no analysis is written, `results/extension-run.json` records exit code 1 with the failures kept.
- A changed sealed file or input hash stops the runner before any work. Corrections go into `AMENDMENT-<n>.md` with a new run directory; the first run directory is never edited or deleted.

## Validation scope

A separate validator, written by a different agent, will recompute from the raw outputs (`results/extension/spikes/`, `events.json`) and `Community.csv`: the eligible event set, each event's recall for both arms, the discordant counts, D, and the control's alert selection for at least 5 countries, without importing `cenrecall`. It will also run corruption tests (for example, moving one alert by 7 days must flip that event's hit). It does not validate the upstream detector beyond the fidelity check on the development slice.

## Unrun

- The sealed extension run itself (`cd toolkit && python3 -m prt heavy -- <pkg>/environment/.venv/bin/python <pkg>/scripts/run_extension.py`).
- The validator and its corruption tests; the clean rerun.
- IDEAS.md candidates 3 to 7 (zero-day and winsorizing ablations, matching-window sweep, alert-budget curve, tuning replay).
- Figure 2, Appendix A.1 and Section 7 of the paper, whose inputs are not in the repository.
