# FEASIBILITY

Checked 2026-12-01 on the laptop that will run the study: Apple M4 Pro, macOS 26.7.3, CPU only, about 51 GB free on the data volume at the start. The machine is shared; the load average was about 10 during the runs below.

## Tools and versions

- uv 0.11.31 (Homebrew). Python 3.12.13 from uv's managed interpreters.
- Python packages: the 40 exact pins of the artifact's requirements.txt (polars 1.32.2, numpy 2.2.6, scipy 1.15.3, statsforecast 2.0.2, scikit-learn 1.7.1, isotree 0.6.1.post8, numba 0.61.2 and the rest) plus pytest 8.3.3. pymoo is not installed, because tuning is not replayed.
- No Docker, no compiler step, no GPU, no paid service, no network access during runs.

## Install commands actually used

```
cd environment
uv lock --python ~/.local/share/uv/python/cpython-3.12-macos-aarch64-none/bin/python3.12   # 45 packages, 13.7 s
uv sync --frozen --python ~/.local/share/uv/python/cpython-3.12-macos-aarch64-none/bin/python3.12   # 1 min 44 s
uv export --frozen --format requirements-txt -o requirements.lock.txt
```

Lockfile hashes: `uv.lock` 16b06974614fa62057aea05a196dd90e33340c1808ff6f2f9a0365c3d3cdbee0; `requirements.lock.txt` b7d7d9b0a284e6093bb7349ee387b5eb686cba716613427292733d95c94033c1.

## Pinned inputs

- Repository: censoredplanet/cenalert-paper at 0d15bb2f4959da60e15be30906d2ba6a85779eeb, GPL-3.0, fetched as https://codeload.github.com/censoredplanet/cenalert-paper/tar.gz/0d15bb2f4959da60e15be30906d2ba6a85779eeb, 6,750,498 bytes, sha256 20bf28da04a52bd3af52b40ce2884e236c5c3c9d4c39d5a13c396e86ab9129d0 (7.5 s download). A partial git checkout of the same commit fetched one blob per request and had not finished after 10 minutes, so it was stopped and the tarball used instead.
- Extracted copy: `private/upstream/` (1,940 files, 20 MB). The tarball is also kept in the shared cache.
- `environment/inputs.sha256` pins 222 files: 4 code files from `cenalert/`, `events/custom/Community.csv`, `auxiliary_data/top_100_impact_events.csv`, and for each of 72 countries its series, selected parameters and merged event list (sha256 of that hash file: 14dfb5b1f991cca88f6636369fdb6609dc4001a4d9dbc59d1b927f118c1ec982). Every runner checks these before it starts.

## Preflight results

- Unit tests: `PYTHONPATH=src environment/.venv/bin/python -m pytest -q tests` gave 17 passed.
- Development-slice replay (`scripts/run_baseline_dev.py`, run through `prt heavy`): AZ 95.4 s, KZ 6.1 s, TM 4.4 s of wall time per subprocess, of which the detector loop itself took 2.5 s, 2.3 s and 1.8 s (receipts in `results/baseline-dev/receipts/`). The first call carries the import and compile cost.
- Power check on the slice (`scripts/power_check_dev.py`): 3.2 s.
- Projection for the sealed run, not measured: 69 countries at 4 to 10 s each after the first is about 5 to 12 minutes, plus a few seconds for the rotations and 10,000 bootstrap draws. Disk: under 50 MB of outputs.

## Not feasible here

- Figure 2, Appendix A.1 and Section 7: the inputs are not in the repository.
- Fresh Google Trends downloads: not needed, because the shipped series are the paper's own inputs; Google Trends' terms of use were not checked (SOURCES.md), so no download is planned.
- Tuning replay: needs pymoo and about 5,000 evaluations for each of 72 countries; left as unrun (IDEAS.md candidate 7).
