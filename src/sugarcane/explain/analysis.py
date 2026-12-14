"""Error analysis on the test subset (C10). Reporting only: no model is changed afterwards.

Usage: python -m sugarcane.explain.analysis --run <run folder> [--image-dir data/processed]
Writes errors.csv, confused_pairs.csv and figures/gradcam_grid.jpg into the run folder.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import keras
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import yaml  # noqa: E402
from PIL import Image  # noqa: E402

from sugarcane.config import CLASS_NAMES, CLASS_NAMES_TR  # noqa: E402
from sugarcane.data.pipeline import prepare_single_image  # noqa: E402
from sugarcane.explain.gradcam import gradcam, overlay  # noqa: E402


def error_tables(pred: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    y, prob = pred["y_true"], pred["y_prob"]
    y_hat = prob.argmax(1)
    wrong = np.flatnonzero(y_hat != y)
    errors = pd.DataFrame(
        {
            "path": pred["paths"][wrong],
            "true": [CLASS_NAMES[i] for i in y[wrong]],
            "predicted": [CLASS_NAMES[i] for i in y_hat[wrong]],
            "confidence": prob[wrong, y_hat[wrong]].round(4),
            "true_class_prob": prob[wrong, y[wrong]].round(4),
        }
    ).sort_values("confidence", ascending=False)
    pairs = (
        errors.groupby(["true", "predicted"])
        .size()
        .rename("count")
        .reset_index()
        .sort_values("count", ascending=False)
    )
    return errors.reset_index(drop=True), pairs.reset_index(drop=True)


def gradcam_grid(model, pred: dict, image_dir: Path, config: dict, out: Path, seed: int = 0):
    """One correct and one wrong test example per class (when available), with Grad-CAM."""
    rng = np.random.default_rng(seed)
    y, prob = pred["y_true"], pred["y_prob"]
    y_hat = prob.argmax(1)
    fig, axes = plt.subplots(len(CLASS_NAMES), 4, figsize=(10, 2.6 * len(CLASS_NAMES)))
    for k, name in enumerate(CLASS_NAMES):
        cases = (((y == k) & (y_hat == k), "doğru"), ((y == k) & (y_hat != k), "yanlış"))
        for col, (mask, tag) in enumerate(cases):
            ax_img, ax_cam = axes[k, 2 * col], axes[k, 2 * col + 1]
            ax_img.axis("off")
            ax_cam.axis("off")
            idx = np.flatnonzero(mask)
            if len(idx) == 0:
                ax_img.set_title(f"{CLASS_NAMES_TR[name]}: {tag} örnek yok", fontsize=8)
                continue
            i = int(rng.choice(idx))
            raw = np.asarray(Image.open(image_dir / str(pred["paths"][i])).convert("RGB"))
            x = prepare_single_image(raw, config["img_size"], config["resize_method"])[0].numpy()
            heat, cls, p = gradcam(model, x)
            ax_img.imshow(x.astype("uint8"))
            ax_img.set_title(f"Gerçek: {CLASS_NAMES_TR[name]} ({tag})", fontsize=8)
            ax_cam.imshow(overlay(x, heat))
            ax_cam.set_title(
                f"Tahmin: {CLASS_NAMES_TR[CLASS_NAMES[cls]]} %{100 * p[cls]:.0f}", fontsize=8
            )
    fig.tight_layout()
    fig.savefig(out, dpi=110, pil_kwargs={"quality": 85})
    plt.close(fig)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="sugarcane.explain.analysis")
    ap.add_argument("--run", required=True)
    ap.add_argument("--image-dir", default=None, help="default: image_dir from config.yaml")
    a = ap.parse_args(argv)
    run = Path(a.run)
    config = yaml.safe_load((run / "config.yaml").read_text(encoding="utf-8"))
    pred = dict(np.load(run / "predictions_test.npz"))
    errors, pairs = error_tables(pred)
    errors.to_csv(run / "errors.csv", index=False)
    pairs.to_csv(run / "confused_pairs.csv", index=False)
    (run / "figures").mkdir(exist_ok=True)
    model = keras.models.load_model(run / "model.keras")
    image_dir = Path(a.image_dir or config["image_dir"])
    gradcam_grid(model, pred, image_dir, config, run / "figures" / "gradcam_grid.jpg")
    print(f"{len(errors)} errors\n", pairs.head(10).to_string(index=False))


if __name__ == "__main__":
    main()
