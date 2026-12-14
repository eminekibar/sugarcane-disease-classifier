"""Hyperparameter search for the custom CNN with Optuna (C06).

Usage:
  python -m sugarcane.training.hpo --base configs/cnn_baseline.yaml --trials 12 \
      --epochs 15 --minutes 45 --out runs/cnn_hpo

Every trial calls ``train(..., evaluate_test=False)``: the test subset is never
loaded. The objective is the validation macro-F1 of the weights restored at the
lowest validation loss. The study lives in SQLite inside ``--out`` so an
interrupted session continues where it stopped.
"""

from __future__ import annotations

import argparse
import gc
import json
from pathlib import Path

import keras
import numpy as np
import optuna
import yaml
from sklearn.metrics import f1_score

from sugarcane.training.train import make_config, train

SEARCH_SPACE = {
    "learning_rate": (1e-4, 1e-2),
    "batch_size": [16, 32, 64],
    "optimizer": ["adam", "sgd", "rmsprop"],
    "dropout": [0.2, 0.3, 0.5],
    "kernel_size": [3, 5],
    "base_filters": [16, 32, 64],
    "dense_units": [64, 128, 256],
    "weight_decay": [0.0, 1e-4, 1e-3],
}


def suggest(trial: optuna.Trial) -> dict:
    lo, hi = SEARCH_SPACE["learning_rate"]
    params = {"learning_rate": trial.suggest_float("learning_rate", lo, hi, log=True)}
    for name, choices in SEARCH_SPACE.items():
        if name != "learning_rate":
            params[name] = trial.suggest_categorical(name, choices)
    return params


class PruningCallback(keras.callbacks.Callback):
    """Reports val_accuracy after each epoch and stops the trial if the pruner says so."""

    def __init__(self, trial: optuna.Trial):
        super().__init__()
        self.trial = trial
        self.pruned = False

    def on_epoch_end(self, epoch, logs=None):
        self.trial.report(float(logs["val_accuracy"]), epoch)
        if self.trial.should_prune():
            self.pruned = True
            self.model.stop_training = True


def val_macro_f1(run_dir: Path) -> float:
    pred = np.load(run_dir / "predictions_val.npz")
    return float(f1_score(pred["y_true"], pred["y_prob"].argmax(1), average="macro"))


def make_objective(base: dict, out: Path):
    def objective(trial: optuna.Trial) -> float:
        config = {**base, **suggest(trial)}
        run_dir = out / "trials" / f"{trial.number:03d}"
        callback = PruningCallback(trial)
        try:
            train(config, run_dir, evaluate_test=False, extra_callbacks=[callback], verbose=0)
            info = json.loads((run_dir / "run.json").read_text())
            trial.set_user_attr("best_epoch", info["best_epoch"])
            trial.set_user_attr("seconds", info["train_seconds"])
            if callback.pruned:
                raise optuna.TrialPruned()
            return val_macro_f1(run_dir)
        finally:
            (run_dir / "model.keras").unlink(missing_ok=True)  # trial weights are not reused
            keras.backend.clear_session()
            gc.collect()

    return objective


def save_figures(study: optuna.Study, fig_dir: Path) -> None:
    import matplotlib.pyplot as plt
    from optuna.visualization import matplotlib as ovm

    fig_dir.mkdir(parents=True, exist_ok=True)
    plots = {
        "history": ovm.plot_optimization_history,
        "importance": ovm.plot_param_importances,
        "parallel": ovm.plot_parallel_coordinate,
        "slice": ovm.plot_slice,
    }
    for name, plot in plots.items():
        try:
            ax = plot(study)
        except (ValueError, RuntimeError) as err:  # e.g. too few finished trials
            print(f"skipped {name}: {err}")
            continue
        fig = (ax.flat[0] if isinstance(ax, np.ndarray) else ax).get_figure()
        fig.set_size_inches(max(fig.get_size_inches()[0], 8), 5)
        fig.savefig(fig_dir / f"C06-{name}.png", dpi=110, bbox_inches="tight")
        plt.close(fig)


def run_search(
    base: dict, out: str | Path, n_trials: int, seed: int = 42, timeout: float | None = None
) -> optuna.Study:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    study = optuna.create_study(
        study_name="cnn",
        storage=f"sqlite:///{(out / 'optuna.db').as_posix()}",
        load_if_exists=True,
        direction="maximize",
        sampler=optuna.samplers.TPESampler(seed=seed, multivariate=True),
        pruner=optuna.pruners.MedianPruner(n_startup_trials=5, n_warmup_steps=5),
    )
    done = len([t for t in study.trials if t.state.is_finished()])
    if n_trials > done:
        study.optimize(make_objective(base, out), n_trials=n_trials - done, timeout=timeout)
    study.trials_dataframe().to_csv(out / "trials.csv", index=False)
    complete = [t for t in study.trials if t.state == optuna.trial.TrialState.COMPLETE]
    if complete:
        best = {**base, **study.best_params}
        (out / "best_cnn.yaml").write_text(yaml.safe_dump(best, sort_keys=False))
        summary = {
            "trials": len(study.trials),
            "complete": len(complete),
            "pruned": len([t for t in study.trials if t.state == optuna.trial.TrialState.PRUNED]),
            "best_trial": study.best_trial.number,
            "best_val_f1_macro": study.best_value,
            "best_params": study.best_params,
        }
        (out / "summary.json").write_text(json.dumps(summary, indent=2))
    save_figures(study, out / "figures")
    return study


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="sugarcane.training.hpo")
    ap.add_argument("--base", default="configs/cnn_baseline.yaml")
    ap.add_argument("--out", required=True)
    ap.add_argument("--trials", type=int, default=12)
    ap.add_argument("--epochs", type=int, default=15, help="maximum epochs per trial")
    ap.add_argument("--patience", type=int, default=5)
    ap.add_argument(
        "--minutes", type=float, default=None, help="stop starting new trials after this"
    )
    ap.add_argument("overrides", nargs="*", help="key=value applied to the base config")
    a = ap.parse_args(argv)
    base = make_config(
        a.base,
        [f"epochs={a.epochs}", f"early_stopping_patience={a.patience}", *a.overrides],
    )
    timeout = a.minutes * 60 if a.minutes else None
    study = run_search(base, a.out, a.trials, timeout=timeout)
    print("best", study.best_value, study.best_params)


if __name__ == "__main__":
    main()
