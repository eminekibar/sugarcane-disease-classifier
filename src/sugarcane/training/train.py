"""Training script shared by the custom CNN and the transfer learning models (C04).

Usage:
  python -m sugarcane.training.train --config configs/transfer.yaml model=transfer:DenseNet121

Writes the S01 run folder: config.yaml, run.json, model.keras, history.json,
history.csv and predictions_{train,val,test}.npz. With evaluate_test=False (used by
the hyperparameter search) the test subset is never loaded.
"""

from __future__ import annotations

import argparse
import json
import platform
import subprocess
import time
from datetime import datetime
from pathlib import Path

import keras
import numpy as np
import pandas as pd
import tensorflow as tf
import yaml

from sugarcane.config import CLASS_NAMES, IMG_SIZE, SEED
from sugarcane.data.pipeline import build_dataset

DEFAULTS = {
    "model": "transfer:EfficientNetV2B0",  # "cnn" or "transfer:<name>"
    "manifest": "data/splits/split_v1.csv",
    "image_dir": "data/processed",
    "img_size": IMG_SIZE,
    "resize_method": "stretch",
    "batch_size": 32,
    "seed": SEED,
    "optimizer": "adam",
    "learning_rate": 1e-3,
    "weight_decay": 0.0,
    "epochs": 100,
    "early_stopping_patience": 8,
    "reduce_lr_patience": 3,
    "dropout": 0.3,
    "mixed_precision": False,
    # transfer learning only
    "weights": "imagenet",
    "fine_tune_from": None,  # run folder of the frozen stage; unfreezes the body
    # custom CNN only (C03)
    "base_filters": 32,
    "kernel_size": 3,
    "dense_units": 128,
}


def make_config(path: str | Path | None = None, overrides: list[str] | None = None) -> dict:
    """Defaults, then the YAML file, then key=value overrides (values parsed as YAML)."""
    config = dict(DEFAULTS)
    if path:
        config.update(yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {})
    for item in overrides or []:
        key, value = item.split("=", 1)
        if key not in DEFAULTS:
            raise KeyError(f"Unknown configuration key '{key}'")
        config[key] = yaml.safe_load(value)
    return config


def make_optimizer(name: str, learning_rate: float, weight_decay: float = 0.0):
    wd = weight_decay or None
    if name == "adam":
        return keras.optimizers.Adam(learning_rate, weight_decay=wd)
    if name == "sgd":
        return keras.optimizers.SGD(learning_rate, momentum=0.9, nesterov=True, weight_decay=wd)
    if name == "rmsprop":
        return keras.optimizers.RMSprop(learning_rate, weight_decay=wd)
    raise ValueError(f"Unknown optimizer '{name}'")


def make_model(config: dict) -> keras.Model:
    shape = (config["img_size"], config["img_size"], 3)
    kind = config["model"]
    if kind == "cnn":
        from sugarcane.models.cnn import build_cnn

        return build_cnn(
            input_shape=shape,
            base_filters=config["base_filters"],
            kernel_size=config["kernel_size"],
            dropout=config["dropout"],
            dense_units=config["dense_units"],
        )
    if kind.startswith("transfer:"):
        from sugarcane.models.transfer import build_transfer_model, set_base_trainable

        if config["fine_tune_from"]:
            # Stage 2: continue from the best weights of the frozen stage, body unfrozen.
            model = keras.models.load_model(Path(config["fine_tune_from"]) / "model.keras")
            set_base_trainable(model, True)
            return model
        return build_transfer_model(
            kind.split(":", 1)[1],
            input_shape=shape,
            dropout=config["dropout"],
            weights=config["weights"],
        )
    raise ValueError(f"Unknown model '{kind}'")


def make_callbacks(run_dir: Path, config: dict, extra: list | None = None) -> list:
    return [
        keras.callbacks.EarlyStopping(
            monitor="val_loss",
            patience=config["early_stopping_patience"],
            min_delta=1e-4,
            restore_best_weights=True,
        ),
        keras.callbacks.ModelCheckpoint(
            run_dir / "model.keras", monitor="val_loss", save_best_only=True
        ),
        keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss", factor=0.5, patience=config["reduce_lr_patience"], min_lr=1e-6
        ),
        keras.callbacks.CSVLogger(run_dir / "history.csv"),
        keras.callbacks.TerminateOnNaN(),
        *(extra or []),
    ]


