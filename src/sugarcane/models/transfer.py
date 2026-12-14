"""Transfer learning models from keras.io/api/applications (C08).

Every model contains its own preprocessing layer, so the data pipeline and the
application feed the same raw [0, 255] images to all models (S01). The pretrained
body is called with training=False: its BatchNormalization layers stay in inference
mode even when the body is unfrozen for fine-tuning (Keras transfer learning guide).
"""

from __future__ import annotations

import keras
from keras import layers

from sugarcane.config import IMG_SIZE, NUM_CLASSES

IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]


def _scale_minus_one_to_one(x):
    """ResNet50V2: keras.applications.resnet_v2.preprocess_input ("tf" mode)."""
    return layers.Rescaling(1.0 / 127.5, offset=-1.0, name="preprocess")(x)


def _imagenet_torch_mode(x):
    """DenseNet121: [0, 1] then ImageNet mean/std ("torch" mode)."""
    x = layers.Rescaling(1.0 / 255, name="preprocess_scale")(x)
    variance = [s**2 for s in IMAGENET_STD]
    return layers.Normalization(mean=IMAGENET_MEAN, variance=variance, name="preprocess")(x)


def _built_in(x):
    """EfficientNetV2B0 and MobileNetV3Large normalize inside the network."""
    return x


MODELS = {
    "ResNet50V2": (keras.applications.ResNet50V2, _scale_minus_one_to_one, {}),
    "DenseNet121": (keras.applications.DenseNet121, _imagenet_torch_mode, {}),
    "MobileNetV3Large": (
        keras.applications.MobileNetV3Large,
        _built_in,
        {"include_preprocessing": True},
    ),
    "EfficientNetV2B0": (
        keras.applications.EfficientNetV2B0,
        _built_in,
        {"include_preprocessing": True},
    ),
}


def build_transfer_model(
    name: str,
    input_shape: tuple[int, int, int] = (IMG_SIZE, IMG_SIZE, 3),
    num_classes: int = NUM_CLASSES,
    dropout: float = 0.3,
    train_base: bool = False,
    weights: str | None = "imagenet",
) -> keras.Model:
    """Input -> preprocessing -> pretrained body -> GAP -> Dropout -> Dense(softmax)."""
    if name not in MODELS:
        raise ValueError(f"Unknown model '{name}'. Choose from {sorted(MODELS)}")
    constructor, preprocess, extra = MODELS[name]
    base = constructor(include_top=False, weights=weights, input_shape=input_shape, **extra)
    base.trainable = train_base
    inputs = keras.Input(shape=input_shape, name="image")
    x = preprocess(inputs)
    x = base(x, training=False)
    x = layers.GlobalAveragePooling2D(name="gap")(x)
    x = layers.Dropout(dropout, name="dropout")(x)
    outputs = layers.Dense(num_classes, activation="softmax", dtype="float32", name="softmax")(x)
    return keras.Model(inputs, outputs, name=name)


def base_model(model: keras.Model) -> keras.Model:
    """The pretrained body nested inside a model built by build_transfer_model."""
    return next(layer for layer in model.layers if isinstance(layer, keras.Model))


def set_base_trainable(model: keras.Model, trainable: bool) -> None:
    """Unfreeze (or freeze) the body for fine-tuning. Recompile the model afterwards."""
    base_model(model).trainable = trainable
