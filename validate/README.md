# validate

Checks written separately from the code under test. Nothing here imports `cenrecall` or `scripts/`.

- `validate_extension.py`: recomputes the cohort, the 371 eligible events, each event's recall in both arms, the control's alerts in all 69 countries, D, its interval and the decision from the raw outputs and the pinned inputs, then runs 11 planted corruptions. Needs numpy, so use the study's environment: `environment/.venv/bin/python validate/validate_extension.py` prints the record and ends with `checks 45 of 45 ok; corruptions rejected 11 of 11; passed True` on stderr. `--write` writes `results/extension-validation.json` once and refuses to overwrite it.
- `clean_rerun.sh`: `setup` copies the 20 sealed files and the seal into `private/clean-rerun/`, builds a new environment from `uv.lock` with the uv cache off and downloads the inputs again; `run` runs the tests and the sealed runner there with a stripped environment. It refuses to reuse an existing `private/clean-rerun/`.
- `compare_rerun.py`: compares the clean rerun with the first run under PROTOCOL.md's rerun tolerance and prints the result; `--write` writes `results/rerun.json` once.
