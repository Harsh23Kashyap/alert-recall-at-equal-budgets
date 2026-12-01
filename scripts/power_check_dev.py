"""Discriminating-power check on the development slice, before the seal.

Reads results/baseline-dev/spikes, runs the control and the chance floor on AZ, KZ and TM only, and projects the
minimum detectable recall difference at the evaluation cohort's event count. Counting cohort events reads the event
list and the window parameter only; no detector runs on cohort countries. Refuses to overwrite its output.
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
from cenrecall import analysis, inputs  # noqa: E402

DESIGN_EFFECT = 2.0
PROVISIONAL_MARGIN = 0.05


def main(out_name):
    spikes_dir = os.path.join(PKG, "results", "baseline-dev", "spikes")
    summary, countries, events = analysis.analyze(spikes_dir, list(inputs.DEV_SLICE), PROVISIONAL_MARGIN)
    cohort_events = analysis.cohort_event_count(inputs.cohort())
    n_cohort = sum(cohort_events.values())
    rate = summary["discordant_rate"]
    report = {
        "development_slice": list(inputs.DEV_SLICE),
        "summary": summary,
        "countries": countries,
        "events": events,
        "cohort_countries": len(cohort_events),
        "cohort_countries_with_events": sum(1 for v in cohort_events.values() if v),
        "cohort_events": n_cohort,
        "design_effect_assumed": DESIGN_EFFECT,
        "mde_at_cohort": analysis.mde(rate, n_cohort, DESIGN_EFFECT),
        "mde_at_cohort_no_clustering": analysis.mde(rate, n_cohort, 1.0),
    }
    with open(os.path.join(PKG, "results", out_name), "x") as f:
        json.dump(report, f, indent=1, default=str)
        f.write("\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("countries", "events")}, indent=1, default=str))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "power-check-dev.json")
