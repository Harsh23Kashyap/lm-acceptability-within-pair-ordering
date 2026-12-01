"""Unit tests for the linking functions, the slice rule and the decision rule. No model or data file needed."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import linking  # noqa: E402
from decide import decide  # noqa: E402


def synthetic(n=400, beta=0.8, gamma=10.0, seed=0):
    rng = np.random.default_rng(seed)
    l = rng.integers(4, 20, n).astype(float)
    u = -rng.uniform(5, 9, n) * l
    p = -rng.uniform(3, 6, n) * l
    y = 0.5 * (p - beta * u + gamma) / l + 0.1
    return p, u, l, y


def test_morcela_recovers_beta_and_gamma():
    p, u, l, y = synthetic()
    got = linking.params("morcela", linking.fit("morcela", p, u, l, y))
    assert abs(got["beta"] - 0.8) < 1e-8 and abs(got["gamma"] - 10.0) < 1e-6


def test_slor_fit_matches_fixed_slor_correlation():
    p, u, l, y = synthetic(beta=1.0, gamma=0.0)
    y = y + np.random.default_rng(1).normal(0, 0.05, len(y))
    pred = linking.predict("slor", linking.fit("slor", p, u, l, y), p, u, l)
    assert abs(linking.pearson(pred, y) - linking.pearson((p - u) / l, y)) < 1e-12


def test_same_length_and_unigram_pairs_get_the_same_decision():
    rng = np.random.default_rng(2)
    l = np.repeat(rng.integers(4, 15, 50).astype(float), 2)
    u = np.repeat(-rng.uniform(30, 90, 50), 2)
    p = -rng.uniform(20, 80, 100)
    y = (p - u) / l + rng.normal(0, 0.5, 100)
    coefs = {fn: linking.fit(fn, p, u, l, y) for fn in ("slor", "morcela")}
    assert coefs["slor"][0] > 0 and coefs["morcela"][0] > 0
    preds = {fn: linking.predict(fn, c, p, u, l) for fn, c in coefs.items()}
    _, cm = linking.within_pair_correct(preds["morcela"][0::2], preds["morcela"][1::2], y[0::2], y[1::2])
    _, cs = linking.within_pair_correct(preds["slor"][0::2], preds["slor"][1::2], y[0::2], y[1::2])
    assert (cm == cs).all()


def test_pair_grouped_folds_keep_pairs_together():
    p, u, l, y = synthetic(n=200)
    unit = np.repeat(np.arange(100), 2)
    for test_units in linking.folds(100, 5, seed=3):
        test = np.isin(unit, test_units)
        assert (test[0::2] == test[1::2]).all()
    pred, r = linking.cv_predict("morcela", p, u, l, y, unit, 5, 0)
    assert r > 0.999 and np.isfinite(pred).all()


def test_slice_rule_is_deterministic_and_by_example():
    assert linking.cluster_of("32.1.martin.20a.g.01") == "32.1.martin.20a"
    assert linking.cluster_of("32.1.martin.20a.*.01") == "32.1.martin.20a"
    names = [f"{i}.1.author.{j}a" for i in range(30) for j in range(10)]
    first = [linking.is_dev(n) for n in names]
    assert first == [linking.is_dev(n) for n in names]
    assert 0.12 < np.mean(first) < 0.28


def test_cluster_bootstrap_interval_contains_mean():
    vals = np.array([1, 0, 0, 1, 1, 0, 0, 0, 1, 0], dtype=float)
    est, lo, hi = linking.cluster_bootstrap_mean(vals, np.arange(10) // 2, n_boot=500, seed=0)
    assert lo <= est <= hi and est == 0.4


def test_decision_rule_outcomes_are_distinct():
    assert decide((-0.01, 0.02), (0.03, 0.09), 0.04).startswith("supported")
    assert decide((0.05, 0.09), (0.03, 0.09), 0.04).startswith("refuted: MORCELA orders pairs better")
    assert decide((-0.09, -0.05), (0.03, 0.09), 0.04).startswith("refuted: MORCELA orders pairs worse")
    assert decide((-0.02, 0.06), (0.03, 0.09), 0.04).startswith("inconclusive: the interval")
    assert decide((-0.01, 0.01), (-0.01, 0.05), 0.04).startswith("inconclusive: the pooled")
