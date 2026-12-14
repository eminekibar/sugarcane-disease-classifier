"""Writes every metric, table and figure the assignment asks for, for one run folder."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402
from sklearn.metrics import (  # noqa: E402
    auc,
    classification_report,
    confusion_matrix,
    roc_curve,
)
from sklearn.preprocessing import label_binarize  # noqa: E402

from sugarcane.config import CLASS_NAMES, CLASS_NAMES_TR  # noqa: E402
from sugarcane.evaluation.metrics import bootstrap_ci, compute_metrics  # noqa: E402

TR = [CLASS_NAMES_TR[c] for c in CLASS_NAMES]


def load_predictions(run_dir: Path, split: str) -> tuple[np.ndarray, np.ndarray]:
    data = np.load(Path(run_dir) / f"predictions_{split}.npz")
    return data["y_true"], data["y_prob"]


def plot_confusion(y_true, y_pred, path: Path, title: str) -> None:
    cm = confusion_matrix(y_true, y_pred, labels=range(len(CLASS_NAMES)))
    norm = cm / cm.sum(axis=1, keepdims=True).clip(min=1)
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))
    for ax, data, fmt, sub in (
        (axes[0], cm, "d", "Sayı"),
        (axes[1], norm, ".2f", "Satıra göre oran"),
    ):
        ax.imshow(data, cmap="Blues")
        ax.set_xticks(range(len(TR)), TR, rotation=35, ha="right")
        ax.set_yticks(range(len(TR)), TR)
        ax.set_xlabel("Tahmin edilen sınıf")
        ax.set_ylabel("Gerçek sınıf")
        ax.set_title(sub)
        limit = data.max() / 2
        for i in range(data.shape[0]):
            for j in range(data.shape[1]):
                ax.text(
                    j,
                    i,
                    format(data[i, j], fmt),
                    ha="center",
                    va="center",
                    color="white" if data[i, j] > limit else "black",
                )
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def plot_roc(y_true, y_prob, path: Path, title: str) -> dict:
    n = y_prob.shape[1]
    y_bin = label_binarize(y_true, classes=range(n))
    fig, ax = plt.subplots(figsize=(6.5, 6))
    grid = np.linspace(0, 1, 501)
    tprs, aucs = [], {}
    for k in range(n):
        fpr, tpr, _ = roc_curve(y_bin[:, k], y_prob[:, k])
        aucs[CLASS_NAMES[k]] = float(auc(fpr, tpr))
        tprs.append(np.interp(grid, fpr, tpr))
        ax.plot(fpr, tpr, lw=1.4, label=f"{TR[k]} (AUC={aucs[CLASS_NAMES[k]]:.3f})")
    macro = np.mean(tprs, axis=0)
    ax.plot(grid, macro, "k--", lw=2, label=f"Macro ortalama (AUC={auc(grid, macro):.3f})")
    fpr, tpr, _ = roc_curve(y_bin.ravel(), y_prob.ravel())
    ax.plot(fpr, tpr, ":", color="gray", lw=2, label=f"Micro ortalama (AUC={auc(fpr, tpr):.3f})")
    ax.plot([0, 1], [0, 1], color="lightgray", lw=1)
    ax.set_xlabel("Yanlış pozitif oranı")
    ax.set_ylabel("Doğru pozitif oranı")
    ax.set_title(title)
    ax.legend(loc="lower right", fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return aucs


def plot_history(history: dict, best_epoch: int, path: Path, title: str) -> None:
    epochs = np.arange(1, len(history["loss"]) + 1)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2))
    for ax, key, label in ((axes[0], "accuracy", "Accuracy"), (axes[1], "loss", "Loss")):
        ax.plot(epochs, history[key], label=f"Eğitim {label.lower()}")
        ax.plot(epochs, history[f"val_{key}"], label=f"Doğrulama {label.lower()}")
        ax.axvline(best_epoch, color="gray", ls="--", lw=1, label=f"En iyi epoch ({best_epoch})")
        ax.set_xlabel("Epoch")
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax.set_ylabel(label)
        ax.set_title(f"{label} değişimi")
        ax.legend()
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def evaluate_run(run_dir: Path, title: str | None = None, with_ci: bool = True) -> dict:
    """Writes metrics_<split>.json, figures/, classification reports and the accuracy table."""
    run_dir = Path(run_dir)
    fig_dir = run_dir / "figures"
    fig_dir.mkdir(exist_ok=True)
    info = json.loads((run_dir / "run.json").read_text())
    title = title or info["model"]
    history = json.loads((run_dir / "history.json").read_text())
    plot_history(history, info["best_epoch"], fig_dir / "history.png", title)

    result = {"model": info["model"], "accuracy": {}}
    for split in ("train", "val", "test"):
        if not (run_dir / f"predictions_{split}.npz").exists():
            continue
        y_true, y_prob = load_predictions(run_dir, split)
        metrics = compute_metrics(y_true, y_prob)
        result["accuracy"][split] = metrics["accuracy"]
        result[split] = metrics
    if "test" in result:
        y_true, y_prob = load_predictions(run_dir, "test")
        y_pred = y_prob.argmax(1)
        plot_confusion(y_true, y_pred, fig_dir / "confusion_matrix.png", f"{title} · test")
        result["test"]["roc_auc_per_class"] = plot_roc(
            y_true, y_prob, fig_dir / "roc.png", f"{title} · test ROC"
        )
        report = classification_report(y_true, y_pred, target_names=CLASS_NAMES, digits=4)
        (run_dir / "classification_report.txt").write_text(report)
        report_dict = classification_report(
            y_true, y_pred, target_names=CLASS_NAMES, digits=4, output_dict=True
        )
        pd.DataFrame(report_dict).T.to_csv(run_dir / "classification_report.csv")
        if with_ci:
            result["test"]["ci95"] = bootstrap_ci(y_true, y_prob)
    for split in ("train", "val", "test"):
        if split in result:
            (run_dir / f"metrics_{split}.json").write_text(json.dumps(result[split], indent=2))
    labels = {"train": "Train Accuracy", "val": "Validation Accuracy", "test": "Test Accuracy"}
    pd.DataFrame(
        [{"Ölçüt": labels[s], "Değer": round(v, 4)} for s, v in result["accuracy"].items()]
    ).to_csv(run_dir / "accuracy_table.csv", index=False)
    return result
