"""Tests for support/report_figures.py on fake result files."""

import copy
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from support import report_figures as rf
from support.config import load_config
from support.evaluate import FOLD_NAMES, results_root, run_dir, save_run
from support.results_table import write_all

PNG = b"\x89PNG\r\n\x1a\n"
LABELS = ["P01", "P02"]


def predictions(split: str, n_correct: int, first: int = 0, n: int = 20) -> pd.DataFrame:
    rows = []
    for i in range(n):
        label = LABELS[i % 2]
        rows.append({"utt_id": f"{split}_{first + i:03d}", "speaker_id": f"spk{(first + i) // 10:02d}", "label": label,
                     "pred": label if i < n_correct else LABELS[(i + 1) % 2]})
    return pd.DataFrame(rows)


def fake_run(n_correct: int) -> dict[str, pd.DataFrame]:
    preds = {"random": predictions("random", n_correct)}
    for k, name in enumerate(FOLD_NAMES):
        preds[name] = predictions("fold", n_correct, first=20 * k)
    return preds


def write_folds(folder: Path) -> None:
    """Five folds over ten speakers s0..s9: fold k tests s(2k-2), s(2k-1) and validates on s(2k mod 10)."""
    folder.mkdir(parents=True, exist_ok=True)
    rows = []
    for k in range(5):
        test = [f"s{2 * k}", f"s{2 * k + 1}"]
        val = f"s{(2 * k + 2) % 10}"
        train = [f"s{i}" for i in range(10) if f"s{i}" not in test + [val]]
        rows.append({"fold": f"fold{k + 1}", "test": ";".join(test), "val": val, "train": ";".join(train)})
    pd.DataFrame(rows).to_csv(folder / "folds.csv", index=False)


class TestFoldGrid(unittest.TestCase):
    def test_speakers_are_ordered_by_the_fold_that_tests_them(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = copy.deepcopy(load_config())
            cfg["paths"]["splits"] = str(Path(tmp) / "splits")
            cfg["datasets"]["fsc"]["subset"] = str(Path(tmp) / "missing.csv")
            write_folds(Path(tmp) / "splits" / "fsc")
            speakers, rows = rf.fold_grid(cfg, "fsc")
            self.assertEqual([s["speaker_id"] for s in speakers], [f"s{i}" for i in range(10)])
            self.assertEqual(len(rows), 5)
            for k, parts in enumerate(rows):            # every speaker has one part; two tested, one validates
                self.assertEqual(parts[2 * k:2 * k + 2], ["test", "test"])
                self.assertEqual(parts.count("val"), 1)
                self.assertEqual(parts.count("train"), 7)
            self.assertEqual([row.count("test") for row in zip(*rows)], [1] * 10)   # each speaker tested once

    def test_no_folds_file_gives_none(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = copy.deepcopy(load_config())
            cfg["paths"]["splits"] = str(Path(tmp) / "none")
            self.assertIsNone(rf.fold_grid(cfg, "fsc"))


class TestCurves(unittest.TestCase):
    def test_mean_curve_averages_the_folds(self):
        """Two folds: epoch 1 at 0.1 and 0.3 -> mean 0.2; epoch 2 at 0.5 and 0.9 -> mean 0.7."""
        summary = {"splits": {
            "random": {"curve": [{"epoch": 1, "val_accuracy": 1.0}]},          # the random split is not a fold
            "fold1": {"curve": [{"epoch": 1, "val_accuracy": 0.1}, {"epoch": 2, "val_accuracy": 0.5}]},
            "fold2": {"curve": [{"epoch": 1, "val_accuracy": 0.3}, {"epoch": 2, "val_accuracy": 0.9}]}}}
        curve = rf.mean_curve(summary)
        self.assertEqual(list(curve["epoch"]), [1, 2])
        self.assertEqual([round(v, 6) for v in curve["mean"]], [0.2, 0.7])
        self.assertEqual(list(curve["low"]), [0.1, 0.5])
        self.assertEqual(list(curve["high"]), [0.3, 0.9])

    def test_runs_without_curves_give_an_empty_table(self):
        self.assertTrue(rf.mean_curve({"splits": {"fold1": {"params": {"n_neighbors": 1}}}}).empty)
        self.assertTrue(rf.mean_curve({}).empty)


class TestDrawAll(unittest.TestCase):
    def make_cfg(self, tmp: Path) -> dict:
        cfg = copy.deepcopy(load_config())
        cfg["paths"].update(results=str(tmp / "results"), images=str(tmp / "images"), splits=str(tmp / "splits"))
        cfg["result_folders"] = {}
        for dataset in cfg["datasets"]:
            cfg["datasets"][dataset]["subset"] = str(tmp / "missing.csv")
        return cfg

    def test_every_figure_is_drawn(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            cfg = self.make_cfg(tmp)
            curve = [{"epoch": e, "train_loss": 4 - e, "val_loss": 4 - e, "val_accuracy": 0.3 * e} for e in (1, 2, 3)]
            save_run("svm", "fsc", fake_run(6), LABELS, cfg=cfg)
            save_run("w2v2_3ep", "fsc", fake_run(18), LABELS,
                     extra={"splits": {name: {"best_epoch": 3, "curve": curve} for name in FOLD_NAMES}}, cfg=cfg)
            save_run("whisper_small", "fsc", fake_run(20), LABELS, cfg=cfg)
            save_run("whisper_small", "l2arctic", fake_run(20), LABELS, cfg=cfg)
            for dataset, wer in (("fsc", [0.02, 0.04]), ("l2arctic", [0.08, 0.2])):
                pd.DataFrame({"speaker_id": ["spk00", "spk01"], "n": 50, "wer": wer}).to_csv(
                    run_dir("whisper_small", dataset, cfg) / "wer_per_speaker.csv", index=False)
            noise = results_root("svm", cfg) / "noise"
            noise.mkdir(parents=True)
            pd.DataFrame([{"run": "w2v2_15ep_noise", "dataset": "fsc", "protocol": protocol, "snr_db": snr, "n": 100,
                           "accuracy": acc, "macro_f1": acc}
                          for protocol in ("random", "folds") for snr, acc in (("clean", 0.9), ("10", 0.8), ("5", 0.7))]
                         ).to_csv(noise / "w2v2_15ep_noise_fsc.csv", index=False)
            pd.DataFrame({"utt_id": ["u"], "snr_db": ["5"]}).to_csv(noise / "w2v2_15ep_noise_fsc_predictions.csv",
                                                                     index=False)
            write_folds(tmp / "splits" / "fsc")
            write_all(cfg=cfg, n_boot=50)
            written = rf.draw_all(cfg)
            self.assertEqual(sorted(p.name for p in written),
                             ["learning_curves.png", "noise.png", "overview.png", "pipeline.png", "whisper_wer.png"])
            for path in written:
                self.assertEqual(path.parent, tmp / "images" / "report")
                self.assertEqual(path.read_bytes()[:8], PNG)
                self.assertLess(path.stat().st_size, 1_000_000)
            table = rf.noise_tables(cfg)["fsc"]                      # only the pooled folds, not the predictions file
            self.assertEqual(sorted(table["snr_db"]), ["10", "5", "clean"])
            self.assertEqual(sorted(rf.speaker_wer(cfg)["dataset"].unique()), ["fsc", "l2arctic"])

    def test_figures_without_inputs_are_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(rf.draw_all(self.make_cfg(Path(tmp))), [])


if __name__ == "__main__":
    unittest.main()
