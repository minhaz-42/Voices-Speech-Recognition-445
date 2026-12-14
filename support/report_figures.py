"""The figures of the final report (task T25), drawn from the result files in one consistent style.

Every figure reads only files under ``results/`` and is written to ``images/report/``:

| File | Shows | From |
|---|---|---|
| ``overview.png`` | every model on seen and unseen speakers, both datasets, with 95% intervals | ``results/all_results.csv`` |
| ``learning_curves.png`` | validation accuracy per epoch of the fine-tuned models (mean of the 5 folds) | each run's ``summary.json`` |
| ``noise.png`` | unseen-speaker accuracy against the noise added to the test clips | ``results/*/noise/<run>_<dataset>.csv`` |
| ``whisper_wer.png`` | Whisper's word error rate per speaker, by dataset and first language | ``wer_per_speaker.csv``, the subset lists |

A figure whose inputs do not exist yet is skipped.

Usage::

    python -m support.results_table      # refresh results/all_results.csv first
    python -m support.report_figures
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from support.config import PROJECT_ROOT, load_config, resolve_path
from support.evaluate import FOLD_NAMES, list_runs, run_dir
from support.results_table import DATASET_NAMES, run_name

GREEN, LEAF, CLAY, GREY, INK, BLUE = "#1f6b45", "#8fb04a", "#d9822b", "#8c958e", "#1b1f1a", "#3b6ea5"
FAMILY = {  # colour of a run by the kind of model
    "knn": GREY, "svm": GREY, "random_forest": GREY, "xgboost": GREY,
    "w2v2_untrained": LEAF, "w2v2_probe": LEAF,
    "w2v2_3ep": GREEN, "w2v2_8ep_noise": GREEN, "w2v2_15ep_noise": GREEN, "w2v2_15ep": GREEN,
    "wavlm_15ep_noise": BLUE, "hubert_15ep_noise": BLUE, "whisper_small": CLAY,
}
CURVES = {  # run -> (colour, line style, label)
    "w2v2_3ep": (LEAF, "-", "wav2vec 2.0, 3 epochs"),
    "w2v2_8ep_noise": (CLAY, "-", "wav2vec 2.0, 8 epochs + noise"),
    "w2v2_15ep_noise": (GREEN, "-", "wav2vec 2.0, 15 epochs + noise"),
    "w2v2_15ep": (GREEN, "--", "wav2vec 2.0, 15 epochs"),
    "wavlm_15ep_noise": (BLUE, "-", "WavLM Base+, 15 epochs + noise"),
    "hubert_15ep_noise": (BLUE, "--", "HuBERT Base, 15 epochs + noise"),
}
NOISE_RUNS = {"w2v2_15ep_noise": (GREEN, "-", "o"), "w2v2_15ep": (CLAY, "--", "s"), "random_forest": (GREY, ":", "^")}
FONT = {"family": "serif", "serif": ["Times New Roman", "Times", "DejaVu Serif"], "size": 8.5}


def _style(ax) -> None:
    """The shared look: light grid, no top or right frame, small serif text."""
    ax.grid(True, color="#e3e7df", linewidth=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#555")
        ax.spines[side].set_linewidth(0.6)
    ax.tick_params(labelsize=8, width=0.6, color="#555")


def _styled(draw):
    """Run a drawing function with the report's fonts (serif, small), without changing global settings."""
    import functools

    import matplotlib

    @functools.wraps(draw)
    def wrapper(*args, **kwargs):
        with matplotlib.rc_context({"font.family": FONT["family"], "font.serif": FONT["serif"],
                                    "font.size": FONT["size"], "mathtext.fontset": "stix"}):
            return draw(*args, **kwargs)
    return wrapper


def _figure(width: float, height: float) -> Figure:
    return Figure(figsize=(width, height))


def _save(fig: Figure, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=220, bbox_inches="tight", pad_inches=0.03)
    return path


