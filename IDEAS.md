# IDEAS: candidate extensions of CenAlert

All candidates run offline on the shipped series, parameters and event lists. None needs a new Google Trends download or any network measurement.

## Candidates

1. Equal-budget event recall against a plain detector (chosen). Run CenAlert as shipped, then a plain trailing Z-score over the same window with zeros kept and no Croston routing, normality switch, winsorizing or imputation, keeping per country the same number of alerts as CenAlert. Score both by the share of community events (Community.csv only, so the authors' post hoc manual entries are left out) with an alert start within 6 days. Cost: one detector pass per country, seconds each.
2. Chance floor for the 6-day date match. Rotate each country's spike starts by a random offset inside its scoring period, keeping count and spacing, and count matched events again; report observed matches against the rotation distribution. Cost: about 5,000 rotations per country, seconds. Kept as a secondary measure of candidate 1.
3. Zero-day ablation. Let the Z-score window include zero days (the paper states the non-zero rule only for the intermittency test) and count how many spikes and matched events change. Needs a patched copy of `detection.py`; GPL-3.0 allows that with notice.
4. Winsorizing ablation. Turn off the top 5% winsorizing applied when a window leaves the sparse regime and repeat the count. Same cost as candidate 3.
5. Matching-window sweep. Recompute matches for windows of 0 to 14 days against community events only, each with its rotation floor, to show how much of the explained count the choice of 6 days carries.
6. Alert-budget curve. Give the plain detector 0.5, 1 and 2 times CenAlert's alert count per country and trace recall against alerts, to see where CenAlert sits on the control's curve.
7. Tuning replay. Rerun NSGA-II with pymoo added to the environment and compare the selected parameters with the shipped ones. About 5,000 evaluations for each of 72 countries; the largest cost of the seven, and it tests the tuning rather than the detector.

## Novelty check

Searched on 2026-12-01 for about 10 minutes: Exa web search for Google Trends VPN spikes as a censorship signal, for detector comparisons against a rolling Z-score at equal alert budgets, and for censorship detection from Tor usage series; OpenAlex for works citing CenAlert.

- CenAlert (IEEE S&P 2026), https://censoredplanet.org/papers/cenalert.pdf: compares four detectors by agreement and alert rate (Table 1) and verifies spikes by date matching plus manual checks. No plain-detector control, no chance floor.
- OpenAlex record W7166842986, https://openalex.org/W7166842986: published 2026-05-18, cited by 0 works, so no later paper repeats candidate 1 or 2.
- Wright, Darer, Farnan, "On Identifying Anomalies in Tor Usage with Applications in Detecting Internet Censorship", WebSci 2018, https://arxiv.org/abs/1507.05819: rolling median and MAD on PCA residuals of per-country Tor usage, checked against a list of known Tor blocking events. Different signal, and no equal-budget comparison.
- Danezis, "An anomaly-based censorship-detection system for Tor", Tor tech report 2011-09-09, https://research.torproject.org/techreports/detector-2011-09-09.pdf: per-country usage ratios against global trends. No event-recall benchmark against a simpler detector.
- Wu and Keogh, "Current Time Series Anomaly Detection Benchmarks are Flawed and are Creating the Illusion of Progress", https://arxiv.org/abs/2009.13807: many benchmark problems fall to one-line detectors, so a plain trailing Z-score is the control a reviewer would ask for first.
- Scharwachter and Muller, "Statistical Evaluation of Anomaly Detectors for Sequences", https://arxiv.org/abs/2008.05788: precision and recall for sequence detectors need a null model, which is what candidate 2 supplies.

Result: I found no work that scores CenAlert, or any Google Trends spike detector, against independent event lists at an equal alert budget. This search was short and did not cover the ACM or IEEE libraries directly, so a missed paper is possible.

## Chosen hypothesis

Candidate 1, with candidate 2 as its chance floor.

Mechanism. The VPN series are sparse: on the development slice, 53% to 92% of days are zero. A plain trailing Z-score that keeps zeros gives an infinite or very large score to the first non-zero day after a run of zeros, and its baseline climbs during a long rise, so its alerts go to sparse noise and to repeats. CenAlert keeps only non-zero days in its window, sends sparse windows to Croston's method and rescales the window after a spike ends. If those steps work as designed, CenAlert spends its alerts on event-driven rises.

Prediction. With alert counts matched per country, CenAlert recalls more community events within 6 days than the control, by at least the projected minimum detectable difference (6.2 percentage points at 371 events, PROTOCOL.md), and the gap is larger in sparse countries (zero share 0.5 or more) than in dense ones.

Outcomes that can be told apart:

- CenAlert higher overall and the gap larger in sparse countries: supports the sparse-window mechanism.
- CenAlert higher overall but no larger gap in sparse countries: the benefit comes from elsewhere, for example the imputation step.
- Tie inside plus or minus 7 points: the machinery adds no event recall at equal alert volume.
- Control higher: the machinery costs recall at equal alert volume.
- CenAlert recall not above its rotation floor: date matching against these lists is too weak to compare detectors, and the comparison is reported as inconclusive.

Development-slice evidence, not a result: on AZ, KZ and TM (22 events, 41 alerts per detector) CenAlert recalled 8 events, the control 6, and rotation predicts 0.73 for either; 2 events were found only by CenAlert and none only by the control. These three countries are excluded from the evaluation cohort.
