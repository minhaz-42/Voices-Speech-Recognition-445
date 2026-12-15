"""Build the final report from ``results/`` (task T25): no number in it is typed by hand.

``docs/sources/report.template.html`` holds the text of the report with placeholders instead of
numbers and tables; this module fills them from the result files and renders the page to PDF:

- every placeholder of ``support/presentation.py`` (``{{fsc:svm:unseen:accuracy}}``,
  ``{{fsc:noise:w2v2_15ep_noise:5}}``, ``{{fsc:wer:whisper_small}}``, ``{{demo:whisper_small}}``);
- from ``results/all_results.csv``: ``{{fsc:svm:unseen:ci}}`` (95% bootstrap interval),
  ``{{fsc:svm:drop}}`` (points lost from seen to unseen speakers), ``{{fsc:svm:fold_mean}}``,
  ``{{fsc:svm:fold_std}}``, ``{{fsc:svm:unseen:weighted_f1}}``;
- from ``results/hypotheses.csv``: ``{{h1:fsc:verdict}}``, ``{{h1:fsc:p}}``, ``{{h1:fsc:effect}}``
  (points), ``{{h1:fsc:best}}`` (the best MFCC model), ``{{h5:verdict}}``, ``{{h5:p}}``;
- Whisper: ``{{l2arctic:wer_l1:hindi}}``, ``{{fsc:wer_median}}``; speed: ``{{fsc:ms:w2v2_15ep_noise:mps}}``,
  ``{{fsc:size_mb:w2v2_15ep_noise}}``; demo clips: ``{{voices:english:whisper_small}}``; errors: ``{{errors:fsc:knn:same_category}}``, ``{{errors:fsc:knn:n}}``;
- whole tables: ``{{table:results:fsc}}``, ``{{table:hypotheses}}``, ``{{table:noise:fsc}}``,
  ``{{table:wer_l1}}``, ``{{table:pairs:fsc:w2v2_15ep_noise}}``.

The first-page header (``{{course:code}}``, ``{{course:section}}``, ``{{course:group}}``,
``{{member:m1:id}}`` …) comes from the ``course`` and ``team`` sections of the config.

A number whose run does not exist yet becomes ``TBD``. ``docs/sources/report_numbers.md`` lists
every number used with the file it comes from. Output: ``others/final_report.pdf``.

Usage::

    python -m support.results_table && python -m support.hypotheses   # refresh the inputs first
    python -m support.report [--no-render]
    python -m support.report --readme     # rewrite the results block of README.md
    python -m support.report --update     # the two-page project update report -> others/update_report.pdf

The update report (``docs/sources/update_report.template.html``) describes the project on ``UPDATE_DATE``
and uses only the runs that were merged by then (``UPDATE_RUNS``); their result files have not changed since.
"""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
from typing import Any

import pandas as pd

from support.config import PROJECT_ROOT, load_config, resolve_path
from support.results_table import DATASET_NAMES, RUN_NAMES, run_name

TEMPLATE, FILLED, PDF, NUMBERS = "report.template.html", "report.html", "final_report.pdf", "report_numbers.md"
UPDATE = ("update_report.template.html", "update_report.html", "update_report.pdf", "update_report_numbers.md")
SOURCES, DELIVERABLES = "docs/sources", "others"   # templates and filled HTML · the files the course asks for
UPDATE_DATE = "26 October 2026"                    # the project update describes the repository on this day
UPDATE_RUNS = {                                    # the runs that were measured and merged by then
    "fsc": ["svm", "random_forest", "xgboost", "w2v2_untrained", "w2v2_probe", "w2v2_8ep_noise", "w2v2_15ep_noise",
            "w2v2_15ep", "wavlm_15ep_noise", "whisper_small"],
    "l2arctic": ["random_forest", "whisper_small"],
}
VERDICTS = {"pass": "holds", "fail": "does not hold", "not yet computable": "not yet computable"}
Values = dict[str, tuple[str, str]]


def _relative(path: Path) -> str:
    """``path`` relative to the project root, with forward slashes."""
    try:
        return Path(path).resolve().relative_to(PROJECT_ROOT).as_posix()
    except ValueError:
        return Path(path).as_posix()


def _pct(value: float, digits: int = 1) -> str:
    return f"{100 * float(value):.{digits}f}%"


