"""Tests for support/results_table.py on fake runs written with support.evaluate.save_run."""

import copy
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from support import results_table as rt
from support.config import load_config
from support.evaluate import FOLD_NAMES, save_run
from support.stats import bootstrap_accuracy_ci

LABELS = ["P01", "P02"]
SPEAKERS = [f"spk{i:02d}" for i in range(1, 11)]  # fold k tests speakers 2k−1 and 2k


def predictions(split: str, speakers, wrong_for: set[str]) -> pd.DataFrame:
    """4 clips per speaker (2 phrases × 2 takes); a speaker in ``wrong_for`` gets the first clip wrong."""
    rows = []
    for spk in speakers:
        for i, (label, take) in enumerate([("P01", 1), ("P02", 1), ("P01", 2), ("P02", 2)]):
            miss = spk in wrong_for and i == 0
            rows.append({"utt_id": f"{split}_{spk}_{label}_t{take}", "speaker_id": spk, "label": label,
                         "pred": "P02" if miss else label})
    return pd.DataFrame(rows)


def fake_run(wrong_random: set[str], wrong_folds: set[str]) -> dict[str, pd.DataFrame]:
    """A random split over all 10 speakers and 5 folds of 2 test speakers each."""
    preds = {"random": predictions("random", SPEAKERS, wrong_random)}
    for k, name in enumerate(FOLD_NAMES):
        preds[name] = predictions(name, SPEAKERS[2 * k:2 * k + 2], wrong_folds)
    return preds


