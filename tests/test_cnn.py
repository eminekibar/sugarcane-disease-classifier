import itertools

import numpy as np
import pytest

keras = pytest.importorskip("keras")
from keras import layers  # noqa: E402

from sugarcane.explain.gradcam import gradcam  # noqa: E402
from sugarcane.models.cnn import build_cnn  # noqa: E402


@pytest.fixture(scope="module")
def model():
    return build_cnn(input_shape=(64, 64, 3))


def test_output_shape_and_probabilities(model):
    x = np.random.default_rng(0).uniform(0, 255, (4, 64, 64, 3)).astype("float32")
    y = model.predict(x, verbose=0)
    assert model.output_shape == (None, 5)
    np.testing.assert_allclose(y.sum(axis=1), 1.0, atol=1e-5)


def test_required_layer_types(model):
    kinds = [type(layer) for layer in model.layers]
    assert kinds.count(layers.Conv2D) >= 2
    for required in (
        layers.BatchNormalization,
        layers.ReLU,
        layers.MaxPooling2D,
        layers.Dropout,
        layers.GlobalAveragePooling2D,
        layers.Dense,
    ):
        assert required in kinds
    assert model.layers[-1].activation.__name__ == "softmax"


def test_filters_double_per_block(model):
    convs = [layer for layer in model.layers if isinstance(layer, layers.Conv2D)]
    assert [c.filters for c in convs] == [32, 32, 64, 64, 128, 128, 256, 256]


def test_default_parameter_count_at_224():
    m = build_cnn()
    assert m.get_layer("gap").input.shape[1:3] == (14, 14)
    assert m.count_params() == 1_209_061


@pytest.mark.parametrize(
    "base_filters,kernel_size,dense_units",
    list(itertools.product([16, 32, 64], [3, 5], [64, 128, 256])),
)
def test_hpo_search_space_builds(base_filters, kernel_size, dense_units):
    m = build_cnn(
        (32, 32, 3), base_filters=base_filters, kernel_size=kernel_size, dense_units=dense_units
    )
    assert m.output_shape == (None, 5)


def test_model_can_overfit_one_batch():
    keras.utils.set_random_seed(0)
    m = build_cnn((32, 32, 3), base_filters=8, dense_units=32, dropout=0.0)
    m.compile(optimizer=keras.optimizers.Adam(1e-2), loss="sparse_categorical_crossentropy")
    rng = np.random.default_rng(0)
    x = rng.uniform(0, 255, (10, 32, 32, 3)).astype("float32")
    y = np.arange(10) % 5
    # Training-mode loss: BatchNorm moving averages need far more than 30 steps to settle.
    loss = m.fit(x, y, epochs=30, batch_size=10, verbose=0).history["loss"]
    assert loss[-1] < 0.5 * loss[0]


def test_mixed_precision_output_is_float32():
    keras.mixed_precision.set_global_policy("mixed_float16")
    try:
        m = build_cnn((32, 32, 3), base_filters=8, dense_units=16)
        y = m(np.zeros((1, 32, 32, 3), "float32"))
        assert keras.backend.standardize_dtype(y.dtype) == "float32"
    finally:
        keras.mixed_precision.set_global_policy("float32")


def test_gradcam_works_on_cnn(model):
    image = np.random.default_rng(1).uniform(0, 255, (64, 64, 3)).astype("float32")
    heatmap, cls, probs = gradcam(model, image)
    assert heatmap.ndim == 2 and 0 <= cls < 5 and probs.shape == (5,)


def test_batchnorm_momentum(model):
    bns = [layer for layer in model.layers if isinstance(layer, layers.BatchNormalization)]
    assert bns and all(bn.momentum == pytest.approx(0.9) for bn in bns)