def git_sha() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def dataset(df: pd.DataFrame, config: dict, split: str, augment: bool = False):
    return build_dataset(
        df,
        split,
        img_size=config["img_size"],
        batch_size=config["batch_size"],
        resize_method=config["resize_method"],
        augment=augment,
        seed=config["seed"],
        image_dir=config["image_dir"],
    )


def write_predictions(model, df, config, run_dir: Path, split: str) -> None:
    """Clean predictions (no augmentation, dropout off) in manifest order."""
    ds = dataset(df, config, split)
    y_true = np.concatenate([y.numpy() for _, y in ds])
    y_prob = model.predict(ds, verbose=0).astype("float32")
    np.savez(
        run_dir / f"predictions_{split}.npz",
        y_true=y_true,
        y_prob=y_prob,
        paths=df.loc[df["split"] == split, "path"].to_numpy(dtype=str),
        class_names=np.array(CLASS_NAMES),
    )


def train(
    config: dict,
    run_dir: str | Path,
    evaluate_test: bool = True,
    extra_callbacks: list | None = None,
    verbose: int = 2,
) -> Path:
    run_dir = Path(run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    keras.utils.set_random_seed(config["seed"])
    if config["mixed_precision"]:
        keras.mixed_precision.set_global_policy("mixed_float16")
    (run_dir / "config.yaml").write_text(yaml.safe_dump(config, sort_keys=False))

    df = pd.read_csv(config["manifest"])
    model = make_model(config)
    model.compile(
        optimizer=make_optimizer(
            config["optimizer"], config["learning_rate"], config["weight_decay"]
        ),
        loss=keras.losses.SparseCategoricalCrossentropy(),
        metrics=["accuracy"],
    )
    start = time.time()
    history = model.fit(
        dataset(df, config, "train", augment=True),
        validation_data=dataset(df, config, "val"),
        epochs=config["epochs"],
        callbacks=make_callbacks(run_dir, config, extra_callbacks),
        verbose=verbose,
    )
    seconds = time.time() - start
    hist = {k: [float(v) for v in values] for k, values in history.history.items()}
    (run_dir / "history.json").write_text(json.dumps(hist, indent=1))

    for split in ("train", "val") + (("test",) if evaluate_test else ()):
        write_predictions(model, df, config, run_dir, split)

    info = {
        "model": model.name,
        "config_model": config["model"],
        "fine_tune_from": config["fine_tune_from"],
        "seed": config["seed"],
        "best_epoch": int(np.argmin(hist["val_loss"])) + 1,
        "epochs_run": len(hist["val_loss"]),
        "best_val_loss": float(np.min(hist["val_loss"])),
        "train_seconds": round(seconds, 1),
        "total_params": int(model.count_params()),
        "trainable_params": int(sum(int(np.prod(w.shape)) for w in model.trainable_weights)),
        "test_evaluated": evaluate_test,
        "git_sha": git_sha(),
        "date": datetime.now().isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "tensorflow": tf.__version__,
        "gpu": [d.name for d in tf.config.list_physical_devices("GPU")],
    }
    (run_dir / "run.json").write_text(json.dumps(info, indent=2))
    return run_dir


def default_run_dir(config: dict) -> Path:
    name = config["model"].replace("transfer:", "")
    stage = "finetune" if config["fine_tune_from"] else "frozen" if ":" in config["model"] else ""
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return Path("artifacts/runs") / name / f"{stamp}{'-' + stage if stage else ''}"


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="sugarcane.training.train")
    ap.add_argument("--config", default=None)
    ap.add_argument("--out", default=None, help="run folder (default: artifacts/runs/...)")
    ap.add_argument("--no-test", action="store_true", help="do not load the test subset")
    ap.add_argument("overrides", nargs="*", help="key=value")
    a = ap.parse_args(argv)
    config = make_config(a.config, a.overrides)
    run_dir = train(config, a.out or default_run_dir(config), evaluate_test=not a.no_test)
    print(run_dir)


if __name__ == "__main__":
    main()
