"""Model comparison on run folders with synthetic predictions (no training)."""

import json

import numpy as np
import pytest

from sugarcane.config import CLASS_NAMES
from sugarcane.evaluation.compare import comparison_table, mcnemar_table, plot_comparison
from sugarcane.evaluation.evaluate import evaluate_run


def make_run(path, accuracy, seed):
    path.mkdir()
    rng = np.random.default_rng(seed)
    for split, n in (("train", 20), ("val", 6), ("test", 30)):
        # Same labels in every run (same split); predictions differ by model.
        y = np.repeat(np.arange(5), n)
        pred = np.where(rng.random(len(y)) < accuracy, y, rng.integers(0, 5, len(y)))
        prob = np.full((len(y), 5), 0.05, dtype="float32")
        prob[np.arange(len(y)), pred] = 0.8
        np.savez(
            path / f"predictions_{split}.npz",
            y_true=y,
            y_prob=prob,
            paths=np.array([str(i) for i in range(len(y))]),
            class_names=np.array(CLASS_NAMES),
        )
    history = {"loss": [1, 0.5], "val_loss": [1, 0.6], "accuracy": [0.5, 0.8]}
    history["val_accuracy"] = [0.5, 0.7]
    (path / "history.json").write_text(json.dumps(history))
    info = {
        "model": path.name,
        "best_epoch": 2,
        "total_params": 1000 * seed,
        "trainable_params": 100 * seed,
        "train_seconds": 10.0 * seed,
    }
    (path / "run.json").write_text(json.dumps(info))
    evaluate_run(path, with_ci=False)
    return path


@pytest.fixture
def runs(tmp_path):
    return {
        "CNN": make_run(tmp_path / "cnn", 0.75, 1),
        "ResNet50V2": make_run(tmp_path / "resnet", 0.9, 2),
        "DenseNet121": make_run(tmp_path / "densenet", 0.92, 3),
    }


def test_comparison_table_has_one_row_per_model(runs, tmp_path):
    table = comparison_table(runs, measure_latency=False)
    assert table["Model"].tolist() == list(runs)
    for col in ("Train Acc.", "Val Acc.", "Accuracy", "Balanced Acc.", "MCC", "F1", "ROC AUC"):
        assert table[col].between(0, 1).all() or col == "MCC"
    plot_comparison(table, tmp_path / "comparison.png")
    assert (tmp_path / "comparison.png").exists()


def test_mcnemar_table_compares_reference_with_others(runs):
    table = mcnemar_table("CNN", runs)
    assert len(table) == 2
    assert (table["p (Holm)"] >= table["p"]).all()
    assert table["p (Holm)"].le(1).all()


def test_missing_evaluation_gives_clear_error(runs):
    (runs["CNN"] / "metrics_test.json").unlink()
    with pytest.raises(FileNotFoundError, match="evaluate"):
        comparison_table(runs, measure_latency=False)
