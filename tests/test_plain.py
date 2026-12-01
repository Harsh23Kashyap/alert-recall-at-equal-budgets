import numpy as np

from cenrecall import plain


def naive_z(x, w):
    out = np.full(len(x), np.nan)
    for t in range(w, len(x)):
        win = x[t - w:t]
        sd = win.std()
        if sd <= 1e-12 * max(1.0, abs(win.mean())):
            out[t] = np.inf if x[t] > win.mean() * (1 + 1e-12) + 1e-12 else 0.0
        else:
            out[t] = (x[t] - win.mean()) / sd
    return out


def test_trailing_z_matches_loop_with_zeros():
    rng = np.random.default_rng(0)
    x = rng.uniform(0, 100, 400)
    x[rng.random(400) < 0.4] = 0.0
    np.testing.assert_allclose(plain.trailing_z(x, 30), naive_z(x, 30), equal_nan=True)


def test_flat_window_gives_inf_or_zero():
    x = np.array([0.0] * 5 + [3.0, 0.0])
    z = plain.trailing_z(x, 5)
    assert np.isnan(z[:5]).all()
    assert z[5] == np.inf
    assert np.isfinite(z[6])


def test_trailing_window_uses_only_past_days():
    x = np.zeros(50)
    x[40] = 10.0
    later = x.copy()
    later[45:] = 99.0
    np.testing.assert_array_equal(plain.trailing_z(x, 10)[:45], plain.trailing_z(later, 10)[:45])


def test_runs():
    assert plain.runs([False, True, True, False, True]) == [(1, 2), (4, 4)]
    assert plain.runs([False, False]) == []
    assert plain.runs([True]) == [(0, 0)]


def test_budget_keeps_highest_peaks_sorted_by_start():
    x = np.ones(200)
    x += np.random.default_rng(1).normal(0, 0.1, 200)
    x[60], x[120], x[180] = 3.0, 9.0, 5.0
    kept = plain.plain_spikes(x, 30, 3.0, 2)
    assert [s for s, _, _ in kept] == [120, 180]
    assert plain.plain_spikes(x, 30, 3.0, 0) == []
    assert len(plain.plain_spikes(x, 30, 3.0, 50)) == len(plain.plain_spikes(x, 30, 3.0, 3))
