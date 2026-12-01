"""Sealed extension run: CenAlert versus the plain trailing Z-score on the evaluation cohort (69 countries).

Refuses to start unless results/freeze.json exists and every sealed file is unchanged, the pinned inputs match
environment/inputs.sha256, and results/extension does not exist yet.
"""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
from cenrecall import analysis, inputs  # noqa: E402

sys.path.insert(0, inputs.TOOLKIT)
from prt import integrity  # noqa: E402

MARGIN = 0.07
MAX_FAILED_COUNTRIES = 5
CLEAN_ENV_KEYS = ("PATH", "HOME", "LANG", "TMPDIR")


def clean_env():
    env = {k: os.environ[k] for k in CLEAN_ENV_KEYS if k in os.environ}
    env["PYTHONHASHSEED"] = "0"
    env["PYTHONPATH"] = os.path.join(PKG, "src")
    return env


def preflight(pkg=PKG):
    run_dir = os.path.join(pkg, "results", "extension")
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        return ["no seal at results/freeze.json"]
    problems = [f"seal: {p}" for p in integrity.check_seal(pkg)]
    if os.path.exists(run_dir):
        problems.append(f"refusing to overwrite {run_dir}")
    if os.path.exists(os.path.join(pkg, "results", "extension-run.json")):
        problems.append("refusing to overwrite results/extension-run.json")
    return problems


def write_json(path, obj):
    with integrity.open_new(path) as f:
        json.dump(obj, f, indent=1, default=str)
        f.write("\n")


def main():
    problems = preflight() + inputs.verify_inputs()
    if problems:
        sys.exit("preflight failed: " + "; ".join(problems[:5]))
    run_dir = os.path.join(PKG, "results", "extension")
    os.mkdir(run_dir)
    spikes_dir = os.path.join(run_dir, "spikes")
    progress = os.path.join(run_dir, "progress.jsonl")
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    done, failed = [], []
    for cc in inputs.cohort():
        cmd = [inputs.VENV_PYTHON, "-m", "cenrecall.detect_one", "--country", cc, "--out", spikes_dir]
        receipt = integrity.run_with_receipt(
            cmd, os.path.join(run_dir, "receipts", f"{cc}.json.gz"), cwd=os.path.join(PKG, "src"), timeout=3600,
            env=clean_env(), inputs=[inputs.series_path(cc), inputs.params_path(cc)])
        integrity.append_progress(progress, {"country": cc, "returncode": receipt["returncode"],
                                             "seconds": receipt["seconds"], "at": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
        (done if receipt["returncode"] == 0 else failed).append(cc)
    outputs = ["results/extension/progress.jsonl"]
    exit_code = 0
    if len(failed) <= MAX_FAILED_COUNTRIES:
        summary, countries, events = analysis.analyze(spikes_dir, done, MARGIN)
        summary["failed_countries"] = failed
        if failed:
            summary["decision"] = f"{summary['decision']} (computed without {len(failed)} failed countries)"
        write_json(os.path.join(run_dir, "summary.json"), summary)
        write_json(os.path.join(run_dir, "countries.json"), countries)
        write_json(os.path.join(run_dir, "events.json"), events)
        outputs += ["results/extension/summary.json", "results/extension/countries.json", "results/extension/events.json"]
    else:
        exit_code = 1
    write_json(os.path.join(PKG, "results", "extension-run.json"), {
        "ran": True, "started": started, "finished": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "exit_code": exit_code,
        "failure_kept": bool(failed), "failed_countries": failed, "countries_run": done, "outputs": outputs,
    })
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
