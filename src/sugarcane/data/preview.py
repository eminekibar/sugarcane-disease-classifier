"""Augmentation preview figure and input pipeline throughput (E06)."""

from __future__ import annotations

import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import tensorflow as tf  # noqa: E402

from sugarcane.config import IMG_SIZE, SEED  # noqa: E402
from sugarcane.data.pipeline import build_dataset, make_augmenter, read_image, resize  # noqa: E402


def plot_augmentations(image_path: Path, out: Path, n: int = 8, seed: int = SEED) -> None:
    """The original training image and n augmented versions of it."""
    img = resize(read_image(tf.constant(str(image_path))), IMG_SIZE)
    augmenter = make_augmenter(seed)
    batch = tf.repeat(img[None], n, axis=0)
    augmented = augmenter(batch, training=True)
    fig, axes = plt.subplots(1, n + 1, figsize=(2 * (n + 1), 2.3))
    axes[0].imshow(img.numpy().astype("uint8"))
    axes[0].set_title("Orijinal", fontsize=9)
    for i in range(n):
        axes[i + 1].imshow(tf.clip_by_value(augmented[i], 0, 255).numpy().astype("uint8"))
        axes[i + 1].set_title(f"Artırma {i + 1}", fontsize=9)
    for ax in axes:
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(out, dpi=110, bbox_inches="tight", pil_kwargs={"quality": 85})
    plt.close(fig)


def measure_throughput(df: pd.DataFrame, image_dir: Path, batch_size: int = 32) -> dict:
    """Images per second for the augmented training pipeline: first (decode) and cached epoch."""
    ds = build_dataset(df, "train", batch_size=batch_size, augment=True, image_dir=image_dir)
    result = {}
    for epoch in ("first_epoch", "second_epoch"):
        start, n = time.perf_counter(), 0
        for x, _ in ds:
            n += int(x.shape[0])
        result[epoch] = round(n / (time.perf_counter() - start), 1)
    result["images"] = n
    return result
