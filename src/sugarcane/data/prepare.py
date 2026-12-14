"""Deterministic image cache: EXIF orientation, RGB, longest side reduced to 512 px.

No random operation happens here, so applying it to every subset is consistent with
the rule that validation and test images get only resizing and normalization.
Files keep their relative path, so the `path` column of the manifest works for both
the raw folder and the cache.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from sugarcane.config import CACHE_LONG_SIDE
from sugarcane.data.dedup import load_rgb


def prepare_images(manifest: pd.DataFrame, raw_dir: Path, out_dir: Path) -> int:
    count = 0
    for rel in manifest["path"]:
        dst = Path(out_dir) / rel
        if dst.exists():
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        img = load_rgb(Path(raw_dir) / rel)
        img.thumbnail((CACHE_LONG_SIDE, CACHE_LONG_SIDE))
        img.save(dst, format="JPEG", quality=95)
        count += 1
    return count
