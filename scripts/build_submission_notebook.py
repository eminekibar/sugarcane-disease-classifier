# ruff: noqa: E501  (long lines are notebook text and shell commands)
"""Builds notebooks/teslim.ipynb from docs/report/rapor.md and result-reading code cells.

The notebook trains nothing: it reads the run folders (S01 format) under
artifacts/runs and shows every result required by the assignment.
Run:  python scripts/build_submission_notebook.py
Then execute it once so the outputs are stored in the file.
"""

from __future__ import annotations

import re
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs" / "report" / "rapor.md"
OUT = ROOT / "notebooks" / "teslim.ipynb"

SETUP = r"""
import json
import os
from pathlib import Path

ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
os.chdir(ROOT)

import keras
import numpy as np
import pandas as pd
import tensorflow as tf
import yaml
from IPython.display import Image, Markdown, display

from sugarcane.config import CLASS_NAMES

RUNS = Path("artifacts/runs")
pd.set_option("display.precision", 3)
pd.set_option("display.max_colwidth", 80)


def show(path, width=850):
    path = Path(path)
    if path.exists():
        display(Image(filename=str(path), width=width))
    else:
        print(f"(bulunamadı: {path})")


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


print("TensorFlow", tf.__version__, "| Keras", keras.__version__)
"""

DATA = r"""
display(pd.Series(load_json("data/splits/dedup_summary.json")).to_frame("Değer"))
display(pd.read_csv("data/splits/split_table.csv"))
show("docs/wiki/img/E04-pairs-by-distance.jpg")
show("docs/wiki/img/E05-leakage-audit.jpg")
"""

AUG = r"""
show("docs/wiki/img/E06-augmentation.jpg")
"""

ARCH = r"""
from sugarcane.models.cnn import build_cnn

build_cnn().summary(line_length=100)
"""

BASELINE = r"""
from sugarcane.evaluation.evaluate import evaluate_run

base = RUNS / "cnn_baseline" / "stretch"
if (base / "run.json").exists():
    evaluate_run(base, title="Baseline CNN", with_ci=False)
    info = load_json(base / "run.json")
    m = {s: load_json(base / f"metrics_{s}.json") for s in ("train", "val")}
    display(pd.DataFrame([{
        "Epoch": info["epochs_run"], "En iyi epoch": info["best_epoch"],
        "Epoch süresi (sn, CPU)": round(info["train_seconds"] / info["epochs_run"], 1),
        "Train Acc.": m["train"]["accuracy"], "Val Acc.": m["val"]["accuracy"],
        "Val macro-F1": m["val"]["f1_macro"],
    }]))
    show(base / "figures" / "history.png")
else:
    print("Baseline çalıştırması bulunamadı.")
"""

HPO = r"""
hpo = RUNS / "cnn_hpo"
if (hpo / "summary.json").exists():
    s = load_json(hpo / "summary.json")
    display(pd.Series({k: v for k, v in s.items() if k != "best_params"}).to_frame("Değer"))
    display(pd.Series(s["best_params"]).to_frame("En iyi değer"))
    trials = pd.read_csv(hpo / "trials.csv")
    cols = ["number", "value", "state"] + [c for c in trials if c.startswith("params_")]
    display(trials[cols].sort_values("value", ascending=False).rename(
        columns=lambda c: c.replace("params_", "")).reset_index(drop=True))
    for name in ("history", "importance", "parallel", "slice"):
        show(hpo / "figures" / f"C06-{name}.png")
else:
    print("Optuna çıktısı bulunamadı.")
"""

