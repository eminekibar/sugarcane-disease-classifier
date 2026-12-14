"""Evaluation of a run folder that follows the S01 contract, without training a model."""

import json

import numpy as np
import pandas as pd
import pytest

from sugarcane.config import CLASS_NAMES
from sugarcane.evaluation.evaluate import evaluate_run


def noisy_predictions(n_per_class: int, accuracy: float, seed: int):
    rng = np.random.default_rng(seed)
    y = np.repeat(np.arange(5), n_per_class)
    pred = np.where(rng.random(len(y)) < accuracy, y, rng.integers(0, 5, len(y)))
    prob = rng.dirichlet(np.ones(5), len(y)).astype("float32") * 0.3
    prob[np.arange(len(y)), pred] += 0.7
    return y, prob / prob.sum(axis=1, keepdims=True)


@pytest.fixture
def run_dir(tmp_path):
    for split, n, acc in (("train", 20, 0.95), ("val", 6, 0.85), ("test", 10, 0.8)):
        y, prob = noisy_predictions(n, acc, seed=len(split))
        np.savez(
            tmp_path / f"predictions_{split}.npz",
            y_true=y,
            y_prob=prob,
            paths=np.array([f"{split}/{i}.jpg" for i in range(len(y))]),
            class_names=np.array(CLASS_NAMES),
        )
    history = {
        "loss": [1.5, 1.0, 0.7],
        "val_loss": [1.4, 1.1, 1.2],
        "accuracy": [0.4, 0.6, 0.8],
        "val_accuracy": [0.45, 0.6, 0.58],
    }
    (tmp_path / "history.json").write_text(json.dumps(history))
    (tmp_path / "run.json").write_text(json.dumps({"model": "toy", "best_epoch": 2}))
    return tmp_path


def test_evaluate_run_writes_every_output(run_dir):
    result = evaluate_run(run_dir, with_ci=False)
    for name in (
        "metrics_train.json",
        "metrics_val.json",
        "metrics_test.json",
        "classification_report.txt",
        "classification_report.csv",
        "accuracy_table.csv",
        "figures/history.png",
        "figures/confusion_matrix.png",
        "figures/roc.png",
    ):
        assert (run_dir / name).exists(), name
    assert set(result["accuracy"]) == {"train", "val", "test"}
    assert set(result["test"]["roc_auc_per_class"]) == set(CLASS_NAMES)


def test_accuracy_table_matches_metrics(run_dir):
    evaluate_run(run_dir, with_ci=False)
    table = pd.read_csv(run_dir / "accuracy_table.csv")
    assert table["Ölçüt"].tolist() == ["Train Accuracy", "Validation Accuracy", "Test Accuracy"]
    test = json.loads((run_dir / "metrics_test.json").read_text())
    assert table["Değer"].iloc[2] == pytest.approx(test["accuracy"], abs=1e-4)


def test_confidence_intervals_written(run_dir):
    evaluate_run(run_dir, with_ci=True)
    ci = json.loads((run_dir / "metrics_test.json").read_text())["ci95"]
    assert set(ci) == {"accuracy", "balanced_accuracy", "f1_macro", "mcc", "roc_auc_macro_ovr"}
    assert all(lo <= hi for lo, hi in ci.values())


def test_run_without_test_predictions(run_dir):
    (run_dir / "predictions_test.npz").unlink()
    result = evaluate_run(run_dir, with_ci=False)
    assert "test" not in result
    assert not (run_dir / "metrics_test.json").exists()
