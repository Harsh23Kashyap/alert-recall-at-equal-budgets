import math

import numpy as np

from cenrecall import analysis, recall


def test_recall_window_is_six_days_each_side():
    events = [100, 200, 300]
    assert recall.recall_mask(events, [106, 193, 400]).tolist() == [True, False, False]
    assert recall.recall_mask(events, [94]).tolist() == [True, False, False]
    assert recall.recall_mask(events, []).tolist() == [False, False, False]
    assert recall.recall_mask([], [5]).tolist() == []


def circular_gaps(points, period):
    p = np.sort(np.asarray(points))
    return sorted(np.append(np.diff(p), period - (p[-1] - p[0])).tolist())


def test_shift_keeps_count_spacing_and_bounds():
    spikes = np.array([40, 45, 90])
    for off in (0, 7, 55, 59):
        moved = recall.shift(spikes, off, 30, 100)
        assert moved.min() >= 30 and moved.max() < 100
        assert len(moved) == 3
        assert circular_gaps(moved, 70) == circular_gaps(spikes, 70)
    np.testing.assert_array_equal(recall.shift(spikes, 0, 30, 100), spikes)
    np.testing.assert_array_equal(recall.shift(spikes, 70, 30, 100), spikes)


def test_hits_per_offset_zero_offset_equals_observed():
    events, spikes = [50, 120, 150], [52, 149]
    counts = recall.hits_per_offset(events, spikes, 30, 200)
    assert len(counts) == 170
    assert counts[0] == recall.recall_mask(events, spikes).sum() == 2


def test_pooled_null_is_seeded():
    per = [np.array([0, 1, 2]), np.array([1, 1])]
    a = recall.pooled_null(per, 50, np.random.default_rng(3))
    b = recall.pooled_null(per, 50, np.random.default_rng(3))
    np.testing.assert_array_equal(a, b)
    assert a.min() >= 1 and a.max() <= 3


def test_paired_counts_and_mcnemar():
    assert recall.paired_counts([1, 1, 0, 0], [1, 0, 1, 0]) == (1, 1)
    assert math.isnan(recall.mcnemar_exact(0, 0))
    assert recall.mcnemar_exact(10, 0) < 0.01


def test_cluster_bootstrap_contains_zero_when_balanced():
    per = [(2, 2, 10), (1, 1, 8), (0, 0, 5), (3, 3, 12)]
    lo, hi = recall.cluster_bootstrap_diff(per, 2000, np.random.default_rng(4))
    assert lo == hi == 0.0
    lo, hi = recall.cluster_bootstrap_diff([(5, 0, 10), (4, 1, 10), (6, 0, 10)], 2000, np.random.default_rng(4))
    assert lo > 0


def test_decision_rule():
    assert recall.decide(-0.01, 0.02, 3, 2, 0.07, 10).startswith("inconclusive: fewer")
    assert recall.decide(0.01, 0.09, 20, 5, 0.07, 10) == "CenAlert higher"
    assert recall.decide(-0.09, -0.01, 5, 20, 0.07, 10) == "control higher"
    assert recall.decide(-0.03, 0.04, 12, 10, 0.07, 10) == "tie within the equivalence margin"
    assert recall.decide(-0.03, 0.08, 15, 10, 0.07, 10).startswith("inconclusive: interval")
    assert recall.decide(0.01, 0.09, 20, 5, 0.07, 10, above_chance=False).endswith("rotation floor")


def test_mde_shrinks_with_events():
    assert analysis.mde(0.1, 400, 2.0) < analysis.mde(0.1, 100, 2.0)
    assert abs(analysis.mde(0.1, 400, 1.0) - 2.801585 * (0.1 / 400) ** 0.5) < 1e-6
