"""Event recall at +-6 days, the circular-shift chance floor, and the paired comparison between two detectors."""
import numpy as np
from scipy.stats import binomtest

from cenrecall.inputs import MATCH_DAYS


def recall_mask(event_idx, spike_idx, tol=MATCH_DAYS):
    """True for each event with at least one spike start within tol days of the event start."""
    e = np.asarray(event_idx, dtype=np.int64)
    s = np.asarray(spike_idx, dtype=np.int64)
    if e.size == 0 or s.size == 0:
        return np.zeros(e.size, dtype=bool)
    return (np.abs(e[:, None] - s[None, :]) <= tol).any(axis=1)


def shift(spike_idx, offset, first, n):
    """Rotate spike starts by offset days inside the scoring period [first, n), keeping count and spacing."""
    s = np.asarray(spike_idx, dtype=np.int64)
    period = n - first
    return first + (s - first + offset) % period


def hits_per_offset(event_idx, spike_idx, first, n, tol=MATCH_DAYS):
    """Recalled-event count for every rotation offset 0 .. period-1."""
    period = n - first
    return np.array([recall_mask(event_idx, shift(spike_idx, o, first, n), tol).sum() for o in range(period)])


def pooled_null(per_country_offsets, draws, rng):
    """Pooled recalled-event counts when every country's spikes get an independent random rotation."""
    total = np.zeros(draws, dtype=np.int64)
    for counts in per_country_offsets:
        if len(counts):
            total += counts[rng.integers(0, len(counts), size=draws)]
    return total


def paired_counts(a, b):
    a = np.asarray(a, dtype=bool)
    b = np.asarray(b, dtype=bool)
    return int((a & ~b).sum()), int((~a & b).sum())


def cluster_bootstrap_diff(per_country, draws, rng):
    """95% percentile interval of (sum a_only - sum b_only) / sum events, resampling countries that have events.

    per_country: list of (a_only, b_only, n_events).
    """
    arr = np.array([r for r in per_country if r[2] > 0], dtype=float)
    if arr.size == 0:
        return float("nan"), float("nan")
    idx = rng.integers(0, len(arr), size=(draws, len(arr)))
    sample = arr[idx]
    diffs = (sample[:, :, 0].sum(axis=1) - sample[:, :, 1].sum(axis=1)) / sample[:, :, 2].sum(axis=1)
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    return float(lo), float(hi)


def mcnemar_exact(a_only, b_only):
    n = a_only + b_only
    return float(binomtest(a_only, n, 0.5).pvalue) if n else float("nan")


def decide(diff_lo, diff_hi, a_only, b_only, margin, floor, above_chance=True):
    """Pre-registered reading of the primary endpoint (PROTOCOL.md, Analysis plan)."""
    if not above_chance:
        return "inconclusive: CenAlert recall not above its rotation floor"
    if a_only + b_only < floor:
        return "inconclusive: fewer discordant events than the floor"
    if diff_lo > 0:
        return "CenAlert higher"
    if diff_hi < 0:
        return "control higher"
    if -margin < diff_lo and diff_hi < margin:
        return "tie within the equivalence margin"
    return "inconclusive: interval crosses zero and a margin"
