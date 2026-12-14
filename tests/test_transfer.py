"""Transfer model builders. weights=None: no download in CI."""

import keras
import numpy as np
import pytest

from sugarcane.models.transfer import (
    MODELS,
    base_model,
    build_transfer_model,
    set_base_trainable,
)

SHAPE = (64, 64, 3)
PREPROCESS = {
    "ResNet50V2": keras.applications.resnet_v2.preprocess_input,
    "DenseNet121": keras.applications.densenet.preprocess_input,
    "MobileNetV3Large": keras.applications.mobilenet_v3.preprocess_input,
    "EfficientNetV2B0": keras.applications.efficientnet_v2.preprocess_input,
}


@pytest.fixture(scope="module", params=sorted(MODELS))
def model(request):
    return build_transfer_model(request.param, input_shape=SHAPE, weights=None)


def random_images(n=2, seed=0):
    return np.random.default_rng(seed).uniform(0, 255, (n, *SHAPE)).astype("float32")


def test_output_is_probability_distribution(model):
    assert model.output_shape == (None, 5)
    out = model.predict(random_images(), verbose=0)
    np.testing.assert_allclose(out.sum(axis=1), 1.0, rtol=1e-5)


def test_frozen_body_has_no_trainable_weights(model):
    assert base_model(model).trainable_weights == []
    trainable = {w.path.split("/")[0] for w in model.trainable_weights}
    assert trainable == {"softmax"}


@pytest.mark.parametrize("name", sorted(MODELS))
def test_preprocessing_matches_keras(name):
    """The input the body receives equals keras.applications.<model>.preprocess_input."""
    m = build_transfer_model(name, input_shape=SHAPE, weights=None)
    body_input = base_model(m).input
    first_body_layer = m.layers[m.layers.index(base_model(m)) - 1]
    to_body = keras.Model(m.input, first_body_layer.output)
    x = random_images()
    expected = PREPROCESS[name](x.copy())
    np.testing.assert_allclose(to_body.predict(x, verbose=0), expected, atol=1e-4)
    assert body_input.shape[1:] == SHAPE


def test_unfreezing_body_for_fine_tuning():
    m = build_transfer_model("MobileNetV3Large", input_shape=SHAPE, weights=None)
    n_frozen = len(m.trainable_weights)
    set_base_trainable(m, True)
    assert len(m.trainable_weights) > n_frozen


def test_save_and_reload_gives_same_prediction(tmp_path):
    m = build_transfer_model("DenseNet121", input_shape=SHAPE, weights=None)
    x = random_images()
    m.save(tmp_path / "m.keras")
    reloaded = keras.models.load_model(tmp_path / "m.keras")
    np.testing.assert_allclose(reloaded.predict(x, verbose=0), m.predict(x, verbose=0), atol=1e-5)


def test_unknown_model_rejected():
    with pytest.raises(ValueError):
        build_transfer_model("VGG16", input_shape=SHAPE, weights=None)
