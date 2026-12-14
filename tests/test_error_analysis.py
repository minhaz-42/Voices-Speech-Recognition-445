"""Tests for support/error_analysis.py with hand-made predictions."""

import copy
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from support import error_analysis as ea
from support.config import load_config
from support.evaluate import save_run

PHRASES = pd.DataFrame({
    "phrase_id": ["P01", "P02", "P03", "P04"],
    "category": ["activate", "activate", "deactivate", "increase"],
    "text": ["turn on the lamp", "switch on the lamp", "turn off the lamp", "volume up"],
})
SPEAKERS = pd.DataFrame({"speaker_id": ["S1", "S2"], "gender": ["female", "male"], "l1": ["Hindi", "Korean"]})

# 12 clips. Errors: P01 -> P02 three times, P02 -> P01 once, P03 -> P01 twice, P04 always right.
ROWS = [
    ("u01", "S1", "P01", "P02"), ("u02", "S1", "P01", "P02"), ("u03", "S2", "P01", "P02"), ("u04", "S2", "P01", "P01"),
    ("u05", "S1", "P02", "P01"), ("u06", "S1", "P02", "P02"), ("u07", "S2", "P02", "P02"),
    ("u08", "S1", "P03", "P01"), ("u09", "S2", "P03", "P01"), ("u10", "S2", "P03", "P03"),
    ("u11", "S1", "P04", "P04"), ("u12", "S2", "P04", "P04"),
]
PRED = pd.DataFrame(ROWS, columns=["utt_id", "speaker_id", "label", "pred"])


class TestWordsApart(unittest.TestCase):
    def test_word_edits(self):
        self.assertEqual(ea.words_apart("turn on the lamp", "turn on the lamp"), 0)
        self.assertEqual(ea.words_apart("turn on the lamp", "switch on the lamp"), 1)   # one word replaced
        self.assertEqual(ea.words_apart("turn on the lamp", "Turn off the lamp"), 1)    # case is ignored
        self.assertEqual(ea.words_apart("volume up", "turn on the lamp"), 4)            # 2 replaced + 2 added


class TestConfusedPairs(unittest.TestCase):
    def test_pairs_are_counted_and_ranked(self):
        """P01→P02 (3 of 4 clips), then P03→P01 (2 of 3), then P02→P01 (1 of 3)."""
        pairs = ea.confused_pairs(PRED["label"], PRED["pred"], PHRASES)
        self.assertEqual(list(zip(pairs["true_id"], pairs["pred_id"], pairs["count"])),
                         [("P01", "P02", 3), ("P03", "P01", 2), ("P02", "P01", 1)])
        self.assertEqual(list(pairs["rank"]), [1, 2, 3])
        first = pairs.iloc[0]
        self.assertEqual((first["true_text"], first["pred_text"]), ("turn on the lamp", "switch on the lamp"))
        self.assertEqual(first["true_n"], 4)
        self.assertAlmostEqual(first["share_of_true"], 0.75)
        self.assertEqual(first["reverse_count"], 1)          # P02 → P01 happened once
        self.assertEqual(list(pairs["same_category"]), [True, False, True])
        self.assertEqual(list(pairs["words_apart"]), [1, 1, 1])

    def test_top_limits_the_pairs_and_ties_follow_the_ids(self):
        y = ["A", "A", "B", "B", "C"]
        p = ["B", "C", "A", "C", "A"]                        # five different errors, one clip each
        pairs = ea.confused_pairs(y, p, top=3)
        self.assertEqual(list(zip(pairs["true_id"], pairs["pred_id"])), [("A", "B"), ("A", "C"), ("B", "A")])
        self.assertEqual(list(pairs["true_text"]), ["", "", ""])  # no phrase list: no texts

    def test_no_errors_and_empty_input(self):
        self.assertTrue(ea.confused_pairs(["A", "B"], ["A", "B"]).empty)
        with self.assertRaises(ValueError):
            ea.confused_pairs([], [])


