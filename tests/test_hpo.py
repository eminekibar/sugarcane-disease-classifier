"""Optuna search: search space, test isolation and a two-trial study."""

import json

import optuna
import pytest
import yaml

from sugarcane.training import hpo
from sugarcane.training import train as train_module
from sugarcane.training.train import make_config


def test_search_space_covers_eight_hyperparameters():
    trial = optuna.trial.FixedTrial(
        {
            "learning_rate": 1e-3,
            "batch_size": 32,
            "optimizer": "adam",
            "dropout": 0.3,
            "kernel_size": 3,
            "base_filters": 32,
            "dense_units": 128,
            "weight_decay": 0.0,
        }
    )
    assert set(hpo.suggest(trial)) == set(hpo.SEARCH_SPACE)
    assert len(hpo.SEARCH_SPACE) == 8


@pytest.fixture
def base(synthetic_dataset, tmp_path):
    root, df = synthetic_dataset
    manifest = tmp_path / "split.csv"
    df.to_csv(manifest, index=False)
    return make_config(
        None,
        [
            f"manifest={manifest.as_posix()}",
            f"image_dir={root.as_posix()}",
            "model=cnn",
            "img_size=32",
            "epochs=2",
            "early_stopping_patience=2",
        ],
    )


@pytest.mark.integration
def test_two_trial_study_never_loads_test(base, tmp_path, monkeypatch):
    original = train_module.dataset

    def guarded(df, config, split, augment=False):
        assert split != "test", "the search must not load the test subset"
        return original(df, config, split, augment)

    monkeypatch.setattr(train_module, "dataset", guarded)
    monkeypatch.setitem(hpo.SEARCH_SPACE, "base_filters", [4])
    monkeypatch.setitem(hpo.SEARCH_SPACE, "dense_units", [8])
    monkeypatch.setitem(hpo.SEARCH_SPACE, "batch_size", [16])
    out = tmp_path / "hpo"
    study = hpo.run_search(base, out, n_trials=2)
    assert len(study.trials) == 2
    assert (out / "trials.csv").exists() and (out / "optuna.db").exists()
    best = yaml.safe_load((out / "best_cnn.yaml").read_text())
    assert best["model"] == "cnn" and best["base_filters"] == 4
    assert json.loads((out / "summary.json").read_text())["trials"] == 2
    assert not list(out.glob("trials/*/predictions_test.npz"))
    # Resuming with the same target adds no trials.
    assert len(hpo.run_search(base, out, n_trials=2).trials) == 2
