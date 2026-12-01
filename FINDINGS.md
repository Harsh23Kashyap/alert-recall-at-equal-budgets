# Findings

## Primary result

In 69 countries, CenAlert's alerts started within 6 days of 136 of 371 community-reported censorship events (36.7%). The plain trailing Z-score control, given CenAlert's alert count as its budget in each country, reached 119 of 371 (32.1%). It filled that budget in only 60 of the 69 countries, so it raised 698 alerts in all against CenAlert's 758.

Paired by event, 22 events were found only by CenAlert, 5 only by the control, 114 by both and 230 by neither. The primary endpoint is D = (22 - 5) / 371 = 0.0458, a gain of 4.6 percentage points, with a 95% interval of 0.0158 to 0.0772 from 10,000 bootstrap draws that resample the 69 countries (seed 20261201).

The decision rule fixed before the run returns "CenAlert higher". It applies three checks in this order, and the result clears each one:

- Chance floor. Rotating each country's alert starts inside its scoring period gives CenAlert an expected 14.6 recalled events (95th percentile 23). The observed 136 gives p = 1/10,001, under the 0.05 floor.
- Discordant floor. 27 events are discordant, against a floor of 10.
- Interval. The lower bound, 0.0158, is above 0.

Below either floor the result would have been inconclusive.

Evidence label: clean rerun. The run itself is actual local execution on this laptop; a separately written validator recomputed it, and a clean rerun in a fresh environment on the same laptop matched byte for byte. Nothing here is fresh reproduced.

Paper and inputs: CenAlert (Ortwein, Ablove, Huremagic, Chang, Fortuna and Ensafi, IEEE S&P 2026), artifact censoredplanet/cenalert-paper at 0d15bb2f (GPL-3.0). PROTOCOL.md was sealed at 2026-12-01T12:43:42+0530, before either detector ran on the 69 evaluation countries.

## The control beside it

| Measure | CenAlert | Plain trailing Z-score |
|---|---|---|
| Events with an alert start within 6 days | 136 of 371 (36.7%) | 119 of 371 (32.1%) |
| Events with an alert start within 1 day | 98 of 371 | 91 of 371 |
| Alerts raised | 758 | 698 |
| Alerts starting within 6 days of a community event | 114 of 758 (15.0%) | 105 of 698 (15.0%) |
| Recalled events expected under rotation (95th percentile) | 14.6 (23) | 13.7 (22) |
| Rotation p | 1/10,001 | 1/10,001 |

The control reads the same series with the same tuned window and z threshold, and its budget is CenAlert's alert count in each country. It keeps zero days and has no Croston routing, normality switch, winsorizing or imputation. It takes the alert runs with the highest peak z over the whole 14 years, so it picks its alerts with hindsight, while CenAlert decides day by day.

Exact McNemar p = 0.0015 on 22 against 5. This test ignores clustering by country; the country bootstrap above does not.

Sparse countries (zero share of scored days at least 0.5; 44 countries, 148 events) give D = 0.054, interval 0.015 to 0.097. Dense countries (25 countries, 223 events) give D = 0.040, interval 0.000 to 0.086. The sparse gain is larger, as the hypothesis predicted. The protocol reports the two subsets and does not test one against the other.

## What failed

- The size prediction missed. The hypothesis predicted D of at least 0.062, the projected minimum detectable difference, and the estimate of 0.046 is 1.6 percentage points short. The interval reaches 0.077, so 0.062 is not ruled out.
- The equal budget held in only 60 of 69 countries. In the other 9 the control found fewer qualifying alert runs than CenAlert's alert count: DZ 32 of 57, ES 13 of 18, ET 18 of 27, HK 10 of 11, IR 20 of 22, KG 4 of 6, NP 8 of 21, UG 4 of 6, VN 27 of 28. In all, the control raised 698 alerts against CenAlert's 758, 60 fewer, a shortfall the protocol's Control section says to report.

No detector run failed: 69 of 69 country subprocesses exited 0 and none timed out, so no amendment was needed.

## Post-hoc counts

