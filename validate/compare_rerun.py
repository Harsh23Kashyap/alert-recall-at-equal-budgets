"""Compare the clean rerun with the first run under PROTOCOL.md, Rerun tolerance, and write results/rerun.json once.

validate/clean_rerun.sh setup copies the 20 sealed files and the seal into private/clean-rerun/projects/study-010,
copies toolkit/prt to private/clean-rerun/toolkit (the runner finds the toolkit two levels above its package), installs
a new venv from uv.lock with the uv cache off and downloads and verifies the inputs again. validate/clean_rerun.sh run
runs the tests and then the sealed runner with only PATH, HOME, TMPDIR and LANG set. Rules: byte-identical
spike files for all 69 countries; identical integers, booleans and strings and floats within 1e-9 in summary.json,
countries.json and events.json; receipts, progress.jsonl and the runner record compared field by field without
their timings, with the rerun's package path mapped back to the first run's.

    python3 validate/compare_rerun.py           print the record
    python3 validate/compare_rerun.py --write   also write results/rerun.json (refuses to overwrite)
"""
import argparse
import gzip
import hashlib
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.join(PKG, "private", "clean-rerun")
COPY = os.path.join(ROOT, "projects", "study-010")
FIRST = os.path.join(PKG, "results", "extension")
SECOND = os.path.join(COPY, "results", "extension")
OUT = os.path.join(PKG, "results", "rerun.json")
FLOAT_TOL = 1e-9
TIMING_KEYS = {"seconds", "at", "started", "finished", "detect_seconds"}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def same_path(text):
    return text.replace(COPY, PKG) if isinstance(text, str) else text


def walk(a, b, path, diffs, skip=()):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k in skip:
                continue
            if k not in a or k not in b:
                diffs.append({"path": f"{path}.{k}", "first": a.get(k, "<absent>"), "rerun": b.get(k, "<absent>")})
            else:
                walk(a[k], b[k], f"{path}.{k}", diffs, skip)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            diffs.append({"path": f"{path}[len]", "first": len(a), "rerun": len(b)})
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, f"{path}[{i}]", diffs, skip)
    elif isinstance(a, float) or isinstance(b, float):
        if isinstance(a, bool) or isinstance(b, bool) or not isinstance(a, (int, float)) or not isinstance(b, (int, float)) \
                or abs(a - b) > FLOAT_TOL:
            diffs.append({"path": path, "first": a, "rerun": b})
    elif type(a) is not type(b) or a != b:
        diffs.append({"path": path, "first": a, "rerun": b})


def load_json(path):
    with open(path) as f:
        return json.load(f)


def receipt(path):
    with gzip.open(path) as f:
        r = json.load(f)
    try:
        r["stdout"] = json.loads(r["stdout"])
    except (ValueError, TypeError):
        pass
    r["cmd"] = [same_path(c) for c in r.get("cmd", [])]
    r["cwd"] = same_path(r.get("cwd"))
    r["input_sha256"] = {same_path(k): v for k, v in r.get("input_sha256", {}).items()}
    return r


def code_lines(path):
    with open(path) as f:
        return [x for x in f.read().splitlines() if not x.lstrip().startswith("#") or x.startswith("#!")]