def _points(value: float) -> str:
    """A difference of two accuracies in percentage points, with a real minus sign."""
    return f"{100 * float(value):+.1f}".replace("-", "−")


def _p_value(p: float) -> str:
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def _hypothesis_key(row: pd.Series) -> str:
    """``h1:fsc`` for H1–H4, ``h5`` for the one hypothesis that compares the datasets."""
    name = str(row["hypothesis"]).lower()
    return name if " vs " in str(row["dataset"]) else f"{name}:{row['dataset']}"


def course_values(cfg: dict[str, Any], source: str = "configs/config.yaml") -> Values:
    """The first-page header: course code, section, group number and every member's student ID.

    Keys ``course:code``, ``course:section``, ``course:group``, ``course:instructor`` and
    ``member:m1:id`` … from the ``course`` and ``team`` sections of the config; a value that
    is not filled in yet is left out, so the report shows ``TBD``.
    """
    values: Values = {}
    for key, value in (cfg.get("course") or {}).items():
        if value not in (None, ""):
            values[f"course:{key}"] = (str(value), source)
    for member in cfg.get("team") or []:
        if member.get("student_id") not in (None, ""):
            values[f"member:{str(member['slot']).lower()}:id"] = (str(member["student_id"]), source)
    return values


def voice_check_values(root: Path) -> Values:
    """The demo's clip checks (``results/demo_voices/*.csv``): correct / total per recogniser.

    ``real_voices.csv`` (recordings of real people, ``docs/sources/demo_video/get_real_voices.py``):
    ``real:command:whisper_small`` gives ``8/9`` for the English commands,
    ``real:translated:whisper_small`` ``0/2`` for the commands in other languages ("Any language"
    mode) and ``real:other:whisper_small`` ``3/3`` for the clips that are not commands (Whisper
    rejected them); ``real:command:n`` etc. are the numbers of clips, and ``real:language`` is in
    how many of all clips Whisper named the spoken language (``13/14``).

    Any other file (the text-to-speech voices): ``voices:english:whisper_small`` or
    ``voices:any:w2v2_15ep`` give ``6/8`` per mode; ``voices:english:n`` and ``voices:any:n``
    the number of clips of that mode.
    """
    values: Values = {}
    for path in sorted((Path(root) / "demo_voices").glob("*.csv")) if (Path(root) / "demo_voices").exists() else []:
        table = pd.read_csv(path)
        correct = table["correct"].astype(str).str.lower().eq("true")
        if path.stem == "real_voices":
            kinds = table["kind"].where(table["kind"].eq("command"), "other") if "kind" in table.columns else "command"
            if "mode" in table.columns:
                kinds = pd.Series(kinds, index=table.index).mask(table["mode"].eq("any") & table.get("kind", "command").eq("command"),
                                                                 "translated")
            if "language_right" in table.columns:
                heard = table[table["recognizer"].eq("whisper_small")]["language_right"].astype(str).str.lower()
                judged = heard[heard.isin(["true", "false"])]
                if len(judged):
                    values["real:language"] = (f"{int(judged.eq('true').sum())}/{len(judged)}", _relative(path))
            for (kind, recognizer), rows in table.assign(_ok=correct, _kind=kinds).groupby(["_kind", "recognizer"]):
                if kind != "other" or recognizer == "whisper_small":  # only Whisper can say "not a command"
                    values[f"real:{kind}:{recognizer}"] = (f"{int(rows['_ok'].sum())}/{len(rows)}", _relative(path))
            for kind, rows in table.assign(_kind=kinds).groupby("_kind"):
                values[f"real:{kind}:n"] = (str(rows["file"].nunique()), _relative(path))
            continue
        for (mode, recognizer), rows in table.assign(_ok=correct).groupby(["mode", "recognizer"]):
            values[f"voices:{mode}:{recognizer}"] = (f"{int(rows['_ok'].sum())}/{len(rows)}", _relative(path))
        for mode, rows in table.groupby("mode"):
            values[f"voices:{mode}:n"] = (str(rows["file"].nunique()), _relative(path))
    return values


