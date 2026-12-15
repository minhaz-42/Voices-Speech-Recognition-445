"""Tests for app.py (the Earshot demo website), with synthetic audio and a small saved SVM."""

import io
import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf

import app
from support.inference import WhisperRecognizer, load_recognizer
from tests.test_inference import PITCHES, save_classical_model, tone


def mic_clip(sample_rate=48000, speech_s=1.0, pad_s=0.3):
    """int16 audio as a microphone gives it: silence, a tone, silence."""
    t = np.arange(int(speech_s * sample_rate)) / sample_rate
    wave = 0.3 * np.sin(2 * np.pi * 440.0 * t)
    pad = np.zeros(int(pad_s * sample_rate))
    return (np.concatenate([pad, wave, pad]) * 32767).astype(np.int16)


def wav_bytes(samples, sample_rate):
    """The clip as the bytes of a WAV file, as the page sends it."""
    buffer = io.BytesIO()
    sf.write(buffer, samples, sample_rate, format="WAV")
    return buffer.getvalue()


class FakeTranscriber:
    """Stands in for Whisper: fixed English text, and a fixed translation with its language."""

    def __call__(self, clips):
        return ["Turn the lights on." for _ in clips]

    def translate(self, clip):
        return "Stop the music.", "es"

    def detect(self, clip):
        return "es", 0.91


class TestProcessAudio(unittest.TestCase):
    def test_empty_audio_gives_message(self):
        processed, facts = app.process_audio(np.zeros(0, dtype=np.int16), 16000)
        self.assertIsNone(processed)
        self.assertIn("No audio", facts["message"])

    def test_microphone_clip_is_processed(self):
        processed, facts = app.process_audio(mic_clip(), 48000)
        self.assertEqual(processed.dtype, np.float32)
        self.assertEqual(facts["sample_rate"], 16000)
        self.assertAlmostEqual(facts["speech_s"], 1.2, delta=0.1)  # 1 s tone + 0.1 s margins, not padded
        self.assertEqual(facts["input_khz"], 48.0)
        self.assertAlmostEqual(facts["input_s"], 1.6, delta=0.01)
        self.assertLessEqual(facts["peak_dbfs"], 0.0)

    def test_stereo_clip_is_processed(self):
        clip = mic_clip(44100)
        processed, facts = app.process_audio(np.stack([clip, clip], axis=1), 44100)
        self.assertEqual(processed.ndim, 1)
        self.assertEqual(facts["sample_rate"], 16000)

    def test_too_long_clip_gives_message(self):
        processed, facts = app.process_audio(mic_clip(16000, speech_s=7.0), 16000)
        self.assertIsNone(processed)
        self.assertIn("6 s", facts["message"])

    def test_silent_clip_gives_message(self):
        processed, facts = app.process_audio(np.zeros(16000, dtype=np.int16), 16000)
        self.assertIsNone(processed)
        self.assertIn("silent", facts["message"])

    def test_signal_views_fit_the_page(self):
        processed, facts = app.process_audio(mic_clip(speech_s=3.0), 48000)
        views = app.signal_views(processed, 16000, columns=100)
        self.assertEqual(len(views["waveform"]), 100)
        self.assertTrue(all(low <= high for low, high in views["waveform"]))
        self.assertEqual(len(views["logmel"]), 40)            # n_mels of the config
        self.assertEqual(len(views["mfcc"]), 12)              # 13 coefficients without the first
        self.assertEqual(len(views["logmel"][0]), 100)
        flat = [v for row in views["logmel"] + views["mfcc"] for v in row]
        self.assertTrue(0 <= min(flat) and max(flat) <= 255)
        self.assertAlmostEqual(views["seconds"], facts["speech_s"], delta=0.01)

    def test_read_audio_bytes(self):
        samples, rate = app.read_audio_bytes(wav_bytes(mic_clip(22050), 22050))
        self.assertEqual(rate, 22050)
        self.assertEqual(samples.size, mic_clip(22050).size)
        with self.assertRaises(ValueError):
            app.read_audio_bytes(b"this is not audio")


