"""Write public/data.json from validated results only. Fails if the validation did not pass or a file it reads changed.

Run outputs (summary, countries, events, spike files) and Community.csv must match the hashes in
results/extension-validation.json. The series excerpts must match environment/inputs.sha256, the sealed input
pins that the validator checked; that pin file itself must match the validation record.
"""
import csv
import datetime as dt
import hashlib
import json
import os
import re
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
COMMIT = "0d15bb2f4959da60e15be30906d2ba6a85779eeb"
UPSTREAM_REL = f"private/upstream/cenalert-paper-{COMMIT}"
WINDOW_DAYS = 6
EXCERPT_DAYS = 20
SAVED_EXAMPLE = "LK-2019-05-13"
PACKAGE_VERSION = "1.0.0"


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def day(s):
    return dt.date.fromisoformat(s)


def split_links(field):
    return [u.strip() for u in re.split(r"[;,]\s*(?=https?://)|\s+(?=https?://)", field or "") if u.strip().startswith("http")]


def build():
    vrec = json.load(open(os.path.join(PKG, "results", "extension-validation.json")))
    assert vrec["passed"] is True, "extension-validation.json did not pass"
    pinned_by_validation = vrec["inputs"]

    def checked(rel):
        assert rel in pinned_by_validation, f"{rel} is not among the validated inputs"
        path = os.path.join(PKG, rel)
        if not os.path.exists(path):
            sys.exit(f"missing {rel}; for upstream files run environment/.venv/bin/python scripts/fetch_inputs.py first")
        assert sha256(path) == pinned_by_validation[rel], f"{rel} changed after the validation"
        return path

    pins = {}
    for line in open(checked("environment/inputs.sha256")):
        digest, rel = line.split(None, 1)
        pins[rel.strip()] = digest

    def series_path(cc):
        rel = f"series/012t0g/{cc}.csv"
        path = os.path.join(PKG, UPSTREAM_REL, rel)
        if not os.path.exists(path):
            sys.exit(f"missing {UPSTREAM_REL}/{rel}; run environment/.venv/bin/python scripts/fetch_inputs.py first")
        assert sha256(path) == pins[rel], f"{rel} does not match environment/inputs.sha256"
        return path

    summary = json.load(open(checked("results/extension/summary.json")))
    countries = json.load(open(checked("results/extension/countries.json")))
    events = json.load(open(checked("results/extension/events.json")))
    community = {(r["country_code"], r["start_date"]): r
                 for r in csv.DictReader(open(checked(f"{UPSTREAM_REL}/events/custom/Community.csv"), encoding="utf-8"))}

    spikes = {}
    for row in countries:
        cc = row["country"]
        spikes[cc] = list(csv.DictReader(open(checked(f"results/extension/spikes/{cc}.spikes.csv"))))

    series = {}
    for cc in spikes:
        rows = list(csv.DictReader(open(series_path(cc))))
        series[cc] = (day(rows[0]["date"]), [float(r["value"]) for r in rows])

    out_countries = []
    for row in sorted(countries, key=lambda r: r["country"]):
        out_countries.append({
            "code": row["country"], "window": row["window"], "z": round(row["z"], 3), "zero_share": round(row["zero_share"], 4),
            "sparse": row["zero_share"] >= 0.5, "days_scored": row["days_scored"], "events": row["events"],
            "cenalert_alerts": row["cenalert_alerts"], "control_alerts": row["control_alerts"],
            "cenalert_hits": row["cenalert_hits"], "control_hits": row["control_hits"],
            "cenalert_hits_1day": row["cenalert_hits_1day"], "control_hits_1day": row["control_hits_1day"],
        })
    assert sum(c["sparse"] for c in out_countries) == summary["sparse_countries"]

    out_events = []
    for e in sorted(events, key=lambda r: (r["country"], r["event_start"])):
        cc, start = e["country"], day(e["event_start"])
        report = community[(cc, e["event_start"])]
        in_window = [{"start": s["start"], "end": s["end"], "offset": (day(s["start"]) - start).days}
                     for s in spikes[cc] if abs((day(s["start"]) - start).days) <= WINDOW_DAYS]
        assert bool(in_window) == e["cenalert_hit"], f"{cc} {e['event_start']}: spike file and events.json disagree"
        first_day, values = series[cc]
        i0 = max(0, (start - first_day).days - EXCERPT_DAYS)
        i1 = min(len(values), (start - first_day).days + EXCERPT_DAYS + 1)
        lo, hi = first_day + dt.timedelta(days=i0), first_day + dt.timedelta(days=i1 - 1)
        excerpt_alerts = [{"start": s["start"], "end": s["end"], "offset": (day(s["start"]) - start).days}
                          for s in spikes[cc] if lo <= day(s["start"]) <= hi]
        verdict = {(True, True): "both", (True, False): "cenalert", (False, True): "control", (False, False): "neither"}[(e["cenalert_hit"], e["control_hit"])]
        out_events.append({
            "id": f"{cc}-{e['event_start']}", "country": cc, "start": e["event_start"], "end": report["end_date"],
            "source": report["source"], "cause": report["cause"], "services": report["affected_services"],
            "regions": report["affected_regions"], "links": split_links(report["link"]),
            "cenalert_hit": e["cenalert_hit"], "control_hit": e["control_hit"], "verdict": verdict,
            "in_window": in_window, "excerpt_first": lo.isoformat(), "excerpt": [round(v, 2) for v in values[i0:i1]],
            "excerpt_alerts": excerpt_alerts,
        })
    tally = {k: sum(ev["verdict"] == k for ev in out_events) for k in ("both", "cenalert", "control", "neither")}
    assert tally["cenalert"] == summary["cenalert_only"] and tally["control"] == summary["control_only"]
    assert len(out_events) == summary["events"] and any(ev["id"] == SAVED_EXAMPLE for ev in out_events)

    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {
        "schema": 1, "package_version": PACKAGE_VERSION,
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "window_days": WINDOW_DAYS, "excerpt_days": EXCERPT_DAYS, "saved_example": SAVED_EXAMPLE,
        "artifact_commit": COMMIT, "countries": out_countries, "events": out_events,
    }
    return data


def main():
    data = build()
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print("wrote", os.path.relpath(OUT, PKG), f"({len(data['events'])} events, {len(data['countries'])} countries)")


if __name__ == "__main__":
    main()
