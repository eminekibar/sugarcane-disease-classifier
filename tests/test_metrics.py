import numpy as np
import pytest
from sklearn.metrics import matthews_corrcoef

from sugarcane.evaluation.metrics import bootstrap_ci, compute_metrics, holm, mcnemar


def one_hot(pred, n=5):
    prob = np.full((len(pred), n), 0.01)
    prob[np.arange(len(pred)), pred] = 0.96
    return prob


def test_perfect_predictions_score_one():
    y = np.repeat(np.arange(5), 4)
    m = compute_metrics(y, one_hot(y))
    for key in ("accuracy", "balanced_accuracy", "mcc", "f1_macro", "roc_auc_macro_ovr"):
        assert m[key] == pytest.approx(1.0)


def test_known_values():
    y = np.array([0, 0, 0, 0, 1, 1, 2, 2, 3, 4])
    pred = np.array([0, 0, 0, 1, 1, 1, 2, 3, 3, 4])
    m = compute_metrics(y, one_hot(pred))
    assert m["accuracy"] == pytest.approx(0.8)
    # balanced accuracy = mean recall = (3/4 + 1 + 1/2 + 1 + 1) / 5
    assert m["balanced_accuracy"] == pytest.approx(0.85)
    assert m["mcc"] == pytest.approx(matthews_corrcoef(y, pred))


def test_bootstrap_is_reproducible_and_contains_estimate():
    rng = np.random.default_rng(0)
    y = np.repeat(np.arange(5), 30)
    pred = np.where(rng.random(150) < 0.8, y, rng.integers(0, 5, 150))
    prob = one_hot(pred)
    a, b = bootstrap_ci(y, prob, n_resamples=200), bootstrap_ci(y, prob, n_resamples=200)
    assert a == b
    acc = compute_metrics(y, prob)["accuracy"]
    assert a["accuracy"][0] <= acc <= a["accuracy"][1]


def test_mcnemar_counts_discordant_pairs():
    y = np.zeros(40, dtype=int)
    a = np.zeros(40, dtype=int)
    b = np.zeros(40, dtype=int)
    b[:30] = 1  # B wrong on 30 images where A is right
    r = mcnemar(y, a, b)
    assert (r["a_only"], r["b_only"], r["method"]) == (30, 0, "chi2")
    assert r["statistic"] == pytest.approx((30 - 1) ** 2 / 30)
    assert r["p_value"] < 0.001


def test_mcnemar_exact_for_few_disagreements():
    y = np.zeros(10, dtype=int)
    r = mcnemar(y, y, np.array([1, 1, 0, 0, 0, 0, 0, 0, 0, 0]))
    assert r["method"] == "exact"
    assert r["p_value"] == pytest.approx(0.5)


def test_holm_adjustment():
    assert holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])
