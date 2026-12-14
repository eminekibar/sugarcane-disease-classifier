"""Predicts the disease class of one or more leaf photos with a trained run.

Usage:
  python -m sugarcane.predict --run artifacts/runs/cnn_final/seed42 photo1.jpg photo2.jpg

Prints the class probabilities and writes <photo>_gradcam.png next to each photo.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import keras  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import yaml  # noqa: E402
from PIL import Image, ImageOps  # noqa: E402

from sugarcane.config import CLASS_NAMES, CLASS_NAMES_TR  # noqa: E402
from sugarcane.data.pipeline import prepare_single_image  # noqa: E402
from sugarcane.explain.gradcam import gradcam, overlay  # noqa: E402


def predict_file(model, config: dict, path: Path) -> tuple[str, np.ndarray, Path]:
    image = np.asarray(ImageOps.exif_transpose(Image.open(path)).convert("RGB"))
    x = prepare_single_image(image, config["img_size"], config["resize_method"])[0].numpy()
    heat, k, prob = gradcam(model, x)
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2), gridspec_kw={"width_ratios": [1, 1, 1.3]})
    axes[0].imshow(x.astype("uint8"))
    axes[0].set_title(path.name, fontsize=9)
    axes[1].imshow(overlay(x, heat))
    axes[1].set_title("Grad-CAM", fontsize=9)
    for ax in axes[:2]:
        ax.axis("off")
    axes[2].barh([CLASS_NAMES_TR[c] for c in CLASS_NAMES], prob)
    axes[2].set_xlim(0, 1)
    axes[2].set_title(f"Tahmin: {CLASS_NAMES_TR[CLASS_NAMES[k]]} (%{100 * prob[k]:.1f})")
    fig.tight_layout()
    out = path.with_name(f"{path.stem}_gradcam.png")
    fig.savefig(out, dpi=100)
    plt.close(fig)
    return CLASS_NAMES[k], prob, out


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="sugarcane.predict")
    ap.add_argument("--run", default="artifacts/runs/cnn_final/seed42")
    ap.add_argument("images", nargs="+")
    a = ap.parse_args(argv)
    run = Path(a.run)
    config = yaml.safe_load((run / "config.yaml").read_text(encoding="utf-8"))
    model = keras.models.load_model(run / "model.keras")
    for name in a.images:
        label, prob, out = predict_file(model, config, Path(name))
        print(f"\n{name}")
        for c, p in sorted(zip(CLASS_NAMES, prob, strict=True), key=lambda t: -t[1]):
            print(f"  {CLASS_NAMES_TR[c]:<20} %{100 * p:5.1f}")
        print(f"  -> Tahmin: {CLASS_NAMES_TR[label]}   (görsel: {out})")


if __name__ == "__main__":
    main()
