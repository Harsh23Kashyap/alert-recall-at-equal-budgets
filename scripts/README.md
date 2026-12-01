# scripts

Run every script from the package folder with the study's environment (`environment/.venv/bin/python`, built as in `environment/README.md`). The runners import `prt.integrity` from `../../toolkit`.

| Script | What it does | Sealed? |
|---|---|---|
| `fetch_inputs.py` | Downloads the cenalert-paper tarball at 0d15bb2f, checks its sha256, extracts it into `private/upstream/` and checks the 222 pinned file hashes. `--tarball PATH` uses a local copy. | yes |
| `pin_inputs.py` | Wrote `environment/inputs.sha256` once; refuses to replace it. | yes |
| `run_baseline_dev.py` | Development-slice replay (AZ, KZ, TM) into `results/baseline-dev/`; refuses to run if that folder exists. | yes |
| `power_check_dev.py` | Discriminating-power check on the same slice, into `results/power-check-dev*.json`. | yes |
| `run_extension.py` | The sealed run on 69 countries into `results/extension/` and `results/extension-run.json`. Checks the seal and the input hashes first and refuses to overwrite earlier outputs. About 8 to 17 minutes on the office laptop; run it through `prt heavy` there. | yes |
| `posthoc_descriptive.py` | Post-hoc counts (no test) from the run's outputs into `results/posthoc-descriptive.json`. | no |

A second run of `run_extension.py` needs a fresh copy of the package without `results/extension/` and `results/extension-run.json`; `HANDOFF.md` gives the commands.
