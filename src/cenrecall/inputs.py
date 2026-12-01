"""Pinned inputs from censoredplanet/cenalert-paper at 0d15bb2f and the hash check that guards them."""
import hashlib
import json
import os

import polars as pl

PKG = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
COMMIT = "0d15bb2f4959da60e15be30906d2ba6a85779eeb"
TARBALL_URL = f"https://codeload.github.com/censoredplanet/cenalert-paper/tar.gz/{COMMIT}"
TARBALL_SHA256 = "20bf28da04a52bd3af52b40ce2884e236c5c3c9d4c39d5a13c396e86ab9129d0"
UPSTREAM = os.path.join(PKG, "private", "upstream", f"cenalert-paper-{COMMIT}")
HASHES = os.path.join(PKG, "environment", "inputs.sha256")
TOOLKIT = os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")
VENV_PYTHON = os.path.join(PKG, "environment", ".venv", "bin", "python")

DEV_SLICE = ("AZ", "KZ", "TM")
MATCH_DAYS = 6
SERIES_START = "2011-01-01"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def parameter_countries(upstream=UPSTREAM):
    folder = os.path.join(upstream, "parameters", "chebyshev_selected")
    # data.json sits beside the country files but matches no country code.
    return sorted(f[:-5] for f in os.listdir(folder) if f.endswith(".json") and f != "data.json")


def cohort(upstream=UPSTREAM):
    return [cc for cc in parameter_countries(upstream) if cc not in DEV_SLICE]


def input_files(upstream=UPSTREAM):
    rels = ["cenalert/__init__.py", "cenalert/lib/__init__.py", "cenalert/lib/detection.py",
            "cenalert/lib/event_match.py", "events/custom/Community.csv", "auxiliary_data/top_100_impact_events.csv"]
    for cc in parameter_countries(upstream):
        rels += [f"series/012t0g/{cc}.csv", f"parameters/chebyshev_selected/{cc}.json", f"events/by_country/{cc}.csv"]
    return rels


def write_hashes(upstream=UPSTREAM, out=HASHES):
    lines = [f"{sha256(os.path.join(upstream, rel))}  {rel}" for rel in input_files(upstream)]
    with open(out, "x") as f:
        f.write("\n".join(lines) + "\n")
    return len(lines)


def verify_inputs(upstream=UPSTREAM, hashes=HASHES):
    listed = {}
    with open(hashes) as f:
        for line in f:
            if line.strip():
                digest, rel = line.rstrip("\n").split("  ", 1)
                listed[rel] = digest
    problems = []
    for rel in input_files(upstream):
        path = os.path.join(upstream, rel)
        if rel not in listed:
            problems.append(f"not pinned: {rel}")
        elif not os.path.exists(path):
            problems.append(f"missing: {rel}")
        elif sha256(path) != listed[rel]:
            problems.append(f"changed: {rel}")
    return problems


def series_path(cc, upstream=UPSTREAM):
    return os.path.join(upstream, "series", "012t0g", f"{cc}.csv")


def params_path(cc, upstream=UPSTREAM):
    return os.path.join(upstream, "parameters", "chebyshev_selected", f"{cc}.json")


def load_series(cc, upstream=UPSTREAM):
    """Read exactly as cenalert/run.py does, so the detector sees the same frame."""
    return pl.read_csv(series_path(cc, upstream), try_parse_dates=True)


def load_params(cc, upstream=UPSTREAM):
    """[window, z, k, min_residual, efficiency], window rounded as cenalert/run.py does."""
    with open(params_path(cc, upstream)) as f:
        params = list(json.load(f))
    params[0] = round(params[0])
    return params


def load_community_events(cc, upstream=UPSTREAM):
    ev = pl.read_csv(os.path.join(upstream, "events", "custom", "Community.csv"), infer_schema_length=0)
    return ev.filter(pl.col("country_code") == cc).with_columns(pl.col("start_date").str.to_date())


def load_country_events(cc, upstream=UPSTREAM):
    """Community events plus the authors' manual entries, read as cenalert/run.py reads them."""
    return pl.read_csv(os.path.join(upstream, "events", "by_country", f"{cc}.csv"), try_parse_dates=True)
