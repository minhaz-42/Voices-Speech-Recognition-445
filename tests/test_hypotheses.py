"""Tests for support/hypotheses.py on synthetic result folders where the right verdict is known."""

import copy
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from support import hypotheses as hy
from support.config import load_config
from support.evaluate import FOLD_NAMES, results_root, run_dir, save_run

LABELS = ["P01", "P02"]
N_FOLD, N_RANDOM = 20, 20            # clips per fold (100 pooled) and in the random split


def _table(split: str, correct: list[bool], first: int = 0) -> pd.DataFrame:
    """Predictions for one split: clip ``i`` is right where ``correct[i]`` is true."""
    rows = []
    for i, ok in enumerate(correct):
        label = LABELS[i % 2]
        rows.append({"utt_id": f"{split}_{first + i:03d}", "speaker_id": f"spk{(first + i) // 10:02d}", "label": label,
                     "pred": label if ok else LABELS[(i + 1) % 2]})
    return pd.DataFrame(rows)


def first_n(n: int, total: int = 100) -> list[bool]:
    """Right on the first ``n`` of ``total`` clips: two such runs differ only on the clips between them."""
    return [i < n for i in range(total)]


def save(cfg, run: str, dataset: str, random_correct: int, unseen: list[bool] | int, folds: int = 5) -> None:
    """A fake run: ``random_correct`` of 20 random-split clips right, ``unseen`` over the 100 pooled clips."""
    mask = first_n(unseen) if isinstance(unseen, int) else unseen
    preds = {"random": _table("random", first_n(random_correct, N_RANDOM))}
    for k, name in enumerate(FOLD_NAMES[:folds]):
        preds[name] = _table("fold", mask[k * N_FOLD:(k + 1) * N_FOLD], first=k * N_FOLD)
    save_run(run, dataset, preds, LABELS, cfg=cfg)


def save_noise(cfg, run: str, dataset: str, correct: dict[str, int], folds: int = 5) -> None:
    """A fake noise test: ``correct[level]`` of the 100 pooled clips right at each level."""
    parts = []
    for level, n in correct.items():
        mask = first_n(n)
        for k, name in enumerate(FOLD_NAMES[:folds]):
            parts.append(_table("fold", mask[k * N_FOLD:(k + 1) * N_FOLD], first=k * N_FOLD)
                         .assign(split=name, snr_db=level))
    root = results_root(run, cfg) / "noise"
    root.mkdir(parents=True, exist_ok=True)
    pd.concat(parts).to_csv(root / f"{run}_{dataset}_predictions.csv", index=False)


def save_wer(cfg, dataset: str, values: list[float]) -> None:
    """A fake ``wer_per_speaker.csv`` of the Whisper run."""
    root = run_dir(hy.WHISPER, dataset, cfg)
    root.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"speaker_id": [f"{dataset}{i}" for i in range(len(values))], "n": 50, "wer": values}).to_csv(
        root / "wer_per_speaker.csv", index=False)


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        self.cfg = copy.deepcopy(load_config())
        self.cfg["paths"].update(results=str(self.root / "results"), images=str(self.root / "images"))
        self.cfg["result_folders"] = {"M9_test": [hy.FINE_TUNED, hy.NO_NOISE, hy.WHISPER]}

    def traditional(self, knn=10, svm=30, random_forest=20, xgboost=25, random_correct=16, dataset="fsc"):
        for run, n in {"knn": knn, "svm": svm, "random_forest": random_forest, "xgboost": xgboost}.items():
            save(self.cfg, run, dataset, random_correct, n)


