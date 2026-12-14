import keras
import numpy as np
import pytest
from keras import layers

from sugarcane.explain.gradcam import gradcam, overlay
from sugarcane.models.transfer import MODELS, build_transfer_model

SHAPE = (64, 64, 3)


def small_cnn():
    """Stand-in with the project's naming convention (last pooling layer called "gap")."""
    inputs = keras.Input(SHAPE)
    x = layers.Rescaling(1 / 255)(inputs)
    x = layers.Conv2D(8, 3, padding="same", activation="relu")(x)
    x = layers.MaxPooling2D()(x)
    x = layers.Conv2D(16, 3, padding="same", activation="relu")(x)
    x = layers.GlobalAveragePooling2D(name="gap")(x)
    outputs = layers.Dense(5, activation="softmax")(x)
    return keras.Model(inputs, outputs)


def image(seed=0):
    return np.random.default_rng(seed).uniform(0, 255, SHAPE).astype("float32")


def check(heatmap):
    assert heatmap.shape == SHAPE[:2]
    assert heatmap.min() >= 0.0 and heatmap.max() <= 1.0


def test_heatmap_shape_and_range_for_cnn():
    heatmap, cls, probs = gradcam(small_cnn(), image())
    check(heatmap)
    assert cls == int(np.argmax(probs))


@pytest.mark.parametrize("name", sorted(MODELS))
def test_works_for_every_transfer_model(name):
    model = build_transfer_model(name, input_shape=SHAPE, weights=None)
    heatmap, _, probs = gradcam(model, image())
    check(heatmap)
    assert probs.shape == (5,)


def test_explains_requested_class():
    model = small_cnn()
    _, cls, _ = gradcam(model, image(), class_idx=3)
    assert cls == 3


def test_heatmap_follows_the_evidence():
    """A model that only responds to the top-left quadrant gets a heatmap there."""
    inputs = keras.Input(SHAPE)
    mask = np.zeros((1, *SHAPE), dtype="float32")
    mask[:, :32, :32, :] = 1.0
    x = layers.Lambda(lambda t: t * mask)(inputs)
    x = layers.Conv2D(4, 3, padding="same", kernel_initializer="ones", activation="relu")(x)
    x = layers.GlobalAveragePooling2D(name="gap")(x)
    # Only class 0 depends on the features, so its score rises with the activations.
    kernel = np.zeros((4, 5), dtype="float32")
    kernel[:, 0] = 0.01
    dense = layers.Dense(
        5, activation="softmax", kernel_initializer=keras.initializers.Constant(kernel)
    )
    outputs = dense(x)
    model = keras.Model(inputs, outputs)
    heatmap, _, _ = gradcam(model, np.full(SHAPE, 1.0, dtype="float32"), class_idx=0)
    assert heatmap[:32, :32].mean() > heatmap[32:, 32:].mean()


def test_overlay_is_rgb_uint8():
    out = overlay(image(), np.zeros(SHAPE[:2]))
    assert out.shape == SHAPE and out.dtype == np.uint8


def test_error_tables_and_grid(synthetic_dataset, tmp_path):
    from sugarcane.explain.analysis import error_tables, gradcam_grid

    root, df = synthetic_dataset
    test = df[df["split"] == "test"]
    y = test["label_idx"].to_numpy()
    y_hat = y.copy()
    y_hat[0] = (y[0] + 1) % 5  # one mistake
    prob = np.full((len(y), 5), 0.05, dtype="float32")
    prob[np.arange(len(y)), y_hat] = 0.8
    pred = {"y_true": y, "y_prob": prob, "paths": test["path"].to_numpy(dtype=str)}
    errors, pairs = error_tables(pred)
    assert len(errors) == 1 and pairs["count"].sum() == 1

    model = small_cnn_layers()
    config = {"img_size": 32, "resize_method": "stretch"}
    gradcam_grid(model, pred, root, config, tmp_path / "grid.jpg")
    assert (tmp_path / "grid.jpg").exists()


def small_cnn_layers():
    inputs = keras.Input((32, 32, 3))
    x = layers.Conv2D(4, 3, padding="same", activation="relu")(inputs)
    x = layers.GlobalAveragePooling2D(name="gap")(x)
    return keras.Model(inputs, layers.Dense(5, activation="softmax")(x))
