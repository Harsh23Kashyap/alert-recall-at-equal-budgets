# CenAlert at equal alert budgets

[Study website](https://harsh23kashyap.github.io/alert-recall-at-equal-budgets/)

An independent study of CenAlert (Ortwein, Ablove, Huremagic, Chang, Fortuna and Ensafi, "CenAlert: Amplifying User Voices to Rally Censorship Investigation", IEEE S&P 2026), built on the authors' public artifact, censoredplanet/cenalert-paper at commit 0d15bb2f (GPL-3.0).

## Question

CenAlert flags spikes in daily Google Trends interest in VPNs as possible censorship events. Its detector is a trailing Z-score with Croston routing, a normality switch, winsorizing and post-spike imputation, and it leaves zero days out of the window. Held to the same number of alerts per country, do CenAlert's alerts start near more community-reported censorship events than a plain trailing Z-score on the same series?

## Finding

In 69 countries, CenAlert's alerts started within 6 days of 136 of 371 community-reported events (36.7%). The plain trailing Z-score control, given CenAlert's alert count in each country as its budget, reached 119 of 371 (32.1%). Paired by event, 22 events were found only by CenAlert and 5 only by the control, so D = (22 - 5) / 371 = 0.0458, with a 95% country-bootstrap interval of 0.0158 to 0.0772. The decision rule fixed before the run returns "CenAlert higher".

The prediction of a gain of at least 0.062 missed: the estimate is 1.6 percentage points short, although the interval does not exclude 0.062. The gain rests on 27 of 371 discordant events in 15 countries, 6 of the 22 CenAlert-only events are in Venezuela, and in 9 of 69 countries the control found fewer qualifying alerts than CenAlert's count (698 alerts against 758). Per alert, both detectors start near a community event 15.0% of the time (114 of 758 and 105 of 698). Details, the post-hoc counts and every limit are in `FINDINGS.md`; each claim and its evidence file are in `CLAIMS.md` and `claims.json`.

## What was reproduced, extended and built

- Reproduced: on a development slice of 3 countries (AZ, KZ, TM, kept out of the cohort), the shipped detector with the shipped parameters gave 2 and 20 spikes for AZ and KZ, as in the paper's Figure 6, and found 7 of 7 of the authors' top-100 dates for those countries (`BASELINE_FIDELITY.md`).
- Extended and measured: the equal-budget comparison above, specified and sealed in `PROTOCOL.md` before either detector ran on the 69 evaluation countries, then run once (`results/extension/`), recomputed by a separately written validator (`results/extension-validation.json`, 45 of 45 checks, 11 of 11 planted corruptions rejected) and rerun from scratch in a fresh environment (byte-identical outputs). The run records and receipts that hold local file paths (`results/extension-run.json`, `results/rerun.json`, the receipt files and `qa/export-check.log`) are left out of the public copy; the summaries, the run outputs and the validation record are included.
- Built: a static site with an event desk. Pick a country and one of its reported events (371 in all), read the evidence (the series around the date, the 13-day matching window, CenAlert's alert starts, both verdicts), compare it with a second event and download a case sheet that `website/tools/check_export.py` can check against the run outputs.

## Run it

From this folder, with the toolkit at `../../toolkit` (the runners import `prt.integrity` from it; this repository does not include it, so without it the runners stop at import), Python 3.12 through uv, and Node 20 or newer:

```
uv python install 3.12
cd environment && uv sync --frozen --python 3.12 && cd ..
environment/.venv/bin/python scripts/fetch_inputs.py
PYTHONPATH=src environment/.venv/bin/python -m pytest -q tests
PYTHONPATH=../../toolkit python3 -B -m prt check-seal .
environment/.venv/bin/python validate/validate_extension.py
cd website && npm ci && npm run build && npm run preview
```

`fetch_inputs.py` downloads the artifact at the pinned commit and checks it against `environment/inputs.sha256`. The validator prints its record and ends with `checks 45 of 45 ok`. The preview serves `website/dist/` on 127.0.0.1. The sealed run itself (`scripts/run_extension.py`, 8 to 17 minutes here) refuses to overwrite `results/extension/`; to run it again, use a fresh copy of the sealed files as `HANDOFF.md` describes. Each code folder has its own README.

## Evidence labels

- Primary result: actual local execution, then separately implemented local validation, then a clean rerun on the same laptop. Nothing here is fresh reproduced on another machine.
- Development-slice fidelity: actual local execution of the shipped detector, compared with the paper's Figure 6 and the authors' top-100 file.
- Post-hoc counts in `FINDINGS.md`: actual local execution, no test.
- Site: locally QA checked (41 of 41 checks on the last of 8 QA runs).
- Unrun: the ablations, the matching-window sweep, the alert-budget curve and the tuning replay in `IDEAS.md` (candidates 3 to 7), and the paper's manual verification.

## Limits

- The score uses one incomplete list, the 371 eligible community reports in `events/custom/Community.csv`, without the authors' manual entries. A date match within 6 days shows timing, not cause.
- The comparison is between whole detectors, so it cannot say which of CenAlert's steps produce the gain.
- The control picks its alerts with hindsight over all 14 years, which favors it; its 60-alert shortfall favors CenAlert.
- The 15.0% per-alert share is a different setup from the paper's 191 of 269 explainable spikes and is not compared with it.

## Licenses and credits

Our code and text are MIT (`LICENSE`). The artifact excerpts inside `website/public/data.json` and `website/dist/data.json` keep GPL-3.0, and the Chivo fonts are OFL-1.1. `DATA_AND_LICENSES.md` and `THIRD_PARTY_NOTICES.md` list every input and its license. The CenAlert method, data and detector are the authors' work.

Built by Harsh Kashyap. This is an independent study; it is not affiliated with or endorsed by the CenAlert authors, Censored Planet or the University of Michigan.
