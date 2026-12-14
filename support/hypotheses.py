"""The five hypotheses, decided by code exactly as frozen before the experiments (task T40).

Every choice below is a row of the *Frozen analysis decisions* table in ``docs/PROJECT_PLAN.md``
(explained in ``docs/ANALYSIS_PLAN.md``); nothing here may be tuned after seeing results.

H1  Fine-tuned wav2vec 2.0 (``w2v2_15ep_noise``) beats the best MFCC model on unseen speakers:
    ≥ 20 points higher pooled-fold accuracy **and** exact two-sided McNemar p < 0.05.
H2  Traditional models depend more on knowing the speaker: the accuracy drop
    (random split − pooled folds) is larger for the best MFCC model than for ``w2v2_15ep_noise``.
H3  White-noise augmentation improves robustness: ``w2v2_15ep_noise`` is more accurate than
    ``w2v2_15ep`` at 10 dB **and** at 5 dB on the pooled-fold test clips, and loses ≤ 2 points on
    clean audio (``support/noise_test.py`` output).
H4  Longer fine-tuning has diminishing returns: the pooled-fold accuracy gain from 8 → 15 epochs
    is smaller than from 3 → 8 epochs (``w2v2_3ep``, ``w2v2_8ep_noise``, ``w2v2_15ep_noise``).
H5  Whisper struggles more with non-native speech: per-speaker WER is higher on TenVoices-L2 than
    on TenVoices-FSC (one-sided exact Mann–Whitney U over the 10 + 10 speakers, p < 0.05).

H1–H4 are decided on each dataset separately, H5 once. A hypothesis whose runs are not all there
yet gets the verdict ``not yet computable``, never a guess.

Output: ``results/hypotheses.csv``, one row per hypothesis and dataset.

Usage::

    python -m support.hypotheses
"""

from __future__ import annotations

import argparse
import json
from typing import Any

import pandas as pd

from support.config import load_config, resolve_path
from support.evaluate import FOLD_NAMES, load_run_predictions, results_root, run_dir
from support.stats import bootstrap_accuracy_ci, mannwhitney_speakers, mcnemar_test

ALPHA = 0.05
FINE_TUNED = "w2v2_15ep_noise"                           # "fine-tuned wav2vec 2.0" in H1, H2
NO_NOISE = "w2v2_15ep"                                   # the same run without augmentation (H3)
TRADITIONAL = ["knn", "svm", "random_forest", "xgboost"]  # the MFCC models (H1, H2)
EPOCH_RUNS = ["w2v2_3ep", "w2v2_8ep_noise", "w2v2_15ep_noise"]  # H4
WHISPER = "whisper_small"                                # H5
H1_MIN_DIFFERENCE = 0.20                                 # ≥ 20 points
H3_MAX_CLEAN_LOSS = 0.02                                 # ≤ 2 points lost on clean audio
H3_SNRS = ["10", "5"]
EPS = 1e-9                                               # guards the thresholds against float rounding

PASS, FAIL, PENDING = "pass", "fail", "not yet computable"
COLUMNS = ["hypothesis", "dataset", "statement", "runs", "test", "statistic", "p_value", "effect", "criterion",
           "verdict", "details"]
STATEMENTS = {
    "H1": "Fine-tuned wav2vec 2.0 beats the best traditional model on unseen speakers",
    "H2": "Traditional models depend more on knowing the speaker",
    "H3": "White-noise augmentation improves robustness",
    "H4": "Longer fine-tuning has diminishing returns",
    "H5": "A general-purpose speech-to-text model struggles more with non-native speech",
}
CRITERIA = {
    "H1": "pooled-fold accuracy of w2v2_15ep_noise at least 20 points above the best MFCC model, and exact "
          "two-sided McNemar p < 0.05",
    "H2": "accuracy drop (random split − pooled folds) of the best MFCC model larger than that of w2v2_15ep_noise",
    "H3": "w2v2_15ep_noise more accurate than w2v2_15ep at 10 dB and at 5 dB (pooled folds), and at most "
          "2 points less accurate on clean audio",
    "H4": "pooled-fold accuracy gain from 8 to 15 epochs smaller than from 3 to 8 epochs",
    "H5": "per-speaker WER on TenVoices-L2 higher than on TenVoices-FSC: one-sided exact Mann–Whitney U, p < 0.05",
}


