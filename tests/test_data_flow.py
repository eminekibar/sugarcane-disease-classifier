"""Integration: raw folder -> duplicates -> split -> cache -> tf.data -> evaluation."""

import json

import numpy as np
import pytest
from PIL import Image

from sugarcane.config import CLASS_NAMES
from sugarcane.data.dedup import build_groups
from sugarcane.data.pipeline import build_dataset
from sugarcane.data.prepare import prepare_images
from sugarcane.data.split import make_split
from sugarcane.evaluation.evaluate import evaluate_run

pytestmark = pytest.mark.integration


@pytest.fixture
def raw_dir(tmp_path):
    """10 distinct images per class, plus one exact copy and one resized copy per class."""
    rng = np.random.default_rng(0)
    root = tmp_path / "raw"
    for label in CLASS_NAMES:
        (root / label).mkdir(parents=True)
        for i in range(10):
            pixels = rng.integers(0, 255, (16, 12, 3), dtype=np.uint8)
            img = Image.fromarray(pixels).resize((96, 128), Image.NEAREST)
            img.save(root / label / f"{i:02d}.jpg", quality=95)
        (root / label / "00_copy.jpg").write_bytes((root / label / "00.jpg").read_bytes())
        Image.open(root / label / "01.jpg").resize((72, 96)).save(root / label / "01_small.jpg")
    return root


def test_raw_folder_to_evaluation(raw_dir, tmp_path):
    groups, removed = build_groups(raw_dir)
    assert len(removed) == len(CLASS_NAMES)  # one exact copy per class
    near = groups[groups["path"].str.contains("/01")]
    assert near.groupby("label")["group_id"].nunique().eq(1).all()  # resized copy grouped

    split, _ = make_split(groups, seeds=range(5))
    assert (split.groupby("group_id")["split"].nunique() == 1).all()

    cache = tmp_path / "processed"
    assert prepare_images(split, raw_dir, cache) == len(split)

    run = tmp_path / "run"
    run.mkdir()
    for name in ("train", "val", "test"):
        part = split[split["split"] == name]
        if part.empty:
            continue
        ds = build_dataset(split, name, img_size=32, batch_size=8, image_dir=cache)
        y = np.concatenate([b.numpy() for _, b in ds])
        np.testing.assert_array_equal(y, part["label_idx"])
        # Stand-in for a trained model: predict the true class with probability 0.6.
        prob = np.full((len(y), 5), 0.1, dtype="float32")
        prob[np.arange(len(y)), y] = 0.6
        np.savez(
            run / f"predictions_{name}.npz",
            y_true=y,
            y_prob=prob,
            paths=part["path"].to_numpy(dtype=str),
            class_names=np.array(CLASS_NAMES),
        )
    (run / "history.json").write_text(
        json.dumps({"loss": [1.0], "val_loss": [1.0], "accuracy": [0.5], "val_accuracy": [0.5]})
    )
    (run / "run.json").write_text(json.dumps({"model": "stand-in", "best_epoch": 1}))
    result = evaluate_run(run, with_ci=False)
    assert result["accuracy"]["train"] == pytest.approx(1.0)