REPORT_FN = r"""
METRIC_ROWS = {
    "accuracy": "Accuracy", "balanced_accuracy": "Balanced Accuracy", "mcc": "MCC",
    "precision_macro": "Precision (macro)", "recall_macro": "Recall (macro)",
    "f1_macro": "F1-Score (macro)", "precision_weighted": "Precision (weighted)",
    "recall_weighted": "Recall (weighted)", "f1_weighted": "F1-Score (weighted)",
    "roc_auc_macro_ovr": "ROC AUC (macro, OvR)",
}


def report_run(run_dir, title, figures=True):
    run_dir = Path(run_dir)
    display(Markdown(f"#### {title}"))
    display(pd.read_csv(run_dir / "accuracy_table.csv"))
    test = load_json(run_dir / "metrics_test.json")
    ci = test.get("ci95", {})
    rows = []
    for key, label in METRIC_ROWS.items():
        lo_hi = ci.get(key)
        rows.append({"Test metriği": label, "Değer": test[key],
                     "%95 GA": f"[{lo_hi[0]:.3f}, {lo_hi[1]:.3f}]" if lo_hi else ""})
    display(pd.DataFrame(rows))
    print("ROC AUC (sınıf bazında):",
          {k: round(v, 4) for k, v in test.get("roc_auc_per_class", {}).items()})
    print("Classification report (test):")
    print((run_dir / "classification_report.txt").read_text())
    if figures:
        show(run_dir / "figures" / "history.png")
        show(run_dir / "figures" / "confusion_matrix.png", width=520)
        show(run_dir / "figures" / "roc.png", width=620)
"""

CNN_FINAL = r"""
seeds = sorted(d for d in (RUNS / "cnn_final").glob("seed*") if (d / "metrics_test.json").exists())
rows = []
for d in seeds:
    info = load_json(d / "run.json")
    m = {s: load_json(d / f"metrics_{s}.json") for s in ("train", "val", "test")}
    rows.append({"Seed": info["seed"], "En iyi epoch": info["best_epoch"],
                 "Train Acc.": m["train"]["accuracy"], "Val Acc.": m["val"]["accuracy"],
                 "Val F1": m["val"]["f1_macro"], "Test Acc.": m["test"]["accuracy"],
                 "Test Balanced Acc.": m["test"]["balanced_accuracy"],
                 "Test F1": m["test"]["f1_macro"], "Test MCC": m["test"]["mcc"],
                 "Test ROC AUC": m["test"]["roc_auc_macro_ovr"]})
seed_table = pd.DataFrame(rows)
display(seed_table)
if len(seed_table) > 1:
    display(seed_table.drop(columns=["Seed", "En iyi epoch"]).agg(["mean", "std"]))
# Representative model: highest validation macro-F1 (test results are not used for the choice).
CNN_RUN = max(seeds, key=lambda d: load_json(d / "metrics_val.json")["f1_macro"]) if seeds else None
print("Temsilci CNN:", CNN_RUN)
if CNN_RUN:
    hist = pd.DataFrame(load_json(CNN_RUN / "history.json"))
    hist.index = hist.index + 1
    hist.index.name = "Epoch"
    display(Markdown("Eğitim kaydı (her epoch sonunda; en iyi epoch val_loss'un en düşük olduğu satırdır):"))
    display(hist.round(4))
    report_run(CNN_RUN, f"Özel CNN ({CNN_RUN.name})")
"""

TRANSFER = r"""
TRANSFER_MODELS = ["EfficientNetV2B0", "MobileNetV3Large", "DenseNet121", "ResNet50V2"]
transfer_runs = {}
for name in TRANSFER_MODELS:
    for stage in ("frozen", "finetune"):
        d = RUNS / name / stage
        if (d / "metrics_test.json").exists():
            transfer_runs[f"{name} ({stage})"] = d
for title, d in transfer_runs.items():
    report_run(d, title)
"""

