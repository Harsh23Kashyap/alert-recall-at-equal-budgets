# BASELINE_FIDELITY: CenAlert Z-score replay on the development slice

Written 2026-12-01 before 12:29 IST, ahead of the baseline run (12:29 to 12:31 IST); `src/cenrecall/detect_one.py`, written after this file, is stamped 12:29:02. The Reported, Ours and Tolerance sections were not edited after the run; the Verdict section was added after it.

Baseline: the paper's chosen detector (Z-score with the Chebyshev switch, class `ChebyshevInequality` in `cenalert/lib/detection.py`) run with the shipped selected parameters on the shipped stitched series, for the development slice only.

Development slice: AZ (Azerbaijan), KZ (Kazakhstan), TM (Turkmenistan). Chosen because AZ and KZ have per-country counts in Figure 6 and all three have rows in the authors' shipped top-100 list, while together they hold only 22 of the 395 community events in countries with shipped parameters, which leaves 373 events for the evaluation cohort. These three countries are excluded from the evaluation cohort.

## Reported

- R1, spike counts per country (Figure 6, page 12, read from a 220 dpi crop): AZ 2 spikes (2 community known, 0 manually verified, 0 other, 0 unknown); KZ 20 spikes (6, 5, 1, 8). TM is not in Figure 6.
- R2, explainable spikes (Figure 6 and the Section 5.2 text "explainable spikes in ... Kazakhstan 12"): AZ 2 of 2, KZ 12 of 20.
- R3, top-100 spike dates from the authors' file `auxiliary_data/top_100_impact_events.csv` (the list behind Section 5.1 and Table 4): AZ 2020-09-27; KZ 2019-06-11 and 2022-01-04; TM 2016-06-25, 2020-04-06, 2021-01-05 and 2023-06-03. Seven dates in all.

## Ours

- Same inputs: `series/012t0g/<CC>.csv` and `parameters/chebyshev_selected/<CC>.json` from censoredplanet/cenalert-paper at 0d15bb2f, taken from the GitHub tarball with sha256 20bf28da04a52bd3af52b40ce2884e236c5c3c9d4c39d5a13c396e86ab9129d0.
- Same code: the detector class is imported from that tarball, not copied or edited. Python 3.12.13 with the exact pins of the repository's requirements.txt (environment/uv.lock).
- Differences: the parameters are read from the JSON lists directly, where `cenalert/run.py` expects pickles; the window is rounded with `round()` as `run.py` does. Date matching uses `cenalert.lib.event_match.match_all` against `events/by_country/<CC>.csv` with |proximity| <= 6 days, as `run.py` does; that file mixes community events with the authors' own manual entries (sources `CenAlert` and `Other`).
- Not replayed: the manual verification itself, the tuning step, and the stitching from raw downloads.
- A spike's date is its start date, the first day over threshold.

## Tolerance

Stated before running:

- T1: spike count within 1 of R1 for each of AZ and KZ.
- T2: at least 6 of the 7 R3 dates equal the start date of one of our spikes in that country; a start one day off counts as a miss but is listed.
- T3: explainable count by date matching within 1 of R2 for each of AZ and KZ.
- Verdict rule: all of T1 to T3 met means "within tolerance". Any miss is recorded here with the cause if found; the extension still compares detectors on our own replay, so a miss changes what the baseline may be called (a replay of the shipped artifact, not of the paper's numbers) but not the comparison design.

## Verdict

Added 2026-12-01 at about 12:38 IST, after the run. Within tolerance on all three checks.

Run: `cd toolkit && python3 -m prt heavy -- environment/.venv/bin/python scripts/run_baseline_dev.py` (absolute paths in the log), 12:29 to 12:31 IST, exit 0. Outputs in `results/baseline-dev/`: one gzip receipt per country, `progress.jsonl`, `spikes/<CC>.spikes.csv`, and `fidelity.json`, which the runner computed from the spike files.

| Check | Reported | Ours | Result |
|---|---|---|---|
| T1 spikes, AZ | 2 | 2 | met |
| T1 spikes, KZ | 20 | 20 | met |
| T2 top-100 start dates | 7 dates | 7 of 7 exact (AZ 1, KZ 2, TM 4) | met |
| T3 explainable by date, AZ | 2 of 2 | 2 of 2 | met |
| T3 explainable by date, KZ | 12 of 20 | 12 of 20 | met |

TM, which Figure 6 does not cover, gave 19 spikes, 1 of them within 6 days of an entry in its merged event list.

What this supports: the shipped detector, parameters and series reproduce the Figure 6 counts for AZ and KZ and the authors' top-100 dates for all three countries exactly, so the evaluation cohort can use the same replay as its CenAlert arm. What it does not support: the manual verification, the 269, 191, 153 and 68 totals, or any country outside the slice. Five of KZ's 20 spikes (all in 2016 to 2018) came from the Croston branch (score 0, positive residual); the comparison keeps them, because they are alerts the shipped system raises.

Exposure: AZ, KZ and TM outputs are now known; they stay out of the evaluation cohort (results/exposure-ledger.md).
