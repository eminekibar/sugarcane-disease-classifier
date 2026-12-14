import numpy as np
import pandas as pd
from PIL import Image

from sugarcane.data.dedup import (
    group_near_duplicates,
    hamming_matrix,
    perceptual_hashes,
    remove_exact_duplicates,
)


def test_hamming_matrix_counts_bits():
    h = np.array([0b0000, 0b1011, 0b1111], dtype=np.uint64)
    d = hamming_matrix(h)
    assert d[0, 1] == 3 and d[0, 2] == 4 and d[1, 2] == 1
    assert (np.diag(d) == 0).all()


def test_grouping_requires_both_hashes_close():
    ph = np.array([0, 1, 0xFFFF], dtype=np.uint64)
    dh = np.array([0, 0xFF, 0xFFFF], dtype=np.uint64)
    # 0 and 1: pHash distance 1 but dHash distance 8 > 4, so not grouped.
    assert len(set(group_near_duplicates(ph, dh, phash_max=2, dhash_max=4))) == 3
    assert group_near_duplicates(ph, dh, phash_max=2, dhash_max=8).tolist()[:2] == [0, 0]


def test_grouping_is_transitive():
    ph = np.array([0b000, 0b001, 0b011], dtype=np.uint64)
    groups = group_near_duplicates(ph, ph, phash_max=1, dhash_max=1)
    assert len(set(groups)) == 1


def test_remove_exact_duplicates_keeps_first_path():
    df = pd.DataFrame({"path": ["b.jpg", "a.jpg", "c.jpg"], "md5": ["x", "x", "y"]})
    kept, removed = remove_exact_duplicates(df)
    assert kept["path"].tolist() == ["a.jpg", "c.jpg"]
    assert removed["path"].tolist() == ["b.jpg"]


def test_perceptual_hash_is_stable_under_resize(tmp_path):
    rng = np.random.default_rng(0)
    img = Image.fromarray(rng.integers(0, 255, (64, 64, 3), dtype=np.uint8)).resize((256, 256))
    img.save(tmp_path / "a.png")
    img.resize((200, 200)).save(tmp_path / "b.png")
    a = perceptual_hashes(tmp_path / "a.png")
    b = perceptual_hashes(tmp_path / "b.png")
    phash = hamming_matrix(np.array([a[0], b[0]], dtype=np.uint64))[0, 1]
    dhash = hamming_matrix(np.array([a[1], b[1]], dtype=np.uint64))[0, 1]
    assert phash <= 8 and dhash <= 14
