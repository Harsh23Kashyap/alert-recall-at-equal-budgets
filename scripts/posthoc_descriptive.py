"""Post-hoc descriptive counts for FINDINGS.md. Not in PROTOCOL.md and not tested; reads the sealed run's outputs only."""
import collections
import json
import os

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(PKG, "results", "extension")


def paired(rows):
    only_c = sum(1 for r in rows if r["cenalert_hit"] and not r["control_hit"])
    only_p = sum(1 for r in rows if r["control_hit"] and not r["cenalert_hit"])
    both = sum(1 for r in rows if r["cenalert_hit"] and r["control_hit"])
    return {"events": len(rows), "cenalert_only": only_c, "control_only": only_p, "both": both,
            "neither": len(rows) - only_c - only_p - both,
            "difference": (only_c - only_p) / len(rows) if rows else None}


def budget(group):
    keys = ("cenalert_alerts", "control_alerts", "cenalert_alerts_near_event", "control_alerts_near_event",
            "cenalert_hits", "control_hits", "events")
    return {"countries": len(group), **{k: sum(r[k] for r in group) for k in keys}}


def main():
    with open(os.path.join(RUN, "countries.json")) as f:
        countries = json.load(f)
    with open(os.path.join(RUN, "events.json")) as f:
        events = json.load(f)
    short = sorted(r["country"] for r in countries if r["control_alerts"] < r["cenalert_alerts"])
    discordant = collections.Counter(e["country"] for e in events if e["cenalert_hit"] != e["control_hit"])
    cenalert_only = collections.Counter(e["country"] for e in events if e["cenalert_hit"] and not e["control_hit"])
    out = {
        "label": "post-hoc descriptive, not in PROTOCOL.md, no test",
        "inputs": ["results/extension/countries.json", "results/extension/events.json"],
        "all": paired(events),
        "shortfall_countries": short,
        "equal_budget": {**budget([r for r in countries if r["country"] not in short]),
                         **paired([e for e in events if e["country"] not in short])},
        "shortfall": {**budget([r for r in countries if r["country"] in short]),
                      **paired([e for e in events if e["country"] in short])},
        "discordant_countries": len(discordant),
        "cenalert_only_by_country": dict(cenalert_only.most_common()),
        "without_VE": paired([e for e in events if e["country"] != "VE"]),
    }
    path = os.path.join(PKG, "results", "posthoc-descriptive.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