@_styled
def draw_overview(table: pd.DataFrame, path: Path) -> Path | None:
    """Every model on seen speakers (hollow circle) and unseen speakers (filled, with its 95% interval)."""
    datasets = [d for d in DATASET_NAMES if d in set(table["dataset"])]
    if not datasets:
        return None
    rows = max(len(table[table["dataset"] == d]) for d in datasets)
    fig = _figure(7.2, 0.19 * rows + 0.95)
    axes = fig.subplots(1, len(datasets), sharey=False, squeeze=False)[0]
    for ax, dataset in zip(axes, datasets):
        block = table[table["dataset"] == dataset].reset_index(drop=True)
        y = np.arange(len(block))[::-1]
        ax.axvline(2, color="#999", linewidth=0.7, linestyle=":")
        for yi, (_, r) in zip(y, block.iterrows()):
            colour = FAMILY.get(r["run"], INK)
            if pd.notna(r["random_accuracy"]) and pd.notna(r["unseen_accuracy"]):
                ax.plot([100 * r["random_accuracy"], 100 * r["unseen_accuracy"]], [yi, yi], color=colour, linewidth=0.8,
                        alpha=0.55)
            if pd.notna(r["random_accuracy"]):
                ax.plot(100 * r["random_accuracy"], yi, "o", markersize=4.6, markerfacecolor="white",
                        markeredgecolor=colour, markeredgewidth=1.0)
            if pd.notna(r["unseen_accuracy"]):
                low, high = 100 * r["unseen_ci_low"], 100 * r["unseen_ci_high"]
                ax.errorbar(100 * r["unseen_accuracy"], yi, xerr=[[100 * r["unseen_accuracy"] - low],
                                                                   [high - 100 * r["unseen_accuracy"]]],
                            fmt="D", markersize=4.2, color=colour, elinewidth=0.9, capsize=1.8)
        ax.set_yticks(y, labels=block["model"], fontsize=8)
        ax.set_xlim(-2, 103)
        ax.set_ylim(-0.7, len(block) - 0.3)
        ax.set_xlabel("accuracy (%)", fontsize=8.5)
        ax.set_title(DATASET_NAMES[dataset], fontsize=9.5, fontweight="bold", loc="left")
        _style(ax)
        ax.grid(axis="y", visible=False)
    handles = [axes[0].plot([], [], "D", color=INK, markersize=4.2, label="unseen speakers (5 folds pooled, 95% interval)")[0],
               axes[0].plot([], [], "o", markerfacecolor="white", markeredgecolor=INK, markersize=4.6,
                            label="seen speakers (random split)")[0],
               axes[0].plot([], [], ":", color="#999", linewidth=0.9, label="chance (2%)")[0]]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=8, bbox_to_anchor=(0.5, -0.045))
    fig.tight_layout(w_pad=1.6)
    return _save(fig, path)


def mean_curve(summary: dict[str, Any]) -> pd.DataFrame:
    """Validation accuracy per epoch, averaged over the folds of a fine-tuned run: ``epoch, mean, low, high``."""
    rows = []
    for name in FOLD_NAMES:
        for point in ((summary.get("splits") or {}).get(name) or {}).get("curve") or []:
            rows.append({"fold": name, "epoch": int(point["epoch"]), "val_accuracy": float(point["val_accuracy"])})
    if not rows:
        return pd.DataFrame(columns=["epoch", "mean", "low", "high"])
    grouped = pd.DataFrame(rows).groupby("epoch")["val_accuracy"]
    return pd.DataFrame({"mean": grouped.mean(), "low": grouped.min(), "high": grouped.max()}).reset_index()


@_styled
def draw_learning_curves(cfg: dict[str, Any], path: Path) -> Path | None:
    """Validation accuracy against the epoch for every fine-tuned run (mean of the 5 folds, band = range)."""
    curves: dict[str, dict[str, pd.DataFrame]] = {}
    for run in list_runs(None, cfg).itertuples():
        if run.run in CURVES:
            curve = mean_curve(json.loads((Path(run.path) / "summary.json").read_text(encoding="utf-8")))
            if len(curve):
                curves.setdefault(run.dataset, {})[run.run] = curve
    datasets = [d for d in DATASET_NAMES if d in curves]
    if not datasets:
        return None
    fig = _figure(7.2, 2.15)
    axes = fig.subplots(1, len(datasets), sharey=True, squeeze=False)[0]
    for ax, dataset in zip(axes, datasets):
        for run, (colour, style, _) in CURVES.items():
            if run in curves[dataset]:
                c = curves[dataset][run]
                ax.fill_between(c["epoch"], 100 * c["low"], 100 * c["high"], color=colour, alpha=0.08, linewidth=0)
                ax.plot(c["epoch"], 100 * c["mean"], style, color=colour, linewidth=1.3, marker="o", markersize=2.4)
        ax.set_xlim(0.6, 15.4)
        ax.set_ylim(-2, 102)
        ax.set_xticks([1, 3, 5, 8, 10, 12, 15])
        ax.set_xlabel("epoch", fontsize=8.5)
        ax.set_title(DATASET_NAMES[dataset], fontsize=9.5, fontweight="bold", loc="left")
        _style(ax)
    axes[0].set_ylabel("validation accuracy (%)", fontsize=8.5)
    shown = [run for run in CURVES if any(run in curves[d] for d in datasets)]
    handles = [axes[0].plot([], [], CURVES[run][1], color=CURVES[run][0], linewidth=1.3, label=CURVES[run][2])[0]
               for run in shown]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=8, bbox_to_anchor=(0.5, -0.13))
    fig.tight_layout(w_pad=1.2)
    return _save(fig, path)


