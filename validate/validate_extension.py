"""Independent validator for the sealed extension run (PROTOCOL.md, Validation scope).

Recomputes from the raw outputs in results/extension/ and the pinned upstream inputs only: the cohort and its
sparse and dense split, the eligible events, the control's alerts in all 69 countries, each event's recall in both
arms, the discordant counts, D and its interval, the rotation nulls, the McNemar p-value and the decision. Then it
plants corruptions in copies of the raw outputs and requires each copy to fail at least one check.
It does not import cenrecall.

From the package root:
    environment/.venv/bin/python validate/validate_extension.py           print the record
    environment/.venv/bin/python validate/validate_extension.py --write   also write results/extension-validation.json (once)
"""
import argparse
import copy
import csv
import datetime as dt
import gzip
import hashlib
import json
import math
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMMIT = "0d15bb2f4959da60e15be30906d2ba6a85779eeb"
UPSTREAM = os.path.join(PKG, "private", "upstream", f"cenalert-paper-{COMMIT}")
RUN = os.path.join(PKG, "results", "extension")
OUT = os.path.join(PKG, "results", "extension-validation.json")

# PROTOCOL.md (Evaluation cohort, Methods, Control, Analysis plan). The 6-day window is the paper's matching
# window (Section 4.2), applied from events to alerts.
DEV_SLICE = ("AZ", "KZ", "TM")
LAST_DAY = dt.date(2024, 12, 31)
MATCH_DAYS = 6
SEED = 20261201
DRAWS = 10_000
MARGIN = 0.07
DISCORDANT_FLOOR = 10
SPARSE_SHARE = 0.5
EXACT = 1e-12
# PROTOCOL.md fixes the seed and the order in which the draws use it, not the numpy calls. Random-draw outputs are
# therefore compared within Monte Carlo tolerances, except where a replay below reproduces them exactly.
TOL_CI = 0.003
TOL_SUBSET_CI = 0.005
TOL_NULL_95TH = 1.0
# The rotation expectation is a mean over every offset, so it is deterministic; PROTOCOL.md's float rule applies.
TOL_FLOAT = 1e-9

