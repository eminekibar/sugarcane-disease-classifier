"""Stratified, group-aware 70/10/20 split.

StratifiedGroupKFold with 10 folds keeps class proportions per fold and never puts
one group in two folds. Folds are then assigned: 7 train, 1 validation, 2 test.
Several seeds are tried and the one whose subset sizes are closest to 70/10/20 is
kept. Only subset sizes are compared, never model results.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

from sugarcane.config import CLASS_NAMES, SPLIT_FOLDS

TARGET = {"train": 0.70, "val": 0.10, "test": 0.20}


def assign_split(df: pd.DataFrame, seed: int) -> pd.Series:
    sgkf = StratifiedGroupKFold(n_splits=10, shuffle=True, random_state=seed)
    fold = np.empty(len(df), dtype=int)
    for k, (_, idx) in enumerate(sgkf.split(df, df["label"], groups=df["group_id"])):
        fold[idx] = k
    names = (
        ["test"] * SPLIT_FOLDS["test"]
        + ["val"] * SPLIT_FOLDS["val"]
        + ["train"] * SPLIT_FOLDS["train"]
    )
    return pd.Series([names[f] for f in fold], index=df.index, name="split")


def ratio_error(split: pd.Series) -> float:
    shares = split.value_counts(normalize=True)
    return max(abs(shares.get(k, 0.0) - v) for k, v in TARGET.items())


def make_split(df: pd.DataFrame, seeds: range = range(50)) -> tuple[pd.DataFrame, int]:
    """Return df with label_idx and split columns, and the chosen seed."""
    best_seed = min(seeds, key=lambda s: ratio_error(assign_split(df, s)))
    out = df.copy()
    out["label_idx"] = out["label"].map(CLASS_NAMES.index)
    out["split"] = assign_split(out, best_seed)
    return out, best_seed


def split_table(df: pd.DataFrame) -> pd.DataFrame:
    """Class x subset counts with totals, for the report."""
    table = pd.crosstab(df["label"], df["split"], margins=True, margins_name="Toplam")
    return table[["train", "val", "test", "Toplam"]]