class TestH1(Base):
    def test_clear_pass(self):
        """wav2vec 2.0 90/100, best MFCC model (SVM) 30/100: 60 points apart; the 60 clips that
        differ all favour wav2vec 2.0 (b = 60, c = 0), so p = 2 / 2⁶⁰."""
        self.traditional()
        save(self.cfg, hy.FINE_TUNED, "fsc", 19, 90)
        row = hy.h1("fsc", self.cfg)
        self.assertEqual(row["verdict"], hy.PASS)
        self.assertEqual(row["runs"], "w2v2_15ep_noise vs svm")
        self.assertEqual(row["statistic"], "b=60, c=0")
        self.assertAlmostEqual(row["effect"], 0.60)
        self.assertLess(row["p_value"], 1e-15)

    def test_clear_fail_less_than_20_points(self):
        """40/100 against 30/100: significant (b = 10, c = 0, p ≈ 0.002) but only 10 points apart."""
        self.traditional()
        save(self.cfg, hy.FINE_TUNED, "fsc", 19, 40)
        row = hy.h1("fsc", self.cfg)
        self.assertEqual(row["verdict"], hy.FAIL)
        self.assertAlmostEqual(row["effect"], 0.10)
        self.assertLess(row["p_value"], 0.05)

    def test_exactly_20_points_passes(self):
        self.traditional()
        save(self.cfg, hy.FINE_TUNED, "fsc", 19, 50)
        self.assertEqual(hy.h1("fsc", self.cfg)["verdict"], hy.PASS)

    def test_20_points_without_significance_fails(self):
        """wav2vec 2.0 right on clips 0–59, SVM right on clips 60–99: 60% vs 40%, but the models
        disagree on all 100 clips (b = 60, c = 40) and the exact two-sided p is 0.057 > 0.05."""
        self.traditional(svm=[i >= 60 for i in range(100)])
        save(self.cfg, hy.FINE_TUNED, "fsc", 19, 60)
        row = hy.h1("fsc", self.cfg)
        self.assertEqual(row["statistic"], "b=60, c=40")
        self.assertAlmostEqual(row["p_value"], 0.0569, places=3)
        self.assertEqual(row["verdict"], hy.FAIL)

    def test_worse_model_fails(self):
        self.traditional(svm=80)
        save(self.cfg, hy.FINE_TUNED, "fsc", 19, 40)
        row = hy.h1("fsc", self.cfg)
        self.assertEqual(row["verdict"], hy.FAIL)
        self.assertAlmostEqual(row["effect"], -0.40)

    def test_best_traditional_is_chosen_per_dataset(self):
        self.traditional()
        self.traditional(knn=50, svm=30, dataset="l2arctic")
        self.assertEqual(hy.best_traditional("fsc", self.cfg)[0], "svm")
        self.assertEqual(hy.best_traditional("l2arctic", self.cfg)[0], "knn")

    def test_not_computable_until_every_run_is_there(self):
        save(self.cfg, "knn", "fsc", 16, 10)
        save(self.cfg, "svm", "fsc", 16, 30)
        save(self.cfg, "random_forest", "fsc", 16, 20, folds=3)       # two folds still missing
        row = hy.h1("fsc", self.cfg)
        self.assertEqual(row["verdict"], hy.PENDING)
        self.assertEqual(row["details"], "missing: random_forest, xgboost, w2v2_15ep_noise")
        self.assertTrue(pd.isna(row["p_value"]) or row["p_value"] is None)


class TestH2(Base):
    def test_pass_when_the_traditional_model_drops_more(self):
        """SVM: 16/20 = 0.80 seen, 0.30 unseen, drop 0.50. wav2vec 2.0: 0.95 seen, 0.90 unseen, drop 0.05."""
        self.traditional()
        save(self.cfg, hy.FINE_TUNED, "fsc", 19, 90)
        row = hy.h2("fsc", self.cfg)
        self.assertEqual(row["verdict"], hy.PASS)
        self.assertAlmostEqual(row["effect"], 0.45)
        self.assertIn("drop +0.500", row["details"])
        self.assertIn("drop +0.050", row["details"])

    def test_fail_when_wav2vec2_drops_more(self):
        """SVM: 0.35 seen, 0.30 unseen, drop 0.05. wav2vec 2.0: 1.00 seen, 0.60 unseen, drop 0.40."""
        self.traditional(random_correct=7)
        save(self.cfg, hy.FINE_TUNED, "fsc", 20, 60)
        row = hy.h2("fsc", self.cfg)
        self.assertEqual(row["verdict"], hy.FAIL)
        self.assertAlmostEqual(row["effect"], -0.35)

    def test_equal_drops_fail(self):
        self.traditional(random_correct=8)                 # 0.40 − 0.30 = 0.10
        save(self.cfg, hy.FINE_TUNED, "fsc", 20, 90)       # 1.00 − 0.90 = 0.10
        self.assertEqual(hy.h2("fsc", self.cfg)["verdict"], hy.FAIL)

    def test_pending(self):
        self.traditional()
        self.assertEqual(hy.h2("fsc", self.cfg)["verdict"], hy.PENDING)


