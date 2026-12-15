"""Tests for support/report.py: placeholders and tables filled from fake result files."""

import copy
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from support import report as rp
from support.config import load_config
from support.evaluate import FOLD_NAMES, results_root, run_dir, save_run
from support.results_table import write_all

LABELS = ["P01", "P02"]


def predictions(split: str, n: int, n_correct: int, first: int = 0) -> pd.DataFrame:
    """``n`` clips of which the first ``n_correct`` are right."""
    rows = []
    for i in range(n):
        label = LABELS[i % 2]
        rows.append({"utt_id": f"{split}_{first + i:03d}", "speaker_id": f"spk{(first + i) // 10:02d}", "label": label,
                     "pred": label if i < n_correct else LABELS[(i + 1) % 2]})
    return pd.DataFrame(rows)


def fake_run(random_correct: int, fold_correct: list[int]) -> dict[str, pd.DataFrame]:
    """A random split of 20 clips and 5 folds of 20 clips each."""
    preds = {"random": predictions("random", 20, random_correct)}
    for k, (name, n) in enumerate(zip(FOLD_NAMES, fold_correct)):
        preds[name] = predictions("fold", 20, n, first=20 * k)
    return preds


class TestReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        tmp = Path(cls.tmp.name)
        cfg = copy.deepcopy(load_config())
        cfg["paths"].update(results=str(tmp / "results"), images=str(tmp / "images"))
        cfg["result_folders"] = {}
        phrases = pd.DataFrame({"phrase_id": LABELS, "category": ["activate", "increase"],
                                "text": ["lamp on", "volume up"]})
        phrases.to_csv(tmp / "phrases.csv", index=False)
        for dataset in cfg["datasets"]:
            cfg["datasets"][dataset].update(phrases=str(tmp / "phrases.csv"), subset=str(tmp / "missing.csv"))
        # svm: 16/20 seen, 30/100 unseen. w2v2_15ep_noise: 20/20 seen, 90/100 unseen.
        save_run("svm", "fsc", fake_run(16, [6, 6, 6, 6, 6]), LABELS, cfg=cfg)
        save_run("w2v2_15ep_noise", "fsc", fake_run(20, [20, 18, 18, 18, 16]), LABELS, cfg=cfg)
        save_run("whisper_small", "l2arctic", fake_run(20, [20] * 5), LABELS,
                 extra={"error_rates_pooled_folds": {"wer": 0.1, "cer": 0.04}}, cfg=cfg)
        folder = run_dir("whisper_small", "l2arctic", cfg)
        pd.DataFrame({"l1": ["Hindi", "Vietnamese"], "n": [100, 100], "wer": [0.04, 0.168], "cer": [0.02, 0.1],
                      "accuracy": [1.0, 0.99]}).to_csv(folder / "wer_per_l1.csv", index=False)
        pd.DataFrame({"speaker_id": ["A", "B", "C"], "n": 50, "wer": [0.04, 0.08, 0.2]}).to_csv(
            folder / "wer_per_speaker.csv", index=False)
        root = results_root("svm", cfg)
        (root / "noise").mkdir(parents=True)
        pd.DataFrame([{"run": "w2v2_15ep_noise", "dataset": "fsc", "protocol": "folds", "snr_db": snr, "n": 100,
                       "accuracy": acc, "macro_f1": acc} for snr, acc in (("clean", 0.9), ("10", 0.8), ("5", 0.7))]
                     ).to_csv(root / "noise" / "w2v2_15ep_noise_fsc.csv", index=False)
        pd.DataFrame([{"run": "svm", "dataset": "fsc", "split_model": "random", "device": "cpu",
                       "mean_ms_per_clip": 12.34, "median_ms_per_clip": 12.0, "repeats": 5, "model_size_mb": 75.7}]
                     ).to_csv(root / "benchmark_fsc.csv", index=False)
        pd.DataFrame([
            {"hypothesis": "H1", "dataset": "fsc", "runs": "w2v2_15ep_noise vs svm", "p_value": 1e-12, "effect": 0.6,
             "verdict": "pass"},
            {"hypothesis": "H2", "dataset": "fsc", "runs": "svm vs w2v2_15ep_noise", "p_value": None, "effect": -0.033,
             "verdict": "fail"},
            {"hypothesis": "H4", "dataset": "l2arctic", "runs": "w2v2_3ep · w2v2_8ep_noise · w2v2_15ep_noise",
             "p_value": None, "effect": None, "verdict": "not yet computable"},
            {"hypothesis": "H5", "dataset": "l2arctic vs fsc", "runs": "whisper_small", "p_value": 0.0123,
             "effect": 0.042, "verdict": "pass"},
        ]).to_csv(root / "hypotheses.csv", index=False)
        from support.error_analysis import run_error_analysis

        run_error_analysis("svm", "fsc", cfg)
        write_all(cfg=cfg, n_boot=200)
        cls.cfg, cls.root = cfg, tmp
        cls.values = rp.collect_values(cfg)
        cls.tables = rp.collect_tables(cfg)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def value(self, key):
        return self.values[key][0]

    def test_course_header_comes_from_the_config(self):
        cfg = {"course": {"code": "ABC123", "section": 2, "group": None, "instructor": ""},
               "team": [{"slot": "M1", "student_id": 1234567890}, {"slot": "M2", "student_id": None}]}
        values = rp.course_values(cfg)
        self.assertEqual(values["course:code"][0], "ABC123")
        self.assertEqual(values["course:section"][0], "2")
        self.assertEqual(values["member:m1:id"][0], "1234567890")
        self.assertNotIn("course:group", values)        # not filled in yet: the report shows TBD
        self.assertNotIn("member:m2:id", values)

    def test_voice_check_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "demo_voices"
            folder.mkdir()
            pd.DataFrame({"file": ["a.wav", "a.wav", "b.wav", "b.wav", "c.wav", "c.wav"],
                          "mode": ["english"] * 4 + ["any"] * 2,
                          "recognizer": ["whisper_small", "random_forest"] * 3,
                          "correct": [True, False, True, True, False, False]}).to_csv(folder / "voices.csv", index=False)
            values = rp.voice_check_values(Path(tmp))
            self.assertEqual(values["voices:english:whisper_small"][0], "2/2")
            self.assertEqual(values["voices:english:random_forest"][0], "1/2")
            self.assertEqual(values["voices:any:whisper_small"][0], "0/1")
            self.assertEqual((values["voices:english:n"][0], values["voices:any:n"][0]), ("2", "1"))
            self.assertEqual(rp.voice_check_values(Path(tmp) / "nothing"), {})

    def test_real_voice_check_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "demo_voices"
            folder.mkdir()
            pd.DataFrame({"file": ["a.wav", "a.wav", "b.wav", "b.wav", "c.mp4", "c.mp4"],
                          "mode": ["english"] * 6, "kind": ["command"] * 4 + ["video"] * 2,
                          "recognizer": ["whisper_small", "w2v2_15ep"] * 3,
                          "correct": [True, False, True, True, True, ""]}).to_csv(folder / "real_voices.csv", index=False)
            values = rp.voice_check_values(Path(tmp))
            self.assertEqual(values["real:command:n"][0], "2")
            self.assertEqual(values["real:command:whisper_small"][0], "2/2")
            self.assertEqual(values["real:command:w2v2_15ep"][0], "1/2")
            self.assertEqual(values["real:other:whisper_small"][0], "1/1")
            self.assertNotIn("real:other:w2v2_15ep", values)        # a saved model cannot say "not a command"
            self.assertNotIn("voices:english:whisper_small", values)  # the real voices have their own keys

    def test_training_values(self):
        """Three folds of an 8-epoch run: kept epochs 8, 7 and 1; last training losses 2.0, 3.0, 4.0."""
        curve = lambda last: [{"epoch": e, "train_loss": 5.0} for e in range(1, 8)] + [{"epoch": 8, "train_loss": last}]  # noqa: E731
        summary = {"splits": {"random": {"best_epoch": 8, "curve": curve(1.0)},
                              "fold1": {"best_epoch": 8, "curve": curve(2.0)},
                              "fold2": {"best_epoch": 7, "curve": curve(3.0)},
                              "fold3": {"best_epoch": 1, "curve": curve(4.0)}}}
        values = rp.training_values("w2v2_8ep_noise", "fsc", summary, "x.json")
        self.assertEqual(values["fsc:w2v2_8ep_noise:final_loss"][0], "3.00")
        self.assertEqual(values["fsc:w2v2_8ep_noise:late_folds"][0], "2 of 3")
        self.assertEqual(values["fsc:w2v2_8ep_noise:stuck_folds"][0], "1 of 3")
        self.assertEqual(rp.training_values("svm", "fsc", {"splits": {"fold1": {"params": {}}}}, "x.json"), {})

    def test_clean_audio_cost_of_noise_training(self):
        values = {"fsc:noise:w2v2_15ep_noise:clean": ("88.5%", "a.csv"), "fsc:noise:w2v2_15ep:clean": ("92.8%", "b.csv")}
        self.assertEqual(rp.noise_cost_values(values)["fsc:noise:clean_loss"][0], "4.3")
        self.assertEqual(rp.noise_cost_values({}), {})

    def test_formatting(self):
        self.assertEqual(rp._points(-0.073), "−7.3")
        self.assertEqual(rp._points(0.115), "+11.5")
        self.assertEqual(rp._p_value(0.00002), "< 0.001")
        self.assertEqual(rp._p_value(0.0569), "0.057")

    def test_accuracies_come_from_the_runs(self):
        self.assertEqual(self.value("fsc:svm:unseen:accuracy"), "30.0%")
        self.assertEqual(self.value("fsc:w2v2_15ep_noise:random:accuracy"), "100.0%")
        self.assertTrue(self.values["fsc:svm:unseen:accuracy"][1].endswith("svm/fsc/summary.json"))

    def test_drop_fold_spread_and_interval(self):
        """svm: 0.80 seen − 0.30 unseen = +50.0 points; folds 20, 18, 18, 18, 16 of 20: mean 90%, SD 7.1."""
        self.assertEqual(self.value("fsc:svm:drop"), "+50.0")
        self.assertEqual(self.value("fsc:w2v2_15ep_noise:drop"), "+10.0")
        self.assertEqual(self.value("fsc:w2v2_15ep_noise:fold_mean"), "90.0%")
        self.assertEqual(self.value("fsc:w2v2_15ep_noise:fold_std"), "7.1")
        low, high = self.value("fsc:svm:unseen:ci").rstrip("%").split("–")
        self.assertLess(float(low), 30.0)
        self.assertGreater(float(high), 30.0)
        self.assertEqual(self.value("fsc:w2v2_15ep_noise:random:ci"), "100.0–100.0%")

    def test_hypotheses(self):
        self.assertEqual(self.value("h1:fsc:verdict"), "holds")
        self.assertEqual(self.value("h1:fsc:p"), "< 0.001")
        self.assertEqual(self.value("h1:fsc:effect"), "+60.0")
        self.assertEqual(self.value("h1:fsc:best"), "SVM")
        self.assertEqual(self.value("h2:fsc:verdict"), "does not hold")
        self.assertEqual(self.value("h2:fsc:effect"), "−3.3")
        self.assertNotIn("h2:fsc:p", self.values)
        self.assertEqual(self.value("h4:l2arctic:verdict"), "not yet computable")
        self.assertEqual(self.value("h5:verdict"), "holds")
        self.assertEqual(self.value("h5:p"), "0.012")

    def test_whisper_speed_noise_and_errors(self):
        self.assertEqual(self.value("l2arctic:wer:whisper_small"), "10.0%")
        self.assertEqual(self.value("l2arctic:cer:whisper_small"), "4.0%")
        self.assertEqual(self.value("l2arctic:wer_l1:vietnamese"), "16.8%")
        self.assertEqual(self.value("l2arctic:wer_median"), "8.0%")
        self.assertEqual(self.value("l2arctic:wer_max"), "20.0%")
        self.assertEqual(self.value("fsc:ms:svm:cpu"), "12.3")
        self.assertEqual(self.value("fsc:size_mb:svm"), "76")
        self.assertEqual(self.value("fsc:noise:w2v2_15ep_noise:5"), "70.0%")
        self.assertEqual(self.value("errors:fsc:svm:n"), "70")
        self.assertEqual(self.value("errors:fsc:svm:same_category"), "0.0%")   # P01 and P02 differ in category

    def test_tables(self):
        results = self.tables["table:results:fsc"][0]
        self.assertIn("<th>Unseen %</th>", results)
        self.assertIn("<td>MFCC + SVM</td><td>80.0</td>", results)
        self.assertIn("<td>+50.0</td>", results)
        self.assertNotIn("Whisper", results)                       # that run is on the other dataset
        self.assertIn("Whisper small, zero-shot", self.tables["table:results:l2arctic"][0])
        hypotheses = self.tables["table:hypotheses"][0]
        self.assertIn("<td>H1</td><td>FSC</td>", hypotheses)
        self.assertIn("<td>−3.3</td><td>–</td><td>no</td>", hypotheses)
        self.assertIn("<td>pending</td>", hypotheses)
        self.assertIn("<td>H5</td><td>L2 vs FSC</td>", hypotheses)
        noise = self.tables["table:noise:fsc"][0]
        self.assertIn("<th>5 dB</th>", noise)
        self.assertIn("<td>wav2vec 2.0, 15 epochs + noise</td><td>90.0</td><td>80.0</td><td>70.0</td>", noise)
        self.assertIn("No noise test", self.tables["table:noise:l2arctic"][0])
        self.assertIn("<td>Vietnamese</td><td>100</td><td>16.8</td>", self.tables["table:wer_l1"][0])
        pairs = self.tables["table:pairs:fsc:svm"][0]
        self.assertIn("<td>lamp on</td><td>volume up</td>", pairs)

    def test_readme_results_block(self):
        cfg = dict(self.cfg, team=[{"slot": "M4", "name": "A One", "short": "Ann", "runs": ["svm"]}])
        block = rp.readme_results_markdown(cfg)
        self.assertIn("**TenVoices-FSC**", block)
        self.assertIn("| MFCC + SVM | M4 | **30.0%** (", block)
        self.assertIn("| 80.0% | +50.0 |", block)
        self.assertIn("**H2** ", block)
        self.assertIn("| **does not hold** |", block)
        self.assertIn("**Noise robustness, TenVoices-FSC**", block)
        self.assertIn("| wav2vec 2.0, 15 epochs + noise | 90.0% | 80.0% | 70.0% |", block)
        readme = self.root / "README.md"
        readme.write_text(f"# Title\n\n{rp.README_START}\nold numbers\n{rp.README_END}\n\nAfter.\n", encoding="utf-8")
        self.assertTrue(rp.update_readme(readme, cfg))
        text = readme.read_text(encoding="utf-8")
        self.assertNotIn("old numbers", text)
        self.assertTrue(text.startswith("# Title") and text.rstrip().endswith("After."))
        self.assertFalse(rp.update_readme(readme, cfg))                 # nothing changes the second time
        readme.write_text("no markers", encoding="utf-8")
        with self.assertRaises(ValueError):
            rp.update_readme(readme, cfg)

    def test_build_fills_the_template_and_lists_the_numbers(self):
        others = self.root / "sources"
        others.mkdir(exist_ok=True)
        (others / rp.TEMPLATE).write_text(
            "<p>SVM {{fsc:svm:unseen:accuracy}}, H1 {{h1:fsc:verdict}}, HuBERT {{fsc:hubert_15ep_noise:unseen:accuracy}}</p>"
            "{{table:results:fsc}}", encoding="utf-8")
        written, used = rp.build(self.cfg, sources=others, do_render=False)
        text = (others / rp.FILLED).read_text(encoding="utf-8")
        self.assertIn("SVM 30.0%, H1 holds, HuBERT TBD", text)
        self.assertIn('<table class="results">', text)
        self.assertEqual([p.name for p in written], [rp.FILLED, rp.NUMBERS])
        self.assertEqual([row["key"] for row in used if row["value"] == "TBD"], ["fsc:hubert_15ep_noise:unseen:accuracy"])
        numbers = (others / rp.NUMBERS).read_text(encoding="utf-8")
        self.assertIn("| `fsc:svm:unseen:accuracy` | 30.0% | `", numbers)
        self.assertIn("| `table:results:fsc` | (table) |", numbers)
        self.assertIn("| `fsc:hubert_15ep_noise:unseen:accuracy` | TBD | not measured yet |", numbers)

    def test_update_build_writes_its_own_files(self):
        sources = self.root / "sources_update"
        sources.mkdir(exist_ok=True)
        template, filled, pdf, numbers = rp.UPDATE
        (sources / template).write_text("<p>{{update:date}}: SVM {{fsc:svm:unseen:accuracy}}</p>{{table:update:fsc}}",
                                        encoding="utf-8")
        written, used = rp.build(self.cfg, sources=sources, do_render=False, update=True)
        text = (sources / filled).read_text(encoding="utf-8")
        self.assertIn(f"{rp.UPDATE_DATE}: SVM 30.0%", text)
        self.assertIn('<table class="results">', text)
        self.assertEqual([p.name for p in written], [filled, numbers])
        self.assertIn(f"`others/{pdf}`", (sources / numbers).read_text(encoding="utf-8"))
        self.assertIn("--update", (sources / numbers).read_text(encoding="utf-8"))

    def test_update_table_keeps_only_the_runs_of_the_update(self):
        table = pd.DataFrame([
            {"run": "svm", "model": "MFCC + SVM", "dataset": "fsc", "random_accuracy": 0.4, "unseen_accuracy": 0.3,
             "unseen_macro_f1": 0.29, "drop": 0.1},
            {"run": "knn", "model": "MFCC + k-NN", "dataset": "fsc", "random_accuracy": 0.2, "unseen_accuracy": 0.1,
             "unseen_macro_f1": 0.09, "drop": 0.1},
        ])
        html_table = rp.update_table_html(table, "fsc")
        self.assertIn("MFCC + SVM", html_table)
        self.assertNotIn("k-NN", html_table)             # k-NN was measured after the update

    def test_runs_named_by_placeholders(self):
        text = ("{{fsc:svm:unseen:accuracy}} {{fsc:noise:w2v2_15ep:5}} {{l2arctic:wer:whisper_small}} "
                "{{fsc:ms:random_forest:cpu}} {{l2arctic:wer_l1:hindi}} {{course:group}} {{table:update:fsc}}")
        self.assertEqual(rp.update_runs_used(text), {("fsc", "svm"), ("fsc", "w2v2_15ep"), ("l2arctic", "whisper_small"),
                                                     ("fsc", "random_forest")})

    def test_update_templates_use_only_runs_that_existed_at_the_update(self):
        for name in ("update_report.template.html", "update_slides.template.html"):
            path = rp.PROJECT_ROOT / rp.SOURCES / name
            if not path.exists():
                continue
            for dataset, run in rp.update_runs_used(path.read_text(encoding="utf-8")):
                if run in ("noise", "clean_loss"):
                    continue
                self.assertIn(run, rp.UPDATE_RUNS[dataset], f"{name} uses {dataset}:{run}, measured after the update")



if __name__ == "__main__":
    unittest.main()
