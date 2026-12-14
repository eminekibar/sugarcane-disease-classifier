from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from sugarcane.config import CLASS_NAMES
from sugarcane.data.split import make_split


@pytest.fixture
def grouped_df():
    """1000 images, 5 classes, groups of 1-3 images (like near-duplicates)."""
    rng = np.random.default_rng(1)
    rows, gid = [], 0
    for label in CLASS_NAMES:
        n = 0
        while n < 200:
            size = int(rng.choice([1, 1, 1, 2, 3]))
            for _ in range(size):
                rows.append({"path": f"{label}/{n}.jpg", "label": label, "group_id": gid})
                n += 1
            gid += 1
    return pd.DataFrame(rows)


def test_subsets_are_disjoint_and_complete(grouped_df):
    df, _ = make_split(grouped_df, seeds=range(5))
    assert set(df["split"]) == {"train", "val", "test"}
    assert df["path"].is_unique
    assert len(df) == len(grouped_df)


def test_no_group_in_two_subsets(grouped_df):
    df, _ = make_split(grouped_df, seeds=range(5))
    assert (df.groupby("group_id")["split"].nunique() == 1).all()


def test_ratios_close_to_70_10_20(grouped_df):
    df, _ = make_split(grouped_df, seeds=range(5))
    shares = df["split"].value_counts(normalize=True)
    for name, target in {"train": 0.7, "val": 0.1, "test": 0.2}.items():
        assert abs(shares[name] - target) <= 0.015


def test_class_proportions_preserved(grouped_df):
    df, _ = make_split(grouped_df, seeds=range(5))
    overall = df["label"].value_counts(normalize=True)
    for _, part in df.groupby("split"):
        share = part["label"].value_counts(normalize=True)
        assert (share - overall).abs().max() <= 0.03


def test_same_seed_same_split(grouped_df):
    a, seed_a = make_split(grouped_df, seeds=range(5))
    b, seed_b = make_split(grouped_df, seeds=range(5))
    assert seed_a == seed_b
    assert a["split"].equals(b["split"])


SPLIT_CSV = Path(__file__).parents[1] / "data" / "splits" / "split_v1.csv"
RAW_DIR = Path(__file__).parents[1] / "data" / "raw"


def test_committed_split_has_no_leakage():
    df = pd.read_csv(SPLIT_CSV)
    assert df["path"].is_unique and df["md5"].is_unique
    assert (df.groupby("group_id")["split"].nunique() == 1).all()
    shares = df["split"].value_counts(normalize=True)
    assert abs(shares["train"] - 0.7) <= 0.015
    assert abs(shares["val"] - 0.1) <= 0.015
    assert abs(shares["test"] - 0.2) <= 0.015
    assert (df["label"].map(CLASS_NAMES.index) == df["label_idx"]).all()


@pytest.mark.skipif(not RAW_DIR.exists(), reason="raw dataset is not part of the repository")
def test_every_listed_file_exists():
    df = pd.read_csv(SPLIT_CSV)
    assert all((RAW_DIR / p).exists() for p in df["path"])