These are not in the protocol and have no test and no interval. scripts/posthoc_descriptive.py computed them from events.json and countries.json (label actual local execution).

- In the 60 equal-budget countries both detectors raised 562 alerts. CenAlert recalled 106 of 322 events there and the control 92 (19 against 5 discordant, D = 0.043).
- The 9 shortfall countries have 49 events: 3 found only by CenAlert, 0 only by the control.
- Discordant events are in 15 of 69 countries. Venezuela has 6 of the 22 CenAlert-only events; without Venezuela, D = (16 - 5) / 330 = 0.033.

## Limits

- The endpoint scores against one incomplete list: the 399 community reports in events/custom/Community.csv (Access Now, Internet Society Pulse, OONI, NetBlocks), 371 of them eligible, without the authors' manual entries. A date match within 6 days shows timing, not cause.
- The gain comes from 27 of 371 discordant events (7.3%) in 15 countries, and 6 of the 22 CenAlert-only events are in Venezuela.
- The comparison is between whole detectors, so it cannot say which of CenAlert's steps produce the gain. The ablations that could are unrun.
- The control has one advantage and one handicap: its hindsight favors it, and its 60-alert shortfall favors CenAlert. In the 60 equal-budget countries the post-hoc gain is 0.043, against 0.046 overall, and that subset has no interval.
- The 15.0% share cannot be set against the paper's headline, 191 of 269 selected spikes explainable. It covers every alert (758 and 698) against community reports only, while the paper counts selected spikes and checked the ones with no community match by hand. The setups differ and the paper runs no plain-detector comparison, so nothing here contradicts it.
- Both detectors read the artifact's inputs as shipped: the stitched daily Google Trends series for the Virtual Private Network topic, 2011 to 2024 (5,114 days per country), with the authors' selected parameters for 72 countries, minus the 3 development countries (AZ, KZ, TM). The upstream detector is checked only by the development-slice fidelity test: AZ 2 and KZ 20 spikes, as in Figure 6, and 7 of 7 of the authors' top-100 dates for the three countries found exactly.
- The 6.2-point projection came from 2 discordant events out of 22 on the development slice, with an assumed design effect of 2. In the cohort, 27 of 371 events were discordant.
- The run and the clean rerun both used this laptop (Apple M4 Pro, CPython 3.12.13).

## Checks behind the numbers

- validate/validate_extension.py, which imports nothing from cenrecall or scripts/, recomputed the cohort, the 371 eligible events, each event's recall in both arms, the control's alerts in all 69 countries, D, its interval and the decision. 45 of 45 checks pass and 11 of 11 planted corruptions were rejected (results/extension-validation.json).
- For the clean rerun, a fresh virtual environment was built from uv.lock with the uv cache off, the inputs were downloaded again and checked against the 222 pinned hashes, and 17 tests passed. 69 of 69 spike files and summary.json, countries.json and events.json came out byte-identical (results/rerun.json, no differences).
- On the development slice (AZ, KZ and TM, kept out of the cohort), the replay of the shipped detector was within tolerance on all three fidelity checks (BASELINE_FIDELITY.md).

## Unrun

- IDEAS.md candidates 3 to 7: the zero-day and winsorizing ablations, a sweep of the matching window from 0 to 14 days, an alert-budget curve (0.5, 1 and 2 times CenAlert's count) and a replay of the NSGA-II tuning (pymoo is missing from the artifact's requirements.txt). No scripts exist for them, so there is no command yet.
- The manual checks behind the paper's 191 of 269 explainable spikes, 153 censorship events and 68 events missing from the community sources.
- Figure 2, Appendix A.1 and Section 7 of the paper, whose inputs are not in the repository.
- A fresh reproduction on another machine. From the package root, with the toolkit at ../../toolkit and neither results/extension nor results/extension-run.json present (the runner refuses to overwrite them): `uv python install 3.12`, `cd environment && uv sync --frozen --python 3.12 && cd ..`, `environment/.venv/bin/python scripts/fetch_inputs.py`, then `environment/.venv/bin/python scripts/run_extension.py` (setup as in environment/README.md).
