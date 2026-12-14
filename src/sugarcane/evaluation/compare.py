"""Comparison of the custom CNN with the transfer learning models."""

from __future__ import annotations

import json
import time
from pathlib import Path

import keras
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from sugarcane.config import IMG_SIZE  # noqa: E402
from sugarcane.evaluation.evaluate import load_predictions  # noqa: E402
from sugarcane.evaluation.metrics import holm, mcnemar  # noqa: E402

COLUMNS = {
    "accuracy": "Accuracy",
    "balanced_accuracy": "Balanced Acc.",
    "mcc": "MCC",
    "precision_macro": "Precision",
    "recall_macro": "Recall",
    "f1_macro": "F1",
    "roc_auc_macro_ovr": "ROC AUC",
}


def cpu_latency_ms(model_path: Path, repeats: int = 100) -> float:
    """Median batch-1 inference time on the current machine (10 warm-up calls)."""
    model = keras.models.load_model(model_path)
    x = np.random.default_rng(0).uniform(0, 255, (1, IMG_SIZE, IMG_SIZE, 3)).astype("float32")
    for _ in range(10):
        model(x, training=False)
    times = []
    for _ in range(repeats):
        t = time.perf_counter()
        model(x, training=False)
        times.append((time.perf_counter() - t) * 1000)
    return float(np.median(times))


def comparison_table(runs: dict[str, Path], measure_latency: bool = True) -> pd.DataFrame:
    rows = []
    for name, run_dir in runs.items():
        run_dir = Path(run_dir)
        missing = [
            f
            for f in ("run.json", "metrics_train.json", "metrics_val.json", "metrics_test.json")
            if not (run_dir / f).exists()
        ]
        if missing:
            raise FileNotFoundError(f"{run_dir}: missing {missing}; run `evaluate` first")
        m = {
            s: json.loads((run_dir / f"metrics_{s}.json").read_text())
            for s in ("train", "val", "test")
        }
        info = json.loads((run_dir / "run.json").read_text())
        row = {
            "Model": name,
            "Train Acc.": m["train"]["accuracy"],
            "Val Acc.": m["val"]["accuracy"],
            "Val F1": m["val"]["f1_macro"],
        }
        for key, col in COLUMNS.items():
            row[col] = m["test"].get(key)
            if key in m["test"].get("ci95", {}):
                lo, hi = m["test"]["ci95"][key]
                row[f"{col} %95 GA"] = f"[{lo:.3f}, {hi:.3f}]"
        row["Parametre"] = info.get("total_params")
        row["Eğitilen parametre"] = info.get("trainable_params")
        model_path = run_dir / "model.keras"
        row["Dosya (MB)"] = (
            round(model_path.stat().st_size / 2**20, 1) if model_path.exists() else None
        )
        row["Eğitim süresi (sn)"] = info.get("train_seconds")
        if measure_latency and model_path.exists():
            row["CPU çıkarım (ms)"] = round(cpu_latency_ms(model_path), 1)
        rows.append(row)
    return pd.DataFrame(rows)


def mcnemar_table(reference: str, runs: dict[str, Path]) -> pd.DataFrame:
    y_true, ref_prob = load_predictions(runs[reference], "test")
    rows = []
    for name, run_dir in runs.items():
        if name == reference:
            continue
        y2, prob = load_predictions(run_dir, "test")
        assert np.array_equal(y_true, y2), "Runs must use the same test subset"
        r = mcnemar(y_true, ref_prob.argmax(1), prob.argmax(1))
        rows.append(
            {
                "Karşılaştırma": f"{reference} - {name}",
                f"Yalnız {reference} doğru": r["a_only"],
                f"Yalnız {name} doğru": r["b_only"],
                "Yöntem": r["method"],
                "p": r["p_value"],
            }
        )
    table = pd.DataFrame(rows)
    table["p (Holm)"] = holm(table["p"].tolist())
    return table


def plot_comparison(table: pd.DataFrame, path: Path) -> None:
    metrics = ["Accuracy", "Balanced Acc.", "MCC", "F1", "ROC AUC"]
    x = np.arange(len(metrics))
    width = 0.8 / len(table)
    fig, ax = plt.subplots(figsize=(11, 4.8))
    for i, (_, row) in enumerate(table.iterrows()):
        ax.bar(x + i * width, [row[m] for m in metrics], width, label=row["Model"])
    ax.set_xticks(x + width * (len(table) - 1) / 2, metrics)
    ax.set_ylim(min(0.5, table[metrics].min().min() - 0.05), 1.0)
    ax.set_ylabel("Test skoru")
    ax.set_title("Modellerin test kümesi karşılaştırması")
    ax.legend(ncol=3, fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)
