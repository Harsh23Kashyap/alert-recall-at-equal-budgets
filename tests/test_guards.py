import importlib.util
import json
import os

import pytest

from cenrecall import detect_one, inputs

PKG = inputs.PKG


def load_runner():
    spec = importlib.util.spec_from_file_location("run_extension", os.path.join(PKG, "scripts", "run_extension.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_runner_refuses_without_seal(tmp_path):
    assert load_runner().preflight(str(tmp_path)) == ["no seal at results/freeze.json"]


def test_runner_refuses_changed_file_and_existing_results(tmp_path):
    (tmp_path / "results" / "extension").mkdir(parents=True)
    (tmp_path / "PROTOCOL.md").write_text("sealed text\n")
    seal = {"label": "protocol", "files": {"PROTOCOL.md": "0" * 64}}
    (tmp_path / "results" / "freeze.json").write_text(json.dumps(seal))
    problems = load_runner().preflight(str(tmp_path))
    assert "seal: changed: PROTOCOL.md" in problems
    assert any(p.startswith("refusing to overwrite") for p in problems)


def test_detect_one_refuses_to_overwrite(tmp_path):
    (tmp_path / "AZ.spikes.csv").write_text("kept\n")
    with pytest.raises(SystemExit):
        detect_one.main(["--country", "AZ", "--out", str(tmp_path)])
    assert (tmp_path / "AZ.spikes.csv").read_text() == "kept\n"


@pytest.mark.skipif(not os.path.isdir(inputs.UPSTREAM), reason="upstream tarball not extracted")
def test_pinned_inputs_and_cohort_rule():
    assert inputs.verify_inputs() == []
    countries = inputs.parameter_countries()
    assert len(countries) == 72
    cohort = inputs.cohort()
    assert len(cohort) == 69 and not set(cohort) & set(inputs.DEV_SLICE)
    assert isinstance(inputs.load_params("RU")[0], int)