class TestH3(Base):
    def test_pass(self):
        """Better at 10 dB (80 vs 60) and at 5 dB (70 vs 30); 1 point lost on clean audio (90 vs 91)."""
        save_noise(self.cfg, hy.FINE_TUNED, "fsc", {"clean": 90, "20": 85, "10": 80, "5": 70})
        save_noise(self.cfg, hy.NO_NOISE, "fsc", {"clean": 91, "20": 80, "10": 60, "5": 30})
        row = hy.h3("fsc", self.cfg)
        self.assertEqual(row["verdict"], hy.PASS)
        self.assertAlmostEqual(row["effect"], 0.20)          # the smaller of the two gains in noise
        self.assertIn("loss on clean audio +1.0 points", row["details"])

    def test_exactly_two_points_lost_still_passes(self):
        save_noise(self.cfg, hy.FINE_TUNED, "fsc", {"clean": 90, "10": 80, "5": 70})
        save_noise(self.cfg, hy.NO_NOISE, "fsc", {"clean": 92, "10": 60, "5": 30})
        self.assertEqual(hy.h3("fsc", self.cfg)["verdict"], hy.PASS)

    def test_fail_when_clean_audio_loses_more_than_two_points(self):
        save_noise(self.cfg, hy.FINE_TUNED, "fsc", {"clean": 88, "10": 80, "5": 70})
        save_noise(self.cfg, hy.NO_NOISE, "fsc", {"clean": 93, "10": 60, "5": 30})
        row = hy.h3("fsc", self.cfg)
        self.assertEqual(row["verdict"], hy.FAIL)
        self.assertIn("loss on clean audio +5.0 points", row["details"])

    def test_fail_when_not_better_at_both_levels(self):
        save_noise(self.cfg, hy.FINE_TUNED, "fsc", {"clean": 90, "10": 80, "5": 30})
        save_noise(self.cfg, hy.NO_NOISE, "fsc", {"clean": 90, "10": 60, "5": 30})   # equal at 5 dB
        self.assertEqual(hy.h3("fsc", self.cfg)["verdict"], hy.FAIL)

    def test_pending_without_both_noise_tests_on_all_folds(self):
        save_noise(self.cfg, hy.FINE_TUNED, "fsc", {"clean": 90, "10": 80, "5": 70})
        row = hy.h3("fsc", self.cfg)
        self.assertEqual(row["verdict"], hy.PENDING)
        self.assertIn("noise test of w2v2_15ep", row["details"])
        save_noise(self.cfg, hy.NO_NOISE, "fsc", {"clean": 91, "10": 60, "5": 30}, folds=2)
        self.assertEqual(hy.h3("fsc", self.cfg)["verdict"], hy.PENDING)
        self.assertEqual(hy.h3("l2arctic", self.cfg)["verdict"], hy.PENDING)


class TestH4(Base):
    def test_pass_with_diminishing_returns(self):
        """10% → 60% → 80%: +50 points from 3 to 8 epochs, +20 from 8 to 15."""
        for run, n in zip(hy.EPOCH_RUNS, (10, 60, 80)):
            save(self.cfg, run, "fsc", 18, n)
        row = hy.h4("fsc", self.cfg)
        self.assertEqual(row["verdict"], hy.PASS)
        self.assertAlmostEqual(row["effect"], 0.30)

    def test_fail_when_the_late_gain_is_larger(self):
        """5% → 20% → 90%: +15 points from 3 to 8 epochs, +70 from 8 to 15."""
        for run, n in zip(hy.EPOCH_RUNS, (5, 20, 90)):
            save(self.cfg, run, "fsc", 18, n)
        row = hy.h4("fsc", self.cfg)
        self.assertEqual(row["verdict"], hy.FAIL)
        self.assertAlmostEqual(row["effect"], -0.55)
        self.assertIn("gain 3→8 +0.150, gain 8→15 +0.700", row["details"])

    def test_equal_gains_fail_and_missing_runs_wait(self):
        for run, n in zip(hy.EPOCH_RUNS, (10, 40, 70)):
            save(self.cfg, run, "fsc", 18, n)
        self.assertEqual(hy.h4("fsc", self.cfg)["verdict"], hy.FAIL)
        row = hy.h4("l2arctic", self.cfg)
        self.assertEqual(row["verdict"], hy.PENDING)
        self.assertEqual(row["details"], "missing: w2v2_3ep, w2v2_8ep_noise, w2v2_15ep_noise")


