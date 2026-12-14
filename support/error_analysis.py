"""Error analysis (task T34): *what* a model gets wrong on unseen speakers.

For one run and dataset, from the pooled test predictions of the speaker-independent folds
(every clip once):

- the most-confused phrase pairs (true phrase → predicted phrase) with their texts, counts,
  whether both phrases are in the same category and how many words their texts differ by;
- accuracy per phrase category (for TenVoices-FSC the kind of request: activate, increase …);
- accuracy per speaker and, where the speakers have different first languages, per first language.

Output (small, committed), in ``results/errors/``:

- ``<run>_<dataset>.csv``: one table with a ``section`` column
  (``confused_pair``, ``category``, ``speaker``, ``l1``);
- ``<run>_<dataset>.md``: the same as a short page for people.

Usage::

    python -m support.error_analysis --run knn --dataset fsc
    python -m support.error_analysis --run knn w2v2_3ep --dataset fsc
    python -m support.error_analysis --all                  # every run and dataset in results/
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any, Sequence

import pandas as pd

from support.config import load_config, resolve_path
from support.evaluate import FOLD_NAMES, list_runs, load_run_predictions
from support.metrics import accuracy_by_group, compute_metrics

COLUMNS = ["section", "rank", "true_id", "true_text", "pred_id", "pred_text", "count", "true_n", "share_of_true",
           "reverse_count", "same_category", "words_apart", "group", "n", "correct", "accuracy"]
PAIR_COLUMNS = ["rank", "true_id", "true_text", "pred_id", "pred_text", "count", "true_n", "share_of_true",
                "reverse_count", "same_category", "words_apart"]


def words_apart(text_a: str, text_b: str) -> int:
    """How many word edits (substitute, insert, delete) turn one phrase text into the other."""
    from support.whisper_asr import edit_distance

    return edit_distance(str(text_a).lower().split(), str(text_b).lower().split())


def pooled_fold_predictions(run: str, dataset: str, cfg: dict[str, Any] | None = None) -> pd.DataFrame:
    """The test predictions of all folds of a run in one table (every clip once).

    Raises:
        FileNotFoundError: If the run has no fold predictions.
    """
    preds = load_run_predictions(run, dataset, cfg)
    folds = [preds[name] for name in FOLD_NAMES if name in preds]
    if not folds:
        raise FileNotFoundError(f"run {run!r} has no fold predictions on {dataset!r}")
    return pd.concat(folds, ignore_index=True)


def confused_pairs(y_true: Sequence[str], y_pred: Sequence[str], phrases: pd.DataFrame | None = None,
                   top: int = 10) -> pd.DataFrame:
    """The most frequent errors as (true phrase → predicted phrase) pairs.

    Args:
        y_true: True phrase IDs.
        y_pred: Predicted phrase IDs.
        phrases: ``phrase_id, text[, category]`` (``support.dataset.load_labels``), for the texts.
        top: Number of pairs kept. Ties are ordered by the phrase IDs.

    Returns:
        ``rank, true_id, true_text, pred_id, pred_text, count, true_n, share_of_true,
        reverse_count, same_category, words_apart``: ``count`` clips of ``true_id`` were
        recognised as ``pred_id``, out of ``true_n`` clips of that phrase; ``reverse_count``
        is the number of errors in the opposite direction.
    """
    frame = pd.DataFrame({"true_id": [str(v) for v in y_true], "pred_id": [str(v) for v in y_pred]})
    if frame.empty:
        raise ValueError("inputs are empty")
    totals = frame["true_id"].value_counts()
    errors = frame[frame["true_id"] != frame["pred_id"]]
    counts = errors.groupby(["true_id", "pred_id"]).size().rename("count").reset_index()
    counts = counts.sort_values(["count", "true_id", "pred_id"], ascending=[False, True, True]).head(top)
    lookup = {(t, p): c for t, p, c in errors.groupby(["true_id", "pred_id"]).size().reset_index().itertuples(index=False)}
    info = phrases.set_index("phrase_id") if phrases is not None else pd.DataFrame()
    texts = info["text"].to_dict() if "text" in info else {}
    categories = info["category"].to_dict() if "category" in info else {}
    rows = []
    for rank, r in enumerate(counts.itertuples(index=False), start=1):
        both = r.true_id in texts and r.pred_id in texts
        rows.append({
            "rank": rank, "true_id": r.true_id, "true_text": texts.get(r.true_id, ""),
            "pred_id": r.pred_id, "pred_text": texts.get(r.pred_id, ""), "count": int(r.count),
            "true_n": int(totals[r.true_id]), "share_of_true": r.count / totals[r.true_id],
            "reverse_count": int(lookup.get((r.pred_id, r.true_id), 0)),
            "same_category": (categories[r.true_id] == categories[r.pred_id]
                              if r.true_id in categories and r.pred_id in categories else None),
            "words_apart": words_apart(texts[r.true_id], texts[r.pred_id]) if both else None,
        })
    return pd.DataFrame(rows, columns=PAIR_COLUMNS)


def same_category_share(y_true: Sequence[str], y_pred: Sequence[str], phrases: pd.DataFrame) -> float | None:
    """Share of the errors whose predicted phrase is in the same category as the true phrase.

    ``None`` when there are no errors or the phrase list has fewer than two categories.
    """
    if "category" not in phrases.columns or phrases["category"].nunique() < 2:
        return None
    category = phrases.set_index("phrase_id")["category"].to_dict()
    pairs = [(category.get(str(t)), category.get(str(p))) for t, p in zip(y_true, y_pred) if str(t) != str(p)]
    pairs = [(a, b) for a, b in pairs if a is not None and b is not None]
    return sum(a == b for a, b in pairs) / len(pairs) if pairs else None


def analyse(pred: pd.DataFrame, phrases: pd.DataFrame, speakers: pd.DataFrame | None = None,
            top: int = 10) -> dict[str, Any]:
    """Every table of the error analysis for one set of predictions.

    Args:
        pred: ``utt_id, speaker_id, label, pred`` (the pooled folds).
        phrases: ``phrase_id, text[, category]``.
        speakers: ``speaker_id, gender, l1`` (optional), for the per-speaker table and the
            accuracy per first language.

    Returns:
        ``{"metrics", "n_errors", "pairs", "categories", "speakers", "l1", "same_category_share"}``;
        ``l1`` is ``None`` unless the speakers have at least two first languages.
    """
    y, p = pred["label"].astype(str).tolist(), pred["pred"].astype(str).tolist()
    category = phrases.set_index("phrase_id")["category"].to_dict() if "category" in phrases.columns else {}
    by_category = accuracy_by_group(y, p, [category.get(v, "") for v in y], name="group")
    by_speaker = accuracy_by_group(y, p, pred["speaker_id"].astype(str).tolist(), name="speaker_id")
    by_l1 = None
    if speakers is not None and len(speakers):
        info = speakers.drop_duplicates("speaker_id").set_index("speaker_id")
        by_speaker["gender"] = by_speaker["speaker_id"].map(info["gender"].to_dict())
        by_speaker["l1"] = by_speaker["speaker_id"].map(info["l1"].to_dict())
        l1 = pred["speaker_id"].astype(str).map(info["l1"].to_dict())
        if l1.notna().all() and l1.nunique() > 1:
            by_l1 = accuracy_by_group(y, p, l1.tolist(), name="group")
    return {"metrics": compute_metrics(y, p), "n_errors": int(sum(a != b for a, b in zip(y, p))),
            "pairs": confused_pairs(y, p, phrases, top), "categories": by_category, "speakers": by_speaker,
            "l1": by_l1, "same_category_share": same_category_share(y, p, phrases)}


def to_table(result: dict[str, Any]) -> pd.DataFrame:
    """The analysis as one table with a ``section`` column (the CSV that is written)."""
    parts = [result["pairs"].assign(section="confused_pair"),
             result["categories"].assign(section="category"),
             result["speakers"].rename(columns={"speaker_id": "group"})[["group", "n", "correct", "accuracy"]]
             .assign(section="speaker")]
    if result["l1"] is not None:
        parts.append(result["l1"].assign(section="l1"))
    return pd.concat([part for part in parts if len(part)], ignore_index=True).reindex(columns=COLUMNS)


def _percent(value: float) -> str:
    return f"{100 * value:.1f}%"


def to_markdown(run: str, dataset: str, result: dict[str, Any]) -> str:
    """The analysis as a short page: headline, confused pairs, categories, speakers."""
    m, pairs = result["metrics"], result["pairs"]
    lines = [f"# Errors of `{run}` on `{dataset}` (unseen speakers)", "",
             f"Pooled test predictions of the speaker-independent folds: {m['n']} clips, "
             f"{result['n_errors']} wrong, accuracy {_percent(m['accuracy'])}. "
             f"Written by `python -m support.error_analysis --run {run} --dataset {dataset}`; "
             f"the same numbers are in `{run}_{dataset}.csv`.", ""]
    share = result["same_category_share"]
    if share is not None:
        lines += [f"Of the wrong answers, {_percent(share)} are another phrase of the **same category** "
                  f"(the same kind of request).", ""]
    lines += ["## Most-confused phrase pairs", ""]
    if pairs.empty:
        lines += ["No errors.", ""]
    else:
        lines += ["| # | Said | Recognised as | Clips | Of that phrase | Other way round | Same category | Words apart |",
                  "|---|---|---|---|---|---|---|---|"]
        for r in pairs.itertuples(index=False):
            same = "–" if r.same_category is None or pd.isna(r.same_category) else ("yes" if r.same_category else "no")
            apart = "–" if r.words_apart is None or pd.isna(r.words_apart) else str(int(r.words_apart))
            lines.append(f"| {r.rank} | {r.true_text or r.true_id} (`{r.true_id}`) | {r.pred_text or r.pred_id} "
                         f"(`{r.pred_id}`) | {r.count} | {r.count} of {r.true_n} | {r.reverse_count} | {same} | {apart} |")
        lines.append("")
    categories = result["categories"]
    if categories["group"].nunique() > 1:
        lines += ["## Accuracy per phrase category", "", "| Category | Clips | Correct | Accuracy |", "|---|---|---|---|"]
        lines += [f"| {r.group} | {r.n} | {r.correct} | {_percent(r.accuracy)} |"
                  for r in categories.sort_values("accuracy").itertuples(index=False)]
        lines.append("")
    if result["l1"] is not None:
        lines += ["## Accuracy per first language", "", "| First language | Clips | Correct | Accuracy |", "|---|---|---|---|"]
        lines += [f"| {r.group} | {r.n} | {r.correct} | {_percent(r.accuracy)} |"
                  for r in result["l1"].sort_values("accuracy").itertuples(index=False)]
        lines.append("")
    speakers = result["speakers"].sort_values("accuracy")
    extra = [c for c in ("gender", "l1") if c in speakers.columns]
    header = ["Speaker"] + [{"gender": "Gender", "l1": "First language"}[c] for c in extra] + ["Clips", "Correct", "Accuracy"]
    lines += ["## Accuracy per speaker (hardest first)", "", "| " + " | ".join(header) + " |",
              "|" + "---|" * len(header)]
    for _, r in speakers.iterrows():
        cells = [f"`{r['speaker_id']}`"] + [str(r[c]) for c in extra] + [str(r["n"]), str(r["correct"]),
                                                                           _percent(r["accuracy"])]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def run_error_analysis(run: str, dataset: str, cfg: dict[str, Any] | None = None, top: int = 10) -> dict[str, Any]:
    """Analyse one run on one dataset and write ``results/errors/<run>_<dataset>.csv`` and ``.md``."""
    from support.dataset import load_labels, load_subset

    cfg = cfg if cfg is not None else load_config()
    pred = pooled_fold_predictions(run, dataset, cfg)
    try:
        speakers = load_subset(dataset, cfg)[["speaker_id", "gender", "l1"]].drop_duplicates("speaker_id")
    except (FileNotFoundError, ValueError):
        speakers = None
    result = analyse(pred, load_labels(dataset, cfg), speakers, top)
    out = resolve_path(cfg, "results") / "errors"
    out.mkdir(parents=True, exist_ok=True)
    to_table(result).to_csv(out / f"{run}_{dataset}.csv", index=False)
    (out / f"{run}_{dataset}.md").write_text(to_markdown(run, dataset, result), encoding="utf-8")
    return result


def main() -> None:
    """Write the error analysis of one or more runs."""
    parser = argparse.ArgumentParser(description="Most-confused phrases, accuracy per category and speaker of a run.")
    parser.add_argument("--run", nargs="+", default=None, help="run name(s), e.g. knn w2v2_3ep")
    parser.add_argument("--dataset", default=None, help="fsc or l2arctic (default with --all: both)")
    parser.add_argument("--all", action="store_true", help="every run in results/ that has fold predictions")
    parser.add_argument("--top", type=int, default=10, help="number of confused pairs kept (default 10)")
    parser.add_argument("--config", default=None, help="config file (default: configs/config.yaml)")
    args = parser.parse_args()
    cfg = load_config(args.config)
    if args.all:
        found = list_runs(args.dataset, cfg)
        jobs = [(r.run, r.dataset) for r in found.itertuples() if args.run is None or r.run in args.run]
    elif args.run and args.dataset:
        jobs = [(run, args.dataset) for run in args.run]
    else:
        parser.error("give --run and --dataset, or --all")
    for run, dataset in jobs:
        try:
            result = run_error_analysis(run, dataset, cfg, args.top)
        except FileNotFoundError as error:
            print(f"{run} · {dataset}: skipped ({error})")
            continue
        m = result["metrics"]
        print(f"{run} · {dataset}: {result['n_errors']} of {m['n']} clips wrong (accuracy {m['accuracy']:.3f})")
        if len(result["pairs"]):
            top = result["pairs"].iloc[0]
            print(f"  most confused: {top['true_text'] or top['true_id']!r} -> {top['pred_text'] or top['pred_id']!r} "
                  f"({top['count']} clips)")


if __name__ == "__main__":
    main()
