"""Statistical tests for comparing models (task T33), so hypotheses are judged by tests, not by eye.

- :func:`bootstrap_accuracy_ci`: how precisely an accuracy is known (95% percentile bootstrap).
- :func:`mcnemar_test`: two models scored on the **same clips**: is one really better?
- :func:`wilcoxon_speakers`: two models' accuracies per speaker, **paired** by speaker (exploratory).
- :func:`mannwhitney_speakers`: per-speaker values of two **different** groups of speakers,
  e.g. Whisper's word error rate on TenVoices-L2 vs TenVoices-FSC (H5).

Labels are phrase IDs such as ``"FSC02"``. Every function raises ``ValueError`` on empty or
mismatched input. The choices (resamples, seed, exact tests, α) are the *Frozen analysis
decisions* of ``docs/PROJECT_PLAN.md``, explained in ``docs/ANALYSIS_PLAN.md``.
"""

from __future__ import annotations

from typing import Any, Mapping, Sequence

import numpy as np
from scipy import stats as sps


def _check_lengths(*arrays: Sequence) -> None:
    """Raise if the arrays are empty or differ in length."""
    lengths = {len(a) for a in arrays}
    if len(lengths) != 1:
        raise ValueError(f"inputs differ in length: {sorted(lengths)}")
    if lengths == {0}:
        raise ValueError("inputs are empty")


def _correct(y_true: Sequence, y_pred: Sequence) -> np.ndarray:
    """True where the prediction equals the label (compared as strings)."""
    return np.asarray([str(t) for t in y_true]) == np.asarray([str(p) for p in y_pred])