def _row(hypothesis: str, dataset: str, verdict: str, **fields: Any) -> dict[str, Any]:
    """One row of the output table; fields that are not given stay empty."""
    row = {"hypothesis": hypothesis, "dataset": dataset, "statement": STATEMENTS[hypothesis],
           "criterion": CRITERIA[hypothesis], "verdict": verdict}
    return {column: row.get(column, fields.get(column)) for column in COLUMNS}


def _pending(hypothesis: str, dataset: str, missing: list[str], runs: list[str]) -> dict[str, Any]:
    return _row(hypothesis, dataset, PENDING, runs=" · ".join(runs), details="missing: " + ", ".join(missing))


def load_complete_run(run: str, dataset: str, cfg: dict[str, Any]) -> dict[str, Any] | None:
    """A run with its random split and all folds, or ``None`` while any of them is missing.

    Returns:
        ``{"summary", "random", "pooled"}``: the ``summary.json``, the random-split predictions
        and the predictions of all folds in one table (every clip once).
    """
    path = run_dir(run, dataset, cfg) / "summary.json"
    if not path.exists():
        return None
    summary = json.loads(path.read_text(encoding="utf-8"))
    preds = load_run_predictions(run, dataset, cfg)
    n_folds = int(cfg.get("splits", {}).get("n_folds", len(FOLD_NAMES)))
    folds = [name for name in FOLD_NAMES[:n_folds] if name in preds]
    if "random" not in summary or "folds" not in summary or "random" not in preds or len(folds) < n_folds:
        return None
    return {"summary": summary, "random": preds["random"],
            "pooled": pd.concat([preds[name] for name in folds], ignore_index=True)}


def _accuracy(pred: pd.DataFrame) -> float:
    return float((pred["label"].astype(str) == pred["pred"].astype(str)).mean())


def best_traditional(dataset: str, cfg: dict[str, Any]) -> tuple[str | None, dict[str, dict[str, Any]], list[str]]:
    """The MFCC model with the highest pooled-fold accuracy on a dataset.

    All four MFCC models must be complete, otherwise "the best" could still change.

    Returns:
        ``(best run or None, {run: loaded run}, missing runs)``; a tie goes to the first model
        in :data:`TRADITIONAL`.
    """
    loaded = {run: load_complete_run(run, dataset, cfg) for run in TRADITIONAL}
    missing = [run for run, value in loaded.items() if value is None]
    if missing:
        return None, {k: v for k, v in loaded.items() if v is not None}, missing
    best = max(TRADITIONAL, key=lambda run: _accuracy(loaded[run]["pooled"]))
    return best, loaded, []


def _aligned(a: pd.DataFrame, b: pd.DataFrame) -> pd.DataFrame:
    """Two prediction tables joined on the clip; raises if they do not cover the same clips."""
    merged = a[["utt_id", "label", "pred"]].merge(b[["utt_id", "label", "pred"]], on="utt_id", suffixes=("_a", "_b"))
    if len(merged) != len(a) or len(merged) != len(b) or (merged["label_a"] != merged["label_b"]).any():
        raise ValueError("the two runs were not tested on the same clips")
    return merged


def h1(dataset: str, cfg: dict[str, Any]) -> dict[str, Any]:
    """H1 on one dataset: accuracy difference ≥ 20 points and exact McNemar p < 0.05."""
    fine = load_complete_run(FINE_TUNED, dataset, cfg)
    best, loaded, missing = best_traditional(dataset, cfg)
    missing = missing + ([] if fine is not None else [FINE_TUNED])
    if missing:
        return _pending("H1", dataset, missing, [FINE_TUNED, "best of " + ", ".join(TRADITIONAL)])
    merged = _aligned(fine["pooled"], loaded[best]["pooled"])
    test = mcnemar_test(merged["label_a"].tolist(), merged["pred_a"].tolist(), merged["pred_b"].tolist())
    acc_fine, acc_best = _accuracy(fine["pooled"]), _accuracy(loaded[best]["pooled"])
    difference = acc_fine - acc_best
    passed = difference >= H1_MIN_DIFFERENCE - EPS and test["p_value"] < ALPHA
    others = ", ".join(f"{run} {_accuracy(loaded[run]['pooled']):.3f}" for run in TRADITIONAL)
    return _row("H1", dataset, PASS if passed else FAIL, runs=f"{FINE_TUNED} vs {best}",
                test="exact two-sided McNemar (pooled folds)", statistic=f"b={test['b']}, c={test['c']}",
                p_value=test["p_value"], effect=difference,
                details=f"unseen-speaker accuracy: {FINE_TUNED} {acc_fine:.3f}, {best} {acc_best:.3f} "
                        f"(MFCC models: {others}); n={test['n']}")


