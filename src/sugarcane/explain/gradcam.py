"""Grad-CAM: which image regions drove a prediction (C10).

Selvaraju et al. (2017). The gradient of the class score with respect to the last
convolutional feature map is averaged per channel; the channels are weighted by
those averages, summed, passed through ReLU and scaled to [0, 1].

Every model in this project ends with a layer named "gap" (GlobalAveragePooling2D),
so the last convolutional feature map is the input of that layer. For transfer
models that input is the output of the nested pretrained body.
"""

from __future__ import annotations

import keras
import numpy as np
import tensorflow as tf


def _feature_and_output_model(model: keras.Model, layer_name: str | None) -> keras.Model:
    name = layer_name or "gap"
    layer = model.get_layer(name)
    features = layer.input if name == "gap" else layer.output
    return keras.Model(model.inputs, [features, model.output])


def gradcam(
    model: keras.Model,
    image: np.ndarray,
    class_idx: int | None = None,
    layer_name: str | None = None,
) -> tuple[np.ndarray, int, np.ndarray]:
    """Heatmap for one image already resized to the model input (H, W, 3), values 0-255.

    Returns (heatmap in [0, 1] with shape (H, W), explained class index, probabilities).
    """
    grad_model = _feature_and_output_model(model, layer_name)
    x = tf.convert_to_tensor(np.asarray(image, dtype="float32")[None])
    with tf.GradientTape() as tape:
        features, probs = grad_model(x, training=False)
        if class_idx is None:
            class_idx = int(tf.argmax(probs[0]))
        score = probs[:, class_idx]
    grads = tape.gradient(score, features)
    weights = tf.reduce_mean(grads, axis=(1, 2))
    cam = tf.nn.relu(tf.reduce_sum(features * weights[:, None, None, :], axis=-1))[0]
    cam = cam / (tf.reduce_max(cam) + 1e-8)
    cam = tf.image.resize(cam[..., None], image.shape[:2], method="bilinear")[..., 0]
    return np.clip(cam.numpy(), 0.0, 1.0), int(class_idx), probs.numpy()[0]


def overlay(image: np.ndarray, heatmap: np.ndarray, alpha: float = 0.4) -> np.ndarray:
    """Blend a jet-coloured heatmap onto the image. Returns uint8 RGB."""
    import matplotlib

    colours = matplotlib.colormaps["jet"](heatmap)[..., :3] * 255
    blended = (1 - alpha) * np.asarray(image, dtype="float32") + alpha * colours
    return np.clip(blended, 0, 255).astype("uint8")