def results_values(table: pd.DataFrame, source: str) -> Values:
    """Intervals, drops and fold spread of every run, from ``all_results.csv``."""
    values: Values = {}
    for _, r in table.iterrows():
        base = f"{r['dataset']}:{r['run']}"
        for part in ("random", "unseen"):
            if pd.notna(r[f"{part}_ci_low"]):
                values[f"{base}:{part}:ci"] = (f"{100 * r[f'{part}_ci_low']:.1f}–{_pct(r[f'{part}_ci_high'])}", source)
            if pd.notna(r[f"{part}_weighted_f1"]):
                values[f"{base}:{part}:weighted_f1"] = (f"{r[f'{part}_weighted_f1']:.3f}", source)
        if pd.notna(r["drop"]):
            values[f"{base}:drop"] = (_points(r["drop"]), source)
        if pd.notna(r["fold_mean_accuracy"]):
            values[f"{base}:fold_mean"] = (_pct(r["fold_mean_accuracy"]), source)
            values[f"{base}:fold_std"] = (f"{100 * r['fold_std_accuracy']:.1f}", source)
    return values


def hypothesis_values(table: pd.DataFrame, source: str) -> Values:
    """Verdict, p-value, effect and compared runs of every hypothesis, from ``hypotheses.csv``."""
    values: Values = {}
    for _, r in table.iterrows():
        key = _hypothesis_key(r)
        values[f"{key}:verdict"] = (VERDICTS.get(str(r["verdict"]), str(r["verdict"])), source)
        if pd.notna(r["p_value"]):
            values[f"{key}:p"] = (_p_value(float(r["p_value"])), source)
        if pd.notna(r["effect"]):
            values[f"{key}:effect"] = (_points(r["effect"]), source)
        runs = str(r["runs"]) if pd.notna(r["runs"]) else ""
        if " vs " in runs and str(r["hypothesis"]) in ("H1", "H2") and str(r["verdict"]) != "not yet computable":
            best = [name for name in runs.split(" vs ") if name != "w2v2_15ep_noise"][0]
            values[f"{key}:best"] = (run_name(best).replace("MFCC + ", ""), source)
            values[f"{key}:best_run"] = (best, source)
    return values


def collect_values(cfg: dict[str, Any] | None = None) -> Values:
    """Every number the report template can use: ``{key: (text, source file)}``."""
    from support.evaluate import list_runs
    from support.presentation import collect_values as presentation_values

    cfg = cfg if cfg is not None else load_config()
    root = resolve_path(cfg, "results")
    values = presentation_values(root)
    values.update(course_values(cfg))
    values.update(voice_check_values(root))

    if (root / "all_results.csv").exists():
        values.update(results_values(pd.read_csv(root / "all_results.csv"), _relative(root / "all_results.csv")))
    if (root / "hypotheses.csv").exists():
        values.update(hypothesis_values(pd.read_csv(root / "hypotheses.csv"), _relative(root / "hypotheses.csv")))

    for run in list_runs(None, cfg).itertuples():
        folder = Path(run.path)
        l1_file, speaker_file = folder / "wer_per_l1.csv", folder / "wer_per_speaker.csv"
        if speaker_file.exists():
            wer = pd.read_csv(speaker_file)["wer"].astype(float)
            values[f"{run.dataset}:wer_median"] = (_pct(wer.median()), _relative(speaker_file))
            values[f"{run.dataset}:wer_min"] = (_pct(wer.min()), _relative(speaker_file))
            values[f"{run.dataset}:wer_max"] = (_pct(wer.max()), _relative(speaker_file))
        if l1_file.exists():
            for r in pd.read_csv(l1_file).itertuples():
                key = str(r.l1).lower().split(" ")[0]
                values[f"{run.dataset}:wer_l1:{key}"] = (_pct(r.wer), _relative(l1_file))
        summary = json.loads((folder / "summary.json").read_text(encoding="utf-8"))
        values.update(training_values(run.run, run.dataset, summary, _relative(folder / "summary.json")))
        cer = (summary.get("error_rates_pooled_folds") or {}).get("cer")
        if cer is not None:
            values[f"{run.dataset}:cer:{run.run}"] = (_pct(cer), _relative(folder / "summary.json"))

    for path in sorted(root.rglob("benchmark_*.csv")):
        for r in pd.read_csv(path).itertuples():
            values[f"{r.dataset}:ms:{r.run}:{r.device}"] = (f"{r.mean_ms_per_clip:.1f}", _relative(path))
            values[f"{r.dataset}:size_mb:{r.run}"] = (f"{r.model_size_mb:.0f}", _relative(path))

    for path in sorted((root / "errors").glob("*.csv")) if (root / "errors").exists() else []:
        values.update(error_values(path, cfg))
    values.update(noise_cost_values(values))
    return values


