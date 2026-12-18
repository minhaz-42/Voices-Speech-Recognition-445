"""The figures of the final report (task T25), drawn from the result files in one consistent style.

Every figure reads only files under ``results/`` (the diagram of Fig. 1 also the fold files in
``data/splits/``) and is written to ``images/report/``. The style follows the figures of the papers
the report cites: serif text at the size of the captions, one colour per kind of model in every
figure, markers and dashes that still separate the lines in grey print, and 300 dpi:

| File | Shows | From |
|---|---|---|
| ``pipeline.png`` | Fig. 1: (a) the four kinds of model from clip to phrase, (b) the speaker-independent folds | ``data/splits/<dataset>/folds.csv``, the subset lists |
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
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

from support.config import PROJECT_ROOT, load_config, resolve_path
from support.evaluate import FOLD_NAMES, list_runs, run_dir
from support.results_table import DATASET_NAMES, run_name

# One colour per kind of model, the same in every figure (checked for colour-blind separation):
# grey MFCC models, light green frozen wav2vec 2.0, dark green fine-tuned wav2vec 2.0, blue the other
# self-supervised models, orange Whisper. Lines also differ in marker and dash, so print in grey works.
GREY, LEAF, GREEN, MID, BLUE, CLAY = "#80868b", "#76a33a", "#0b7a46", "#3f9a4a", "#3a5fb8", "#c75f12"
INK, RULE = "#1b1f23", "#cfd4d8"
FAMILY = {  # colour of a run by the kind of model
    "knn": GREY, "svm": GREY, "random_forest": GREY, "xgboost": GREY,
    "w2v2_untrained": LEAF, "w2v2_probe": LEAF,
    "w2v2_3ep": GREEN, "w2v2_8ep_noise": GREEN, "w2v2_15ep_noise": GREEN, "w2v2_15ep": GREEN,
    "wavlm_15ep_noise": BLUE, "hubert_15ep_noise": BLUE, "whisper_small": CLAY,
}
CURVES = {  # run -> (colour, line style, marker, label); wav2vec 2.0 darker the longer it is trained
    "w2v2_3ep": (LEAF, ":", "^", "wav2vec 2.0, 3 epochs"),
    "w2v2_8ep_noise": (MID, "-.", "s", "wav2vec 2.0, 8 epochs + noise"),
    "w2v2_15ep_noise": (GREEN, "-", "o", "wav2vec 2.0, 15 epochs + noise"),
    "w2v2_15ep": (GREEN, "--", "o", "wav2vec 2.0, 15 epochs"),
    "wavlm_15ep_noise": (BLUE, "-", "D", "WavLM Base+, 15 epochs + noise"),
    "hubert_15ep_noise": (BLUE, "--", "D", "HuBERT Base, 15 epochs + noise"),
}
HOLLOW = {"w2v2_15ep", "hubert_15ep_noise"}     # runs drawn with hollow markers (the dashed partner of a solid line)
NOISE_RUNS = {"w2v2_15ep_noise": (GREEN, "-", "o"), "w2v2_15ep": (GREEN, "--", "s"), "random_forest": (GREY, ":", "^")}
FONT = {"family": "serif", "serif": ["Times New Roman", "Times", "DejaVu Serif"], "size": 8.5}
DPI = 300


def _style(ax) -> None:
    """The shared look: dotted grid, no top or right frame, small serif text."""
    ax.grid(True, color=RULE, linewidth=0.5, linestyle=(0, (1, 2)))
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
    fig.savefig(path, dpi=DPI, bbox_inches="tight", pad_inches=0.03)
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
    for panel, (ax, dataset) in enumerate(zip(axes, datasets)):
        block = table[table["dataset"] == dataset].reset_index(drop=True)
        y = np.arange(len(block))[::-1]
        ax.axvline(2, color="#999", linewidth=0.7, linestyle=":")
        colours = [FAMILY.get(run, INK) for run in block["run"]]
        for i in range(1, len(block)):                   # a thin rule between kinds of model
            if colours[i] != colours[i - 1]:
                ax.axhline(y[i] + 0.5, color=RULE, linewidth=0.6)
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
        ax.set_title(f"({'ab'[panel]}) {DATASET_NAMES[dataset]}", fontsize=9, loc="left")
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

    def line(ax, run, x, y):
        colour, style, marker, label = CURVES[run]
        return ax.plot(x, y, style, color=colour, linewidth=1.2, marker=marker, markersize=3.4, label=label,
                       markerfacecolor="white" if run in HOLLOW else colour, markeredgewidth=0.9)[0]

    for panel, (ax, dataset) in enumerate(zip(axes, datasets)):
        for run in CURVES:
            if run in curves[dataset]:
                c = curves[dataset][run]
                line(ax, run, c["epoch"], 100 * c["mean"])
        ax.set_xlim(0.6, 15.4)
        ax.set_ylim(-2, 102)
        ax.set_xticks([1, 3, 5, 8, 10, 12, 15])
        ax.set_xlabel("epoch", fontsize=8.5)
        ax.set_title(f"({'ab'[panel]}) {DATASET_NAMES[dataset]}", fontsize=9, loc="left")
        _style(ax)
    axes[0].set_ylabel("validation accuracy (%)", fontsize=8.5)
    shown = [run for run in CURVES if any(run in curves[d] for d in datasets)]
    handles = [line(axes[0], run, [], []) for run in shown]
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
    labels = {"w2v2_15ep_noise": "wav2vec 2.0, 15 epochs, trained with noise",
              "w2v2_15ep": "wav2vec 2.0, 15 epochs, trained without", "random_forest": "MFCC + Random Forest"}

    def line(ax, run, x, y):
        colour, style, marker = NOISE_RUNS[run]
        return ax.plot(x, y, style, color=colour, marker=marker, markersize=4, linewidth=1.2, label=labels[run],
                       markerfacecolor="white" if run == "w2v2_15ep" else colour, markeredgewidth=0.9)[0]

    for panel, (ax, dataset) in enumerate(zip(axes, datasets)):
        ax.axhline(2, color="#999", linewidth=0.7, linestyle=":")
        for run in NOISE_RUNS:
            rows = tables[dataset][tables[dataset]["run"] == run].set_index("snr_db")
            present = [l for l in levels if l in rows.index]
            if present:
                line(ax, run, [levels.index(l) for l in present], [100 * float(rows.loc[l, "accuracy"]) for l in present])
        ax.set_xticks(range(len(levels)), labels=["clean", "20 dB", "10 dB", "5 dB"])
        ax.set_xlim(-0.3, len(levels) - 0.7)
        ax.set_ylim(-3, 103)
        ax.set_xlabel("white noise added to the test clips (SNR)", fontsize=8.5)
        ax.set_title(f"({'ab'[panel]}) {DATASET_NAMES[dataset]}", fontsize=9, loc="left")
        _style(ax)
    axes[0].set_ylabel("accuracy on unseen speakers (%)", fontsize=8.5)
    handles = [line(axes[0], run, [], []) for run in NOISE_RUNS]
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
    groups: list[tuple[str, pd.Series, bool]] = []          # (label, WER per speaker, native speakers)
    fsc = table[table["dataset"] == "fsc"]
    if len(fsc):
        groups.append(("US English", fsc["wer"], True))
    l2 = table[table["dataset"] == "l2arctic"]
    for l1 in l2.groupby("l1")["wer"].mean().sort_values().index:
        groups.append((str(l1) if l1 else "L2", l2[l2["l1"] == l1]["wer"], False))
    fig = _figure(3.5, 2.3)
    ax = fig.subplots()
    for i, (_, values, native) in enumerate(groups):   # orange is Whisper; hollow dots: the non-native speakers
        spread = 0.3 if len(values) > 3 else 0.16
        offsets = np.linspace(-spread, spread, len(values)) if len(values) > 1 else np.zeros(1)
        ax.plot(i + offsets, 100 * values.sort_values().to_numpy(), "o", color=CLAY, markersize=4,
                markerfacecolor=CLAY if native else "white", markeredgewidth=0.9)
        ax.plot([i - spread - 0.1, i + spread + 0.1], [100 * values.median()] * 2, color=INK, linewidth=1.1)
    top = 1.18 * 100 * table["wer"].max()
    if len(fsc) and len(l2):
        ax.axvline(0.5, color="#999", linewidth=0.7, linestyle=":")
    header = {"fontsize": 7.5, "va": "top", "ha": "center", "style": "italic"}
    if len(fsc):
        ax.text(0, top * 0.985, "FSC", **header)
    if len(l2):
        ax.text((len(groups) + (1 if len(fsc) else 0) - 1) / 2, top * 0.985, "TenVoices-L2, by first language", **header)
    ax.set_xticks(range(len(groups)), labels=[g[0] for g in groups], fontsize=7.2, rotation=30, ha="right",
                  rotation_mode="anchor")
    ax.set_xlim(-0.6, len(groups) - 0.4)
    ax.set_ylim(0, top)
    ax.set_ylabel("word error rate per speaker (%)", fontsize=8.5)
    _style(ax)
    ax.grid(axis="x", visible=False)
    fig.tight_layout()
    return _save(fig, path)


L1_CODES = {"Hindi": "HI", "Mandarin": "ZH", "Spanish": "ES", "Korean": "KO", "Vietnamese": "VI"}


def fold_grid(cfg: dict[str, Any], dataset: str) -> tuple[list[dict[str, str]], list[list[str]]] | None:
    """The speaker-independent folds of a dataset as a grid, read from ``<splits>/<dataset>/folds.csv``.

    Returns ``(speakers, rows)``: the speakers ordered by the fold that tests them (each with
    ``speaker_id``, ``gender`` ``F``/``M`` or empty, and ``l1``), and per fold the part of every
    speaker, ``"test"``, ``"val"`` or ``"train"``. ``None`` when the folds file does not exist.
    """
    path = resolve_path(cfg, "splits") / dataset / "folds.csv"
    if not path.exists():
        return None
    folds = pd.read_csv(path, dtype=str).fillna("")
    try:
        from support.dataset import load_subset

        info = load_subset(dataset, cfg).drop_duplicates("speaker_id").set_index("speaker_id")
        gender = {s: str(g)[:1].upper() for s, g in info["gender"].items()}
        l1 = info["l1"].astype(str).to_dict()
    except (FileNotFoundError, ValueError, KeyError):
        gender, l1 = {}, {}
    order: list[str] = []
    for test in folds["test"]:
        order += sorted((s for s in test.split(";") if s and s not in order), key=lambda s: (gender.get(s, ""), s))
    for column in ("val", "train"):                       # speakers never tested (should not happen) go last
        for cell in folds[column]:
            order += [s for s in cell.split(";") if s and s not in order]
    rows = []
    for _, fold in folds.iterrows():
        part = {s: name for name in ("train", "val", "test") for s in fold[name].split(";") if s}
        rows.append([part.get(s, "") for s in order])
    speakers = [{"speaker_id": s, "gender": gender.get(s, ""), "l1": l1.get(s, "")} for s in order]
    return speakers, rows


def _box(ax, x: float, y: float, w: float, h: float, face: str, edge: str, hatch: str | None = None,
         radius: float = 0.035, lw: float = 0.7) -> None:
    """A rounded box with its lower-left corner at (x, y), in inches."""
    ax.add_patch(FancyBboxPatch((x + radius, y + radius), w - 2 * radius, h - 2 * radius,
                                boxstyle=f"round,pad={radius}", facecolor=face, edgecolor=edge, linewidth=lw,
                                hatch=hatch))


def _arrow(ax, start: tuple[float, float], end: tuple[float, float], colour: str = INK) -> None:
    ax.annotate("", xy=end, xytext=start,
                arrowprops={"arrowstyle": "-|>,head_length=0.32,head_width=0.16", "color": colour, "lw": 0.7,
                            "shrinkA": 0, "shrinkB": 0})


def _tint(colour: str, amount: float) -> str:
    """``colour`` mixed with white; ``amount`` 0 gives white, 1 the colour itself."""
    from matplotlib.colors import to_hex, to_rgb

    return to_hex([1 - amount * (1 - c) for c in to_rgb(colour)])


def _chain(ax, x: float, y: float, w: float, blocks: list[tuple[str, bool]], colour: str) -> None:
    """A row of small blocks joined by arrows, e.g. CNN -> Transformer; ``True`` marks trained weights.

    Frozen or fixed blocks are hatched, trained ones filled, as in the architecture figures of
    the self-supervised speech papers.
    """
    import matplotlib
    from matplotlib.backends.backend_agg import FigureCanvasAgg

    gap, h, pad = 0.09, 0.15, 0.09
    fig = ax.figure
    renderer = (fig.canvas if isinstance(fig.canvas, FigureCanvasAgg) else FigureCanvasAgg(fig)).get_renderer()
    size = 6.2
    while True:                                   # the largest font (down to 5 pt) at which every label fits
        texts = [ax.text(0, 0, name, fontsize=size) for name, _ in blocks]
        widths = [t.get_window_extent(renderer).width / fig.dpi + pad for t in texts]
        for t in texts:
            t.remove()
        if sum(widths) + gap * (len(blocks) - 1) <= w or size <= 5:
            break
        size -= 0.2
    spare = max(0.0, w - sum(widths) - gap * (len(blocks) - 1))
    widths = [width + spare * width / sum(widths) for width in widths]     # fill the row
    left = x
    with matplotlib.rc_context({"hatch.color": _tint(colour, 0.55), "hatch.linewidth": 0.45}):
        for i, ((name, trained), width) in enumerate(zip(blocks, widths)):
            _box(ax, left, y, width, h, _tint(colour, 0.38) if trained else "white", colour,
                 hatch=None if trained else "////", radius=0.02, lw=0.6)
            ax.text(left + width / 2, y + h / 2, name, ha="center", va="center", fontsize=size, color=INK,
                    bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.3} if not trained else None)
            if i < len(blocks) - 1:
                _arrow(ax, (left + width, y + h / 2), (left + width + gap, y + h / 2))
            left += width + gap


def _waveform(ax, x: float, y: float, w: float, h: float) -> None:
    """A drawn (not recorded) waveform icon: a few syllable-like bursts."""
    t = np.linspace(0, 1, 900)
    envelope = sum(a * np.exp(-((t - c) / s) ** 2) for a, c, s in ((0.8, 0.2, 0.07), (1.0, 0.45, 0.09),
                                                                   (0.65, 0.68, 0.06), (0.5, 0.86, 0.05)))
    wiggle = np.sin(2 * np.pi * 95 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t + 1.3))
    ax.plot(x + w * t, y + h / 2 * envelope * wiggle, color=INK, linewidth=0.35)


@_styled
def draw_pipeline(cfg: dict[str, Any], path: Path, dataset: str = "fsc", second: str = "l2arctic") -> Path | None:
    """Fig. 1: (a) the four kinds of model from clip to phrase, (b) the speaker-independent folds.

    Panel (a) is a system diagram: the shared pre-processing, then per kind of model its
    representation (hatched = frozen weights, filled = trained) and its classifier, and the
    shared output. Panel (b) is drawn from the fold files in ``data/splits/``: one row per fold,
    one column per speaker. Needs the folds of ``dataset``; without them nothing is drawn.
    """
    grid = fold_grid(cfg, dataset)
    if grid is None:
        return None
    width, height, split = 7.16, 2.45, 0.735
    fig = _figure(width, height)
    ax = fig.add_axes([0, 0, split, 1])
    ax.set_xlim(0, width * split)
    ax.set_ylim(0, height)
    ax.axis("off")

    rows_y, box_h = [2.06, 1.53, 1.00, 0.47], 0.44
    middle = (rows_y[0] + rows_y[-1]) / 2
    title = {"fontsize": 7, "fontweight": "bold", "ha": "left", "va": "top", "color": INK}
    small = {"fontsize": 6.0, "ha": "left", "va": "top", "color": "#33383d", "linespacing": 1.15}

    _waveform(ax, 0.03, middle + 0.02, 0.5, 0.36)
    ax.text(0.28, middle - 0.2, "audio clip\n(one phrase)", fontsize=6.3, ha="center", va="top", color="#33383d")
    _arrow(ax, (0.54, middle), (0.62, middle))
    _box(ax, 0.62, middle - 0.36, 0.76, 0.72, "#f3f4f5", "#6b7177")
    ax.text(0.67, middle + 0.3, "Pre-processing", **title)
    ax.text(0.67, middle + 0.16, "mono, 16 kHz\ntrim silence\npeak-normalise\n(same for all)", **small)

    bus_in, enc_x, enc_w, head_x, head_w, bus_out, out_x = 1.47, 1.58, 1.3, 3.0, 1.13, 4.23, 4.33
    rows = [
        (GREY, "Hand-crafted features", [("MFCC + Δ + ΔΔ", False), ("μ, σ: 78", False)],
         "Classical classifier", "k-NN · SVM ·\nRandom Forest · XGBoost"),
        (LEAF, "wav2vec 2.0 Base, frozen", [("CNN", False), ("Transformer ×12", False)],
         "Linear head", "untrained (baseline) or\nlogistic regression (probe)"),
        (GREEN, "wav2vec 2.0 Base, fine-tuned", [("CNN", False), ("Transformer ×12", True)],
         "50-class head", "3 / 8 / 15 epochs; white\nnoise at 5–30 dB SNR"),
        (CLAY, "Whisper small, zero-shot", [("log-mel", False), ("encoder", False), ("decoder", False)],
         "Phrase matching", "transcript → the nearest\nof the 50 phrases by WER"),
    ]
    ax.plot([1.38, bus_in], [middle, middle], color=INK, linewidth=0.7)
    ax.plot([bus_in, bus_in], [rows_y[-1], rows_y[0]], color=INK, linewidth=0.7)
    ax.plot([bus_out, bus_out], [rows_y[-1], rows_y[0]], color=INK, linewidth=0.7)
    for number, (y, (colour, name, blocks, head, detail)) in enumerate(zip(rows_y, rows), start=1):
        bottom = y - box_h / 2
        _arrow(ax, (bus_in, y), (enc_x, y))
        ax.add_patch(Circle(
            (bus_in, y), 0.055, facecolor=colour, edgecolor="white", linewidth=0.6, zorder=3))
        ax.text(bus_in, y - 0.004, str(number), fontsize=5.6, color="white", ha="center", va="center",
                fontweight="bold", zorder=4)
        _box(ax, enc_x, bottom, enc_w, box_h, _tint(colour, 0.12), colour)
        ax.text(enc_x + 0.06, y + box_h / 2 - 0.05, name, **title)
        _chain(ax, enc_x + 0.07, bottom + 0.06, enc_w - 0.14, blocks, colour)
        _arrow(ax, (enc_x + enc_w, y), (head_x, y))
        _box(ax, head_x, bottom, head_w, box_h, _tint(colour, 0.12), colour)
        ax.text(head_x + 0.06, y + box_h / 2 - 0.05, head, **title)
        ax.text(head_x + 0.06, y + box_h / 2 - 0.17, detail, **small)
        ax.plot([head_x + head_w, bus_out], [y, y], color=INK, linewidth=0.7)
    _arrow(ax, (bus_out, middle), (out_x, middle))
    _box(ax, out_x, middle - 0.36, width * split - out_x - 0.03, 0.72, "#f3f4f5", "#6b7177")
    ax.text(out_x + 0.06, middle + 0.3, "Predicted phrase", **title)
    ax.text(out_x + 0.06, middle + 0.16, "one of the 50\nphrases, with a score;\nsame evaluation code\nand splits for all",
            **small)
    ax.text(0.03, 0.1, "(a) From clip to phrase: hatched blocks are frozen or fixed, filled blocks are trained.",
            fontsize=7.6, ha="left", va="bottom", color=INK)

    bx = fig.add_axes([split, 0, 1 - split, 1])
    panel_w = width * (1 - split)
    bx.set_xlim(0, panel_w)
    bx.set_ylim(0, height)
    bx.axis("off")
    shade = {"test": INK, "val": "#9aa1a8", "train": "#e3e6e9", "": "white"}
    cell, row_h, x0 = 0.128, 0.1, 0.4

    def draw_grid(top: float, speakers: list[dict[str, str]], rows: list[list[str]], name: str, labels: str) -> float:
        bx.text(0.02, top + 0.15, name, fontsize=7, fontweight="bold", ha="left", va="bottom", color=INK)
        for r, parts in enumerate(rows):
            y = top - (r + 1) * row_h
            bx.text(x0 - 0.05, y + row_h / 2, str(r + 1), fontsize=6, ha="right", va="center", color="#33383d")
            for c, part in enumerate(parts):
                bx.add_patch(Rectangle(
                    (x0 + c * cell, y), cell, row_h, facecolor=shade[part], edgecolor="white", linewidth=0.8))
        bx.text(0.17, top - len(rows) * row_h / 2, "fold", fontsize=6, rotation=90, ha="center", va="center",
                color="#33383d")
        if labels == "gender":
            for c, s in enumerate(speakers):
                bx.text(x0 + (c + 0.5) * cell, top + 0.02, s["gender"], fontsize=5.6, ha="center", va="bottom",
                        color="#33383d")
        else:                                              # the first language under each pair of speakers
            for c in range(0, len(speakers) - 1, 2):
                code = L1_CODES.get(speakers[c]["l1"], speakers[c]["l1"][:2].upper())
                if speakers[c]["l1"] == speakers[c + 1]["l1"]:
                    bx.text(x0 + (c + 1) * cell, top + 0.02, code, fontsize=5.6, ha="center", va="bottom",
                            color="#33383d")
        return top - len(rows) * row_h

    bottom = draw_grid(2.14, *grid, DATASET_NAMES.get(dataset, dataset), "gender")
    other = fold_grid(cfg, second) if second else None
    if other is not None:
        bottom = draw_grid(bottom - 0.33, *other, DATASET_NAMES.get(second, second), "l1")
    legend_y = bottom - 0.2
    for i, (part, label) in enumerate((("test", "test (2)"), ("val", "validation (1)"), ("train", "training (7)"))):
        lx = 0.04 + [0.0, 0.45, 1.07][i]
        bx.add_patch(Rectangle(
            (lx, legend_y), 0.085, 0.07, facecolor=shade[part], edgecolor="#9aa1a8", linewidth=0.4))
        bx.text(lx + 0.11, legend_y + 0.035, label, fontsize=6, ha="left", va="center", color="#33383d")
    bx.text(0.02, 0.1, "(b) Speaker-independent folds.", fontsize=7.6, ha="left", va="bottom", color=INK)
    return _save(fig, path)


def draw_all(cfg: dict[str, Any] | None = None, out: str | Path | None = None) -> list[Path]:
    """Draw every figure whose inputs exist; returns the files written."""
    cfg = cfg if cfg is not None else load_config()
    out = Path(out) if out is not None else resolve_path(cfg, "images") / "report"
    written = [draw_pipeline(cfg, out / "pipeline.png")]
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