COUNTRY_KEYS = ["country", "window", "z", "days_scored", "zero_share", "cenalert_alerts", "control_alerts", "events",
                "cenalert_hits", "control_hits", "cenalert_hits_1day", "control_hits_1day",
                "cenalert_alerts_near_event", "control_alerts_near_event"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def day(text):
    return dt.date.fromisoformat(text[:10])


def rel(path):
    return os.path.relpath(path, PKG)


def read_pinned():
    pinned = {}
    with open(os.path.join(PKG, "environment", "inputs.sha256")) as f:
        for line in f:
            if line.strip():
                digest, name = line.rstrip("\n").split("  ", 1)
                pinned[name] = digest
    return pinned


def load_inputs():
    folder = os.path.join(UPSTREAM, "parameters", "chebyshev_selected")
    param_countries = sorted(f[:-5] for f in os.listdir(folder) if f.endswith(".json") and f != "data.json")
    cohort = [cc for cc in param_countries if cc not in DEV_SLICE]
    series, params = {}, {}
    for cc in cohort:
        with open(os.path.join(UPSTREAM, "series", "012t0g", f"{cc}.csv"), newline="") as f:
            rows = list(csv.DictReader(f))
        series[cc] = ([day(r["date"]) for r in rows], np.array([float(r["value"]) for r in rows]))
        with open(os.path.join(folder, f"{cc}.json")) as f:
            params[cc] = json.load(f)
    with open(os.path.join(UPSTREAM, "events", "custom", "Community.csv"), newline="") as f:
        community = list(csv.DictReader(f))
    return {"param_countries": param_countries, "cohort": cohort, "series": series, "params": params,
            "community": community}


def load_raw():
    raw = {"spikes": {}, "receipts": {}}
    for name in sorted(os.listdir(os.path.join(RUN, "spikes"))):
        with open(os.path.join(RUN, "spikes", name), newline="") as f:
            raw["spikes"][name.split(".")[0]] = list(csv.DictReader(f))
    for name in sorted(os.listdir(os.path.join(RUN, "receipts"))):
        with gzip.open(os.path.join(RUN, "receipts", name)) as f:
            raw["receipts"][name.split(".")[0]] = json.load(f)
    for key in ("events", "countries", "summary"):
        with open(os.path.join(RUN, f"{key}.json")) as f:
            raw[key] = json.load(f)
    with open(os.path.join(RUN, "progress.jsonl")) as f:
        raw["progress"] = [json.loads(line) for line in f if line.strip()]
    with open(os.path.join(PKG, "results", "extension-run.runner.json")) as f:
        raw["run"] = json.load(f)
    with open(os.path.join(PKG, "results", "extension-run.json")) as f:
        raw["run_record"] = json.load(f)
    return raw


def raw_input_hashes():
    paths = [os.path.join(RUN, f"{k}.json") for k in ("summary", "countries", "events")]
    paths += [os.path.join(RUN, "progress.jsonl"), os.path.join(PKG, "results", "extension-run.runner.json"),
              os.path.join(PKG, "results", "extension-run.json"), os.path.join(PKG, "results", "freeze.json"),
              os.path.join(PKG, "PROTOCOL.md"), os.path.join(PKG, "environment", "inputs.sha256"),
              os.path.join(UPSTREAM, "events", "custom", "Community.csv")]
    for sub in ("spikes", "receipts"):
        paths += [os.path.join(RUN, sub, n) for n in sorted(os.listdir(os.path.join(RUN, sub)))]
    return {rel(p): sha256(p) for p in paths}


def plain_z(x, w):
    """Trailing Z-score over x[t-w..t-1], population std, zeros kept; a flat window scores +inf above its mean, else 0."""
    windows = np.lib.stride_tricks.sliding_window_view(x, w)[:-1]
    mean = windows.mean(axis=1)
    std = windows.std(axis=1)
    cur = x[w:]
    z = np.zeros(len(cur))
    flat = std == 0
    z[~flat] = (cur[~flat] - mean[~flat]) / std[~flat]
    z[flat & (cur > mean)] = np.inf
    return z


def control_alerts(x, w, threshold, budget, z):
    """Start indices of the kept runs and the number of runs. Runs rank by peak z, then peak value, then start."""
    above = z >= threshold
    runs, i, n = [], 0, len(z)
    while i < n:
        if not above[i]:
            i += 1
            continue
        j = i
        while j + 1 < n and above[j + 1]:
            j += 1
        runs.append((float(z[i:j + 1].max()), float(x[w + i:w + j + 1].max()), w + i))
        i = j + 1
    runs.sort(key=lambda r: (-r[0], -r[1], r[2]))
    return sorted(r[2] for r in runs[:budget]), len(runs)


def recalled(alerts, events, days):
    a = np.array(alerts, dtype=np.int64)
    return [bool(len(a)) and bool(np.any(np.abs(a - e) <= days)) for e in events]


def rotation_table(alert_pos, event_pos, length):
    """Recalled-event count for each rotation offset 0..length-1 of the alert starts inside the scoring period."""
    counts = np.zeros(length, dtype=np.int64)
    if not alert_pos or not event_pos:
        return counts
    pos = (np.array(alert_pos)[None, :] + np.arange(length)[:, None]) % length
    for e in event_pos:
        counts += np.any(np.abs(pos - e) <= MATCH_DAYS, axis=1)
    return counts


def bootstrap_ci(rng, only_c, only_p, events):
    idx = rng.integers(0, len(events), size=(DRAWS, len(events)))
    d = (only_c[idx].sum(axis=1) - only_p[idx].sum(axis=1)) / events[idx].sum(axis=1)
    return [float(v) for v in np.percentile(d, [2.5, 97.5])]


def null_draws(rng, tables):
    total = np.zeros(DRAWS, dtype=np.int64)
    for t in tables:
        total += t[rng.integers(0, len(t), size=DRAWS)]
    return total


def mcnemar_exact(b, c):
    n, k = b + c, min(b, c)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def decide(null_p, discordant, lo, hi):
    if not null_p < 0.05:
        return "inconclusive"
    if discordant < DISCORDANT_FLOOR:
        return "inconclusive"
    if lo > 0:
        return "CenAlert higher"
    if hi < 0:
        return "control higher"
    if -MARGIN < lo and hi < MARGIN:
        return "tie"
    return "inconclusive"


def recompute(raw, inp, zcache):
    countries, events, extra = {}, [], {}
    community = [(r["country_code"], day(r["start_date"])) for r in inp["community"]]
    for cc in inp["cohort"]:
        dates, x = inp["series"][cc]
        window, threshold = round(inp["params"][cc][0]), inp["params"][cc][1]
        length = len(x) - window
        first = dates[window]
        index = {d: i for i, d in enumerate(dates)}
        eligible = sorted({d for c, d in community if c == cc and first <= d <= LAST_DAY})
        any_event = sorted({d for c, d in community if c == cc})
        c_days = [day(r["start"]) for r in raw["spikes"].get(cc, [])]
        outside = [str(d) for d in c_days if d not in index or index[d] < window]
        if cc not in zcache:
            zcache[cc] = plain_z(x, window)
        p_idx, runs = control_alerts(x, window, threshold, len(c_days), zcache[cc])
        p_days = [dates[i] for i in p_idx]
        ev_ord = [d.toordinal() for d in eligible]
        c_ord, p_ord = [d.toordinal() for d in c_days], [d.toordinal() for d in p_days]
        hc, hp = recalled(c_ord, ev_ord, MATCH_DAYS), recalled(p_ord, ev_ord, MATCH_DAYS)
        any_ord = [d.toordinal() for d in any_event]
        near_c = sum(recalled(any_ord, c_ord, MATCH_DAYS))
        near_p = sum(recalled(any_ord, p_ord, MATCH_DAYS))
        countries[cc] = {
            "country": cc, "window": window, "z": threshold, "days_scored": length,
            "zero_share": float(np.mean(x[window:] == 0)), "cenalert_alerts": len(c_days),
            "control_alerts": len(p_days), "events": len(eligible), "cenalert_hits": sum(hc), "control_hits": sum(hp),
            "cenalert_hits_1day": sum(recalled(c_ord, ev_ord, 1)), "control_hits_1day": sum(recalled(p_ord, ev_ord, 1)),
            "cenalert_alerts_near_event": near_c, "control_alerts_near_event": near_p}
        for d, a, b in zip(eligible, hc, hp):
            events.append({"country": cc, "event_start": str(d), "cenalert_hit": a, "control_hit": b})
        ev_pos = [index[d] - window for d in eligible]
        extra[cc] = {
            "runs": runs, "outside": outside,
            "near_eligible_only": (sum(recalled(ev_ord, c_ord, MATCH_DAYS)), sum(recalled(ev_ord, p_ord, MATCH_DAYS))),
            "rot_c": rotation_table([index[d] - window for d in c_days if d in index and index[d] >= window], ev_pos, length),
            "rot_p": rotation_table([i - window for i in p_idx], ev_pos, length)}
    return countries, events, extra


def summarize(countries, events, extra, cohort):
    rows = [countries[cc] for cc in cohort]
    col = lambda key: np.array([r[key] for r in rows], dtype=np.int64)  # noqa: E731
    by_cc = {cc: [e for e in events if e["country"] == cc] for cc in cohort}
    only_c = np.array([sum(e["cenalert_hit"] and not e["control_hit"] for e in by_cc[cc]) for cc in cohort])
    only_p = np.array([sum(e["control_hit"] and not e["cenalert_hit"] for e in by_cc[cc]) for cc in cohort])
    n_ev = col("events")
    total = int(n_ev.sum())
    b, c = int(only_c.sum()), int(only_p.sum())
    hc, hp = int(col("cenalert_hits").sum()), int(col("control_hits").sum())
    rng = np.random.default_rng(SEED)
    ci = bootstrap_ci(rng, only_c, only_p, n_ev)
    tables_c = [extra[cc]["rot_c"] for cc in cohort]
    tables_p = [extra[cc]["rot_p"] for cc in cohort]
    null_c, null_p = null_draws(rng, tables_c), null_draws(rng, tables_p)
    sparse = np.array([countries[cc]["zero_share"] >= SPARSE_SHARE for cc in cohort])
    subsets = {}
    for name, mask in (("sparse", sparse), ("dense", ~sparse)):
        subsets[name] = {"countries": int(mask.sum()), "events": int(n_ev[mask].sum()),
                         "difference": float((only_c[mask].sum() - only_p[mask].sum()) / n_ev[mask].sum()),
                         "ci": bootstrap_ci(rng, only_c[mask], only_p[mask], n_ev[mask])}
    p_null_c = (1 + int(np.sum(null_c >= hc))) / (DRAWS + 1)
    p_null_p = (1 + int(np.sum(null_p >= hp))) / (DRAWS + 1)
    return {
        "countries": len(rows), "countries_with_events": int(np.sum(n_ev > 0)), "events": total,
        "cenalert_alerts": int(col("cenalert_alerts").sum()), "control_alerts": int(col("control_alerts").sum()),
        "cenalert_hits": hc, "control_hits": hp, "cenalert_recall": hc / total, "control_recall": hp / total,
        "recall_difference": (b - c) / total, "difference_ci95": ci, "cenalert_only": b, "control_only": c,
        "mcnemar_exact_p": mcnemar_exact(b, c), "discordant_rate": (b + c) / total,
        "cenalert_chance_hits_expected": float(sum(t.mean() for t in tables_c)),
        "control_chance_hits_expected": float(sum(t.mean() for t in tables_p)),
        "cenalert_null_p": p_null_c, "control_null_p": p_null_p,
        "cenalert_null_95th": float(np.percentile(null_c, 95)), "control_null_95th": float(np.percentile(null_p, 95)),
        "cenalert_hits_1day": int(col("cenalert_hits_1day").sum()), "control_hits_1day": int(col("control_hits_1day").sum()),
        "cenalert_alerts_near_event": int(col("cenalert_alerts_near_event").sum()),
        "control_alerts_near_event": int(col("control_alerts_near_event").sum()),
        "margin": MARGIN, "discordant_floor": DISCORDANT_FLOOR, "seed": SEED, "boot_draws": DRAWS, "null_draws": DRAWS,
        "decision": decide(p_null_c, b + c, ci[0], ci[1]),
        "sparse_countries": subsets["sparse"]["countries"], "sparse_events": subsets["sparse"]["events"],
        "sparse_difference": subsets["sparse"]["difference"], "sparse_difference_ci95": subsets["sparse"]["ci"],
        "dense_countries": subsets["dense"]["countries"], "dense_events": subsets["dense"]["events"],
        "dense_difference": subsets["dense"]["difference"], "dense_difference_ci95": subsets["dense"]["ci"],
        "failed_countries": [], "_only_c": only_c, "_only_p": only_p, "_n_ev": n_ev}


def replay_main_ci(only_c, only_p, n_ev):
    """Three common ways to draw the country bootstrap from a fresh generator; returns the ones that give each CI."""
    out = {}
    rng = np.random.default_rng(SEED)
    out["one integers call of shape (draws, countries)"] = bootstrap_ci(rng, only_c, only_p, n_ev)
    rng = np.random.default_rng(SEED)
    d = []
    for _ in range(DRAWS):
        i = rng.integers(0, len(n_ev), size=len(n_ev))
        d.append((only_c[i].sum() - only_p[i].sum()) / n_ev[i].sum())
    out["one integers call per draw"] = [float(v) for v in np.percentile(d, [2.5, 97.5])]
    rng = np.random.default_rng(SEED)
    i = rng.choice(len(n_ev), size=(DRAWS, len(n_ev)), replace=True)
    out["one choice call of shape (draws, countries)"] = [
        float(v) for v in np.percentile((only_c[i].sum(1) - only_p[i].sum(1)) / n_ev[i].sum(1), [2.5, 97.5])]
    return out


class Checks:
    def __init__(self):
        self.items = []

    def add(self, name, ok, detail=""):
        self.items.append({"name": name, "ok": bool(ok), "detail": detail})

    def close(self, name, got, want, tol):
        ok = got is not None and want is not None and abs(got - want) <= tol
        same = ok and abs(got - want) <= EXACT
        self.add(name, ok, f"recomputed {got!r}, reported {want!r}, tolerance {tol}" + ("; equal to 1e-12" if same and tol > EXACT else ""))

    @property
    def ok(self):
        return all(c["ok"] for c in self.items)


def file_checks(checks, inp, raw):
    pinned = read_pinned()
    bad = [n for n, d in pinned.items() if not os.path.exists(os.path.join(UPSTREAM, n)) or sha256(os.path.join(UPSTREAM, n)) != d]
    checks.add("pinned upstream inputs match environment/inputs.sha256", not bad and len(pinned) == 222,
               f"{len(pinned) - len(bad)} of {len(pinned)} files match" + (f"; differ: {bad[:5]}" if bad else ""))
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        seal = json.load(f)["files"]
    changed = [n for n, d in seal.items() if not os.path.exists(os.path.join(PKG, n)) or sha256(os.path.join(PKG, n)) != d]
    checks.add("sealed protocol, runner and producer code unchanged (results/freeze.json)", not changed,
               f"{len(seal) - len(changed)} of {len(seal)} sealed files match" + (f"; changed: {changed}" if changed else ""))


def content_checks(checks, raw, inp, zcache):
    cohort = inp["cohort"]
    countries, events, extra = recompute(raw, inp, zcache)
    s = summarize(countries, events, extra, cohort)
    rep = raw["summary"]

    # Cohort, split and membership
    checks.add("cohort: parameter files minus AZ, KZ, TM, alphabetical",
               len(inp["param_countries"]) == 72 and len(cohort) == 69
               and [r.get("country") for r in raw["countries"]] == cohort and raw["run"].get("countries_run") == cohort
               and sorted(raw["spikes"]) == cohort and sorted(raw["receipts"]) == cohort
               and [p.get("country") for p in raw["progress"]] == cohort,
               f"{len(inp['param_countries'])} parameter files, {len(cohort)} cohort countries; countries.json, "
               f"countries_run, spike files, receipts and progress.jsonl all list the same {len(cohort)} in order")
    leaked = sorted({cc for cc in DEV_SLICE if cc in raw["spikes"] or cc in raw["receipts"]
                     or any(e.get("country") == cc for e in raw["events"]) or any(r.get("country") == cc for r in raw["countries"])})
    checks.add("development slice AZ, KZ, TM absent from every output", not leaked, f"present: {leaked}")
    pairs = [(r["country_code"], r["start_date"]) for r in inp["community"]]
    checks.add("Community.csv has one row per distinct country and start date", len(pairs) == len(set(pairs)) == 399,
               f"{len(pairs)} rows, {len(set(pairs))} distinct (country, start date) pairs")
    keys = [(e.get("country"), e.get("event_start")) for e in raw["events"]]
    want = [(e["country"], e["event_start"]) for e in events]
    checks.add("eligible event set: Community.csv rows of cohort countries from series index w to 2024-12-31",
               sorted(keys) == sorted(want) and len(keys) == len(set(keys)),
               f"recomputed {len(want)} events, events.json has {len(keys)} rows, {len(set(keys))} distinct; "
               f"missing {sorted(set(want) - set(keys))[:3]}, extra {sorted(set(keys) - set(want))[:3]}")
    checks.add("events.json rows in cohort order, start date ascending", keys == want, "positional comparison of keys")
    outside = {cc: extra[cc]["outside"] for cc in cohort if extra[cc]["outside"]}
    checks.add("every CenAlert alert starts inside its country's scoring period", not outside, f"outside: {outside}")

    # Per-event recall, both arms
    by_key = {(e.get("country"), e.get("event_start")): e for e in raw["events"]}
    wrong = [k for k, e in ((k, by_key.get(k)) for k in want) if e is None or
             (e.get("cenalert_hit"), e.get("control_hit")) != next((x["cenalert_hit"], x["control_hit"]) for x in events
                                                                   if (x["country"], x["event_start"]) == k)]
    checks.add("each event's recall recomputed for both arms (|alert start - event start| <= 6 days)", not wrong,
               f"{len(want) - len(wrong)} of {len(want)} events agree" + (f"; differ: {wrong[:5]}" if wrong else ""))

    # Per-country table
    rep_c = {r.get("country"): r for r in raw["countries"]}
    diffs = []
    for cc in cohort:
        r = rep_c.get(cc, {})
        if sorted(r) != sorted(COUNTRY_KEYS):
            diffs.append((cc, "keys"))
            continue
        for k in COUNTRY_KEYS:
            got, have = countries[cc][k], r[k]
            same = abs(got - have) <= EXACT if isinstance(got, float) else got == have
            if not same:
                diffs.append((cc, k, got, have))
    checks.add("per-country table recomputed (window, z, days scored, zero share, alerts, events, hits)", not diffs,
               f"{len(cohort)} countries x {len(COUNTRY_KEYS) - 1} fields" + (f"; differ: {diffs[:5]}" if diffs else ""))

    # Control selection, including the fewer-than-N branch
    short = {cc: (countries[cc]["control_alerts"], countries[cc]["cenalert_alerts"]) for cc in cohort
             if extra[cc]["runs"] < countries[cc]["cenalert_alerts"]}
    budget_ok = all(countries[cc]["control_alerts"] == min(extra[cc]["runs"], countries[cc]["cenalert_alerts"]) for cc in cohort)
    rep_short = {cc: (rep_c[cc]["control_alerts"], rep_c[cc]["cenalert_alerts"]) for cc in cohort
                 if cc in rep_c and rep_c[cc].get("control_alerts", 0) < rep_c[cc].get("cenalert_alerts", 0)}
    checks.add("control alert selection recomputed in all 69 countries (protocol asks for at least 5)",
               budget_ok and short == rep_short and all(countries[cc]["control_alerts"] == rep_c.get(cc, {}).get("control_alerts") for cc in cohort),
               f"budget N = CenAlert's alert count; fewer-than-N branch in {len(short)} countries: "
               + ", ".join(f"{cc} {a} of {b}" for cc, (a, b) in short.items()))

    # Rotation identity: offset 0 is the observed alignment
    rot_ok = all(extra[cc]["rot_c"][0] == countries[cc]["cenalert_hits"] and extra[cc]["rot_p"][0] == countries[cc]["control_hits"]
                 for cc in cohort)
    checks.add("rotation tables: offset 0 reproduces each country's observed hits", rot_ok, "69 countries, both arms")

    # Summary: integers exact, deterministic floats to 1e-12, random-draw outputs within stated tolerances
    ints = ["countries", "countries_with_events", "events", "cenalert_alerts", "control_alerts", "cenalert_hits",
            "control_hits", "cenalert_only", "control_only", "cenalert_hits_1day", "control_hits_1day",
            "cenalert_alerts_near_event", "control_alerts_near_event", "sparse_countries", "sparse_events",
            "dense_countries", "dense_events", "seed", "boot_draws", "null_draws", "discordant_floor"]
    bad = [(k, s[k], rep.get(k)) for k in ints if s[k] != rep.get(k)]
    checks.add("summary counts recomputed exactly", not bad, f"{len(ints) - len(bad)} of {len(ints)} counts agree" + (f"; differ: {bad}" if bad else ""))
    for k in ("recall_difference", "cenalert_recall", "control_recall", "discordant_rate", "mcnemar_exact_p",
              "sparse_difference", "dense_difference", "margin"):
        checks.close(f"summary {k}", s[k], rep.get(k), EXACT)
    checks.close("primary endpoint D = (CenAlert-only - control-only) / eligible events", (s["cenalert_only"] - s["control_only"]) / s["events"],
                 rep.get("recall_difference"), EXACT)
    for k in ("cenalert_chance_hits_expected", "control_chance_hits_expected"):
        checks.close(f"summary {k} (mean over all rotations)", s[k], rep.get(k), TOL_FLOAT)
    for k in ("cenalert_null_95th", "control_null_95th"):
        checks.close(f"summary {k} (own 10,000 null draws)", s[k], rep.get(k), TOL_NULL_95TH)
    for k in ("cenalert_null_p", "control_null_p"):
        checks.close(f"summary {k} (own 10,000 null draws)", s[k], rep.get(k), EXACT)
    rep_ci = rep.get("difference_ci95") or [None, None]
    replays = replay_main_ci(s["_only_c"], s["_only_p"], s["_n_ev"])
    exact = [name for name, ci in replays.items() if all(abs(a - b) <= EXACT for a, b in zip(ci, rep_ci) if b is not None) and None not in rep_ci]
    for i, side in enumerate(("lower", "upper")):
        checks.close(f"D interval {side} bound (own country bootstrap)", s["difference_ci95"][i], rep_ci[i], TOL_CI)
    for name in ("sparse", "dense"):
        rci = rep.get(f"{name}_difference_ci95") or [None, None]
        for i, side in enumerate(("lower", "upper")):
            checks.close(f"{name} D interval {side} bound (own country bootstrap)", s[f"{name}_difference_ci95"][i], rci[i], TOL_SUBSET_CI)
    checks.add("decision recomputed from the protocol's ordered rules", s["decision"] == rep.get("decision"),
               f"recomputed '{s['decision']}', reported '{rep.get('decision')}'")
    checks.add("no failed countries", rep.get("failed_countries") == [] and raw["run"].get("failed_countries") == []
               and raw["run"].get("exit_code") == 0, f"runner exit {raw['run'].get('exit_code')}")
    rr = raw["run_record"]
    runner_sha = sha256(os.path.join(PKG, "results", "extension-run.runner.json"))
    pr = rr.get("primary_result", {})
    record_ok = (rr.get("runner_record", {}).get("sha256") == runner_sha
                 and all(rr.get(k) == v for k, v in raw["run"].items() if k != "outputs")
                 and set(raw["run"]["outputs"]) <= set(rr.get("outputs", []))
                 and all(os.path.exists(os.path.join(PKG, o)) for o in rr.get("outputs", []))
                 and rr.get("receipts") == len(raw["receipts"]) == len(cohort)
                 and all(pr.get(k) == rep.get(k) for k in pr) and len(pr) > 0)
    checks.add("results/extension-run.json repeats the runner record (sha256 kept), lists existing outputs, copies summary.json",
               record_ok, f"runner record sha256 {runner_sha[:12]}; {len(rr.get('outputs', []))} outputs, "
               f"{rr.get('receipts')} receipts; {len(pr)} primary_result fields compared")

    # Identities across files
    flags_c = sum(bool(e.get("cenalert_hit")) for e in raw["events"])
    flags_p = sum(bool(e.get("control_hit")) for e in raw["events"])
    both = sum(bool(e.get("cenalert_hit")) and bool(e.get("control_hit")) for e in raw["events"])
    sums = {k: sum(r.get(k, 0) for r in raw["countries"]) for k in ints if k in COUNTRY_KEYS}
    ident = [
        ("events.json flags sum to the reported hits", flags_c == rep.get("cenalert_hits") and flags_p == rep.get("control_hits")),
        ("hits = both + only, per arm", rep.get("cenalert_hits") == both + rep.get("cenalert_only", -1)
         and rep.get("control_hits") == both + rep.get("control_only", -1)),
        ("recall difference equals D", abs(rep.get("cenalert_recall", 0) - rep.get("control_recall", 0) - rep.get("recall_difference", 1)) <= EXACT),
        ("summary totals equal the sums over countries.json", all(sums[k] == rep.get(k) for k in sums)),
        ("events.json rows equal the summary event count", len(raw["events"]) == rep.get("events")),
        ("sparse plus dense equals the cohort", rep.get("sparse_countries", 0) + rep.get("dense_countries", 0) == rep.get("countries")
         and rep.get("sparse_events", 0) + rep.get("dense_events", 0) == rep.get("events")),
        ("control never exceeds CenAlert's budget", all(r.get("control_alerts", 0) <= r.get("cenalert_alerts", 0) for r in raw["countries"])),
    ]
    for name, ok in ident:
        checks.add(f"identity: {name}", ok)

    # Receipts tie each spike file to an exit-0 detector call on the pinned inputs
    pinned = read_pinned()
    bad_r = []
    for cc in cohort:
        r = raw["receipts"].get(cc)
        if r is None:
            bad_r.append((cc, "missing"))
            continue
        try:
            n_spikes = json.loads(r["stdout"])["spikes"]
        except (ValueError, KeyError, TypeError):
            n_spikes = None
        ins = {p.split(f"cenalert-paper-{COMMIT}/", 1)[-1]: d for p, d in r.get("input_sha256", {}).items()}
        if r.get("returncode") != 0 or r.get("timed_out") or r.get("stderr") or n_spikes != len(raw["spikes"].get(cc, [])) \
                or ins != {f"series/012t0g/{cc}.csv": pinned.get(f"series/012t0g/{cc}.csv"),
                           f"parameters/chebyshev_selected/{cc}.json": pinned.get(f"parameters/chebyshev_selected/{cc}.json")}:
            bad_r.append((cc, r.get("returncode"), n_spikes, len(raw["spikes"].get(cc, []))))
    checks.add("receipts: exit 0, no stderr, pinned input hashes, spike count equals the spike file", not bad_r,
               f"{len(cohort) - len(bad_r)} of {len(cohort)} receipts agree" + (f"; differ: {bad_r[:5]}" if bad_r else ""))
    return s, countries, events, extra, replays, exact


def corruptions(raw):
    """Each entry: name, function that edits a deep copy of the raw outputs in place."""
    ev = raw["events"]
    hit_i = next(i for i, e in enumerate(ev) if e["cenalert_hit"] and not e["control_hit"])

    def shift_flags(r):
        flags = [e["cenalert_hit"] for e in r["events"]]
        for e, f in zip(r["events"], flags[-1:] + flags[:-1]):
            e["cenalert_hit"] = f

    def swap_spike_files(r):
        a, b = next((a, b) for a in r["spikes"] for b in r["spikes"] if len(r["spikes"][a]) != len(r["spikes"][b]))
        r["spikes"][a], r["spikes"][b] = r["spikes"][b], r["spikes"][a]

    def move_alert(r):
        # An event recalled by exactly one CenAlert alert that starts on or after it: +7 days puts it 7 or more days away.
        for e in r["events"]:
            if not e["cenalert_hit"]:
                continue
            ed = day(e["event_start"])
            rows = r["spikes"][e["country"]]
            near = [x for x in rows if abs((day(x["start"]) - ed).days) <= MATCH_DAYS]
            if len(near) == 1 and day(near[0]["start"]) >= ed:
                near[0]["start"] = str(day(near[0]["start"]) + dt.timedelta(days=7))
                r["_moved"] = (e["country"], e["event_start"])
                return
        raise RuntimeError("no single-alert hit to move")

    def nudge_d(r):
        r["summary"]["recall_difference"] += 0.001

    def fill_shortfall(r):
        row = next(x for x in r["countries"] if x["control_alerts"] < x["cenalert_alerts"])
        r["summary"]["control_alerts"] += row["cenalert_alerts"] - row["control_alerts"]
        row["control_alerts"] = row["cenalert_alerts"]

    def drop_event(r):
        e = r["events"].pop(next(i for i, x in enumerate(r["events"]) if not x["cenalert_hit"] and not x["control_hit"]))
        row = next(x for x in r["countries"] if x["country"] == e["country"])
        row["events"] -= 1
        s = r["summary"]
        s["events"] -= 1
        s["cenalert_recall"], s["control_recall"] = s["cenalert_hits"] / s["events"], s["control_hits"] / s["events"]
        s["recall_difference"] = (s["cenalert_only"] - s["control_only"]) / s["events"]

    def add_dev_country(r):
        r["countries"].append(dict(r["countries"][0], country="AZ"))

    def flip_consistently(r):
        e = r["events"][hit_i]
        e["cenalert_hit"] = False
        row = next(x for x in r["countries"] if x["country"] == e["country"])
        row["cenalert_hits"] -= 1
        s = r["summary"]
        s["cenalert_hits"] -= 1
        s["cenalert_only"] -= 1
        s["cenalert_recall"] = s["cenalert_hits"] / s["events"]
        s["recall_difference"] = (s["cenalert_only"] - s["control_only"]) / s["events"]
        s["discordant_rate"] = (s["cenalert_only"] + s["control_only"]) / s["events"]

    def flip_control_flag(r):
        e = next(x for x in r["events"] if not x["control_hit"])
        e["control_hit"] = True

    def flip_decision(r):
        r["summary"]["decision"] = "tie"

    def relabel_sparse(r):
        row = next(x for x in r["countries"] if x["zero_share"] >= SPARSE_SHARE)
        row["zero_share"] = 0.49
        s = r["summary"]
        s["sparse_countries"] -= 1
        s["dense_countries"] += 1
        s["sparse_events"] -= row["events"]
        s["dense_events"] += row["events"]

    return [
        ("reorder: CenAlert hit flags shifted one row against the event keys (totals unchanged)", shift_flags),
        ("reorder: spike files of two countries swapped", swap_spike_files),
        ("score change: one recalling CenAlert alert moved 7 days later", move_alert),
        ("score change: summary D raised by 0.001", nudge_d),
        ("score change: control alert count of a shortfall country raised to CenAlert's budget", fill_shortfall),
        ("membership change: one unrecalled eligible event dropped, counts and D adjusted to match", drop_event),
        ("membership change: development-slice country AZ added to countries.json", add_dev_country),
        ("label flip: one CenAlert-only hit flipped to a miss, every count and D adjusted to match", flip_consistently),
        ("label flip: one control miss flipped to a hit", flip_control_flag),
        ("label flip: decision changed from 'CenAlert higher' to 'tie'", flip_decision),
        ("label flip: one sparse country relabelled dense, split counts adjusted to match", relabel_sparse),
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true", help=f"write {rel(OUT)}; refuses to overwrite")
    a = ap.parse_args()
    inp, raw = load_inputs(), load_raw()
    zcache = {}
    checks = Checks()
    file_checks(checks, inp, raw)
    s, countries, events, extra, replays, exact = content_checks(checks, raw, inp, zcache)

    tests = []
    for name, edit in corruptions(raw):
        bad = copy.deepcopy(raw)
        edit(bad)
        c = Checks()
        content_checks(c, bad, inp, zcache)
        failed = [x["name"] for x in c.items if not x["ok"]]
        test = {"name": name, "rejected": bool(failed), "failed_checks": failed}
        if "_moved" in bad:
            cc, start = bad["_moved"]
            after = next(e for e in recompute(bad, inp, zcache)[1] if (e["country"], e["event_start"]) == (cc, start))
            test["detail"] = f"event {cc} {start}: CenAlert hit recomputed as {after['cenalert_hit']} after the move (was true)"
            test["rejected"] = test["rejected"] and after["cenalert_hit"] is False
        tests.append(test)

    near_alt = (sum(extra[cc]["near_eligible_only"][0] for cc in inp["cohort"]), sum(extra[cc]["near_eligible_only"][1] for cc in inp["cohort"]))
    record = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "inputs": raw_input_hashes(),
        "passed": checks.ok and all(t["rejected"] for t in tests),
        "checks": checks.items,
        "corruption_tests": tests,
        "recomputed": {
            "primary_endpoint": s["recall_difference"],
            "primary_endpoint_terms": {"cenalert_only": s["cenalert_only"], "control_only": s["control_only"], "eligible_events": s["events"]},
            "difference_ci95_own_bootstrap": s["difference_ci95"],
            "difference_ci95_exact_replay": exact,
            "difference_ci95_replays": replays,
            "decision": s["decision"],
            "cenalert_hits": s["cenalert_hits"], "control_hits": s["control_hits"],
            "cenalert_alerts": s["cenalert_alerts"], "control_alerts": s["control_alerts"],
            "mcnemar_exact_p": s["mcnemar_exact_p"],
            "chance_hits_expected": [s["cenalert_chance_hits_expected"], s["control_chance_hits_expected"]],
            "null_95th_own_draws": [s["cenalert_null_95th"], s["control_null_95th"]],
            "null_p_own_draws": [s["cenalert_null_p"], s["control_null_p"]],
            "hits_1day": [s["cenalert_hits_1day"], s["control_hits_1day"]],
            "alerts_near_any_community_event": [s["cenalert_alerts_near_event"], s["control_alerts_near_event"]],
            "alerts_near_eligible_event_only": list(near_alt),
            "sparse": [s["sparse_countries"], s["sparse_events"], s["sparse_difference"], s["sparse_difference_ci95"]],
            "dense": [s["dense_countries"], s["dense_events"], s["dense_difference"], s["dense_difference_ci95"]],
            "control_shortfall_countries": {cc: [countries[cc]["control_alerts"], countries[cc]["cenalert_alerts"]]
                                            for cc in inp["cohort"] if extra[cc]["runs"] < countries[cc]["cenalert_alerts"]},
        },
        "tolerances": {"exact": EXACT, "D interval bounds": TOL_CI, "subset interval bounds": TOL_SUBSET_CI,
                       "rotation expectation": TOL_FLOAT, "null 95th percentile": TOL_NULL_95TH},
        "not_validated": ["the upstream CenAlert detector itself (PROTOCOL.md: covered only by the development-slice fidelity check)"],
    }
    text = json.dumps(record, indent=1, default=float)
    if a.write:
        with open(OUT, "x") as f:
            f.write(text + "\n")
    print(text if not a.write else f"wrote {rel(OUT)}")
    print(f"checks {sum(c['ok'] for c in checks.items)} of {len(checks.items)} ok; corruptions rejected "
          f"{sum(t['rejected'] for t in tests)} of {len(tests)}; passed {record['passed']}", file=sys.stderr)
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