def training_values(run: str, dataset: str, summary: dict[str, Any], source: str) -> Values:
    """How far a fine-tuned run got, from the learning curves of its folds in ``summary.json``.

    ``{{fsc:w2v2_15ep_noise:final_loss}}``: training loss of the last epoch, mean of the folds;
    ``{{fsc:w2v2_15ep_noise:late_folds}}``: in how many folds the kept epoch is in the last
    quarter of the run, as ``4 of 5``; ``{{fsc:w2v2_8ep_noise:stuck_folds}}``: in how many
    folds the kept model is the one of epoch 1 (it never improved on validation data).
    """
    folds = [(summary.get("splits") or {}).get(name) or {} for name in ("fold1", "fold2", "fold3", "fold4", "fold5")]
    folds = [f for f in folds if f.get("curve") and f["curve"][-1].get("train_loss") is not None]   # trained runs only
    if not folds:
        return {}
    base = f"{dataset}:{run}"
    epochs = max(len(f["curve"]) for f in folds)
    losses = [float(f["curve"][-1]["train_loss"]) for f in folds]
    late = sum(int(f.get("best_epoch", 0)) > 0.75 * epochs for f in folds)
    stuck = sum(int(f.get("best_epoch", 0)) == 1 for f in folds)
    return {f"{base}:final_loss": (f"{sum(losses) / len(losses):.2f}", source),
            f"{base}:late_folds": (f"{late} of {len(folds)}", source),
            f"{base}:stuck_folds": (f"{stuck} of {len(folds)}", source)}


def noise_cost_values(values: Values) -> Values:
    """``{{fsc:noise:clean_loss}}``: points lost on clean audio by training with noise (unseen speakers)."""
    out: Values = {}
    for dataset in ("fsc", "l2arctic"):
        with_noise = values.get(f"{dataset}:noise:w2v2_15ep_noise:clean")
        without = values.get(f"{dataset}:noise:w2v2_15ep:clean")
        if with_noise and without:
            loss = float(without[0].rstrip("%")) - float(with_noise[0].rstrip("%"))
            out[f"{dataset}:noise:clean_loss"] = (f"{loss:.1f}", with_noise[1])
    return out


def error_values(path: Path, cfg: dict[str, Any]) -> Values:
    """Error counts of one analysed run (``results/errors/<run>_<dataset>.csv``) for the text."""
    from support.dataset import load_labels
    from support.error_analysis import pooled_fold_predictions, same_category_share

    stem = path.stem
    dataset = next((d for d in cfg["datasets"] if stem.endswith(f"_{d}")), None)
    if dataset is None:
        return {}
    run, source = stem[: -len(dataset) - 1], _relative(path)
    values: Values = {}
    try:
        pred = pooled_fold_predictions(run, dataset, cfg)
    except FileNotFoundError:
        return values
    wrong = int((pred["label"] != pred["pred"]).sum())
    values[f"errors:{dataset}:{run}:n"] = (f"{wrong:,}", source)
    share = same_category_share(pred["label"], pred["pred"], load_labels(dataset, cfg))
    if share is not None:
        values[f"errors:{dataset}:{run}:same_category"] = (_pct(share), source)
    table = pd.read_csv(path)
    speakers = table[table["section"] == "speaker"]
    if len(speakers):
        values[f"errors:{dataset}:{run}:speaker_min"] = (_pct(speakers["accuracy"].min()), source)
        values[f"errors:{dataset}:{run}:speaker_max"] = (_pct(speakers["accuracy"].max()), source)
    for r in table[table["section"] == "l1"].itertuples():
        values[f"errors:{dataset}:{run}:l1:{str(r.group).lower()}"] = (_pct(r.accuracy), source)
    return values


# ---------------------------------------------------------------- tables

def _html_table(header: list[str], rows: list[list[str]], classes: str = "") -> str:
    """A small HTML table; cell texts are escaped, the first column is left-aligned by the CSS."""
    head = "".join(f"<th>{html.escape(h)}</th>" for h in header)
    body = "".join("<tr>" + "".join(f"<td>{html.escape(str(c))}</td>" for c in row) + "</tr>" for row in rows)
    return f'<table class="{classes}"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'


