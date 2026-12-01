# src/cenrecall

The study's own Python package. It is sealed: `results/freeze.json` holds its hashes, and the runners refuse to start if any file changed.

- `inputs.py`: pinned input paths, the cohort list, loaders for the series and parameters, and the hash check against `environment/inputs.sha256`.
- `detect_one.py`: runs the shipped CenAlert detector (`ChebyshevInequality`, imported from `private/upstream/` at run time) on one country and writes its spike file.
- `plain.py`: the control, a plain trailing Z-score with the same window and threshold, held to CenAlert's alert count per country.
- `recall.py`: event matching (an alert start within 6 days), the circular-shift chance floor, the paired counts, the country bootstrap and the exact McNemar test.
- `analysis.py`: per-country records and the summary: D, its interval, the sparse and dense subsets and the minimum detectable difference.
- `fidelity.py`: the development-slice fidelity checks against Figure 6 and the top-100 dates.

Use it through the scripts, from the package folder: `environment/.venv/bin/python scripts/run_extension.py` (see `scripts/README.md`); tests run with `PYTHONPATH=src`. Do not edit these files; a change needs an amendment and a new run directory (PROTOCOL.md).
