"""Figures that justify the near-duplicate threshold (E04) and audit the split (E05)."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from sugarcane.data.dedup import hamming_matrix, load_rgb  # noqa: E402


def hex_to_uint64(values) -> np.ndarray:
    return np.array([int(v, 16) for v in values], dtype=np.uint64)


def nearest_neighbour_distances(dist: np.ndarray) -> np.ndarray:
    d = dist.astype(np.int32).copy()
    np.fill_diagonal(d, 999)
    return d.min(axis=1)


def plot_nn_histogram(groups: pd.DataFrame, threshold: int, path: Path) -> np.ndarray:
    nn = nearest_neighbour_distances(hamming_matrix(hex_to_uint64(groups["phash"])))
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(nn, bins=np.arange(0, nn.max() + 2) - 0.5, color="#4C72B0")
    ax.axvline(threshold + 0.5, color="crimson", ls="--", label=f"Eşik (≤ {threshold})")
    ax.set_xlabel("En yakın komşuya pHash Hamming uzaklığı")
    ax.set_ylabel("Görüntü sayısı")
    ax.set_title("Her görüntünün en yakın komşusuna uzaklığı")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return nn


def plot_pairs_by_distance(
    groups: pd.DataFrame, raw_dir: Path, path: Path, distances=range(0, 15, 2), per_row: int = 3
) -> None:
    """For selected pHash distances, show example image pairs side by side."""
    dist = hamming_matrix(hex_to_uint64(groups["phash"]))
    rng = np.random.default_rng(0)
    rows = []
    for d in distances:
        a, b = np.nonzero(np.triu(dist == d, k=1))
        if len(a):
            pick = rng.choice(len(a), min(per_row, len(a)), replace=False)
            rows.append((d, [(a[i], b[i]) for i in pick]))
    fig, axes = plt.subplots(len(rows), per_row * 2, figsize=(per_row * 3.2, len(rows) * 1.9))
    axes = np.atleast_2d(axes)
    for r, (d, pairs) in enumerate(rows):
        for c in range(per_row * 2):
            axes[r, c].axis("off")
        for k, (i, j) in enumerate(pairs):
            for m, idx in enumerate((i, j)):
                ax = axes[r, 2 * k + m]
                img = load_rgb(raw_dir / groups["path"].iloc[idx])
                img.thumbnail((160, 160))
                ax.imshow(img)
                ax.set_title(groups["label"].iloc[idx], fontsize=7)
        axes[r, 0].text(
            -0.15,
            0.5,
            f"d={d}",
            transform=axes[r, 0].transAxes,
            ha="right",
            va="center",
            fontsize=10,
            weight="bold",
        )
    fig.suptitle("pHash uzaklığına göre örnek görüntü çiftleri", y=1.0)
    fig.tight_layout()
    fig.savefig(path, dpi=110, bbox_inches="tight", pil_kwargs={"quality": 80})
    plt.close(fig)


def leakage_audit(
    split: pd.DataFrame,
    raw_dir: Path | None = None,
    fig_path: Path | None = None,
    n_pairs: int = 20,
) -> pd.DataFrame:
    """Closest training image (pHash distance) for every test image.

    Returns one row per test image, sorted by distance. When fig_path is given, the
    n_pairs closest pairs are drawn side by side.
    """
    dist = hamming_matrix(hex_to_uint64(split["phash"]))
    test = np.flatnonzero(split["split"].to_numpy() == "test")
    train = np.flatnonzero(split["split"].to_numpy() == "train")
    sub = dist[np.ix_(test, train)]
    nearest = train[sub.argmin(axis=1)]
    out = (
        pd.DataFrame(
            {
                "test_path": split["path"].to_numpy()[test],
                "train_path": split["path"].to_numpy()[nearest],
                "phash_distance": sub.min(axis=1),
            }
        )
        .sort_values("phash_distance", kind="stable")
        .reset_index(drop=True)
    )
    if fig_path is not None and raw_dir is not None:
        top = out.head(n_pairs)
        cols = 4
        rows = int(np.ceil(len(top) / cols))
        fig, axes = plt.subplots(rows, cols * 2, figsize=(cols * 3.4, rows * 1.9))
        axes = np.atleast_2d(axes)
        for ax in axes.ravel():
            ax.axis("off")
        for k, row in enumerate(top.itertuples()):
            r, c = divmod(k, cols)
            for m, (p, tag) in enumerate(((row.test_path, "test"), (row.train_path, "train"))):
                img = load_rgb(raw_dir / p)
                img.thumbnail((160, 160))
                axes[r, 2 * c + m].imshow(img)
                axes[r, 2 * c + m].set_title(f"{tag} · d={row.phash_distance}", fontsize=7)
        fig.suptitle("Test görüntüleri ve eğitimdeki en yakın komşuları", y=1.0)
        fig.tight_layout()
        fig.savefig(fig_path, dpi=110, bbox_inches="tight", pil_kwargs={"quality": 80})
        plt.close(fig)
    return out