COMPARE = r"""
from sugarcane.evaluation.compare import comparison_table, mcnemar_table, plot_comparison

# Best stage per transfer model, chosen by validation macro-F1.
best_transfer = {}
for title, d in transfer_runs.items():
    name = title.split(" (")[0]
    f1 = load_json(d / "metrics_val.json")["f1_macro"]
    if name not in best_transfer or f1 > best_transfer[name][1]:
        best_transfer[name] = (d, f1)
compare_runs = ({"CNN": CNN_RUN} if CNN_RUN else {}) | {
    f"{n} ({d.name})": d for n, (d, _) in best_transfer.items()}
table = comparison_table(compare_runs, measure_latency=False)
display(table)
fig_path = RUNS / "comparison.png"
plot_comparison(table, fig_path)
show(fig_path)
if CNN_RUN:
    mc = mcnemar_table("CNN", compare_runs)
    other = mc.filter(like="Yalnız").drop(columns="Yalnız CNN doğru").bfill(axis=1).iloc[:, 0]
    display(pd.DataFrame({
        "Karşılaştırma": mc["Karşılaştırma"], "Yalnız CNN doğru": mc["Yalnız CNN doğru"],
        "Yalnız diğer model doğru": other.astype(int), "Yöntem": mc["Yöntem"],
        "p": mc["p"], "p (Holm)": mc["p (Holm)"]}))
"""

GRADCAM = r"""
from sugarcane.explain.analysis import error_tables, gradcam_grid

# The representative CNN and the transfer model with the highest validation macro-F1.
best_tl = max((t for t in compare_runs if t != "CNN"),
              key=lambda t: load_json(compare_runs[t] / "metrics_val.json")["f1_macro"])
for title in [t for t in ("CNN", best_tl) if t in compare_runs]:
    d = compare_runs[title]
    pred = dict(np.load(d / "predictions_test.npz"))
    errors, pairs = error_tables(pred)
    display(Markdown(f"#### {title}: {len(errors)} hatalı test tahmini"))
    display(pairs.head(8))
    display(errors.head(8))
    config = yaml.safe_load((d / "config.yaml").read_text(encoding="utf-8"))
    out = d / "figures" / "gradcam_grid.jpg"
    if not out.exists():
        model = keras.models.load_model(d / "model.keras")
        gradcam_grid(model, pred, Path("data/processed"), config, out)
    show(out, width=800)
"""

PREDICT = r"""
import shutil

from sugarcane.predict import predict_file

# Photos saved from a web search on 14.12.2026, one per class, in the order of the search terms.
# The label is the search term; it was not checked by an expert.
WEB = Path("../deneme")
photos = [
    ("images.jpg", "Rust", "sugarcane rust leaf"),
    ("images (1).jpg", "RedRot", "sugarcane red rot leaf"),
    ("images (2).jpg", "Mosaic", "sugarcane mosaic virus leaf"),
    ("images (3).jpg", "Yellow", "sugarcane yellow leaf disease"),
    ("1-s2.0-S2352340924002373-fx11.jpg", "Healthy", "healthy sugarcane leaf"),
]
models = {"Özel CNN": CNN_RUN, "EfficientNetV2B0 (finetune)": RUNS / "EfficientNetV2B0" / "finetune"}
rows = []
for mname, run in models.items():
    model = keras.models.load_model(run / "model.keras")
    cfg = yaml.safe_load((run / "config.yaml").read_text(encoding="utf-8"))
    out_dir = run / "figures" / "web"
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, true, query in photos:
        dst = out_dir / name
        shutil.copy(WEB / name, dst)
        label, prob, png = predict_file(model, cfg, dst)
        rows.append({"Model": mname, "Arama": query, "Gerçek": true, "Tahmin": label,
                     "Olasılık": float(prob.max()), "Doğru": label == true})
        if mname == "Özel CNN":
            show(png, width=900)
web = pd.DataFrame(rows)
display(web)
display(web.groupby("Model")["Doğru"].agg(["sum", "count"]).rename(columns={"sum": "Doğru", "count": "Fotoğraf"}))
"""

# Code cells inserted after the markdown section whose heading starts with the key.
AFTER = {
    "### 2.3.": DATA,
    "### 3.3.": AUG,
    "## 4. CNN Mimarisi": ARCH,
    "### 5.3.": BASELINE,
    "### 5.4.": HPO,
    "## 6. Değerlendirme": REPORT_FN,
    "### 7.1.": CNN_FINAL,
    "### 7.2.": TRANSFER,
    "### 7.3.": COMPARE,
    "### 7.4.": GRADCAM,
    "### 7.5.": PREDICT,
}