def _cell(value: Any, fmt=_pct) -> str:
    return "–" if pd.isna(value) else fmt(value)


def results_table_html(table: pd.DataFrame, dataset: str) -> str:
    """Every model on one dataset: seen and unseen speakers with intervals, F1, fold spread, drop."""
    rows = []
    for _, r in table[table["dataset"] == dataset].iterrows():
        ci = lambda part: ("–" if pd.isna(r[f"{part}_ci_low"])  # noqa: E731
                           else f"{100 * r[f'{part}_ci_low']:.1f}–{100 * r[f'{part}_ci_high']:.1f}")
        rows.append([r["model"], _cell(r["random_accuracy"], lambda v: f"{100 * v:.1f}"), ci("random"),
                     _cell(r["unseen_accuracy"], lambda v: f"{100 * v:.1f}"), ci("unseen"),
                     _cell(r["unseen_macro_f1"], lambda v: f"{v:.3f}"),
                     "–" if pd.isna(r["fold_mean_accuracy"]) else f"{100 * r['fold_mean_accuracy']:.1f} ± {100 * r['fold_std_accuracy']:.1f}",
                     _cell(r["drop"], _points)])
    return _html_table(["Model", "Seen %", "95% CI", "Unseen %", "95% CI", "Macro F1", "Folds: mean ± SD", "Drop"],
                       rows, "results")


def update_table_html(table: pd.DataFrame, dataset: str) -> str:
    """The models measured by the project update on one dataset: seen and unseen speakers, F1, drop."""
    rows = []
    for _, r in table[(table["dataset"] == dataset) & table["run"].isin(UPDATE_RUNS.get(dataset, []))].iterrows():
        rows.append([r["model"], _cell(r["random_accuracy"], lambda v: f"{100 * v:.1f}"),
                     _cell(r["unseen_accuracy"], lambda v: f"{100 * v:.1f}"),
                     _cell(r["unseen_macro_f1"], lambda v: f"{v:.3f}"), _cell(r["drop"], _points)])
    return _html_table(["Model", "Seen %", "Unseen %", "Macro F1", "Drop"], rows, "results")


MEASURES = {  # what the "effect" of each hypothesis is, in words
    "H1": "accuracy: fine-tuned − MFCC",
    "H2": "drop: MFCC − fine-tuned",
    "H3": "smaller gain at 10, 5 dB",
    "H4": "gain 3→8 − gain 8→15",
    "H5": "median WER: L2 − FSC",
}
HOLDS = {"pass": "yes", "fail": "no", "not yet computable": "pending"}


def hypotheses_table_html(table: pd.DataFrame) -> str:
    """One row per hypothesis and dataset: what is measured, its value, the p-value, whether it holds."""
    rows = []
    for _, r in table.iterrows():
        dataset = " vs ".join(DATASET_NAMES.get(d, d).replace("TenVoices-", "") for d in str(r["dataset"]).split(" vs "))
        rows.append([r["hypothesis"], dataset, MEASURES.get(str(r["hypothesis"]), ""), _cell(r["effect"], _points),
                     _cell(r["p_value"], lambda p: _p_value(float(p))), HOLDS.get(str(r["verdict"]), str(r["verdict"]))])
    return _html_table(["", "Data", "Measure (points)", "Value", "p", "Holds"], rows, "hypotheses")


def noise_table_html(root: Path, dataset: str) -> str:
    """Unseen-speaker accuracy of every noise-tested run, clean and at each SNR."""
    from support.visualization import noise_table

    table = noise_table(root, dataset)
    if table.empty:
        return "<p><em>No noise test on this dataset yet.</em></p>"
    levels = [l for l in ["clean", "20", "10", "5"] if l in set(table["snr_db"].astype(str))]
    rows = []
    for model in dict.fromkeys(table["model"]):
        by_level = table[table["model"] == model].assign(snr_db=lambda t: t["snr_db"].astype(str)).set_index("snr_db")
        rows.append([run_name(model)] + [f"{100 * float(by_level.loc[l, 'accuracy']):.1f}" if l in by_level.index else "–"
                                         for l in levels])
    order = list(RUN_NAMES.values())
    rows.sort(key=lambda row: order.index(row[0]) if row[0] in order else len(order))
    return _html_table(["Model"] + ["Clean" if l == "clean" else f"{l} dB" for l in levels], rows, "noise")


