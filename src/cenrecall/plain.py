"""Control detector: a plain trailing Z-score over the same window, zeros kept, with no Croston routing, no
normality switch, no winsorizing and no post-spike imputation. Its alert count is matched to CenAlert's per country."""
import numpy as np


def trailing_z(values, window):
    """z[t] = (x[t] - mean(x[t-window:t])) / std(x[t-window:t]), population std; NaN for t < window.

    A flat window (std 0) gives +inf when x[t] is above its mean and 0 otherwise.
    """
    x = np.asarray(values, dtype=float)
    n = x.size
    z = np.full(n, np.nan)
    if n <= window:
        return z
    win = np.lib.stride_tricks.sliding_window_view(x[:-1], window)
    mean = win.mean(axis=1)
    sd = win.std(axis=1)
    cur = x[window:]
    flat = sd <= 1e-12 * np.maximum(1.0, np.abs(mean))
    with np.errstate(divide="ignore", invalid="ignore"):
        zt = (cur - mean) / sd
    zt[flat] = np.where(cur[flat] > mean[flat] * (1 + 1e-12) + 1e-12, np.inf, 0.0)
    z[window:] = zt
    return z


def runs(mask):
    """Inclusive (start, end) index pairs of the maximal runs of True."""
    m = np.concatenate(([False], np.asarray(mask, dtype=bool), [False])).astype(np.int8)
    d = np.diff(m)
    return list(zip(np.flatnonzero(d == 1).tolist(), (np.flatnonzero(d == -1) - 1).tolist()))


def plain_spikes(values, window, threshold, budget):
    """Runs of z >= threshold; keep the `budget` runs with the highest peak z (ties: higher peak value, then earlier).

    Returns (start, end, peak_z) tuples sorted by start. Choosing the top runs uses the whole series, which gives the
    control hindsight that the online CenAlert detector does not have.
    """
    x = np.asarray(values, dtype=float)
    z = trailing_z(x, window)
    with np.errstate(invalid="ignore"):
        over = z >= threshold
    found = []
    for s, e in runs(over):
        found.append((s, e, float(np.max(z[s:e + 1])), float(np.max(x[s:e + 1]))))
    found.sort(key=lambda r: (-r[2], -r[3], r[0]))
    kept = sorted(found[:max(int(budget), 0)])
    return [(s, e, pz) for s, e, pz, _ in kept]
