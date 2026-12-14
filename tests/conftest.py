"""Synthetic dataset fixture: no real data is used in tests or CI."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from PIL import Image

from sugarcane.config import CLASS_NAMES


@pytest.fixture(scope="session")
def synthetic_dataset(tmp_path_factory):
    """5 classes x 12 small JPEGs, each class with its own base colour.

    Returns (image_dir, manifest) where the manifest has the split columns used by
    the pipeline (7/1/2 images per 10 in train/val/test, rounded per class).
    """
    root = tmp_path_factory.mktemp("synthetic")
    rng = np.random.default_rng(0)
    rows = []
    for k, label in enumerate(CLASS_NAMES):
        (root / label).mkdir()
        for i in range(12):
            base = np.zeros((48, 40, 3)) + [40 * k + 30, 200 - 30 * k, 90]
            pixels = np.clip(base + rng.normal(0, 20, base.shape), 0, 255).astype("uint8")
            rel = f"{label}/img_{i:02d}.jpg"
            Image.fromarray(pixels).save(root / rel)
            split = "train" if i < 8 else ("val" if i < 10 else "test")
            rows.append(
                {
                    "path": rel,
                    "image": rel,
                    "label": label,
                    "label_idx": k,
                    "group_id": k * 100 + i,
                    "split": split,
                }
            )
    return root, pd.DataFrame(rows)
