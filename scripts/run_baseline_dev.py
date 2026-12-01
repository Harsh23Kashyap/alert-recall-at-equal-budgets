"""Baseline replay on the development slice (AZ, KZ, TM): shipped detector, shipped parameters, one receipt per country.

Runs before the protocol seal, so it checks the pinned inputs but not the seal. It refuses to run if results/baseline-dev exists.
"""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
from cenrecall import fidelity, inputs  # noqa: E402

sys.path.insert(0, inputs.TOOLKIT)
from prt import integrity  # noqa: E402

CLEAN_ENV_KEYS = ("PATH", "HOME", "LANG", "TMPDIR")


def clean_env():
    env = {k: os.environ[k] for k in CLEAN_ENV_KEYS if k in os.environ}
    env["PYTHONHASHSEED"] = "0"
    env["PYTHONPATH"] = os.path.join(PKG, "src")
    return env


def main():
    problems = inputs.verify_inputs()
    if problems:
        sys.exit("input check failed: " + "; ".join(problems[:5]))
    run_dir = os.path.join(PKG, "results", "baseline-dev")
    os.makedirs(os.path.dirname(run_dir), exist_ok=True)
    os.mkdir(run_dir)
    spikes_dir = os.path.join(run_dir, "spikes")
    progress = os.path.join(run_dir, "progress.jsonl")
    for cc in inputs.DEV_SLICE:
        cmd = [inputs.VENV_PYTHON, "-m", "cenrecall.detect_one", "--country", cc, "--out", spikes_dir]
        receipt = integrity.run_with_receipt(
            cmd, os.path.join(run_dir, "receipts", f"{cc}.json.gz"), cwd=os.path.join(PKG, "src"), timeout=3600,
            env=clean_env(), inputs=[inputs.series_path(cc), inputs.params_path(cc)])
        integrity.append_progress(progress, {"country": cc, "returncode": receipt["returncode"],
                                             "seconds": receipt["seconds"], "at": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
        if receipt["returncode"] != 0:
            sys.exit(f"{cc} failed; receipt kept in {run_dir}/receipts")
    with integrity.open_new(os.path.join(run_dir, "fidelity.json")) as f:
        json.dump(fidelity.fidelity(spikes_dir), f, indent=1)
        f.write("\n")
    print(f"done: {run_dir}")


if __name__ == "__main__":
    main()
