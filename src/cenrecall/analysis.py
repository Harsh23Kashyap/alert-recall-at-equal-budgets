"""Equal-budget event recall: CenAlert spikes versus the plain trailing Z-score, scored against community events."""
import math
import os

import numpy as np
import polars as pl

from cenrecall import inputs, plain, recall

SEED = 20261201
BOOT_DRAWS = 10000
NULL_DRAWS = 10000
DISCORDANT_FLOOR = 10
SPARSE_ZERO_SHARE = 0.5
CHANCE_ALPHA = 0.05


def day_index(dates, start):
    return np.array([(d - start).days for d in dates], dtype=np.int64)


def country_record(cc, spike_dir):
    series = inputs.load_series(cc)
    params = inputs.load_params(cc)
    window, z_threshold = params[0], params[1]
    dates = series["date"].to_list()
    values = series["value"].to_numpy()
    start, n = dates[0], len(dates)
    spikes = pl.read_csv(os.path.join(spike_dir, f"{cc}.spikes.csv"), try_parse_dates=True)
    cen_idx = day_index(spikes["start"].to_list(), start) if spikes.height else np.array([], dtype=np.int64)
    budget = len(cen_idx)
    ctl = plain.plain_spikes(values, window, z_threshold, budget)
    ctl_idx = np.array([s for s, _, _ in ctl], dtype=np.int64)
    events = inputs.load_community_events(cc)
    first_day, last_day = dates[window], dates[-1]
    ev_dates = sorted(d for d in events["start_date"].unique().to_list() if first_day <= d <= last_day)
    ev_idx = day_index(ev_dates, start)
    cen_hit = recall.recall_mask(ev_idx, cen_idx)
    ctl_hit = recall.recall_mask(ev_idx, ctl_idx)
    cen_near = recall.recall_mask(ev_idx, cen_idx, tol=1)
    ctl_near = recall.recall_mask(ev_idx, ctl_idx, tol=1)
    near_event_cen = recall.recall_mask(cen_idx, ev_idx).sum() if len(cen_idx) else 0
    near_event_ctl = recall.recall_mask(ctl_idx, ev_idx).sum() if len(ctl_idx) else 0
    return {
        "country": cc, "window": window, "z": z_threshold, "days_scored": n - window,
        "zero_share": float(np.mean(values[window:] == 0)),
        "cenalert_alerts": budget, "control_alerts": len(ctl_idx), "events": len(ev_idx),
        "cenalert_hits": int(cen_hit.sum()), "control_hits": int(ctl_hit.sum()),
        "cenalert_hits_1day": int(cen_near.sum()), "control_hits_1day": int(ctl_near.sum()),
        "cenalert_alerts_near_event": int(near_event_cen), "control_alerts_near_event": int(near_event_ctl),
        "_events": [str(d) for d in ev_dates], "_cen_hit": cen_hit.tolist(), "_ctl_hit": ctl_hit.tolist(),
        "_null_cen": recall.hits_per_offset(ev_idx, cen_idx, window, n) if len(ev_idx) else np.array([]),
        "_null_ctl": recall.hits_per_offset(ev_idx, ctl_idx, window, n) if len(ev_idx) else np.array([]),
    }


