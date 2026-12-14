"""Training script: configuration, optimizers, test isolation and an end-to-end run."""

import json

import keras
import numpy as np
import pandas as pd
import pytest

from sugarcane.evaluation.evaluate import evaluate_run
from sugarcane.training import train as train_module
from sugarcane.training.train import make_config, make_optimizer, train


def test_config_layers_defaults_file_and_overrides(tmp_path):
    path = tmp_path / "c.yaml"
    path.write_text("batch_size: 16\nlearning_rate: 0.01\n")
    config = make_config(path, ["learning_rate=0.0005", "optimizer=sgd"])
    assert config["batch_size"] == 16
    assert config["learning_rate"] == pytest.approx(0.0005)
    assert config["optimizer"] == "sgd"
    assert config["seed"] == 42


def test_unknown_override_rejected():
    with pytest.raises(KeyError):
        make_config(None, ["lerning_rate=0.1"])


@pytest.mark.parametrize(
    ("name", "cls"),
    [
        ("adam", keras.optimizers.Adam),
        ("sgd", keras.optimizers.SGD),
        ("rmsprop", keras.optimizers.RMSprop),
    ],
)
def test_optimizer_factory(name, cls):
    opt = make_optimizer(name, 0.01, 1e-4)
    assert isinstance(opt, cls)
    assert float(opt.learning_rate.numpy()) == pytest.approx(0.01)
    assert opt.weight_decay == pytest.approx(1e-4)


def test_sgd_uses_nesterov_momentum():
    opt = make_optimizer("sgd", 0.01)
    assert opt.momentum == pytest.approx(0.9) and opt.nesterov


@pytest.fixture
def config(synthetic_dataset, tmp_path):
    root, df = synthetic_dataset
    manifest = tmp_path / "split.csv"
    df.to_csv(manifest, index=False)
    return make_config(
        None,
        [
            f"manifest={manifest.as_posix()}",
            f"image_dir={root.as_posix()}",
            "model=transfer:MobileNetV3Large",
            "weights=null",
            "img_size=32",
            "batch_size=8",
            "epochs=2",
        ],
    )


def test_search_mode_never_loads_test_subset(config, tmp_path, monkeypatch):
    real = train_module.build_dataset
    loaded = []

    def spy(df, split, *args, **kwargs):
        loaded.append(split)
        return real(df, split, *args, **kwargs)

    monkeypatch.setattr(train_module, "build_dataset", spy)
    run = train(config, tmp_path / "run", evaluate_test=False, verbose=0)
    assert "test" not in loaded
    assert not (run / "predictions_test.npz").exists()
    assert json.loads((run / "run.json").read_text())["test_evaluated"] is False


@pytest.mark.integration
def test_two_stage_transfer_run_follows_contract(config, tmp_path):
    frozen = train(config, tmp_path / "frozen", verbose=0)
    for name in (
        "config.yaml",
        "run.json",
        "model.keras",
        "history.json",
        "history.csv",
        "predictions_train.npz",
        "predictions_val.npz",
        "predictions_test.npz",
    ):
        assert (frozen / name).exists(), name
    pred = np.load(frozen / "predictions_val.npz")
    assert pred["y_prob"].shape == (10, 5) and pred["y_prob"].dtype == np.float32
    assert list(pred["class_names"]) == ["Healthy", "Mosaic", "RedRot", "Rust", "Yellow"]

    # The saved model reproduces the stored predictions.
    model = keras.models.load_model(frozen / "model.keras")
    ds = train_module.dataset(pd.read_csv(config["manifest"]), config, "val")
    np.testing.assert_allclose(model.predict(ds, verbose=0), pred["y_prob"], atol=1e-5)

    fine = train(
        {**config, "fine_tune_from": str(frozen), "learning_rate": 1e-5},
        tmp_path / "finetune",
        verbose=0,
    )
    info_frozen = json.loads((frozen / "run.json").read_text())
    info_fine = json.loads((fine / "run.json").read_text())
    assert info_fine["trainable_params"] > info_frozen["trainable_params"]

    result = evaluate_run(fine, with_ci=False)
    assert set(result["accuracy"]) == {"train", "val", "test"}