def wer_l1_table_html(path: Path) -> str:
    """Whisper on TenVoices-L2 per first language: WER, CER and phrase accuracy."""
    if not path.exists():
        return "<p><em>Not measured yet.</em></p>"
    table = pd.read_csv(path).sort_values("wer")
    rows = [[r.l1, r.n, f"{100 * r.wer:.1f}", f"{100 * r.cer:.1f}", f"{100 * r.accuracy:.1f}"] for r in table.itertuples()]
    return _html_table(["First language", "Clips", "WER %", "CER %", "Phrase accuracy %"], rows, "wer")


def pairs_table_html(path: Path, top: int = 5) -> str:
    """The most-confused phrase pairs of one run (``results/errors/<run>_<dataset>.csv``)."""
    if not path.exists():
        return "<p><em>Not analysed yet.</em></p>"
    table = pd.read_csv(path)
    pairs = table[table["section"] == "confused_pair"].head(top)
    if pairs.empty:
        return "<p><em>No errors.</em></p>"
    rows = [[r.true_text if isinstance(r.true_text, str) else r.true_id,
             r.pred_text if isinstance(r.pred_text, str) else r.pred_id, f"{int(r['count'])} of {int(r.true_n)}"]
            for _, r in pairs.iterrows()]
    return _html_table(["Said", "Recognised as", "Clips"], rows, "pairs")


def collect_tables(cfg: dict[str, Any] | None = None) -> Values:
    """Every ``{{table:…}}`` block: ``{key: (html, source file)}``."""
    from support.evaluate import run_dir

    cfg = cfg if cfg is not None else load_config()
    root = resolve_path(cfg, "results")
    tables: Values = {}
    if (root / "all_results.csv").exists():
        results = pd.read_csv(root / "all_results.csv")
        for dataset in dict.fromkeys(results["dataset"]):
            tables[f"table:results:{dataset}"] = (results_table_html(results, dataset), _relative(root / "all_results.csv"))
            tables[f"table:update:{dataset}"] = (update_table_html(results, dataset), _relative(root / "all_results.csv"))
    if (root / "hypotheses.csv").exists():
        tables["table:hypotheses"] = (hypotheses_table_html(pd.read_csv(root / "hypotheses.csv")),
                                      _relative(root / "hypotheses.csv"))
    for dataset in cfg["datasets"]:
        tables[f"table:noise:{dataset}"] = (noise_table_html(root, dataset), _relative(root) + "/*/noise/")
    l1 = run_dir("whisper_small", "l2arctic", cfg) / "wer_per_l1.csv"
    tables["table:wer_l1"] = (wer_l1_table_html(l1), _relative(l1))
    if (root / "errors").exists():
        for path in sorted((root / "errors").glob("*.csv")):
            dataset = next((d for d in cfg["datasets"] if path.stem.endswith(f"_{d}")), None)
            if dataset:
                run = path.stem[: -len(dataset) - 1]
                tables[f"table:pairs:{dataset}:{run}"] = (pairs_table_html(path), _relative(path))
    return tables


# ---------------------------------------------------------------- README

README_START = "<!-- results: written by python -m support.report --readme; do not edit by hand -->"
README_END = "<!-- end of results -->"


def _owners(cfg: dict[str, Any]) -> dict[str, str]:
    """Run name -> slot of the workstream the run belongs to (``team`` in the config), e.g. ``M3``."""
    return {run: str(member.get("slot", "")) for member in cfg.get("team") or [] for run in member.get("runs") or []}


def _md_table(header: list[str], rows: list[list[str]], align: str = "") -> str:
    marks = [":---"] + [":---:"] * (len(header) - 1) if not align else list(align)
    lines = ["| " + " | ".join(header) + " |", "| " + " | ".join(marks) + " |"]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(lines)