class TestAnalyse(unittest.TestCase):
    def setUp(self):
        self.result = ea.analyse(PRED, PHRASES, SPEAKERS)

    def test_headline(self):
        self.assertEqual(self.result["n_errors"], 6)
        self.assertAlmostEqual(self.result["metrics"]["accuracy"], 0.5)

    def test_same_category_share(self):
        """6 errors: P01→P02 ×3 and P02→P01 ×1 stay in "activate" (4), P03→P01 ×2 leave it: 4/6."""
        self.assertAlmostEqual(self.result["same_category_share"], 4 / 6)
        one_category = PHRASES.assign(category="sentence")
        self.assertIsNone(ea.same_category_share(PRED["label"], PRED["pred"], one_category))

    def test_accuracy_per_category(self):
        """activate: 7 clips, 3 right; deactivate: 3 clips, 1 right; increase: 2 of 2."""
        table = self.result["categories"].set_index("group")
        self.assertEqual((table.loc["activate", "n"], table.loc["activate", "correct"]), (7, 3))
        self.assertAlmostEqual(table.loc["deactivate", "accuracy"], 1 / 3)
        self.assertAlmostEqual(table.loc["increase", "accuracy"], 1.0)

    def test_accuracy_per_speaker_and_first_language(self):
        """S1: 6 clips, 2 right (u06, u11); S2: 6 clips, 4 right."""
        speakers = self.result["speakers"].set_index("speaker_id")
        self.assertAlmostEqual(speakers.loc["S1", "accuracy"], 2 / 6)
        self.assertAlmostEqual(speakers.loc["S2", "accuracy"], 4 / 6)
        self.assertEqual(speakers.loc["S1", "l1"], "Hindi")
        l1 = self.result["l1"].set_index("group")
        self.assertAlmostEqual(l1.loc["Korean", "accuracy"], 4 / 6)

    def test_one_first_language_gives_no_l1_table(self):
        same = SPEAKERS.assign(l1="English")
        self.assertIsNone(ea.analyse(PRED, PHRASES, same)["l1"])
        self.assertIsNone(ea.analyse(PRED, PHRASES)["l1"])

    def test_table_has_every_section(self):
        table = ea.to_table(self.result)
        self.assertEqual(list(table.columns), ea.COLUMNS)
        self.assertEqual(table["section"].value_counts().to_dict(),
                         {"confused_pair": 3, "category": 3, "speaker": 2, "l1": 2})

    def test_markdown(self):
        text = ea.to_markdown("knn", "fsc", self.result)
        self.assertIn("12 clips, 6 wrong, accuracy 50.0%", text)
        self.assertIn("66.7% are another phrase of the **same category**", text)
        self.assertIn("| 1 | turn on the lamp (`P01`) | switch on the lamp (`P02`) | 3 | 3 of 4 | 1 | yes | 1 |", text)
        self.assertIn("## Accuracy per first language", text)
        self.assertLess(text.index("`S1`"), text.index("`S2`"))   # hardest speaker first


class TestRun(unittest.TestCase):
    def test_files_are_written_from_a_saved_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            cfg = copy.deepcopy(load_config())
            cfg["paths"].update(results=str(tmp / "results"), images=str(tmp / "images"))
            cfg["result_folders"] = {}
            PHRASES.to_csv(tmp / "phrases.csv", index=False)
            cfg["datasets"]["fsc"].update(phrases=str(tmp / "phrases.csv"), subset=str(tmp / "missing.csv"))
            folds = {"fold1": PRED[PRED["speaker_id"] == "S1"], "fold2": PRED[PRED["speaker_id"] == "S2"],
                     "random": PRED.assign(pred=PRED["label"])}   # the random split is not analysed
            save_run("knn", "fsc", folds, list(PHRASES["phrase_id"]), cfg=cfg)
            result = ea.run_error_analysis("knn", "fsc", cfg)
            self.assertEqual(result["n_errors"], 6)
            table = pd.read_csv(tmp / "results" / "errors" / "knn_fsc.csv")
            self.assertEqual(int(table.loc[table["section"] == "confused_pair", "count"].iloc[0]), 3)
            self.assertIn("accuracy 50.0%", (tmp / "results" / "errors" / "knn_fsc.md").read_text(encoding="utf-8"))

            save_run("only_random", "fsc", {"random": PRED}, list(PHRASES["phrase_id"]), cfg=cfg)
            with self.assertRaises(FileNotFoundError):
                ea.run_error_analysis("only_random", "fsc", cfg)


if __name__ == "__main__":
    unittest.main()