def _interval(pred: pd.DataFrame, cfg: dict[str, Any]) -> str:
    ci = bootstrap_accuracy_ci(pred["label"].tolist(), pred["pred"].tolist(), seed=int(cfg.get("seed", 42)))
    return f"{ci['accuracy']:.3f} [{ci['ci_low']:.3f}, {ci['ci_high']:.3f}]"


def h2(dataset: str, cfg: dict[str, Any]) -> dict[str, Any]:
    """H2 on one dataset: the drop from seen to unseen speakers, compared directly."""
    fine = load_complete_run(FINE_TUNED, dataset, cfg)
    best, loaded, missing = best_traditional(dataset, cfg)
    missing = missing + ([] if fine is not None else [FINE_TUNED])
    if missing:
        return _pending("H2", dataset, missing, [FINE_TUNED, "best of " + ", ".join(TRADITIONAL)])
    drop_best = _accuracy(loaded[best]["random"]) - _accuracy(loaded[best]["pooled"])
    drop_fine = _accuracy(fine["random"]) - _accuracy(fine["pooled"])
    details = (f"{best}: random {_interval(loaded[best]['random'], cfg)}, unseen {_interval(loaded[best]['pooled'], cfg)}, "
               f"drop {drop_best:+.3f}; {FINE_TUNED}: random {_interval(fine['random'], cfg)}, "
               f"unseen {_interval(fine['pooled'], cfg)}, drop {drop_fine:+.3f} (accuracy [95% bootstrap interval])")
    return _row("H2", dataset, PASS if drop_best > drop_fine + EPS else FAIL, runs=f"{best} vs {FINE_TUNED}",
                test="direct comparison of the accuracy drops", effect=drop_best - drop_fine, details=details)


def load_noise_predictions(run: str, dataset: str, cfg: dict[str, Any]) -> pd.DataFrame | None:
    """The fold predictions of a run's noise test (``utt_id, split, snr_db, label, pred``), or ``None``."""
    path = results_root(run, cfg) / "noise" / f"{run}_{dataset}_predictions.csv"
    if not path.exists():
        return None
    table = pd.read_csv(path, dtype=str)
    return table[table["split"].isin(FOLD_NAMES)]


def h3(dataset: str, cfg: dict[str, Any]) -> dict[str, Any]:
    """H3 on one dataset: with vs without noise training at 10 dB, 5 dB and clean (pooled folds)."""
    with_noise, without = (load_noise_predictions(run, dataset, cfg) for run in (FINE_TUNED, NO_NOISE))
    missing = [f"noise test of {run}" for run, table in ((FINE_TUNED, with_noise), (NO_NOISE, without)) if table is None]
    n_folds = int(cfg.get("splits", {}).get("n_folds", len(FOLD_NAMES)))
    for run, table in ((FINE_TUNED, with_noise), (NO_NOISE, without)):
        if table is not None:
            levels = set(table["snr_db"])
            if table["split"].nunique() < n_folds or not {"clean", *H3_SNRS} <= levels:
                missing.append(f"noise test of {run} (all folds; clean, 10 and 5 dB)")
    if missing:
        return _pending("H3", dataset, missing, [FINE_TUNED, NO_NOISE])
    accuracy, p_values = {}, {}
    for level in ["clean", *H3_SNRS]:
        merged = _aligned(with_noise[with_noise["snr_db"] == level], without[without["snr_db"] == level])
        accuracy[level] = (float((merged["label_a"] == merged["pred_a"]).mean()),
                           float((merged["label_a"] == merged["pred_b"]).mean()))
        p_values[level] = mcnemar_test(merged["label_a"].tolist(), merged["pred_a"].tolist(),
                                       merged["pred_b"].tolist())["p_value"]
    clean_loss = accuracy["clean"][1] - accuracy["clean"][0]
    better_in_noise = all(accuracy[level][0] > accuracy[level][1] + EPS for level in H3_SNRS)
    passed = better_in_noise and clean_loss <= H3_MAX_CLEAN_LOSS + EPS
    details = "; ".join(f"{level}{'' if level == 'clean' else ' dB'}: with noise training {accuracy[level][0]:.3f}, "
                        f"without {accuracy[level][1]:.3f} (exploratory McNemar p={p_values[level]:.2g})"
                        for level in ["clean", *H3_SNRS]) + f"; loss on clean audio {100 * clean_loss:+.1f} points"
    return _row("H3", dataset, PASS if passed else FAIL, runs=f"{FINE_TUNED} vs {NO_NOISE}",
                test="direct comparison at 10 dB, 5 dB and clean (identical noise per clip)",
                effect=min(accuracy[level][0] - accuracy[level][1] for level in H3_SNRS), details=details)