def dists(venv):
    site = os.path.join(venv, "lib", "python3.12", "site-packages")
    return sorted(d[:-len(".dist-info")] for d in os.listdir(site) if d.endswith(".dist-info"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    diffs = []

    names1 = sorted(os.listdir(os.path.join(FIRST, "spikes")))
    names2 = sorted(os.listdir(os.path.join(SECOND, "spikes")))
    if names1 != names2:
        diffs.append({"path": "spikes/ file list", "first": names1, "rerun": names2})
    identical = 0
    for n in sorted(set(names1) & set(names2)):
        h1, h2 = sha256(os.path.join(FIRST, "spikes", n)), sha256(os.path.join(SECOND, "spikes", n))
        identical += h1 == h2
        if h1 != h2:
            diffs.append({"path": f"spikes/{n} sha256", "first": h1, "rerun": h2})

    byte_same = {}
    for name in ("summary.json", "countries.json", "events.json"):
        p1, p2 = os.path.join(FIRST, name), os.path.join(SECOND, name)
        byte_same[name] = sha256(p1) == sha256(p2)
        walk(load_json(p1), load_json(p2), name, diffs)

    r1 = sorted(os.listdir(os.path.join(FIRST, "receipts")))
    r2 = sorted(os.listdir(os.path.join(SECOND, "receipts")))
    if r1 != r2:
        diffs.append({"path": "receipts/ file list", "first": r1, "rerun": r2})
    for n in sorted(set(r1) & set(r2)):
        walk(receipt(os.path.join(FIRST, "receipts", n)), receipt(os.path.join(SECOND, "receipts", n)), f"receipts/{n}",
             diffs, skip=TIMING_KEYS)

    with open(os.path.join(FIRST, "progress.jsonl")) as f1, open(os.path.join(SECOND, "progress.jsonl")) as f2:
        walk([json.loads(x) for x in f1 if x.strip()], [json.loads(x) for x in f2 if x.strip()], "progress.jsonl", diffs,
             skip=TIMING_KEYS)
    run1 = load_json(os.path.join(PKG, "results", "extension-run.runner.json"))
    run2 = load_json(os.path.join(COPY, "results", "extension-run.json"))
    walk(run1, run2, "extension-run (runner record)", diffs, skip=TIMING_KEYS)

    d1 = dists(os.path.join(PKG, "environment", ".venv"))
    d2 = dists(os.path.join(COPY, "environment", ".venv"))
    if d1 != d2:
        diffs.append({"path": "environment: installed distributions", "first": d1, "rerun": d2})
    logs = os.path.join(ROOT, "logs")
    as_run, script = os.path.join(logs, "clean_rerun.as-run.sh"), os.path.join(PKG, "validate", "clean_rerun.sh")
    if code_lines(as_run) != code_lines(script):
        diffs.append({"path": "validate/clean_rerun.sh code lines", "first": "as run", "rerun": "changed since"})
    with open(os.path.join(logs, "uv-sync.log")) as f:
        uv_log = f.read()
    with open(os.path.join(logs, "tests.log")) as f:
        tests_tail = [x for x in f.read().splitlines() if x.strip()][-1]

    record = {
        "label": "clean rerun",
        "environment": ("fresh venv from environment/uv.lock with the uv cache disabled (UV_NO_CACHE=1, --no-cache), "
                        f"{len(d2)} distributions, the same name and version set as the first run's venv: {d1 == d2}; "
                        "fresh copy of the 20 sealed files and the seal with no __pycache__; inputs downloaded again "
                        "from codeload.github.com and checked against the pinned tarball sha256 and the 222 file "
                        "hashes; HOME and TMPDIR pointed at new empty directories; only PATH, HOME, TMPDIR and LANG "
                        "passed to the runner. Bytecode and numba caches made during the rerun are its own."),
        "python": uv_log.splitlines()[0].strip() if uv_log else "",
        "commands": [
            f"{PKG}/validate/clean_rerun.sh setup",
            f"cd {os.path.dirname(os.path.dirname(PKG))}/toolkit && python3 -m prt heavy -- /bin/bash {PKG}/validate/clean_rerun.sh run",
            f"cd {PKG} && python3 validate/compare_rerun.py --write",
        ],
        "rerun_dir": os.path.relpath(SECOND, PKG),
        "rerun_started": run2.get("started"), "rerun_finished": run2.get("finished"),
        "rerun_seal_check": open(os.path.join(logs, "check-seal.log")).read().strip(),
        "rerun_tests": tests_tail,
        "script_as_run": {"path": os.path.relpath(as_run, PKG), "sha256": sha256(as_run),
                          "note": "validate/clean_rerun.sh had its header comment cut to one line after the run; "
                                  f"non-comment lines identical to the copy kept as run: {code_lines(as_run) == code_lines(script)}"},
        "compared": [
            f"results/extension/spikes/*.spikes.csv: sha256 of {len(names1)} files",
            "results/extension/summary.json: every field",
            "results/extension/countries.json: every field of every row",
            "results/extension/events.json: every field of every row",
            "results/extension/receipts/*.json.gz: cmd, cwd (rerun path mapped to the first run's), returncode, "
            "timed_out, stdout fields, stderr, input_sha256",
            "results/extension/progress.jsonl: country order and returncode",
            "results/extension-run.runner.json against the rerun's results/extension-run.json: every field",
            "environment: installed distribution names and versions",
        ],
        "excluded_fields": ["timings: receipts.seconds, receipts.stdout.detect_seconds, progress.seconds, progress.at, "
                            "runner record started and finished"],
        "tolerances": {"spike files": "byte-identical", "integers, booleans, strings": "identical",
                       "floats": f"absolute difference at most {FLOAT_TOL}"},
        "spike_files_identical": f"{identical} of {len(names1)}",
        "json_outputs_byte_identical": byte_same,
        "matched": not diffs,
        "differences": diffs,
    }
    text = json.dumps(record, indent=1, default=str)
    if a.write:
        with open(OUT, "x") as f:
            f.write(text + "\n")
    print(text)
    return 0 if record["matched"] else 1


if __name__ == "__main__":
    sys.exit(main())
