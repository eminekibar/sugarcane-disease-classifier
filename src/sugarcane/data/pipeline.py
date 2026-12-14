"""tf.data pipeline (S01 contract).

Output images are float32 in [0, 255] with shape (B, H, W, 3); labels are int32 (B,).
Every model carries its own normalization layer. Augmentation is applied only to the
training subset, in memory, so no augmented copy of an image can reach another subset.
"""

from __future__ import annotations

from pathlib import Path

import keras
import pandas as pd
import tensorflow as tf

from sugarcane.config import IMG_SIZE, SEED

AUTOTUNE = tf.data.AUTOTUNE
RESIZE_METHODS = ("stretch", "pad", "center_crop")


def make_augmenter(seed: int = SEED) -> keras.Sequential:
    """Geometric and light photometric augmentation.

    Hue and saturation are not changed: the classes differ mainly in colour
    (yellowing, rust pustules, red lesions), so changing hue could change the label.
    """
    return keras.Sequential(
        [
            keras.layers.RandomFlip("horizontal_and_vertical", seed=seed),
            keras.layers.RandomRotation(0.15, fill_mode="reflect", seed=seed),
            keras.layers.RandomZoom(0.15, fill_mode="reflect", seed=seed),
            keras.layers.RandomTranslation(0.1, 0.1, fill_mode="reflect", seed=seed),
            keras.layers.RandomBrightness(0.2, value_range=(0, 255), seed=seed),
            keras.layers.RandomContrast(0.2, seed=seed),
        ],
        name="augmentation",
    )


def resize(img: tf.Tensor, img_size: int, method: str = "stretch") -> tf.Tensor:
    """Deterministic resize to (img_size, img_size). Same for every subset and the app.

    stretch: ignores the aspect ratio. pad: keeps it and pads with black.
    center_crop: scales the short side to img_size and crops the centre.
    """
    img = tf.cast(img, tf.float32)
    if method == "stretch":
        out = tf.image.resize(img, (img_size, img_size), antialias=True)
    elif method == "pad":
        out = tf.image.resize_with_pad(img, img_size, img_size, antialias=True)
    elif method == "center_crop":
        shape = tf.cast(tf.shape(img)[:2], tf.float32)
        scale = img_size / tf.reduce_min(shape)
        new = tf.cast(tf.math.ceil(shape * scale), tf.int32)
        out = tf.image.resize(img, new, antialias=True)
        out = tf.image.resize_with_crop_or_pad(out, img_size, img_size)
    else:
        raise ValueError(f"resize_method must be one of {RESIZE_METHODS}, got '{method}'")
    return tf.clip_by_value(out, 0.0, 255.0)


def read_image(path: tf.Tensor) -> tf.Tensor:
    return tf.io.decode_jpeg(tf.io.read_file(path), channels=3)


def load_manifest(manifest: str | Path | pd.DataFrame) -> pd.DataFrame:
    return manifest if isinstance(manifest, pd.DataFrame) else pd.read_csv(manifest)


def build_dataset(
    manifest: str | Path | pd.DataFrame,
    split: str,
    img_size: int = IMG_SIZE,
    batch_size: int = 32,
    resize_method: str = "stretch",
    augment: bool = False,
    seed: int = SEED,
    image_dir: str | Path = "data/processed",
    shuffle: bool | None = None,
) -> tf.data.Dataset:
    """(image, label) batches for one subset of the split manifest.

    shuffle defaults to True only for augmented training data. Prediction datasets
    keep manifest order, so labels, predictions and file paths stay aligned.
    """
    if augment and split != "train":
        raise ValueError(f"Augmentation is only allowed on the training subset, not '{split}'")
    if resize_method not in RESIZE_METHODS:
        raise ValueError(f"resize_method must be one of {RESIZE_METHODS}, got '{resize_method}'")
    df = load_manifest(manifest)
    part = df[df["split"] == split]
    if part.empty:
        raise ValueError(f"Subset '{split}' is empty")
    paths = [str(Path(image_dir) / p) for p in part["path"]]
    labels = part["label_idx"].astype("int32").tolist()

    ds = tf.data.Dataset.from_tensor_slices((paths, labels))
    ds = ds.map(
        lambda p, y: (resize(read_image(p), img_size, resize_method), y),
        num_parallel_calls=AUTOTUNE,
    )
    ds = ds.cache()
    if shuffle is None:
        shuffle = augment
    if shuffle:
        ds = ds.shuffle(len(paths), seed=seed, reshuffle_each_iteration=True)
    ds = ds.batch(batch_size)
    if augment:
        augmenter = make_augmenter(seed)
        ds = ds.map(lambda x, y: (augmenter(x, training=True), y), num_parallel_calls=AUTOTUNE)
    return ds.prefetch(AUTOTUNE)


def prepare_single_image(image, img_size: int = IMG_SIZE, resize_method: str = "stretch"):
    """Resize one RGB image (H, W, 3, uint8) exactly like the validation pipeline.

    Returns a (1, img_size, img_size, 3) float32 batch, ready for model.predict.
    """
    return resize(tf.convert_to_tensor(image), img_size, resize_method)[None]
