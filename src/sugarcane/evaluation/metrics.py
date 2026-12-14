"""Metrics required by the assignment, bootstrap confidence intervals and McNemar's test."""

from __future__ import annotations

import numpy as np
from scipy.stats import binom, chi2
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    f1_score,
    matthews_corrcoef,
    precision_score,
    recall_score,
    roc_auc_score,
)


def compute_metrics(y_true: np.ndarray, y_prob: np.ndarray) -> dict:
    y_pred = y_prob.argmax(axis=1)
    labels = np.arange(y_prob.shape[1])
    out = {
        "accuracy": accuracy_score(y_true, y_pred),
        "balanced_accuracy": balanced_accuracy_score(y_true, y_pred),
        "mcc": matthews_corrcoef(y_true, y_pred),
    }
    for avg in ("macro", "weighted"):
        out[f"precision_{avg}"] = precision_score(
            y_true, y_pred, labels=labels, average=avg, zero_division=0
        )
        out[f"recall_{avg}"] = recall_score(
            y_true, y_pred, labels=labels, average=avg, zero_division=0
        )
        out[f"f1_{avg}"] = f1_score(y_true, y_pred, labels=labels, average=avg, zero_division=0)
    if len(np.unique(y_true)) == len(labels):
        out["roc_auc_macro_ovr"] = roc_auc_score(
            y_true, y_prob, multi_class="ovr", average="macro", labels=labels
        )
    return {k: float(v) for k, v in out.items()}


CI_METRICS = ("accuracy", "balanced_accuracy", "f1_macro", "mcc", "roc_auc_macro_ovr")


def bootstrap_ci(
    y_true: np.ndarray, y_prob: np.ndarray, n_resamples: int = 1000, seed: int = 42
) -> dict:
    """95% percentile intervals from resampling the test images with replacement."""
    rng = np.random.default_rng(seed)
    n = len(y_true)
    samples = {k: [] for k in CI_METRICS}
    for _ in range(n_resamples):
        idx = rng.integers(0, n, n)
        if len(np.unique(y_true[idx])) < y_prob.shape[1]:
            continue  # AUC is undefined when a class is missing from the resample
        m = compute_metrics(y_true[idx], y_prob[idx])
        for k in CI_METRICS:
            samples[k].append(m[k])
    return {
        k: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] for k, v in samples.items()
    }


def mcnemar(y_true: np.ndarray, pred_a: np.ndarray, pred_b: np.ndarray) -> dict:
    """McNemar's test on the images where exactly one of two models is correct.

    Exact binomial test below 25 discordant pairs, otherwise chi-square with
    continuity correction (Dietterich, 1998).
    """
    a_ok, b_ok = pred_a == y_true, pred_b == y_true
    b = int(np.sum(a_ok & ~b_ok))  # A right, B wrong
    c = int(np.sum(~a_ok & b_ok))  # A wrong, B right
    if b + c == 0:
        return {"a_only": b, "b_only": c, "statistic": 0.0, "p_value": 1.0, "method": "none"}
    if b + c < 25:
        p = min(1.0, 2 * binom.cdf(min(b, c), b + c, 0.5))
        return {
            "a_only": b,
            "b_only": c,
            "statistic": float(min(b, c)),
            "p_value": float(p),
            "method": "exact",
        }
    stat = (abs(b - c) - 1) ** 2 / (b + c)
    return {
        "a_only": b,
        "b_only": c,
        "statistic": float(stat),
        "p_value": float(chi2.sf(stat, 1)),
        "method": "chi2",
    }


def holm(p_values: list[float]) -> list[float]:
    """Holm-Bonferroni adjusted p-values, in the original order."""
    m = len(p_values)
    order = np.argsort(p_values)
    adjusted = np.empty(m)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (m - rank) * p_values[i])
        adjusted[i] = min(1.0, running)
    return adjusted.tolist()
