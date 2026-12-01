"""Compare dist/data.json and the claim sentences in dist/index.html back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, "..", ".."))
DIST = os.path.join(HERE, "..", "dist")
sys.path.insert(0, HERE)
import project_data  # noqa: E402  (same folder; rebuilds the projection from the hash-checked files)


def main():
    problems = []
    shipped = json.load(open(os.path.join(DIST, "data.json")))
    fresh = project_data.build()
    body = json.dumps(fresh, sort_keys=True)
    fresh["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    for key in sorted(set(fresh) | set(shipped)):
        if fresh.get(key) != shipped.get(key):
            problems.append(f"field {key} differs from a fresh projection of the validated files")

    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    for c in shipped["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")

    # Direct checks against the run outputs, independent of the projection code
    events = {(e["country"], e["event_start"]): e for e in json.load(open(os.path.join(PKG, "results", "extension", "events.json")))}
    for ev in shipped["events"]:
        src = events.get((ev["country"], ev["start"]))
        if not src or (src["cenalert_hit"], src["control_hit"]) != (ev["cenalert_hit"], ev["control_hit"]):
            problems.append(f"event {ev['id']} verdict differs from events.json")
    if len(shipped["events"]) != len(events):
        problems.append("event count differs from events.json")
    summary = json.load(open(os.path.join(PKG, "results", "extension", "summary.json")))
    rows = {r["country"]: r for r in json.load(open(os.path.join(PKG, "results", "extension", "countries.json")))}
    for c in shipped["countries"]:
        r = rows[c["code"]]
        for k in ("window", "events", "cenalert_alerts", "control_alerts", "cenalert_hits", "control_hits", "cenalert_hits_1day", "control_hits_1day", "days_scored"):
            if c[k] != r[k]:
                problems.append(f"country {c['code']} field {k} differs from countries.json")
    if sum(c["cenalert_hits"] for c in shipped["countries"]) != summary["cenalert_hits"] or sum(c["control_hits"] for c in shipped["countries"]) != summary["control_hits"]:
        problems.append("per-country hits do not add up to summary.json")

    page = open(os.path.join(DIST, "index.html"), encoding="utf-8").read()
    seen = []
    for cid, inner in re.findall(r'<p data-claim="(C\d+)">(.*?)</p>', page, flags=re.S):
        seen.append(cid)
        text = html.unescape(re.sub(r"<[^>]+>", "", inner))
        if cid not in claims or text != claims[cid]["text"]:
            problems.append(f"page sentence for {cid} differs from claims.json")
    for cid in claims:
        if seen.count(cid) != 1:
            problems.append(f"claim {cid} appears {seen.count(cid)} times on the page (expected once)")

    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(shipped['events'])} events, {len(shipped['countries'])} countries, {len(seen)} claim sentences)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