def bootstrap_accuracy_ci(y_true: Sequence, y_pred: Sequence, n_boot: int = 10_000,
                          confidence: float = 0.95, seed: int = 42) -> dict[str, Any]:
    """Accuracy with a percentile bootstrap confidence interval.

    Use it to say how precisely an accuracy is known from the clips that were tested: the
    clips are resampled with replacement ``n_boot`` times, the accuracy is computed each
    time, and the interval runs from the ``(1 − confidence)/2`` to the
    ``1 − (1 − confidence)/2`` quantile of those accuracies.

    Args:
        y_true: True phrase IDs.
        y_pred: Predicted phrase IDs.
        n_boot: Number of resamples.
        confidence: Coverage of the interval, between 0 and 1.
        seed: Seed of ``numpy.random.default_rng``; the same seed gives the same interval.

    Returns:
        ``{"accuracy", "ci_low", "ci_high", "n", "n_boot", "confidence"}``.

    Raises:
        ValueError: On empty or mismatched input, or a bad ``n_boot`` / ``confidence``.
    """
    _check_lengths(y_true, y_pred)
    if n_boot < 1:
        raise ValueError("n_boot must be at least 1")
    if not 0.0 < confidence < 1.0:
        raise ValueError("confidence must be between 0 and 1")
    correct = _correct(y_true, y_pred)
    n = len(correct)
    rng = np.random.default_rng(seed)
    accuracies = np.empty(n_boot)
    chunk = max(1, 2_000_000 // n)          # resamples drawn at a time, to keep memory small
    for start in range(0, n_boot, chunk):
        size = min(chunk, n_boot - start)
        picks = rng.integers(0, n, size=(size, n))
        accuracies[start:start + size] = correct[picks].mean(axis=1)
    alpha = (1.0 - confidence) / 2.0
    low, high = np.quantile(accuracies, [alpha, 1.0 - alpha])
    return {"accuracy": float(correct.mean()), "ci_low": float(low), "ci_high": float(high),
            "n": int(n), "n_boot": int(n_boot), "confidence": float(confidence)}


def mcnemar_test(y_true: Sequence, pred_a: Sequence, pred_b: Sequence) -> dict[str, Any]:
    """Exact two-sided McNemar test for two models scored on the same clips.

    Use it to decide whether model A and model B differ in accuracy when both predicted
    exactly the same clips (in the same order). Only the clips on which they disagree in
    correctness count: ``b`` = A right and B wrong, ``c`` = A wrong and B right. Under the
    null hypothesis each such clip is equally likely to fall either way, so the p-value is
    the exact binomial test of ``b`` out of ``b + c`` with probability 0.5.

    Returns:
        ``{"n", "b", "c", "p_value", "better"}`` with ``better`` = ``"A"``, ``"B"`` or
        ``"tie"`` (by ``b`` vs ``c``); ``p_value`` is 1.0 when ``b + c == 0``.

    Raises:
        ValueError: On empty or mismatched input.
    """
    _check_lengths(y_true, pred_a, pred_b)
    right_a, right_b = _correct(y_true, pred_a), _correct(y_true, pred_b)
    b = int(np.sum(right_a & ~right_b))
    c = int(np.sum(~right_a & right_b))
    p_value = 1.0 if b + c == 0 else float(sps.binomtest(b, b + c, 0.5).pvalue)
    better = "A" if b > c else "B" if c > b else "tie"
    return {"n": int(len(right_a)), "b": b, "c": c, "p_value": p_value, "better": better}


def _paired(a: Sequence | Mapping, b: Sequence | Mapping) -> tuple[np.ndarray, np.ndarray]:
    """Two equal-length float arrays; dicts are paired by key and must have the same keys."""
    if isinstance(a, Mapping) != isinstance(b, Mapping):
        raise ValueError("give two sequences or two {speaker_id: value} dicts, not one of each")
    if isinstance(a, Mapping):
        if set(a) != set(b):
            raise ValueError(f"the speakers differ: {sorted(set(a) ^ set(b))}")
        keys = sorted(a)
        a, b = [a[k] for k in keys], [b[k] for k in keys]
    _check_lengths(a, b)
    return np.asarray(a, dtype=float), np.asarray(b, dtype=float)


def _values(values: Sequence | Mapping) -> np.ndarray:
    """A float array from a sequence or the values of a ``{speaker_id: value}`` dict."""
    array = np.asarray(list(values.values()) if isinstance(values, Mapping) else list(values), dtype=float)
    if array.size == 0:
        raise ValueError("inputs are empty")
    return array


def wilcoxon_speakers(acc_a: Sequence | Mapping, acc_b: Sequence | Mapping) -> dict[str, Any]:
    """Two-sided Wilcoxon signed-rank test over paired per-speaker accuracies.

    Use it to ask whether model A is consistently better or worse than model B across
    speakers (each speaker is one pair), not just on average. With 10 speakers it has little
    power, so in TenVoices its p-values are exploratory.

    Args:
        acc_a: Per-speaker accuracies of model A: a sequence, or ``{speaker_id: accuracy}``.
        acc_b: The same for model B: aligned with ``acc_a``, or a dict with the same speakers.

    Returns:
        ``{"n", "statistic", "p_value", "median_difference"}`` (difference = A − B). When the
        two models are equal on every speaker the test is undefined: ``statistic`` 0.0 and
        ``p_value`` 1.0.

    Raises:
        ValueError: On empty or mismatched input, or dicts with different speakers.
    """
    a, b = _paired(acc_a, acc_b)
    difference = a - b
    if np.allclose(difference, 0.0):
        statistic, p_value = 0.0, 1.0
    else:
        result = sps.wilcoxon(a, b, alternative="two-sided")
        statistic, p_value = float(result.statistic), float(result.pvalue)
    return {"n": int(len(a)), "statistic": statistic, "p_value": p_value,
            "median_difference": float(np.median(difference))}


def mannwhitney_speakers(values_a: Sequence | Mapping, values_b: Sequence | Mapping,
                         alternative: str = "two-sided") -> dict[str, Any]:
    """Exact Mann–Whitney U test for per-speaker values of two different groups of speakers.

    Use it when the two groups are **not** the same speakers, so nothing can be paired:
    e.g. Whisper's word error rate per speaker on TenVoices-L2 (group A) against
    TenVoices-FSC (group B) for H5. The groups may differ in size.

    Args:
        values_a: Per-speaker values of group A: a sequence or ``{speaker_id: value}``.
        values_b: The same for group B.
        alternative: ``"two-sided"``, ``"greater"`` (A tends to be larger than B) or ``"less"``.

    Returns:
        ``{"n_a", "n_b", "statistic", "p_value", "alternative", "median_a", "median_b"}``
        where ``statistic`` is U of group A.

    Raises:
        ValueError: On empty input or an unknown ``alternative``.
    """
    if alternative not in ("two-sided", "greater", "less"):
        raise ValueError(f"unknown alternative: {alternative!r}")
    a, b = _values(values_a), _values(values_b)
    result = sps.mannwhitneyu(a, b, alternative=alternative, method="exact")
    return {"n_a": int(len(a)), "n_b": int(len(b)), "statistic": float(result.statistic),
            "p_value": float(result.pvalue), "alternative": alternative,
            "median_a": float(np.median(a)), "median_b": float(np.median(b))}