def h4(dataset: str, cfg: dict[str, Any]) -> dict[str, Any]:
    """H4 on one dataset: the gain from 8 → 15 epochs against the gain from 3 → 8 epochs."""
    loaded = {run: load_complete_run(run, dataset, cfg) for run in EPOCH_RUNS}
    missing = [run for run, value in loaded.items() if value is None]
    if missing:
        return _pending("H4", dataset, missing, EPOCH_RUNS)
    acc3, acc8, acc15 = (_accuracy(loaded[run]["pooled"]) for run in EPOCH_RUNS)
    early, late = acc8 - acc3, acc15 - acc8
    return _row("H4", dataset, PASS if late < early - EPS else FAIL, runs=" · ".join(EPOCH_RUNS),
                test="direct comparison of the accuracy gains", effect=early - late,
                details=f"unseen-speaker accuracy: 3 epochs {acc3:.3f}, 8 epochs {acc8:.3f}, 15 epochs {acc15:.3f}; "
                        f"gain 3→8 {early:+.3f}, gain 8→15 {late:+.3f} (the 3-epoch run has no noise augmentation)")


def load_speaker_wer(dataset: str, cfg: dict[str, Any]) -> dict[str, float] | None:
    """Whisper's word error rate per speaker on a dataset (``wer_per_speaker.csv``), or ``None``."""
    path = run_dir(WHISPER, dataset, cfg) / "wer_per_speaker.csv"
    if not path.exists():
        return None
    table = pd.read_csv(path, dtype={"speaker_id": str})
    return dict(zip(table["speaker_id"], table["wer"].astype(float)))


def h5(cfg: dict[str, Any]) -> dict[str, Any]:
    """H5: per-speaker WER on TenVoices-L2 against TenVoices-FSC, one-sided exact Mann–Whitney U."""
    dataset = "l2arctic vs fsc"
    wer = {name: load_speaker_wer(name, cfg) for name in ("l2arctic", "fsc")}
    missing = [f"{WHISPER} on {name}" for name, value in wer.items() if not value]
    if missing:
        return _pending("H5", dataset, missing, [WHISPER])
    test = mannwhitney_speakers(wer["l2arctic"], wer["fsc"], alternative="greater")
    return _row("H5", dataset, PASS if test["p_value"] < ALPHA else FAIL, runs=WHISPER,
                test="one-sided exact Mann–Whitney U (L2 > FSC) over per-speaker WER",
                statistic=f"U={test['statistic']:g}", p_value=test["p_value"],
                effect=test["median_a"] - test["median_b"],
                details=f"median per-speaker WER: TenVoices-L2 {test['median_a']:.3f} (n={test['n_a']}), "
                        f"TenVoices-FSC {test['median_b']:.3f} (n={test['n_b']}); the two datasets also differ in "
                        f"their texts (sentences vs commands)")


def evaluate_all(cfg: dict[str, Any] | None = None) -> pd.DataFrame:
    """Every hypothesis on every dataset: H1–H4 per dataset, H5 once."""
    cfg = cfg if cfg is not None else load_config()
    rows = [test(dataset, cfg) for test in (h1, h2, h3, h4) for dataset in cfg["datasets"]]
    rows.append(h5(cfg))
    return pd.DataFrame(rows, columns=COLUMNS)


def main() -> None:
    """Write ``results/hypotheses.csv`` and print the verdicts."""
    parser = argparse.ArgumentParser(description="Decide H1-H5 from the runs in results/, as frozen in the plan.")
    parser.add_argument("--config", default=None, help="config file (default: configs/config.yaml)")
    args = parser.parse_args()
    cfg = load_config(args.config)
    table = evaluate_all(cfg)
    out = resolve_path(cfg, "results")
    out.mkdir(parents=True, exist_ok=True)
    table.to_csv(out / "hypotheses.csv", index=False)
    for row in table.itertuples(index=False):
        print(f"{row.hypothesis} · {row.dataset}: {row.verdict.upper()}  ({row.details})")


if __name__ == "__main__":
    main()