class TestH5(Base):
    def test_pass_when_every_l2_speaker_is_worse(self):
        """10 + 10 speakers, completely separated: U = 100, one-sided p = 1 / C(20, 10) = 1/184756."""
        save_wer(self.cfg, "fsc", [0.01 * i for i in range(1, 11)])
        save_wer(self.cfg, "l2arctic", [0.2 + 0.01 * i for i in range(1, 11)])
        row = hy.h5(self.cfg)
        self.assertEqual(row["verdict"], hy.PASS)
        self.assertEqual(row["statistic"], "U=100")
        self.assertAlmostEqual(row["p_value"], 1 / 184756, places=12)
        self.assertAlmostEqual(row["effect"], 0.2)           # difference of the medians

    def test_fail_when_l2_is_not_higher(self):
        """The direction is fixed: lower WER on L2 can never pass (p is close to 1)."""
        save_wer(self.cfg, "l2arctic", [0.01 * i for i in range(1, 11)])
        save_wer(self.cfg, "fsc", [0.2 + 0.01 * i for i in range(1, 11)])
        row = hy.h5(self.cfg)
        self.assertEqual(row["verdict"], hy.FAIL)
        self.assertGreater(row["p_value"], 0.99)

    def test_pending_without_both_datasets(self):
        save_wer(self.cfg, "fsc", [0.1, 0.2])
        row = hy.h5(self.cfg)
        self.assertEqual(row["verdict"], hy.PENDING)
        self.assertEqual(row["details"], "missing: whisper_small on l2arctic")


class TestAll(Base):
    def test_one_row_per_hypothesis_and_dataset(self):
        self.traditional()
        save(self.cfg, hy.FINE_TUNED, "fsc", 19, 90)
        table = hy.evaluate_all(self.cfg)
        self.assertEqual(list(table.columns), hy.COLUMNS)
        self.assertEqual(list(zip(table["hypothesis"], table["dataset"])),
                         [("H1", "fsc"), ("H1", "l2arctic"), ("H2", "fsc"), ("H2", "l2arctic"), ("H3", "fsc"),
                          ("H3", "l2arctic"), ("H4", "fsc"), ("H4", "l2arctic"), ("H5", "l2arctic vs fsc")])
        verdicts = dict(zip(zip(table["hypothesis"], table["dataset"]), table["verdict"]))
        self.assertEqual(verdicts[("H1", "fsc")], hy.PASS)
        self.assertEqual(verdicts[("H2", "fsc")], hy.PASS)
        for key in [("H1", "l2arctic"), ("H3", "fsc"), ("H4", "fsc"), ("H5", "l2arctic vs fsc")]:
            self.assertEqual(verdicts[key], hy.PENDING)
        self.assertTrue(table["criterion"].notna().all())
        self.assertTrue(table["statement"].notna().all())

    def test_different_test_clips_raise(self):
        self.traditional()
        save(self.cfg, hy.FINE_TUNED, "fsc", 19, 90)
        path = run_dir(hy.FINE_TUNED, "fsc", self.cfg) / "predictions_fold1.csv"
        table = pd.read_csv(path)
        table["utt_id"] = "other_" + table["utt_id"]
        table.to_csv(path, index=False)
        with self.assertRaises(ValueError):
            hy.h1("fsc", self.cfg)


if __name__ == "__main__":
    unittest.main()