def noise_tables(cfg: dict[str, Any]) -> dict[str, pd.DataFrame]:
    """Per dataset: ``run, snr_db, accuracy`` on the pooled folds of every noise test found."""
    root = resolve_path(cfg, "results")
    out: dict[str, pd.DataFrame] = {}
    for dataset in cfg["datasets"]:
        frames = [pd.read_csv(p, dtype={"snr_db": str}) for p in sorted(root.rglob(f"noise/*_{dataset}.csv"))
                  if not p.name.endswith("_predictions.csv")]
        if frames:
            table = pd.concat(frames, ignore_index=True)
            out[dataset] = table[table["protocol"] == "folds"][["run", "snr_db", "accuracy"]]
    return out


@_styled
def draw_noise(cfg: dict[str, Any], path: Path) -> Path | None:
    """Unseen-speaker accuracy clean and at 20 / 10 / 5 dB, for the runs with a noise test."""
    tables = noise_tables(cfg)
    datasets = [d for d in DATASET_NAMES if d in tables]
    if not datasets:
        return None
    levels = ["clean", "20", "10", "5"]
    fig = _figure(3.5 * len(datasets) + 0.2, 2.35)
    axes = fig.subplots(1, len(datasets), sharey=True, squeeze=False)[0]
    for ax, dataset in zip(axes, datasets):
        ax.axhline(2, color="#999", linewidth=0.7, linestyle=":")
        for run, (colour, style, marker) in NOISE_RUNS.items():
            rows = tables[dataset][tables[dataset]["run"] == run].set_index("snr_db")
            present = [l for l in levels if l in rows.index]
            if present:
                values = [100 * float(rows.loc[l, "accuracy"]) for l in present]
                ax.plot([levels.index(l) for l in present], values, style, color=colour, marker=marker, markersize=4,
                        linewidth=1.3)
                for l, v in zip(present, values):
                    below = run == "w2v2_15ep_noise"           # keeps the two wav2vec 2.0 labels apart
                    ax.annotate(f"{v:.0f}", (levels.index(l), v), textcoords="offset points",
                                xytext=(0, -11 if below else 5), ha="center", fontsize=7, color=colour)
        ax.set_xticks(range(len(levels)), labels=["clean", "20 dB", "10 dB", "5 dB"])
        ax.set_xlim(-0.3, len(levels) - 0.7)
        ax.set_ylim(-3, 108)
        ax.set_xlabel("white noise added to the test clips (SNR)", fontsize=8.5)
        ax.set_title(DATASET_NAMES[dataset], fontsize=9.5, fontweight="bold", loc="left")
        _style(ax)
    axes[0].set_ylabel("accuracy on unseen speakers (%)", fontsize=8.5)
    labels = {"w2v2_15ep_noise": "wav2vec 2.0, trained with noise", "w2v2_15ep": "wav2vec 2.0, trained without",
              "random_forest": "MFCC + Random Forest"}
    handles = [axes[0].plot([], [], style, color=colour, marker=marker, markersize=4, linewidth=1.3, label=labels[run])[0]
               for run, (colour, style, marker) in NOISE_RUNS.items()]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=8, bbox_to_anchor=(0.5, -0.13))
    fig.tight_layout(w_pad=1.2)
    return _save(fig, path)


