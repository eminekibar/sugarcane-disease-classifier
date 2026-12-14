import numpy as np
import pytest

from sugarcane.data.pipeline import RESIZE_METHODS, build_dataset, prepare_single_image


def make(df, root, split, **kw):
    kw.setdefault("img_size", 32)
    kw.setdefault("batch_size", 4)
    return build_dataset(df, split, image_dir=root, **kw)


def test_shapes_dtype_and_range(synthetic_dataset):
    root, df = synthetic_dataset
    x, y = next(iter(make(df, root, "val")))
    assert x.shape == (4, 32, 32, 3) and x.dtype.name == "float32"
    assert y.dtype.name == "int32"
    values = x.numpy()
    assert values.min() >= 0.0 and values.max() <= 255.0
    assert values.max() > 1.0  # not normalized: every model normalizes its own input


@pytest.mark.parametrize("split", ["val", "test"])
def test_augmentation_forbidden_outside_train(synthetic_dataset, split):
    root, df = synthetic_dataset
    with pytest.raises(ValueError):
        make(df, root, split, augment=True)


def test_validation_is_deterministic(synthetic_dataset):
    root, df = synthetic_dataset
    ds = make(df, root, "val")
    first = np.concatenate([x.numpy() for x, _ in ds])
    second = np.concatenate([x.numpy() for x, _ in ds])
    np.testing.assert_array_equal(first, second)


def test_labels_follow_manifest_order(synthetic_dataset):
    root, df = synthetic_dataset
    labels = np.concatenate([y.numpy() for _, y in make(df, root, "train", batch_size=8)])
    np.testing.assert_array_equal(labels, df.loc[df["split"] == "train", "label_idx"])


def test_counts_match_manifest(synthetic_dataset):
    root, df = synthetic_dataset
    for split in ("train", "val", "test"):
        n = sum(int(y.shape[0]) for _, y in make(df, root, split, batch_size=5))
        assert n == int((df["split"] == split).sum())


def test_augmented_batches_differ_between_epochs(synthetic_dataset):
    root, df = synthetic_dataset
    ds = make(df, root, "train", batch_size=40, augment=True)
    a = next(iter(ds))[0].numpy()
    b = next(iter(ds))[0].numpy()
    assert not np.allclose(a, b)


def test_training_order_reproducible_with_seed(synthetic_dataset):
    root, df = synthetic_dataset

    def order(seed):
        ds = make(df, root, "train", batch_size=40, shuffle=True, seed=seed)
        return next(iter(ds))[1].numpy()

    np.testing.assert_array_equal(order(7), order(7))


@pytest.mark.parametrize("method", RESIZE_METHODS)
def test_resize_methods_produce_target_size(method):
    image = np.random.default_rng(0).integers(0, 255, (60, 30, 3), dtype=np.uint8)
    out = prepare_single_image(image, img_size=24, resize_method=method)
    assert out.shape == (1, 24, 24, 3)


def test_unknown_resize_method_rejected(synthetic_dataset):
    root, df = synthetic_dataset
    with pytest.raises(ValueError):
        make(df, root, "val", resize_method="zoom")


def test_single_image_matches_validation_pipeline(synthetic_dataset):
    from PIL import Image

    root, df = synthetic_dataset
    first = df[df["split"] == "val"].iloc[0]
    x, _ = next(iter(make(df, root, "val", batch_size=1)))
    single = prepare_single_image(np.asarray(Image.open(root / first["path"])), img_size=32)
    # PIL and TensorFlow use different JPEG decoders; pixel values differ by up to ~3 levels.
    np.testing.assert_allclose(single.numpy(), x.numpy(), atol=3.0)