SOURCES = [
    ("Veri: kopya ve yakın kopya tespiti", "src/sugarcane/data/dedup.py"),
    ("Veri: grup bazlı bölme", "src/sugarcane/data/split.py"),
    ("Veri hattı ve veri artırma", "src/sugarcane/data/pipeline.py"),
    ("Özel CNN modeli", "src/sugarcane/models/cnn.py"),
    ("Transfer learning modelleri", "src/sugarcane/models/transfer.py"),
    ("Eğitim betiği (CNN ve transfer modelleri)", "src/sugarcane/training/train.py"),
    ("Optuna hiperparametre araması", "src/sugarcane/training/hpo.py"),
    ("Değerlendirme metrikleri, bootstrap ve McNemar", "src/sugarcane/evaluation/metrics.py"),
    ("Değerlendirme çıktıları (grafikler, raporlar)", "src/sugarcane/evaluation/evaluate.py"),
    ("Grad-CAM", "src/sugarcane/explain/gradcam.py"),
    ("Tek fotoğraf için tahmin", "src/sugarcane/predict.py"),
]

APPENDIX_INTRO = """## Ek B. Kaynak Kod

Bu defter eğitim yapmaz; eğitim klasörlerini okuyarak sonuçları gösterir. Eğitimler aşağıdaki kodla, Google Colab'da (Tesla T4) şu komutlarla yapılmıştır:

```bash
# Veri hazırlığı (kopya analizi, bölme, 512 px önbellek)
python -m sugarcane.cli dedup && python -m sugarcane.cli split && python -m sugarcane.cli prepare
# Baseline CNN (yerel CPU, test kümesi yüklenmez)
python -m sugarcane.training.train --config configs/cnn_baseline.yaml --no-test epochs=15 early_stopping_patience=5
# Optuna araması (45 dakika, deneme başına en fazla 15 epoch)
python -m sugarcane.training.hpo --base configs/cnn_baseline.yaml --out runs/cnn_hpo --trials 30 --epochs 15 --minutes 45
# Final CNN
python -m sugarcane.training.train --config runs/cnn_hpo/best_cnn.yaml seed=42 epochs=40 early_stopping_patience=8
# Transfer learning: aşama 1 (dondurulmuş gövde) ve aşama 2 (ince ayar)
python -m sugarcane.training.train --config configs/transfer.yaml model=transfer:EfficientNetV2B0
python -m sugarcane.training.train --config configs/transfer_finetune.yaml model=transfer:EfficientNetV2B0 fine_tune_from=<aşama 1 klasörü>
# Her çalıştırmanın değerlendirilmesi
python -m sugarcane.cli evaluate --run <çalıştırma klasörü>
```

Aşağıda projenin temel modülleri yer almaktadır."""


def split_sections(text: str) -> list[str]:
    parts = re.split(r"(?m)^(?=#{2,3} )", text)
    return [p for p in parts if p.strip()]


def main() -> None:
    text = REPORT.read_text(encoding="utf-8")
    text = re.sub(r"(?m)^!\[.*\]\(.*\)\n?", "", text)  # images are shown by code cells
    cells = []
    for section in split_sections(text):
        cells.append(nbf.v4.new_markdown_cell(section.strip()))
        if not cells[1:]:
            cells.append(nbf.v4.new_code_cell(SETUP.strip()))
        for key, code in AFTER.items():
            if section.startswith(key):
                cells.append(nbf.v4.new_code_cell(code.strip()))
    cells.append(nbf.v4.new_markdown_cell(APPENDIX_INTRO))
    for title, rel in SOURCES:
        code = (ROOT / rel).read_text(encoding="utf-8").rstrip()
        cells.append(nbf.v4.new_markdown_cell(f"### {title}\n\n`{rel}`\n\n```python\n{code}\n```"))
    nb = nbf.v4.new_notebook(cells=cells)
    nb.metadata["kernelspec"] = {
        "name": "python3",
        "display_name": "Python 3",
        "language": "python",
    }
    nbf.write(nb, OUT)
    print(f"{OUT} ({len(cells)} cells)")


if __name__ == "__main__":
    main()
