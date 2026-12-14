"""One table with every model on both protocols, built from ``results/`` by code (task T20).

No number is copied by hand: every run found by :func:`support.evaluate.list_runs` gives one
row per dataset, from its ``summary.json`` and the predictions next to it.

Output (small, committed):

- ``results/all_results.csv``: per run and dataset, the random split (seen speakers) and the
  pooled folds (unseen speakers): accuracy with its 95% bootstrap interval, macro and weighted
  F1, the fold mean ± standard deviation, the drop from seen to unseen speakers, and the word
  and character error rate of speech-to-text runs;
- ``results/per_speaker_<dataset>.csv``: pooled-fold accuracy of every run for every speaker;
- ``images/all_results_table.png``: the table as an image.

It works with whatever runs exist, one or twenty.

Usage::

    python -m support.results_table                # every dataset
    python -m support.results_table --dataset fsc  # one dataset only
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import pandas as pd
from matplotlib.figure import Figure

from support.config import load_config, resolve_path
from support.evaluate import FOLD_NAMES, list_runs
from support.metrics import per_speaker_accuracy
from support.stats import bootstrap_accuracy_ci

# Row order and display names; runs not listed here follow in alphabetical order under their own name.
RUN_NAMES = {
    "knn": "MFCC + k-NN",
    "svm": "MFCC + SVM",
    "random_forest": "MFCC + Random Forest",
    "xgboost": "MFCC + XGBoost",
    "w2v2_untrained": "wav2vec 2.0, untrained head",
    "w2v2_probe": "wav2vec 2.0 frozen + linear probe",
    "w2v2_3ep": "wav2vec 2.0, 3 epochs",
    "w2v2_8ep_noise": "wav2vec 2.0, 8 epochs + noise",
    "w2v2_15ep_noise": "wav2vec 2.0, 15 epochs + noise",
    "w2v2_15ep": "wav2vec 2.0, 15 epochs",
    "wavlm_15ep_noise": "WavLM Base+, 15 epochs + noise",
    "hubert_15ep_noise": "HuBERT Base, 15 epochs + noise",
    "whisper_small": "Whisper small, zero-shot",
}
DATASET_NAMES = {"fsc": "TenVoices-FSC", "l2arctic": "TenVoices-L2"}
DATASET_ORDER = ["fsc", "l2arctic"]
METRICS = ("accuracy", "macro_f1", "weighted_f1")
COLUMNS = (["run", "model", "dataset", "folder", "random_n"]
           + [f"random_{m}" for m in METRICS] + ["random_ci_low", "random_ci_high", "unseen_n"]
           + [f"unseen_{m}" for m in METRICS] + ["unseen_ci_low", "unseen_ci_high", "n_folds",
                                                 "fold_mean_accuracy", "fold_std_accuracy", "drop", "wer", "cer"])


def run_name(run: str) -> str:
    """The display name of a run (the run name itself when it is not a planned run)."""
    return RUN_NAMES.get(run, run)


def _order(frame: pd.DataFrame) -> pd.DataFrame:
    """Sort by dataset (FSC first), then by the planned model order, then alphabetically."""
    runs, datasets = list(RUN_NAMES), DATASET_ORDER
    key = frame.assign(
        _d=frame["dataset"].map(lambda d: datasets.index(d) if d in datasets else len(datasets)),
        _r=frame["run"].map(lambda r: runs.index(r) if r in runs else len(runs)))
    return key.sort_values(["_d", "dataset", "_r", "run"], ignore_index=True).drop(columns=["_d", "_r"])


def _read_predictions(path: Path) -> dict[str, pd.DataFrame]:
    """The ``predictions_<split>.csv`` files of one run folder."""
    return {f.stem.removeprefix("predictions_"):
            pd.read_csv(f, dtype={"utt_id": str, "speaker_id": str, "label": str, "pred": str})
            for f in sorted(Path(path).glob("predictions_*.csv"))}


def pooled_folds(preds: dict[str, pd.DataFrame]) -> pd.DataFrame | None:
    """The test predictions of all folds in one table (every clip once), or ``None`` without folds."""
    folds = [preds[name] for name in FOLD_NAMES if name in preds]
    return pd.concat(folds, ignore_index=True) if folds else None


def _interval(pred: pd.DataFrame, n_boot: int, seed: int) -> tuple[float, float]:
    """The 95% bootstrap interval of the accuracy of one set of predictions."""
    ci = bootstrap_accuracy_ci(pred["label"].tolist(), pred["pred"].tolist(), n_boot=n_boot, seed=seed)
    return ci["ci_low"], ci["ci_high"]


def run_row(run: str, dataset: str, path: Path, folder: str = "", n_boot: int = 10_000,
            seed: int = 42) -> dict[str, Any]:
    """One row of the table: a run on a dataset, from its ``summary.json`` and predictions.

    A part that the run does not have yet (random split or folds) is left empty.
    """
    summary = json.loads((Path(path) / "summary.json").read_text(encoding="utf-8"))
    preds = _read_predictions(path)
    row: dict[str, Any] = {"run": run, "model": run_name(run), "dataset": dataset, "folder": folder}
    if "random" in summary:
        row["random_n"] = int(summary["random"]["n"])
        row.update({f"random_{m}": float(summary["random"][m]) for m in METRICS})
        if "random" in preds:
            row["random_ci_low"], row["random_ci_high"] = _interval(preds["random"], n_boot, seed)
    if "folds" in summary:
        folds = summary["folds"]
        row["unseen_n"] = int(folds["pooled"]["n"])
        row.update({f"unseen_{m}": float(folds["pooled"][m]) for m in METRICS})
        row["n_folds"] = len(folds["per_fold"])
        row["fold_mean_accuracy"] = float(folds["mean"]["accuracy"])
        row["fold_std_accuracy"] = float(folds["std"]["accuracy"])
        pooled = pooled_folds(preds)
        if pooled is not None:
            row["unseen_ci_low"], row["unseen_ci_high"] = _interval(pooled, n_boot, seed)
    if "random" in summary and "folds" in summary:
        row["drop"] = row["random_accuracy"] - row["unseen_accuracy"]
    rates = summary.get("error_rates_pooled_folds") or {}
    if "wer" in rates:
        row["wer"], row["cer"] = float(rates["wer"]), float(rates.get("cer", float("nan")))
    return row


def build_table(dataset: str | None = None, cfg: dict[str, Any] | None = None, n_boot: int = 10_000) -> pd.DataFrame:
    """The results table: one row per run and dataset (columns: :data:`COLUMNS`).

    Args:
        dataset: Only this dataset (default: every dataset with a run).
        cfg: Settings (default: config file); ``paths.results`` is searched for runs.
        n_boot: Bootstrap resamples for the intervals.
    """
    cfg = cfg if cfg is not None else load_config()
    seed = int(cfg.get("seed", 42))
    rows = [run_row(r.run, r.dataset, Path(r.path), r.folder, n_boot, seed)
            for r in list_runs(dataset, cfg).itertuples()]
    table = pd.DataFrame(rows, columns=COLUMNS)
    for column in ("random_n", "unseen_n", "n_folds"):
        table[column] = table[column].astype("Int64")
    return _order(table)


def per_speaker_table(dataset: str, cfg: dict[str, Any] | None = None) -> pd.DataFrame:
    """Pooled-fold accuracy per speaker and run: ``run, model, speaker_id, n, correct, accuracy``."""
    cfg = cfg if cfg is not None else load_config()
    parts = []
    for r in list_runs(dataset, cfg).itertuples():
        pooled = pooled_folds(_read_predictions(Path(r.path)))
        if pooled is None:
            continue
        table = per_speaker_accuracy(pooled["label"].tolist(), pooled["pred"].tolist(), pooled["speaker_id"].tolist())
        table.insert(0, "model", run_name(r.run))
        table.insert(0, "run", r.run)
        table.insert(0, "dataset", dataset)
        parts.append(table)
    columns = ["dataset", "run", "model", "speaker_id", "n", "correct", "accuracy"]
    if not parts:
        return pd.DataFrame(columns=columns)
    table = pd.concat(parts, ignore_index=True).sort_values("speaker_id", kind="stable")
    return _order(table)[columns]


def _pct(value: Any, digits: int = 1) -> str:
    """A share as a percentage, or a dash when it is missing."""
    return "–" if pd.isna(value) else f"{100 * float(value):.{digits}f}"


def _with_interval(row: pd.Series, part: str) -> str:
    """``accuracy [low, high]`` in percent for the random split or the pooled folds."""
    if pd.isna(row[f"{part}_accuracy"]):
        return "–"
    if pd.isna(row[f"{part}_ci_low"]):
        return _pct(row[f"{part}_accuracy"])
    return f"{_pct(row[f'{part}_accuracy'])}  [{_pct(row[f'{part}_ci_low'])}, {_pct(row[f'{part}_ci_high'])}]"


def display_table(table: pd.DataFrame) -> pd.DataFrame:
    """The table as text for people: percentages with their intervals, one row per run and dataset."""
    rows = []
    for _, r in table.iterrows():
        spread = "–" if pd.isna(r["fold_mean_accuracy"]) else f"{_pct(r['fold_mean_accuracy'])} ± {_pct(r['fold_std_accuracy'])}"
        rows.append({
            "Dataset": DATASET_NAMES.get(r["dataset"], r["dataset"]),
            "Model": r["model"],
            "Seen speakers: accuracy % [95% CI]": _with_interval(r, "random"),
            "Unseen speakers: accuracy % [95% CI]": _with_interval(r, "unseen"),
            "Unseen: macro F1 %": _pct(r["unseen_macro_f1"]),
            "Unseen: fold mean ± SD %": spread,
            "Drop (points)": "–" if pd.isna(r["drop"]) else f"{100 * r['drop']:+.1f}",
            "WER %": _pct(r["wer"]),
        })
    return pd.DataFrame(rows)


def plot_table(table: pd.DataFrame, path: str | Path | None = None) -> Figure:
    """Draw the results table as an image, one block per dataset, and optionally save it."""
    shown = display_table(table)
    datasets = list(dict.fromkeys(shown["Dataset"])) if len(shown) else []
    heights = [len(shown[shown["Dataset"] == d]) + 2.4 for d in datasets] or [2.0]
    fig = Figure(figsize=(15.5, 0.36 * sum(heights) + 0.6))
    axes = fig.subplots(len(heights), 1, height_ratios=heights, squeeze=False)[:, 0]
    for ax in axes:
        ax.axis("off")
    if not datasets:
        axes[0].text(0.5, 0.5, "no runs yet", ha="center", va="center")
    widths = [0.24, 0.19, 0.19, 0.10, 0.13, 0.08, 0.07]
    for ax, name in zip(axes, datasets):
        block = shown[shown["Dataset"] == name].drop(columns="Dataset")
        ax.set_title(f"{name}: every model on seen speakers (random 80/20 split) and unseen speakers "
                     f"(5 speaker-independent folds, pooled)", fontsize=11, loc="left", fontweight="bold")
        drawn = ax.table(cellText=block.values, colLabels=[c.replace(": ", "\n") for c in block.columns],
                         colWidths=widths, cellLoc="center", loc="upper center")
        drawn.auto_set_font_size(False)
        drawn.set_fontsize(9)
        drawn.scale(1, 1.35)
        for (i, j), cell in drawn.get_celld().items():
            cell.set_edgecolor("#c9d3cd")
            if i == 0:
                cell.set_facecolor("#1f5f4a")
                cell.set_text_props(color="white", fontweight="bold")
                cell.set_height(cell.get_height() * 1.7)
            else:
                cell.set_facecolor("#f3f7f4" if i % 2 == 0 else "white")
            if j == 0 and i > 0:
                cell.set_text_props(ha="left")
                cell._loc = "left"
    fig.tight_layout()
    if path is not None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=150)
    return fig


def write_all(dataset: str | None = None, cfg: dict[str, Any] | None = None, n_boot: int = 10_000) -> pd.DataFrame:
    """Build the table and write the CSV files and the image; returns the table."""
    cfg = cfg if cfg is not None else load_config()
    results = resolve_path(cfg, "results")
    results.mkdir(parents=True, exist_ok=True)
    table = build_table(dataset, cfg, n_boot)
    table.to_csv(results / "all_results.csv", index=False)
    for ds in dict.fromkeys(table["dataset"]):
        per_speaker_table(ds, cfg).to_csv(results / f"per_speaker_{ds}.csv", index=False)
    plot_table(table, resolve_path(cfg, "images") / "all_results_table.png")
    return table


def main() -> None:
    """Rebuild the results table from every run in ``results/``."""
    parser = argparse.ArgumentParser(description="Build results/all_results.csv from every run in results/.")
    parser.add_argument("--dataset", default=None, help="fsc or l2arctic (default: both)")
    parser.add_argument("--config", default=None, help="config file (default: configs/config.yaml)")
    args = parser.parse_args()
    table = write_all(args.dataset, load_config(args.config))
    print(display_table(table).to_string(index=False))


if __name__ == "__main__":
    main()
