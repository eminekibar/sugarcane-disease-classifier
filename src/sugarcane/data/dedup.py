"""Exact and near-duplicate detection.

Exact duplicates (identical bytes, same MD5) are removed: keeping them would count
the same picture twice in the test metrics. Near duplicates (same photo re-saved,
slightly cropped or resized) are kept but grouped, so that the split can place a
whole group in a single subset.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import imagehash
import numpy as np
import pandas as pd
from PIL import Image, ImageOps

from sugarcane.config import CLASS_NAMES

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png"}


def list_images(raw_dir: Path) -> pd.DataFrame:
    """Return one row per image with its path relative to raw_dir and its class."""
    rows = []
    for label in CLASS_NAMES:
        for path in sorted((raw_dir / label).iterdir()):
            if path.suffix.lower() in IMAGE_SUFFIXES:
                rows.append({"path": path.relative_to(raw_dir).as_posix(), "label": label})
    if not rows:
        raise FileNotFoundError(f"No images found under {raw_dir}")
    return pd.DataFrame(rows)


def md5_of(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def load_rgb(path: Path) -> Image.Image:
    """Open an image, apply its EXIF orientation and convert it to RGB."""
    with Image.open(path) as img:
        return ImageOps.exif_transpose(img).convert("RGB")


def perceptual_hashes(path: Path) -> tuple[int, int]:
    img = load_rgb(path)
    return int(str(imagehash.phash(img)), 16), int(str(imagehash.dhash(img)), 16)


def hamming_matrix(hashes: np.ndarray) -> np.ndarray:
    """Pairwise Hamming distances between 64-bit hashes."""
    hashes = hashes.astype(np.uint64)
    xor = hashes[:, None] ^ hashes[None, :]
    bits = np.unpackbits(xor.view(np.uint8).reshape(len(hashes), len(hashes), 8), axis=-1)
    return bits.sum(axis=-1).astype(np.int16)


class UnionFind:
    def __init__(self, n: int):
        self.parent = list(range(n))

    def find(self, i: int) -> int:
        while self.parent[i] != i:
            self.parent[i] = self.parent[self.parent[i]]
            i = self.parent[i]
        return i

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[max(ra, rb)] = min(ra, rb)


def group_near_duplicates(
    phash: np.ndarray, dhash: np.ndarray, phash_max: int, dhash_max: int
) -> np.ndarray:
    """Group images whose pHash AND dHash distances are both within the thresholds."""
    n = len(phash)
    close = (hamming_matrix(phash) <= phash_max) & (hamming_matrix(dhash) <= dhash_max)
    uf = UnionFind(n)
    for a, b in zip(*np.nonzero(np.triu(close, k=1)), strict=True):
        uf.union(int(a), int(b))
    roots = [uf.find(i) for i in range(n)]
    # Renumber groups 0..k-1 in order of first appearance.
    mapping: dict[int, int] = {}
    return np.array([mapping.setdefault(r, len(mapping)) for r in roots])


def remove_exact_duplicates(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Keep the first file (by path) of each MD5 group. Returns (kept, removed)."""
    df = df.sort_values("path").reset_index(drop=True)
    dup = df.duplicated("md5", keep="first")
    return df[~dup].reset_index(drop=True), df[dup].reset_index(drop=True)


def has_exif_rotation(path: Path) -> bool:
    with Image.open(path) as img:
        return img.getexif().get(0x0112, 1) not in (1, None)


def build_groups(
    raw_dir: Path, phash_max: int = 8, dhash_max: int = 14
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Hash every image, drop exact duplicates and assign near-duplicate groups.

    Returns the kept images (path, label, md5, phash, dhash, exif_rotated, group_id)
    and the removed exact duplicates.
    """
    df = list_images(raw_dir)
    df["md5"] = [md5_of(raw_dir / p) for p in df["path"]]
    df["exif_rotated"] = [has_exif_rotation(raw_dir / p) for p in df["path"]]
    kept, removed = remove_exact_duplicates(df)
    hashes = [perceptual_hashes(raw_dir / p) for p in kept["path"]]
    kept["phash"] = [f"{h[0]:016x}" for h in hashes]
    kept["dhash"] = [f"{h[1]:016x}" for h in hashes]
    ph = np.array([h[0] for h in hashes], dtype=np.uint64)
    dh = np.array([h[1] for h in hashes], dtype=np.uint64)
    kept["group_id"] = group_near_duplicates(ph, dh, phash_max, dhash_max)
    return kept, removed
