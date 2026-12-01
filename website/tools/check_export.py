"""Check a case sheet downloaded from the event desk against the site's data file and the run's result files.

Usage, from the package folder: python3 website/tools/check_export.py <case-sheet.json>
Exit 0 when every check passes, 1 otherwise.
"""
import csv
import datetime as dt
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
COMMIT = "0d15bb2f4959da60e15be30906d2ba6a85779eeb"
WINDOW_DAYS = 6  # PROTOCOL.md, Methods: an alert start s matches an event start e when |s - e| <= 6 days
VERDICTS = {(True, True): "both", (True, False): "cenalert", (False, True): "control", (False, False): "neither"}


def main(path):
    problems, notes = [], []
    sheet = json.load(open(path))
    for key in ("schema", "package_version", "data_sha256", "claim_ids", "exported_at", "kind", "window_days", "selected", "compared"):
        if key not in sheet:
            problems.append(f"missing field {key}")
    if problems:
        return report(problems, notes)
    if sheet["schema"] != 1 or sheet["kind"] != "cenalert-event-case-sheet":
        problems.append("not a schema 1 case sheet")
    if sheet["window_days"] != WINDOW_DAYS:
        problems.append(f"window_days {sheet['window_days']} is not the protocol's {WINDOW_DAYS}")

    site = next((p for p in (os.path.join(PKG, "website", "dist", "data.json"), os.path.join(PKG, "website", "public", "data.json")) if os.path.exists(p)), None)
    if not site:
        problems.append("no website/dist/data.json or website/public/data.json to compare with")
    else:
        data = json.load(open(site))
        if sheet["data_sha256"] != data["data_sha256"]:
            problems.append("data_sha256 does not match the site's data file")
        if sheet["package_version"] != data["package_version"]:
            problems.append("package_version does not match the site's data file")
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    unknown = [c for c in sheet["claim_ids"] if c not in claim_ids]
    if unknown or not sheet["claim_ids"]:
        problems.append(f"claim ids not in claims.json: {unknown or 'none listed'}")

    events = {(e["country"], e["event_start"]): e for e in json.load(open(os.path.join(PKG, "results", "extension", "events.json")))}
    community_path = os.path.join(PKG, "private", "upstream", f"cenalert-paper-{COMMIT}", "events", "custom", "Community.csv")
    community = None
    if os.path.exists(community_path):
        community = {(r["country_code"], r["start_date"]): r for r in csv.DictReader(open(community_path, encoding="utf-8"))}
    else:
        notes.append("Community.csv not present, report fields not checked")

    cases = [("selected", sheet["selected"])] + ([("compared", sheet["compared"])] if sheet["compared"] else [])
    for name, case in cases:
        key = (case.get("country"), case.get("event_start"))
        row = events.get(key)
        if not row:
            problems.append(f"{name}: {key} is not an eligible event in events.json")
            continue
        if (case.get("cenalert_hit"), case.get("control_hit")) != (row["cenalert_hit"], row["control_hit"]):
            problems.append(f"{name}: hit flags differ from events.json")
        if case.get("verdict") != VERDICTS[(row["cenalert_hit"], row["control_hit"])]:
            problems.append(f"{name}: verdict {case.get('verdict')} differs from events.json")
        start = dt.date.fromisoformat(row["event_start"])
        spikes = csv.DictReader(open(os.path.join(PKG, "results", "extension", "spikes", f"{row['country']}.spikes.csv")))
        inside = [s["start"] for s in spikes if abs((dt.date.fromisoformat(s["start"]) - start).days) <= WINDOW_DAYS]
        if case.get("cenalert_alert_starts_in_window") != inside:
            problems.append(f"{name}: CenAlert alert starts in the window differ from the spike file ({inside})")
        if bool(inside) != row["cenalert_hit"]:
            problems.append(f"{name}: spike file and events.json disagree")
        if community is not None:
            src = community.get(key)
            rep = case.get("report", {})
            if not src or (rep.get("source"), rep.get("end_date"), rep.get("cause"), rep.get("services"), rep.get("regions")) != (
                    src["source"], src["end_date"], src["cause"], src["affected_services"], src["affected_regions"]):
                problems.append(f"{name}: report fields differ from Community.csv")
    return report(problems, notes, len(cases))


def report(problems, notes, n=0):
    for n_ in notes:
        print("note", n_)
    for p in problems:
        print("FAIL", p)
    print("case sheet check", "FAIL" if problems else "PASS", f"({n} event{'s' if n != 1 else ''} checked)")
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