def speaker_wer(cfg: dict[str, Any]) -> pd.DataFrame:
    """Whisper's WER per speaker on both datasets with the speaker's first language: ``dataset, speaker_id, l1, wer``."""
    from support.dataset import load_subset

    parts = []
    for dataset in cfg["datasets"]:
        path = run_dir("whisper_small", dataset, cfg) / "wer_per_speaker.csv"
        if not path.exists():
            continue
        table = pd.read_csv(path, dtype={"speaker_id": str})[["speaker_id", "wer"]]
        try:
            l1 = load_subset(dataset, cfg).drop_duplicates("speaker_id").set_index("speaker_id")["l1"].to_dict()
        except (FileNotFoundError, ValueError):
            l1 = {}
        table["l1"] = table["speaker_id"].map(l1).fillna("")
        parts.append(table.assign(dataset=dataset))
    columns = ["dataset", "speaker_id", "l1", "wer"]
    return pd.concat(parts, ignore_index=True)[columns] if parts else pd.DataFrame(columns=columns)


@_styled
def draw_whisper_wer(cfg: dict[str, Any], path: Path) -> Path | None:
    """One dot per speaker: Whisper's WER, grouped by dataset and (on TenVoices-L2) first language."""
    table = speaker_wer(cfg)
    if table.empty:
        return None
    groups: list[tuple[str, pd.Series, str]] = []
    fsc = table[table["dataset"] == "fsc"]
    if len(fsc):
        groups.append(("FSC (native)", fsc["wer"], GREEN))
    l2 = table[table["dataset"] == "l2arctic"]
    for l1 in l2.groupby("l1")["wer"].mean().sort_values().index:
        groups.append((str(l1) if l1 else "L2", l2[l2["l1"] == l1]["wer"], CLAY))
    fig = _figure(3.5, 2.2)
    ax = fig.subplots()
    for i, (_, values, colour) in enumerate(groups):
        offsets = np.linspace(-0.16, 0.16, len(values)) if len(values) > 1 else np.zeros(1)
        ax.plot(i + offsets, 100 * values.sort_values().to_numpy(), "o", color=colour, markersize=4.2, alpha=0.85)
        ax.plot([i - 0.28, i + 0.28], [100 * values.median()] * 2, color=INK, linewidth=1.1)
    if len(fsc) and len(l2):
        ax.axvline(0.5, color="#999", linewidth=0.7, linestyle=":")
    ax.set_xticks(range(len(groups)), labels=[g[0] for g in groups], fontsize=7.2)
    for label in ax.get_xticklabels()[1::2]:                 # every second label a line lower, so long names fit
        label.set_y(label.get_position()[1] - 0.075)
    ax.set_xlim(-0.6, len(groups) - 0.4)
    ax.set_ylim(bottom=0)
    ax.set_ylabel("word error rate per speaker (%)", fontsize=8.5)
    _style(ax)
    ax.grid(axis="x", visible=False)
    fig.tight_layout()
    return _save(fig, path)


def draw_all(cfg: dict[str, Any] | None = None, out: str | Path | None = None) -> list[Path]:
    """Draw every figure whose inputs exist; returns the files written."""
    cfg = cfg if cfg is not None else load_config()
    out = Path(out) if out is not None else resolve_path(cfg, "images") / "report"
    written = []
    results = resolve_path(cfg, "results") / "all_results.csv"
    if results.exists():
        table = pd.read_csv(results)
        table["model"] = table["run"].map(run_name)
        written.append(draw_overview(table, out / "overview.png"))
    written += [draw_learning_curves(cfg, out / "learning_curves.png"), draw_noise(cfg, out / "noise.png"),
                draw_whisper_wer(cfg, out / "whisper_wer.png")]
    return [path for path in written if path is not None]


def main() -> None:
    """Draw the report's figures from ``results/``."""
    parser = argparse.ArgumentParser(description="Draw the figures of the final report from results/.")
    parser.add_argument("--config", default=None, help="config file (default: configs/config.yaml)")
    args = parser.parse_args()
    for path in draw_all(load_config(args.config)):
        shown = path.relative_to(PROJECT_ROOT) if path.is_relative_to(PROJECT_ROOT) else path
        print(f"saved: {shown} ({path.stat().st_size / 1e3:.0f} kB)")


if __name__ == "__main__":
    main()