class TestPhrasesAndResults(unittest.TestCase):
    def test_phrase_table_has_the_50_commands(self):
        rows = app.phrase_table()
        self.assertEqual(len(rows), 50)
        self.assertEqual(rows[0]["phrase_id"], "FSC01")
        self.assertIn("category", rows[0])
        self.assertEqual(len(app.phrase_texts()), 50)

    def test_run_label(self):
        self.assertEqual(app.run_label("svm")["stage_name"], "Traditional ML")
        self.assertIn("sound features", app.run_label("svm")["plain"])
        self.assertEqual(app.run_label("whisper_small")["stage"], 4)
        self.assertEqual(app.run_label("something_new")["name"], "something_new")
        self.assertEqual(app.run_of("outputs/models/w2v2_15ep/fsc/fold5"), "w2v2_15ep")
        self.assertEqual(app.run_of("outputs/models/svm/fsc/random.joblib"), "svm")

    def test_results_overview_reads_the_result_files(self):
        rows = app.results_overview()
        measured = [r["unseen"] for r in rows if r["unseen"] is not None]
        self.assertEqual(measured, sorted(measured, reverse=True))  # best first
        for row in rows:
            self.assertIn("name", row)
            for value in (row["unseen"], row["random"]):
                self.assertTrue(value is None or 0.0 <= value <= 1.0)

    def test_results_overview_without_results_is_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(app.results_overview(results=tmp), [])