class TestResultsTable(unittest.TestCase):
    """Two complete runs in different folders, one run with the random split only, one run on L2."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        tmp = Path(cls.tmp.name)
        cfg = copy.deepcopy(load_config())
        cfg["paths"].update(results=str(tmp / "results"), images=str(tmp / "images"))
        cfg["result_folders"] = {"M9_test": ["w2v2_15ep_noise", "whisper_small"]}
        # knn: random split perfect (40/40); unseen: 5 speakers miss one clip each -> 35/40.
        save_run("knn", "fsc", fake_run(set(), set(SPEAKERS[:5])), LABELS, cfg=cfg)
        # w2v2_15ep_noise: random 38/40 (two speakers miss one), unseen 39/40 (one speaker misses one).
        save_run("w2v2_15ep_noise", "fsc", fake_run(set(SPEAKERS[:2]), {SPEAKERS[9]}), LABELS, cfg=cfg)
        save_run("my_new_run", "fsc", {"random": predictions("random", SPEAKERS, set())}, LABELS, cfg=cfg)
        save_run("whisper_small", "l2arctic", fake_run(set(), set()), LABELS,
                 extra={"error_rates_pooled_folds": {"wer": 0.1, "cer": 0.04}}, cfg=cfg)
        cls.cfg, cls.root = cfg, tmp
        cls.table = rt.write_all(cfg=cfg, n_boot=500)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def row(self, run, dataset="fsc"):
        return self.table[(self.table["run"] == run) & (self.table["dataset"] == dataset)].iloc[0]

    def test_one_row_per_run_and_dataset_in_the_planned_order(self):
        self.assertEqual(list(zip(self.table["dataset"], self.table["run"])),
                         [("fsc", "knn"), ("fsc", "w2v2_15ep_noise"), ("fsc", "my_new_run"),
                          ("l2arctic", "whisper_small")])
        self.assertEqual(list(self.table.columns), rt.COLUMNS)
        self.assertEqual(self.row("knn")["model"], "MFCC + k-NN")
        self.assertEqual(self.row("my_new_run")["model"], "my_new_run")
        self.assertEqual(self.row("w2v2_15ep_noise")["folder"], "M9_test")
        self.assertEqual(self.row("knn")["folder"], "")

    def test_accuracies_and_drop(self):
        """knn: 40/40 seen, 35/40 unseen, drop 0.125. w2v2: 38/40 seen, 39/40 unseen, drop −0.025."""
        knn, w2v2 = self.row("knn"), self.row("w2v2_15ep_noise")
        self.assertEqual((knn["random_n"], knn["unseen_n"], knn["n_folds"]), (40, 40, 5))
        self.assertAlmostEqual(knn["random_accuracy"], 1.0)
        self.assertAlmostEqual(knn["unseen_accuracy"], 35 / 40)
        self.assertAlmostEqual(knn["drop"], 0.125)
        self.assertAlmostEqual(w2v2["random_accuracy"], 38 / 40)
        self.assertAlmostEqual(w2v2["unseen_accuracy"], 39 / 40)
        self.assertAlmostEqual(w2v2["drop"], -0.025)

    def test_fold_mean_and_std(self):
        """knn folds: 6/8, 6/8, 7/8, 8/8, 8/8 -> mean 0.875, sample SD of (.75, .75, .875, 1, 1) = 0.125."""
        knn = self.row("knn")
        self.assertAlmostEqual(knn["fold_mean_accuracy"], 0.875)
        self.assertAlmostEqual(knn["fold_std_accuracy"], 0.125)

    def test_intervals_come_from_the_bootstrap(self):
        knn = self.row("knn")
        self.assertEqual((knn["random_ci_low"], knn["random_ci_high"]), (1.0, 1.0))  # nothing wrong: no spread
        y = ["P01"] * 40
        expected = bootstrap_accuracy_ci(y, ["P02"] * 5 + ["P01"] * 35, n_boot=500, seed=42)
        self.assertLessEqual(knn["unseen_ci_low"], knn["unseen_accuracy"])
        self.assertGreaterEqual(knn["unseen_ci_high"], knn["unseen_accuracy"])
        self.assertAlmostEqual(knn["unseen_ci_high"] - knn["unseen_ci_low"],
                               expected["ci_high"] - expected["ci_low"], delta=0.08)

    def test_a_run_without_folds_has_empty_unseen_columns(self):
        new = self.row("my_new_run")
        self.assertAlmostEqual(new["random_accuracy"], 1.0)
        for column in ("unseen_accuracy", "unseen_ci_low", "fold_mean_accuracy", "drop", "n_folds"):
            self.assertTrue(pd.isna(new[column]), column)

    def test_error_rates_only_for_speech_to_text(self):
        self.assertAlmostEqual(self.row("whisper_small", "l2arctic")["wer"], 0.1)
        self.assertAlmostEqual(self.row("whisper_small", "l2arctic")["cer"], 0.04)
        self.assertTrue(pd.isna(self.row("knn")["wer"]))

    def test_files_are_written(self):
        results = self.root / "results"
        saved = pd.read_csv(results / "all_results.csv")
        self.assertEqual(len(saved), 4)
        self.assertAlmostEqual(saved.loc[saved["run"] == "knn", "drop"].iloc[0], 0.125)
        self.assertTrue((results / "per_speaker_fsc.csv").exists())
        self.assertTrue((results / "per_speaker_l2arctic.csv").exists())
        image = self.root / "images" / "all_results_table.png"
        self.assertEqual(image.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
        self.assertLess(image.stat().st_size, 1_000_000)

    def test_per_speaker_table(self):
        """Every run with folds gives one row per speaker; knn's first five speakers score 3/4."""
        table = pd.read_csv(self.root / "results" / "per_speaker_fsc.csv")
        self.assertEqual(sorted(set(table["run"])), ["knn", "w2v2_15ep_noise"])  # my_new_run has no folds
        knn = table[table["run"] == "knn"].set_index("speaker_id")
        self.assertEqual(len(knn), 10)
        self.assertEqual(list(knn.loc[SPEAKERS[:5], "accuracy"]), [0.75] * 5)
        self.assertEqual(list(knn.loc[SPEAKERS[5:], "accuracy"]), [1.0] * 5)
        self.assertEqual(int(knn["n"].sum()), 40)

    def test_one_dataset_only(self):
        table = rt.build_table("l2arctic", self.cfg, n_boot=100)
        self.assertEqual(list(table["run"]), ["whisper_small"])

    def test_display_table(self):
        shown = rt.display_table(self.table)
        first = shown.iloc[0]
        self.assertEqual(first["Dataset"], "TenVoices-FSC")
        self.assertEqual(first["Model"], "MFCC + k-NN")
        self.assertTrue(first["Seen speakers: accuracy % [95% CI]"].startswith("100.0"))
        self.assertTrue(first["Unseen speakers: accuracy % [95% CI]"].startswith("87.5  ["))
        self.assertEqual(first["Drop (points)"], "+12.5")
        self.assertEqual(shown.iloc[2]["Unseen speakers: accuracy % [95% CI]"], "–")
        self.assertEqual(shown.iloc[3]["WER %"], "10.0")


class TestEmpty(unittest.TestCase):
    def test_no_runs_gives_an_empty_table_and_still_draws(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = copy.deepcopy(load_config())
            cfg["paths"].update(results=str(Path(tmp) / "results"), images=str(Path(tmp) / "images"))
            table = rt.write_all(cfg=cfg, n_boot=10)
            self.assertTrue(table.empty)
            self.assertEqual(list(table.columns), rt.COLUMNS)
            self.assertTrue((Path(tmp) / "images" / "all_results_table.png").exists())


if __name__ == "__main__":
    unittest.main()
