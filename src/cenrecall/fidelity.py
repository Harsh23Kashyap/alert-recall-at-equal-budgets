"""Compare a CenAlert replay with the counts in Figure 6 and the authors' top-100 file (BASELINE_FIDELITY.md T1 to T3)."""
import os
import sys

import polars as pl

from cenrecall import inputs

# Figure 6, page 12: spikes per country and how many were explained (community + manual + other).
REPORTED = {"AZ": {"spikes": 2, "explainable": 2}, "KZ": {"spikes": 20, "explainable": 12}}
COUNT_TOLERANCE = 1
TOP100_MIN_EXACT = 6


def read_spikes(spike_dir, cc):
    return pl.read_csv(os.path.join(spike_dir, f"{cc}.spikes.csv"), try_parse_dates=True)


def fidelity(spike_dir, countries=inputs.DEV_SLICE):
    sys.path.insert(0, inputs.UPSTREAM)
    from cenalert.lib.event_match import match_all

    top = pl.read_csv(os.path.join(inputs.UPSTREAM, "auxiliary_data", "top_100_impact_events.csv"), try_parse_dates=True)
    per_country = {}
    top_total = top_exact = 0
    for cc in countries:
        spikes = read_spikes(spike_dir, cc)
        matches = match_all(spikes, inputs.load_country_events(cc))
        explainable = matches.filter(pl.col("proximity").abs() <= inputs.MATCH_DAYS).height
        starts = set(spikes["start"].to_list())
        top_dates = top.filter(pl.col("country") == cc)["date"].to_list()
        exact = [d for d in top_dates if d in starts]
        one_off = [d for d in top_dates if d not in starts and any(abs((d - s).days) == 1 for s in starts)]
        top_total += len(top_dates)
        top_exact += len(exact)
        per_country[cc] = {
            "spikes": spikes.height,
            "explainable_by_date": explainable,
            "top100_dates": [str(d) for d in top_dates],
            "top100_exact": [str(d) for d in exact],
            "top100_one_day_off": [str(d) for d in one_off],
            "spike_starts": [str(s) for s in sorted(starts)],
        }
    t1 = all(abs(per_country[cc]["spikes"] - rep["spikes"]) <= COUNT_TOLERANCE for cc, rep in REPORTED.items() if cc in per_country)
    t3 = all(abs(per_country[cc]["explainable_by_date"] - rep["explainable"]) <= COUNT_TOLERANCE for cc, rep in REPORTED.items() if cc in per_country)
    t2 = top_exact >= TOP100_MIN_EXACT
    return {
        "reported": REPORTED,
        "per_country": per_country,
        "T1_counts_within_1": t1,
        "T2_top100_exact": f"{top_exact} of {top_total}",
        "T2_pass": t2,
        "T3_explainable_within_1": t3,
        "within_tolerance": t1 and t2 and t3,
    }
