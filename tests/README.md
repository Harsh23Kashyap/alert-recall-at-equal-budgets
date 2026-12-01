# tests

17 pytest tests for the sealed code, run from the package folder:

```
PYTHONPATH=src environment/.venv/bin/python -m pytest -q tests
```

- `test_guards.py`: the runner refuses to start without the seal, with a changed sealed file or with existing results; `detect_one.py` refuses to overwrite a spike file; the pinned inputs and the 69-country cohort rule (skipped when `private/upstream/` is missing).
- `test_plain.py`: the control detector on small hand-made series.
- `test_recall.py`: the 6-day window, the circular shift, the seeded chance floor, the paired counts and McNemar, the country bootstrap, the decision rule and the minimum detectable difference.

Apart from the cohort test, the tests use small synthetic inputs.