class TestRecognise(unittest.TestCase):
    """The demo with a small SVM saved like support.classical does (see tests/test_inference.py)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.model_path = Path(cls.tmp.name) / "svm.joblib"
        save_classical_model(cls.model_path)
        cls.recognizer = load_recognizer(cls.model_path)
        cls.texts = {"P01": "low tone", "P02": "middle tone", "P03": "high tone"}
        cls.clip = (tone(PITCHES["P02"], sr=48000) * 32767).astype(np.int16)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def whisper(self):
        phrases = [{"phrase_id": p["phrase_id"], "text": p["text"]} for p in app.phrase_table()]
        return WhisperRecognizer(phrases, transcriber=FakeTranscriber())

    def test_top_phrases(self):
        top = app.recognise(self.clip, 48000, self.recognizer, self.texts, k=3)
        self.assertEqual(len(top), 3)
        self.assertEqual((top[0]["phrase_id"], top[0]["text"]), ("P02", "middle tone"))
        self.assertEqual(app.recognise(np.zeros(0), 16000, self.recognizer), [])

    def test_load_model(self):
        recognizer, status = app.load_model(self.model_path)
        self.assertIsNotNone(recognizer)
        self.assertIn("svm.joblib", status)
        missing, status = app.load_model(Path(self.tmp.name) / "missing.joblib")
        self.assertIsNone(missing)
        self.assertIn("No model", status)

    def test_analyse_with_a_model_only(self):
        out = app.analyse(self.clip, 48000, [("svm", self.recognizer)])
        self.assertTrue(out["ok"])
        self.assertIsNone(out["whisper"])
        self.assertEqual(out["verdict"]["source"], "svm")
        self.assertEqual(out["verdict"]["phrase_id"], "P02")
        self.assertTrue(out["models"][0]["agrees"])
        self.assertEqual(out["models"][0]["name"], "SVM")
        self.assertIn("waveform", out["signal"])

    def test_analyse_with_whisper_leads_the_verdict(self):
        out = app.analyse(self.clip, 48000, [("svm", self.recognizer)], self.whisper())
        self.assertEqual(out["whisper"]["transcript"], "Turn the lights on.")
        self.assertEqual(out["whisper"]["language"], "en")
        self.assertEqual(out["verdict"]["source"], "whisper_small")
        self.assertEqual(out["verdict"]["phrase_id"], "FSC41")
        self.assertEqual(out["verdict"]["category"], "activate")
        self.assertFalse(out["verdict"]["rejected"])
        self.assertFalse(out["verdict"]["guess"])
        self.assertFalse(out["models"][0]["agrees"])  # the toy SVM only knows P01-P03
        # the language Whisper hears is reported next to the transcript, with how sure it is
        self.assertEqual((out["whisper"]["spoken_language"], out["whisper"]["spoken_language_name"]), ("es", "Spanish"))
        self.assertAlmostEqual(out["whisper"]["spoken_probability"], 0.91)

    def test_analyse_always_names_a_command(self):
        class FarAway(FakeTranscriber):   # a transcript that is far from all 50 commands
            def __call__(self, clips):
                return ["we choose to go to the moon in this decade"] * len(clips)

        phrases = [{"phrase_id": p["phrase_id"], "text": p["text"]} for p in app.phrase_table()]
        out = app.analyse(self.clip, 48000, [("svm", self.recognizer)], WhisperRecognizer(phrases, transcriber=FarAway()))
        self.assertTrue(out["whisper"]["rejected"])
        self.assertTrue(out["verdict"]["guess"])                      # shown as the closest command
        self.assertTrue(out["verdict"]["phrase_id"].startswith("FSC"))
        self.assertIn("text", out["verdict"])

    def test_analyse_any_language_translates(self):
        out = app.analyse(self.clip, 48000, [], self.whisper(), translate=True)
        self.assertTrue(out["translate"])
        self.assertEqual(out["whisper"]["transcript"], "Stop the music.")
        self.assertEqual(out["whisper"]["language"], "es")
        self.assertEqual(out["whisper"]["language_name"], "Spanish")
        self.assertEqual(out["verdict"]["phrase_id"], "FSC23")

    def test_analyse_refuses_a_silent_clip(self):
        out = app.analyse(np.zeros(16000, dtype=np.int16), 16000, [("svm", self.recognizer)])
        self.assertFalse(out["ok"])
        self.assertIn("silent", out["message"])

    def test_check_files_records_each_model(self):
        wav = Path(self.tmp.name) / "p03.wav"
        sf.write(wav, tone(PITCHES["P03"], sr=44100), 44100)
        table = app.check_files([str(wav)], [str(self.model_path)], expect=["P03"])
        self.assertEqual(len(table), 1)
        row = table.iloc[0]
        self.assertEqual(row["file"], "p03.wav")
        self.assertEqual(row["phrase_id"], "P03")
        self.assertTrue(row["correct"])
        with self.assertRaises(ValueError):
            app.check_files([str(wav)], [str(Path(self.tmp.name) / "missing.joblib")])

    def test_check_files_handles_clips_that_are_not_commands(self):
        wav = Path(self.tmp.name) / "speech.wav"
        sf.write(wav, tone(PITCHES["P02"], sr=22050), 22050)
        phrases = [{"phrase_id": p["phrase_id"], "text": p["text"]} for p in app.phrase_table()]

        class Rejecting(FakeTranscriber):   # a transcript that is far from all 50 commands
            def __call__(self, clips):
                return ["we choose to go to the moon in this decade"] * len(clips)

        from unittest import mock

        whisper = WhisperRecognizer(phrases, transcriber=Rejecting())
        with mock.patch("support.inference.WhisperRecognizer", return_value=whisper):
            table = app.check_files([str(wav)], [str(self.model_path)], expect=[app.NOT_A_COMMAND], use_whisper=True)
        by_recogniser = {row["recognizer"]: row for _, row in table.iterrows()}
        self.assertTrue(by_recogniser["whisper_small"]["rejected"])
        self.assertTrue(by_recogniser["whisper_small"]["correct"])    # it said "not a command"
        saved = table[table["recognizer"] != "whisper_small"].iloc[0]
        self.assertEqual(saved["correct"], "")                        # a saved model cannot say that

    def test_sample_clips_lists_only_files_that_exist(self):
        folder = Path(self.tmp.name) / "real"
        folder.mkdir()
        sf.write(folder / "Voice 1 - a.wav", tone(PITCHES["P01"], sr=22050), 22050)
        (folder / "clips.csv").write_text("file,voice,spoken,expected,kind,licence\n"
                                          "Voice 1 - a.wav,\"Woman, native speaker\",low tone,P01,,CC BY-NC 4.0\n"
                                          "missing.wav,Nobody,nothing,P02,music,\n", encoding="utf-8")
        found, clips = app.sample_clips(folder)
        self.assertEqual(found, folder)
        self.assertEqual([c["file"] for c in clips], ["Voice 1 - a.wav"])
        self.assertEqual((clips[0]["voice"], clips[0]["kind"]), ("Woman, native speaker", "command"))
        self.assertEqual(app.sample_clips(Path(self.tmp.name) / "nothing here"), (None, []))
        # a clip marked show = no stays in the list for the check but is not offered on the page
        sf.write(folder / "hidden.wav", tone(PITCHES["P02"], sr=22050), 22050)
        (folder / "clips.csv").write_text("file,voice,expected,show\nVoice 1 - a.wav,A,P01,yes\nhidden.wav,B,P02,no\n",
                                          encoding="utf-8")
        self.assertEqual([c["file"] for c in app.sample_clips(folder)[1]], ["Voice 1 - a.wav"])

    def test_check_list_keeps_the_voice_and_language(self):
        folder = Path(self.tmp.name) / "voices"
        folder.mkdir()
        sf.write(folder / "a.wav", tone(PITCHES["P01"], sr=22050), 22050)
        (folder / "clips.csv").write_text("file,voice,language,mode,spoken,expected\n"
                                          "a.wav,Test voice,English (US),english,low tone,P01\n", encoding="utf-8")
        table = app.check_list(folder / "clips.csv", [str(self.model_path)])
        row = table.iloc[0]
        self.assertEqual((row["voice"], row["language"], row["phrase_id"]), ("Test voice", "English (US)", "P01"))
        self.assertTrue(row["correct"])


class TestWebsite(unittest.TestCase):
    """The pages and the two API routes, through FastAPI's test client."""

    @classmethod
    def setUpClass(cls):
        from fastapi.testclient import TestClient

        cls.tmp = tempfile.TemporaryDirectory()
        model_path = Path(cls.tmp.name) / "svm.joblib"
        save_classical_model(model_path)
        phrases = [{"phrase_id": p["phrase_id"], "text": p["text"]} for p in app.phrase_table()]
        whisper = WhisperRecognizer(phrases, transcriber=FakeTranscriber())
        samples = Path(cls.tmp.name) / "samples"
        samples.mkdir()
        sf.write(samples / "Voice 1 - high tone.wav", tone(PITCHES["P02"], sr=22050), 22050)
        (samples / "clips.csv").write_text("file,voice,spoken,expected\nVoice 1 - high tone.wav,Test voice,high tone,P02\n",
                                           encoding="utf-8")
        (samples / "secret.txt").write_text("not a listed clip", encoding="utf-8")
        cls.client = TestClient(app.build_app(recognizers=[("svm", load_recognizer(model_path))], whisper=whisper,
                                              samples=samples))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_page_and_its_files_are_served(self):
        page = self.client.get("/")
        self.assertEqual(page.status_code, 200)
        self.assertIn(app.APP_NAME, page.text)
        for file in ("styles.css", "app.js", "fonts/jakarta.woff2", "fonts/inter.woff2"):
            self.assertEqual(self.client.get(f"/static/{file}").status_code, 200, file)

    def test_meta(self):
        meta = self.client.get("/api/meta").json()
        self.assertEqual(meta["name"], app.APP_NAME)
        self.assertEqual(len(meta["phrases"]), 50)
        self.assertEqual([m["run"] for m in meta["models"]], ["svm"])
        self.assertEqual(meta["whisper"]["status"], "ready")
        self.assertIsInstance(meta["results"], list)

    def test_test_clips_are_listed_and_served(self):
        samples = self.client.get("/api/meta").json()["samples"]
        self.assertEqual([s["file"] for s in samples], ["Voice 1 - high tone.wav"])
        clip = self.client.get("/samples/Voice%201%20-%20high%20tone.wav")
        self.assertEqual(clip.status_code, 200)
        out = self.client.post("/api/analyse", content=clip.content).json()
        self.assertEqual(out["models"][0]["top"][0]["phrase_id"], "P02")
        for other in ("secret.txt", "clips.csv", "nothing.wav"):     # only the clips of clips.csv are served
            self.assertEqual(self.client.get(f"/samples/{other}").status_code, 404, other)

    def test_analyse_a_clip(self):
        clip = (tone(PITCHES["P02"], sr=22050) * 32767).astype(np.int16)
        out = self.client.post("/api/analyse", content=wav_bytes(clip, 22050)).json()
        self.assertTrue(out["ok"])
        self.assertEqual(out["verdict"]["phrase_id"], "FSC41")
        self.assertEqual(out["models"][0]["top"][0]["phrase_id"], "P02")
        translated = self.client.post("/api/analyse?translate=1", content=wav_bytes(clip, 22050)).json()
        self.assertEqual(translated["verdict"]["phrase_id"], "FSC23")
        self.assertEqual(translated["whisper"]["language_name"], "Spanish")

    def test_bad_uploads_are_refused_with_a_message(self):
        self.assertEqual(self.client.post("/api/analyse", content=b"").status_code, 400)
        out = self.client.post("/api/analyse", content=b"not audio at all").json()
        self.assertFalse(out["ok"])
        self.assertIn("not audio", out["message"])

    def test_build_app_without_models(self):
        from fastapi.testclient import TestClient

        meta = TestClient(app.build_app(model_paths=[], samples="")).get("/api/meta").json()
        self.assertEqual(meta["models"], [])
        self.assertEqual(meta["samples"], [])
        self.assertEqual(meta["whisper"]["status"], "off")


if __name__ == "__main__":
    unittest.main()