def readme_results_markdown(cfg: dict[str, Any] | None = None) -> str:
    """The results section of the README: every model on both datasets, the hypotheses and the noise tests.

    Built from ``results/all_results.csv``, ``results/hypotheses.csv`` and the noise tests, so
    the README shows exactly the numbers of the report.
    """
    from support.visualization import noise_table

    cfg = cfg if cfg is not None else load_config()
    root = resolve_path(cfg, "results")
    owners = _owners(cfg)
    parts = []
    if (root / "all_results.csv").exists():
        table = pd.read_csv(root / "all_results.csv")
        for dataset in dict.fromkeys(table["dataset"]):
            rows = []
            for _, r in table[table["dataset"] == dataset].iterrows():
                unseen = "–" if pd.isna(r["unseen_accuracy"]) else (
                    f"**{_pct(r['unseen_accuracy'])}** ({100 * r['unseen_ci_low']:.1f}–{100 * r['unseen_ci_high']:.1f})")
                spread = "–" if pd.isna(r["fold_mean_accuracy"]) else (
                    f"{100 * r['fold_mean_accuracy']:.1f} ± {100 * r['fold_std_accuracy']:.1f}")
                rows.append([r["model"], owners.get(r["run"], ""), unseen, _cell(r["unseen_macro_f1"], lambda v: f"{v:.3f}"),
                             spread, _cell(r["random_accuracy"], _pct), _cell(r["drop"], _points)])
            parts.append(f"**{DATASET_NAMES.get(dataset, dataset)}**: accuracy on unseen speakers (5 speaker-independent "
                         f"folds pooled, with the 95% bootstrap interval) and on seen speakers (random split); "
                         f"chance is 2%.\n\n"
                         + _md_table(["Model", "Slot", "Unseen speakers (95% CI)", "Macro F1, unseen", "Folds: mean ± SD",
                                      "Seen speakers", "Drop (points)"], rows))
    if (root / "hypotheses.csv").exists():
        rows = []
        for _, r in pd.read_csv(root / "hypotheses.csv").iterrows():
            dataset = " vs ".join(DATASET_NAMES.get(d, d) for d in str(r["dataset"]).split(" vs "))
            statement = r["statement"] if "statement" in r.index and pd.notna(r["statement"]) else ""
            rows.append([f"**{r['hypothesis']}** {statement}", dataset, MEASURES.get(str(r["hypothesis"]), ""),
                         _cell(r["effect"], _points), _cell(r["p_value"], lambda p: _p_value(float(p))),
                         f"**{VERDICTS.get(str(r['verdict']), str(r['verdict']))}**"])
        parts.append("**Hypotheses** (fixed before any model was trained; decided by `python -m support.hypotheses`):\n\n"
                     + _md_table(["Hypothesis", "Dataset", "Measure (points)", "Value", "p", "Verdict"], rows))
    for dataset in cfg["datasets"]:
        noise = noise_table(root, dataset)
        if noise.empty:
            continue
        levels = [l for l in ["clean", "20", "10", "5"] if l in set(noise["snr_db"].astype(str))]
        rows = []
        for model in sorted(dict.fromkeys(noise["model"]), key=lambda m: list(RUN_NAMES).index(m) if m in RUN_NAMES else 99):
            by = noise[noise["model"] == model].assign(snr_db=lambda t: t["snr_db"].astype(str)).set_index("snr_db")
            rows.append([run_name(model)] + [_pct(by.loc[l, "accuracy"]) if l in by.index else "–" for l in levels])
        parts.append(f"**Noise robustness, {DATASET_NAMES.get(dataset, dataset)}** (unseen speakers; white noise added to "
                     f"the test clips, identical for every model):\n\n"
                     + _md_table(["Model"] + ["Clean" if l == "clean" else f"{l} dB" for l in levels], rows))
    return "\n\n".join(parts)


def update_readme(path: str | Path, cfg: dict[str, Any] | None = None) -> bool:
    """Rewrite the block between the results markers of the README; returns whether the file changed.

    Raises:
        ValueError: If the README has no results markers.
    """
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    if README_START not in text or README_END not in text:
        raise ValueError(f"{path} has no results markers ({README_START} … {README_END})")
    start, end = text.index(README_START) + len(README_START), text.index(README_END)
    new = text[:start] + "\n\n" + readme_results_markdown(cfg) + "\n\n" + text[end:]
    if new != text:
        path.write_text(new, encoding="utf-8", newline="\n")
    return new != text


# ---------------------------------------------------------------- build

