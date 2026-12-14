"""Command line entry point: python -m sugarcane.cli <command> ...

Data commands, run once on a CPU in this order:
  dedup      exact and near-duplicate detection        -> data/splits/groups_v1.csv   (E04)
  split      stratified group split 70/10/20            -> data/splits/split_v1.csv    (E05)
  prepare    deterministic image cache (512 px)         -> data/processed/             (E06)
Evaluation commands, run after training:
  evaluate   metrics, tables and figures for one run folder                            (E07)
  compare    comparison table, McNemar tests, comparison figure                        (E08)
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

SPLITS = Path("data/splits")
FIGURES = Path("docs/wiki/img")


def cmd_dedup(a) -> None:
    from sugarcane.data.audit import plot_nn_histogram, plot_pairs_by_distance
    from sugarcane.data.dedup import build_groups

    raw = Path(a.raw)
    kept, removed = build_groups(raw, a.phash_max, a.dhash_max)
    SPLITS.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    kept.to_csv(SPLITS / "groups_v1.csv", index=False)
    removed.to_csv(SPLITS / "removed_duplicates.csv", index=False)
    nn = plot_nn_histogram(kept, a.phash_max, FIGURES / "E04-nn-distance.png")
    if not a.no_pairs:
        plot_pairs_by_distance(kept, raw, FIGURES / "E04-pairs-by-distance.jpg")
    sizes = kept["group_id"].value_counts()
    labels_per_group = kept.groupby("group_id")["label"].nunique()
    summary = {
        "images_total": len(kept) + len(removed),
        "exact_duplicates_removed": len(removed),
        "removed_per_class": removed["label"].value_counts().to_dict(),
        "images_kept": len(kept),
        "exif_rotated": int(kept["exif_rotated"].sum()),
        "phash_max": a.phash_max,
        "dhash_max": a.dhash_max,
        "groups": int(kept["group_id"].nunique()),
        "multi_image_groups": int((sizes > 1).sum()),
        "images_in_multi_image_groups": int(sizes[sizes > 1].sum()),
        "largest_group": int(sizes.max()),
        "cross_class_groups": int((labels_per_group > 1).sum()),
        "nn_distance_counts_0_15": {int(d): int((nn == d).sum()) for d in range(16)},
    }
    (SPLITS / "dedup_summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


def cmd_split(a) -> None:
    from sugarcane.data.audit import leakage_audit
    from sugarcane.data.split import make_split, split_table

    groups = pd.read_csv(SPLITS / "groups_v1.csv")
    df, seed = make_split(groups)
    cols = ["path", "label", "label_idx", "md5", "phash", "dhash", "group_id", "split"]
    df[cols].to_csv(SPLITS / "split_v1.csv", index=False)
    table = split_table(df)
    table.to_csv(SPLITS / "split_table.csv")
    audit = leakage_audit(df, Path(a.raw), FIGURES / "E05-leakage-audit.jpg")
    audit.to_csv(SPLITS / "leakage_audit.csv", index=False)
    d = audit["phash_distance"]
    summary = {
        "split_seed": seed,
        "split_shares": df["split"].value_counts(normalize=True).round(4).to_dict(),
        "groups_in_more_than_one_subset": int(
            (df.groupby("group_id")["split"].nunique() > 1).sum()
        ),
        "test_to_train_nearest_phash": {
            "min": int(d.min()),
            "median": float(d.median()),
            "count_le_4": int((d <= 4).sum()),
            "count_le_8": int((d <= 8).sum()),
        },
    }
    (SPLITS / "split_summary.json").write_text(json.dumps(summary, indent=2))
    print(table.to_string(), json.dumps(summary, indent=2), sep="\n")


def cmd_prepare(a) -> None:
    from sugarcane.data.prepare import prepare_images

    df = pd.read_csv(SPLITS / "split_v1.csv")
    print(f"cached {prepare_images(df, Path(a.raw), Path(a.out))} images into {a.out}")
    if a.preview:
        from sugarcane.data.preview import measure_throughput, plot_augmentations

        sample = df[df["split"] == "train"].iloc[0]["path"]
        plot_augmentations(Path(a.out) / sample, FIGURES / "E06-augmentation.jpg")
        print(json.dumps(measure_throughput(df, Path(a.out)), indent=2))


def cmd_evaluate(a) -> None:
    from sugarcane.evaluation.evaluate import evaluate_run

    result = evaluate_run(Path(a.run), a.title, with_ci=not a.no_ci)
    print(json.dumps(result["accuracy"], indent=2))


def cmd_compare(a) -> None:
    from sugarcane.evaluation.compare import comparison_table, mcnemar_table, plot_comparison

    runs = {k: Path(v) for k, v in (item.split("=", 1) for item in a.runs)}
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    table = comparison_table(runs, measure_latency=not a.no_latency)
    table.to_csv(out / "comparison.csv", index=False)
    plot_comparison(table, out / "comparison.png")
    tests = mcnemar_table(a.reference, runs)
    tests.to_csv(out / "mcnemar.csv", index=False)
    print(table.round(4).to_string(index=False), tests.to_string(index=False), sep="\n\n")


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="sugarcane")
    sub = ap.add_subparsers(dest="command", required=True)

    p = sub.add_parser("dedup", help="E04")
    p.add_argument("--raw", default="data/raw", help="folder with Healthy/, Mosaic/, ...")
    p.add_argument("--phash-max", type=int, default=8)
    p.add_argument("--dhash-max", type=int, default=14)
    p.add_argument("--no-pairs", action="store_true", help="skip the example pair figure")
    p.set_defaults(func=cmd_dedup)

    p = sub.add_parser("split", help="E05")
    p.add_argument("--raw", default="data/raw")
    p.set_defaults(func=cmd_split)

    p = sub.add_parser("prepare", help="E06")
    p.add_argument("--raw", default="data/raw")
    p.add_argument("--out", default="data/processed")
    p.add_argument("--preview", action="store_true", help="augmentation figure and throughput")
    p.set_defaults(func=cmd_prepare)

    p = sub.add_parser("evaluate", help="E07")
    p.add_argument("--run", required=True)
    p.add_argument("--title", default=None)
    p.add_argument("--no-ci", action="store_true")
    p.set_defaults(func=cmd_evaluate)

    p = sub.add_parser("compare", help="E08")
    p.add_argument("--runs", nargs="+", required=True, help="Name=run_dir ...")
    p.add_argument("--reference", required=True, help="Name of the custom CNN run")
    p.add_argument("--out", default="artifacts/comparison")
    p.add_argument("--no-latency", action="store_true")
    p.set_defaults(func=cmd_compare)
    return ap


def main(argv: list[str] | None = None) -> None:
    a = build_parser().parse_args(argv)
    a.func(a)


if __name__ == "__main__":
    main()
