"""Web application: upload a sugarcane leaf photo, get the disease class and a Grad-CAM map.

Usage:
  python -m sugarcane.app --run artifacts/runs/EfficientNetV2B0/finetune

Uses the same resize as validation (prepare_single_image) and the same Grad-CAM code
as the report, so the app sees images exactly as the model did during evaluation.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import gradio as gr
import keras
import numpy as np
import yaml

from sugarcane.config import CLASS_NAMES, CLASS_NAMES_TR
from sugarcane.data.pipeline import prepare_single_image
from sugarcane.explain.gradcam import gradcam, overlay


def make_predict(run: Path):
    """Load the model once and return the function Gradio calls for every upload."""
    config = yaml.safe_load((run / "config.yaml").read_text(encoding="utf-8"))
    model = keras.models.load_model(run / "model.keras")

    def predict(image: np.ndarray):
        x = prepare_single_image(image, config["img_size"], config["resize_method"])[0].numpy()
        heat, _, prob = gradcam(model, x)
        scores = {CLASS_NAMES_TR[c]: float(p) for c, p in zip(CLASS_NAMES, prob, strict=True)}
        return scores, overlay(x, heat)

    return predict


def build_app(run: Path) -> gr.Interface:
    return gr.Interface(
        fn=make_predict(run),
        inputs=gr.Image(type="numpy", label="Yaprak fotoğrafı"),
        outputs=[
            gr.Label(num_top_classes=5, label="Tahmin"),
            gr.Image(label="Grad-CAM: modelin baktığı bölgeler"),
        ],
        title="Şeker Kamışı Yaprak Hastalığı Sınıflandırma",
        description=(
            "Bir şeker kamışı yaprağı fotoğrafı yükleyin. Model beş sınıfın olasılığını ve "
            f"karar verirken baktığı bölgeleri gösterir. Model: {run.parent.name} ({run.name})."
        ),
        flagging_mode="never",
    )


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="sugarcane.app")
    ap.add_argument("--run", default="artifacts/runs/EfficientNetV2B0/finetune")
    ap.add_argument("--port", type=int, default=7860)
    a = ap.parse_args(argv)
    build_app(Path(a.run)).launch(server_port=a.port, inbrowser=False)


if __name__ == "__main__":
    main()