def numbers_markdown(used: list[dict[str, Any]], pdf: str = f"{DELIVERABLES}/{PDF}", command: str = "python -m support.report") -> str:
    """The numbers checklist of a report: every placeholder used, its value and its source file."""
    lines = ["# Numbers in the report", "",
             f"Written by `{command}`; do not edit by hand. Every number and table of "
             f"`{pdf}` with the file it comes from.", "",
             "| Placeholder | Value | Source |", "|---|---|---|"]
    for row in used:
        value = "(table)" if row["key"].startswith("table:") else row["value"]
        source = f"`{row['source']}`" if row["source"] else "not measured yet"
        lines.append(f"| `{row['key']}` | {value} | {source} |")
    return "\n".join(lines) + "\n"


def build(cfg: dict[str, Any] | None = None, sources: str | Path = SOURCES, do_render: bool = True,
          chrome: str | None = None, update: bool = False, out: str | Path = DELIVERABLES,
          ) -> tuple[list[Path], list[dict[str, Any]]]:
    """Fill a report template, write its numbers checklist and (optionally) render the PDF.

    Args:
        sources: Folder of the template; the filled HTML and the checklist are written next to it.
        update: Build the two-page project update report instead of the final report.
        out: Folder of the PDF.

    Returns:
        ``(files written, placeholders used)``; a placeholder without a value has the text ``TBD``.
    """
    from support.presentation import fill, render

    cfg = cfg if cfg is not None else load_config()
    sources = PROJECT_ROOT / sources if not Path(sources).is_absolute() else Path(sources)
    out = PROJECT_ROOT / out if not Path(out).is_absolute() else Path(out)
    template, filled, pdf, numbers = UPDATE if update else (TEMPLATE, FILLED, PDF, NUMBERS)
    values = collect_values(cfg) | collect_tables(cfg) | {"update:date": (UPDATE_DATE, "support/report.py")}
    text, used = fill((sources / template).read_text(encoding="utf-8"), values)
    (sources / filled).write_text(text, encoding="utf-8", newline="\n")
    command = "python -m support.report" + (" --update" if update else "")
    (sources / numbers).write_text(numbers_markdown(used, f"{DELIVERABLES}/{pdf}", command), encoding="utf-8", newline="\n")
    written = [sources / filled, sources / numbers]
    if do_render:
        out.mkdir(parents=True, exist_ok=True)
        render(sources / filled, out / pdf, 794, 1123, chrome)
        written.append(out / pdf)
    return written, used


def update_runs_used(text: str) -> set[tuple[str, str]]:
    """The ``(dataset, run)`` pairs a template's placeholders refer to (``{{fsc:svm:…}}``, ``{{fsc:noise:svm:5}}``)."""
    import re

    pairs = set()
    for key in re.findall(r"\{\{([a-z0-9_:.]+)\}\}", text):
        parts = key.split(":")
        if parts[0] in DATASET_NAMES and len(parts) >= 3 and parts[1] not in ("wer_l1", "wer_median"):
            pairs.add((parts[0], parts[2] if parts[1] in ("noise", "wer", "ms", "size_mb") else parts[1]))
    return pairs


def main() -> None:
    """Fill the report from ``results/`` and render it to PDF."""
    parser = argparse.ArgumentParser(description="Fill docs/sources/report.template.html from results/ and render the PDF.")
    parser.add_argument("--update", action="store_true",
                        help="build the two-page project update report (others/update_report.pdf) instead")
    parser.add_argument("--no-render", action="store_true", help="only write the filled HTML and the numbers checklist")
    parser.add_argument("--chrome", default=None, help="path of Chrome / Edge (default: found automatically)")
    parser.add_argument("--config", default=None, help="config file (default: configs/config.yaml)")
    parser.add_argument("--readme", action="store_true",
                        help="only rewrite the results block of README.md from results/")
    args = parser.parse_args()
    if args.readme:
        changed = update_readme(PROJECT_ROOT / "README.md", load_config(args.config))
        print("README.md: results block " + ("updated" if changed else "already up to date"))
        return
    written, used = build(load_config(args.config), do_render=not args.no_render, chrome=args.chrome, update=args.update)
    for path in written:
        print(f"saved: {_relative(path)}")
    missing = [row["key"] for row in used if row["value"] == "TBD"]
    if missing:
        print(f"{len(missing)} placeholder(s) without a value yet: {', '.join(missing)}")


if __name__ == "__main__":
    main()
