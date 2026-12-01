# Environment for study-010

Everything runs on CPU with free tools. Tested on an Apple M4 Pro Mac (macOS 26.7.3) on 2026-12-01.

## Pieces

- `pyproject.toml`: Python 3.12 and the 40 exact pins from requirements.txt of censoredplanet/cenalert-paper at 0d15bb2f, plus pytest 8.3.3.
- `uv.lock`: the resolved lock (45 packages). `requirements.lock.txt` is the same set exported for pip.
- `inputs.sha256`: sha256 of the 222 upstream files the runs read (detector code, event lists, the top-100 file, and the series, parameters and per-country event lists of 72 countries).

## Setup on a fresh machine

From the package root:

```
uv python install 3.12
cd environment && uv sync --frozen --python 3.12 && cd ..
environment/.venv/bin/python scripts/fetch_inputs.py
PYTHONPATH=src environment/.venv/bin/python -m pytest -q tests
```

`fetch_inputs.py` downloads https://codeload.github.com/censoredplanet/cenalert-paper/tar.gz/0d15bb2f4959da60e15be30906d2ba6a85779eeb (6,750,498 bytes), refuses it unless its sha256 is 20bf28da04a52bd3af52b40ce2884e236c5c3c9d4c39d5a13c396e86ab9129d0, extracts it into `private/upstream/`, and checks every file against `inputs.sha256`.

The runners import `prt.integrity` from `../../toolkit` (the study toolkit, which this repository does not include) for the seal check, receipts and write-once outputs; without it they stop at import.

## Runs

- `scripts/run_baseline_dev.py`: development-slice replay (AZ, KZ, TM), done before the seal.
- `scripts/power_check_dev.py`: discriminating-power check on the same slice.
- `scripts/run_extension.py`: the sealed run on 69 countries. It checks `results/freeze.json` and refuses to overwrite `results/extension/`.

Heavy runs on the shared laptop go through `cd ../../toolkit && python3 -m prt heavy -- <command>`.
