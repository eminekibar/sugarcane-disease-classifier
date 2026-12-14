"""Custom CNN trained from scratch (C03).

Four blocks of two Conv2D -> BatchNorm -> ReLU units followed by MaxPooling.
The number of filters doubles in every block. Global Average Pooling replaces
Flatten so the classifier head stays small for a dataset of about 1600 images.
The input is scaled to [0, 1] inside the model (S01: models own their input
normalisation). The last pooling layer is named ``gap`` for Grad-CAM.

BatchNormalization uses momentum 0.9 instead of the Keras default 0.99. With 51
steps per epoch and fast-changing weights the default moving averages lagged the
batch statistics so much that inference-mode predictions collapsed to one class
(validation accuracy at chance while training accuracy rose).
"""

from __future__ import annotations

import keras
from keras import layers

from sugarcane.config import IMG_SIZE, NUM_CLASSES

N_BLOCKS = 4
BN_MOMENTUM = 0.9


def conv_unit(x, filters: int, kernel_size: int, name: str):
    """Conv2D -> BatchNormalization -> ReLU. The bias is dropped because BatchNorm adds a shift."""
    x = layers.Conv2D(filters, kernel_size, padding="same", use_bias=False, name=f"{name}_conv")(x)
    x = layers.BatchNormalization(momentum=BN_MOMENTUM, name=f"{name}_bn")(x)
    return layers.ReLU(name=f"{name}_relu")(x)


def build_cnn(
    input_shape: tuple[int, int, int] = (IMG_SIZE, IMG_SIZE, 3),
    num_classes: int = NUM_CLASSES,
    base_filters: int = 32,
    kernel_size: int = 3,
    dropout: float = 0.3,
    dense_units: int = 128,
    n_blocks: int = N_BLOCKS,
) -> keras.Model:
    inputs = keras.Input(shape=input_shape, name="image")
    x = layers.Rescaling(1.0 / 255, name="rescale")(inputs)
    for b in range(n_blocks):
        filters = base_filters * 2**b
        x = conv_unit(x, filters, kernel_size, name=f"block{b + 1}_1")
        x = conv_unit(x, filters, kernel_size, name=f"block{b + 1}_2")
        x = layers.MaxPooling2D(2, name=f"block{b + 1}_pool")(x)
    x = layers.GlobalAveragePooling2D(name="gap")(x)
    x = layers.Dense(dense_units, use_bias=False, name="fc")(x)
    x = layers.BatchNormalization(momentum=BN_MOMENTUM, name="fc_bn")(x)
    x = layers.ReLU(name="fc_relu")(x)
    x = layers.Dropout(dropout, name="dropout")(x)
    # float32 output keeps softmax stable under mixed precision (S01: probabilities are float32).
    outputs = layers.Dense(num_classes, activation="softmax", dtype="float32", name="predictions")(
        x
    )
    return keras.Model(inputs, outputs, name="sugarcane_cnn")