def analyze(spike_dir, countries, margin, seed=SEED):
    recs = [country_record(cc, spike_dir) for cc in countries]
    n_events = sum(r["events"] for r in recs)
    cen_hits = sum(r["cenalert_hits"] for r in recs)
    ctl_hits = sum(r["control_hits"] for r in recs)
    per_country = []
    event_rows = []
    for r in recs:
        a_only, b_only = recall.paired_counts(r["_cen_hit"], r["_ctl_hit"])
        per_country.append((a_only, b_only, r["events"]))
        for d, a, b in zip(r["_events"], r["_cen_hit"], r["_ctl_hit"]):
            event_rows.append({"country": r["country"], "event_start": d, "cenalert_hit": a, "control_hit": b})
    a_only = sum(p[0] for p in per_country)
    b_only = sum(p[1] for p in per_country)
    rng = np.random.default_rng(seed)
    lo, hi = recall.cluster_bootstrap_diff(per_country, BOOT_DRAWS, rng)
    null_cen = recall.pooled_null([r["_null_cen"] for r in recs], NULL_DRAWS, rng)
    null_ctl = recall.pooled_null([r["_null_ctl"] for r in recs], NULL_DRAWS, rng)
    expected_cen = sum(float(np.mean(r["_null_cen"])) for r in recs if len(r["_null_cen"]))
    expected_ctl = sum(float(np.mean(r["_null_ctl"])) for r in recs if len(r["_null_ctl"]))
    diff = (a_only - b_only) / n_events if n_events else float("nan")
    cen_null_p = float((1 + np.sum(null_cen >= cen_hits)) / (NULL_DRAWS + 1))
    summary = {
        "countries": len(recs), "countries_with_events": sum(1 for r in recs if r["events"]), "events": n_events,
        "cenalert_alerts": sum(r["cenalert_alerts"] for r in recs), "control_alerts": sum(r["control_alerts"] for r in recs),
        "cenalert_hits": cen_hits, "control_hits": ctl_hits,
        "cenalert_recall": cen_hits / n_events if n_events else float("nan"),
        "control_recall": ctl_hits / n_events if n_events else float("nan"),
        "recall_difference": diff, "difference_ci95": [lo, hi],
        "cenalert_only": a_only, "control_only": b_only, "mcnemar_exact_p": recall.mcnemar_exact(a_only, b_only),
        "discordant_rate": (a_only + b_only) / n_events if n_events else float("nan"),
        "cenalert_chance_hits_expected": expected_cen, "control_chance_hits_expected": expected_ctl,
        "cenalert_null_p": cen_null_p,
        "control_null_p": float((1 + np.sum(null_ctl >= ctl_hits)) / (NULL_DRAWS + 1)),
        "cenalert_null_95th": float(np.percentile(null_cen, 95)), "control_null_95th": float(np.percentile(null_ctl, 95)),
        "cenalert_hits_1day": sum(r["cenalert_hits_1day"] for r in recs), "control_hits_1day": sum(r["control_hits_1day"] for r in recs),
        "cenalert_alerts_near_event": sum(r["cenalert_alerts_near_event"] for r in recs),
        "control_alerts_near_event": sum(r["control_alerts_near_event"] for r in recs),
        "margin": margin, "discordant_floor": DISCORDANT_FLOOR, "seed": seed,
        "boot_draws": BOOT_DRAWS, "null_draws": NULL_DRAWS,
        "decision": recall.decide(lo, hi, a_only, b_only, margin, DISCORDANT_FLOOR, cen_null_p < CHANCE_ALPHA),
    }
    for name, keep in (("sparse", lambda r: r["zero_share"] >= SPARSE_ZERO_SHARE),
                       ("dense", lambda r: r["zero_share"] < SPARSE_ZERO_SHARE)):
        part = [(p, r) for p, r in zip(per_country, recs) if keep(r)]
        n_part = sum(p[2] for p, _ in part)
        summary[f"{name}_countries"] = len(part)
        summary[f"{name}_events"] = n_part
        summary[f"{name}_difference"] = (sum(p[0] for p, _ in part) - sum(p[1] for p, _ in part)) / n_part if n_part else float("nan")
        summary[f"{name}_difference_ci95"] = list(recall.cluster_bootstrap_diff([p for p, _ in part], BOOT_DRAWS, rng))
    countries_out = [{k: v for k, v in r.items() if not k.startswith("_")} for r in recs]
    return summary, countries_out, event_rows


def mde(discordant_rate, n_events, design_effect, z_alpha=1.959964, z_power=0.841621):
    """Smallest paired recall difference detectable at two-sided alpha 0.05 with 80% power (normal approximation)."""
    if not n_events or not discordant_rate or math.isnan(discordant_rate):
        return float("nan")
    return (z_alpha + z_power) * math.sqrt(discordant_rate * design_effect / n_events)


def cohort_event_count(countries):
    """Eligible community events per country (counts only; no detector output is read)."""
    out = {}
    for cc in countries:
        params = inputs.load_params(cc)
        series = inputs.load_series(cc)
        dates = series["date"].to_list()
        first_day, last_day = dates[params[0]], dates[-1]
        ev = inputs.load_community_events(cc)["start_date"].unique().to_list()
        out[cc] = sum(1 for d in ev if first_day <= d <= last_day)
    return out
