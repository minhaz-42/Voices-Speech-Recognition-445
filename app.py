"""The live demo of the project (Speaker-Independent Spoken Phrase Recognition): a small website that shows which command it heard.

Speak one of the 50 TenVoices-FSC commands into the microphone, or upload a clip. The page
shows the detected command in large type, what each loaded model heard (zero-shot Whisper,
fine-tuned wav2vec 2.0, a traditional MFCC model) and whether they agree, the signal the
models receive after pre-processing (waveform, log-mel spectrogram, MFCCs), the accuracy of
every run in ``results/`` and the 50 commands. With "Any language", Whisper detects the
language and translates the speech to English before matching (demo only). When a folder of
test clips with a ``clips.csv`` is on this computer (real voices: ``outputs/real_voices``, see
``docs/sources/demo_video/get_real_voices.py``), the page offers them as "Try a real voice".

The pages are plain HTML, CSS and JavaScript in ``support/web/``; this file is the server.

Usage::

    python app.py [--model <saved model> ...] [--samples <folder>] [--no-whisper] [--device cpu] [--port 7860]
    python app.py --check a.wav b.wav --expect FSC41 FSC35 --model <model> [<model> ...] [--whisper] \
        [--translate] --out results/demo_voices/<name>.csv
    python app.py --check-list outputs/real_voices/clips.csv --whisper --out results/demo_voices/<name>.csv
"""

from __future__ import annotations

import argparse
import io
import tempfile
import threading
import time
from pathlib import Path
from typing import Any, Sequence

import numpy as np
from fastapi import Request  # at module level: the endpoint's annotation must be resolvable

from support.audio import peak_dbfs, preprocess
from support.config import PROJECT_ROOT, load_config
from support.dataset import load_labels

APP_NAME = "Spoken Phrase Recognition"
DATASET = "fsc"  # the demo recognises the 50 spoken commands of TenVoices-FSC
WEB_DIR = PROJECT_ROOT / "support" / "web"
TOP_K = 3
MAX_UPLOAD_BYTES = 20_000_000
SIGNAL_COLUMNS = 320  # time resolution of the waveform and spectrogram sent to the page

# Tried in order at start-up; the first fine-tuned model and the first traditional model that
# exist on this computer are loaded (models are not in git: docs/RUNS.md).
DEFAULT_NEURAL = ["outputs/models/w2v2_15ep_noise/fsc/random", "outputs/models/w2v2_15ep/fsc/random",
                  "outputs/models/w2v2_15ep/fsc/fold5", "outputs/models/w2v2_15ep_noise/fsc/fold5"]
DEFAULT_CLASSICAL = ["outputs/models/svm/fsc/random.joblib", "outputs/models/random_forest/fsc/random.joblib",
                     "outputs/models/knn/fsc/random.joblib"]

# run name -> (name, how it works, stage of the comparison)
RUN_LABELS = {
    "knn": ("k-NN", "MFCC features", 1),
    "svm": ("SVM", "MFCC features", 1),
    "random_forest": ("Random Forest", "MFCC features", 1),
    "xgboost": ("XGBoost", "MFCC features", 1),
    "w2v2_untrained": ("wav2vec 2.0", "classification head not trained", 2),
    "w2v2_probe": ("Linear probe", "frozen wav2vec 2.0", 2),
    "w2v2_3ep": ("wav2vec 2.0", "fine-tuned, 3 epochs", 3),
    "w2v2_8ep_noise": ("wav2vec 2.0", "fine-tuned, 8 epochs + noise", 3),
    "w2v2_15ep": ("wav2vec 2.0", "fine-tuned, 15 epochs", 3),
    "w2v2_15ep_noise": ("wav2vec 2.0", "fine-tuned, 15 epochs + noise", 3),
    "wavlm_15ep_noise": ("WavLM Base+", "fine-tuned, 15 epochs + noise", 3),
    "hubert_15ep_noise": ("HuBERT Base", "fine-tuned, 15 epochs + noise", 3),
    "whisper_small": ("Whisper small", "zero-shot speech-to-text", 4),
}
STAGES = {1: "Traditional ML", 2: "Baseline", 3: "Fine-tuned", 4: "Open vocabulary"}
# the same four stages in words for a visitor who has never heard of the models
STAGES_PLAIN = {1: "Classic model on hand-made sound features",
                2: "Pre-trained network, not yet taught the commands",
                3: "Network we trained on the 50 commands",
                4: "Speech-to-text AI, never trained on our data"}
# Folders of test clips offered on the page as "Try a real voice": the first one that has a clips.csv
DEFAULT_SAMPLES = ["outputs/real_voices", "outputs/demo_voices"]
NOT_A_COMMAND = "none"  # `expected` of a test clip that is not one of the 50 commands


def run_label(run: str) -> dict[str, Any]:
    """``{"run", "name", "detail", "stage", "stage_name", "plain"}`` for a run name (unknown runs keep their name)."""
    name, detail, stage = RUN_LABELS.get(run, (run, "", 0))
    return {"run": run, "name": name, "detail": detail, "stage": stage, "stage_name": STAGES.get(stage, ""),
            "plain": STAGES_PLAIN.get(stage, "")}


# ---------------------------------------------------------------- audio

def read_audio_bytes(data: bytes) -> tuple[np.ndarray, int]:
    """Decode an uploaded clip: WAV / FLAC / OGG directly, anything else (MP3, M4A, video) with ffmpeg."""
    import soundfile as sf

    try:
        samples, rate = sf.read(io.BytesIO(data), dtype="float32", always_2d=False)
        return samples, int(rate)
    except Exception:  # noqa: BLE001 - not a format soundfile reads: let ffmpeg try
        from support.inference import read_input

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "upload"
            path.write_bytes(data)
            try:
                return read_input(path)
            except Exception as err:  # noqa: BLE001
                raise ValueError("this file is not audio the demo can read (use WAV, FLAC, OGG or MP3)") from err


def process_audio(samples: np.ndarray, sample_rate: int,
                  audio_cfg: dict[str, Any] | None = None) -> tuple[np.ndarray | None, dict[str, Any]]:
    """Pre-process one clip exactly like the training data and describe it.

    Args:
        samples: Raw audio, int16 or float, mono or ``(frames, channels)``.
        sample_rate: Its sample rate.
        audio_cfg: The ``audio`` section of the config. Defaults to ``configs/config.yaml``.

    Returns:
        ``(processed, facts)``: the 16 kHz mono clip (silence trimmed, peak-normalised, not
        padded) and ``{"input_khz", "input_s", "speech_s", "peak_dbfs", "sample_rate"}``. For
        empty, silent or too long audio, ``processed`` is ``None`` and ``facts`` is
        ``{"message": why}``.
    """
    samples = np.asarray(samples)
    if samples.size == 0:
        return None, {"message": "No audio yet: record a command or upload a clip."}
    cfg = audio_cfg if audio_cfg is not None else load_config()["audio"]
    target_sr = int(cfg["sample_rate"])
    try:
        processed = preprocess(samples, int(sample_rate), cfg, pad=False)
    except ValueError as err:
        return None, {"message": f"Cannot use this clip: {err}"}
    if processed.size == 0 or not np.any(processed):
        return None, {"message": "The clip is silent: please record or upload a spoken command."}
    max_s = float(cfg["max_duration_s"])
    if processed.size / target_sr > max_s:
        return None, {"message": f"The clip is {processed.size / target_sr:.1f} s long after trimming the silence; "
                                 f"commands must fit in {max_s:g} s. Please record a shorter clip."}
    return processed, {"input_khz": round(int(sample_rate) / 1000, 1),
                       "input_s": round(samples.shape[0] / float(sample_rate), 2),
                       "speech_s": round(processed.size / target_sr, 2),
                       "peak_dbfs": round(float(peak_dbfs(processed)), 1), "sample_rate": target_sr}


def _pool_columns(matrix: np.ndarray, columns: int) -> np.ndarray:
    """Average neighbouring time frames so the matrix has at most ``columns`` columns."""
    if matrix.shape[1] <= columns:
        return matrix
    edges = np.linspace(0, matrix.shape[1], columns + 1).astype(int)
    return np.stack([matrix[:, a:max(b, a + 1)].mean(axis=1) for a, b in zip(edges[:-1], edges[1:])], axis=1)


def _to_bytes(matrix: np.ndarray) -> list[list[int]]:
    """Scale a matrix to 0-255 integers (rows = bands, low band first)."""
    low, high = float(matrix.min()), float(matrix.max())
    scaled = np.zeros_like(matrix) if high - low < 1e-9 else (matrix - low) / (high - low)
    return np.rint(255 * scaled).astype(int).tolist()


def signal_views(processed: np.ndarray, sample_rate: int = 16000, feat_cfg: dict[str, Any] | None = None,
                 columns: int = SIGNAL_COLUMNS) -> dict[str, Any]:
    """What the models receive, small enough to draw in the browser.

    Returns:
        ``{"waveform": [[min, max], ...], "logmel": rows, "mfcc": rows, "seconds"}``: the
        waveform as one min/max pair per column, and the log-mel spectrogram and the MFCCs
        (the features of the traditional models, same settings as ``support.features``) as
        rows of 0-255 integers, lowest band first.
    """
    import librosa

    cfg = feat_cfg if feat_cfg is not None else load_config()["features"]
    y = np.asarray(processed, dtype=np.float32)
    edges = np.linspace(0, y.size, min(columns, y.size) + 1).astype(int)
    waveform = [[round(float(y[a:max(b, a + 1)].min()), 4), round(float(y[a:max(b, a + 1)].max()), 4)]
                for a, b in zip(edges[:-1], edges[1:])]
    mel = librosa.feature.melspectrogram(y=y, sr=sample_rate, n_fft=int(cfg["n_fft"]),
                                         hop_length=int(cfg["hop_length"]), n_mels=int(cfg["n_mels"]))
    logmel = np.clip(librosa.power_to_db(mel, ref=np.max), -70.0, 0.0)
    mfcc = librosa.feature.mfcc(y=y, sr=sample_rate, n_mfcc=int(cfg["n_mfcc"]), n_fft=int(cfg["n_fft"]),
                                hop_length=int(cfg["hop_length"]), n_mels=int(cfg["n_mels"]))
    # MFCCs without the first (energy) coefficient, each coefficient scaled on its own so all are visible
    rows = _pool_columns(mfcc[1:], columns)
    spread = np.maximum(rows.max(axis=1, keepdims=True) - rows.min(axis=1, keepdims=True), 1e-9)
    return {"waveform": waveform, "logmel": _to_bytes(_pool_columns(logmel, columns)),
            "mfcc": _to_bytes((rows - rows.min(axis=1, keepdims=True)) / spread),
            "seconds": round(y.size / sample_rate, 2)}


# ---------------------------------------------------------------- phrases, results, models

def phrase_table(dataset: str = DATASET) -> list[dict[str, str]]:
    """The dataset's phrases as ``{"phrase_id", "text", "category"}``."""
    labels = load_labels(dataset)
    columns = [c for c in ("phrase_id", "text", "category") if c in labels.columns]
    return labels[columns].astype(str).to_dict("records")


def phrase_texts(dataset: str = DATASET) -> dict[str, str]:
    """``{phrase_id: text}`` of the dataset's phrases, to label the predictions."""
    return {p["phrase_id"]: p["text"] for p in phrase_table(dataset)}


def results_overview(dataset: str = DATASET, results: str | Path | None = None) -> list[dict[str, Any]]:
    """Accuracy of every merged run, read from ``results/`` (never typed by hand).

    Returns:
        One dict per run, best first: the :func:`run_label` fields plus ``unseen`` (accuracy on
        unseen speakers, 5 folds pooled) and ``random`` (random 80/20 split); a missing
        protocol is ``None``. Empty when no run has been saved.
    """
    from support.visualization import results_table

    try:
        table = results_table(results, dataset)
    except (FileNotFoundError, KeyError, ValueError):
        return []
    rows = []
    for run, part in table.groupby("run"):
        by_protocol = dict(zip(part["protocol"], part["accuracy"]))
        rows.append({**run_label(str(run)), "unseen": by_protocol.get("unseen"), "random": by_protocol.get("random")})
    rows.sort(key=lambda r: -(r["unseen"] if r["unseen"] is not None else -1.0))
    return rows


def _is_probe(path: str | Path) -> bool:
    """True for a model saved by ``support.classical --features w2v2`` (the linear probe)."""
    import joblib

    return joblib.load(path).get("feature_kind", "mfcc") == "w2v2"


def load_model(path: str | Path | None, device: str | None = None):
    """Open a saved model: a linear probe (``w2v2_probe``) with ``support.embeddings.ProbeRecognizer``,
    anything else with ``support.inference.load_recognizer``.

    Returns:
        ``(recognizer, status)``: the recogniser (``None`` when ``path`` is missing or
        cannot be opened) and a one-line status.
    """
    if not path:
        return None, "No model given."
    if not Path(path).exists():
        return None, (f"No model at {path}: train one with python -m support.classical --model svm "
                      f"--dataset {DATASET}, or start the app with --model <saved model>.")
    from support.inference import load_recognizer

    try:
        if Path(path).suffix == ".joblib" and _is_probe(path):
            from support.embeddings import ProbeRecognizer

            return ProbeRecognizer(path), f"Model: {path} (linear probe on frozen wav2vec 2.0)"
        return load_recognizer(path, device), f"Model: {path}"
    except (ValueError, OSError) as err:
        return None, f"Cannot open {path}: {err}"


def run_of(path: str | Path) -> str:
    """The run name of a saved model: ``outputs/models/<run>/<dataset>/<split>[.joblib]``."""
    return Path(path).parent.parent.name


def default_models() -> list[str]:
    """The saved models to load when ``--model`` is not given: one fine-tuned and one traditional, if present."""
    found = []
    for candidates in (DEFAULT_NEURAL, DEFAULT_CLASSICAL):
        for path in candidates:
            full = PROJECT_ROOT / path
            if full.is_file() or (full / "model.safetensors").exists():
                found.append(path)
                break
    return found


def sample_clips(folder: str | Path | None = None) -> tuple[Path | None, list[dict[str, str]]]:
    """The test clips the page offers as "Try a real voice".

    Args:
        folder: A folder with audio or video files and a ``clips.csv`` (columns ``file`` and
            any of ``name, voice, language, mode, spoken, expected, meaning, kind, source,
            licence, credit, show``; a clip with ``show`` ``no`` is kept for the clip check but
            not offered on the page). Default: the first folder of ``DEFAULT_SAMPLES`` that has one.

    Returns:
        ``(folder, clips)``: one dict per listed file that exists, all values strings, with
        ``kind`` (``command``, ``speech``, ``video`` or ``music``; default ``command``).
        ``(None, [])`` when there is no such folder.
    """
    import csv

    candidates = [Path(folder)] if folder else [PROJECT_ROOT / path for path in DEFAULT_SAMPLES]
    for candidate in candidates:
        listing = candidate / "clips.csv"
        if not listing.is_file():
            continue
        with open(listing, encoding="utf-8", newline="") as handle:
            rows = [{key: (value or "").strip() for key, value in row.items() if key} for row in csv.DictReader(handle)]
        clips = [{"kind": "command", **{k: v for k, v in row.items() if v or k != "kind"}}
                 for row in rows if row.get("file") and (candidate / row["file"]).is_file()
                 and row.get("show", "").lower() not in ("no", "false", "0")]
        return candidate, clips
    return None, []


def language_name(code: str) -> str:
    """English name of a Whisper language code (``"bn"`` -> ``"Bengali"``); the code itself if unknown."""
    try:
        from transformers.models.whisper.tokenization_whisper import LANGUAGES

        return LANGUAGES.get(code, code).title()
    except Exception:  # noqa: BLE001 - transformers missing or moved: show the code
        return code


# ---------------------------------------------------------------- recognition

def recognise(samples: np.ndarray, sample_rate: int, recognizer, texts: dict[str, str] | None = None,
              k: int = TOP_K) -> list[dict[str, Any]]:
    """The top-k phrases of one clip: ``[{"phrase_id", "text", "score"}, ...]``, or ``[]`` for a clip
    the recogniser cannot use."""
    if np.asarray(samples).size == 0:
        return []
    try:
        return recognizer.predict(np.asarray(samples), int(sample_rate), k=k, texts=texts)
    except ValueError:
        return []


def analyse(samples: np.ndarray, sample_rate: int, models: Sequence[tuple[str, Any]] = (), whisper=None,
            translate: bool = False, dataset: str = DATASET) -> dict[str, Any]:
    """Everything the page shows for one clip.

    Args:
        samples: Raw audio from the microphone or a file.
        sample_rate: Its sample rate.
        models: ``(run name, recogniser)`` pairs of the saved models.
        whisper: A ``support.inference.WhisperRecognizer``, or ``None``.
        translate: Let Whisper detect the language and translate to English (demo only).

    Returns:
        ``{"ok": False, "message"}`` for a clip that cannot be used, otherwise ``{"ok": True,
        "clip", "signal", "verdict", "whisper", "models"}``. ``whisper`` also names the language
        it hears (``spoken_language_name``, ``spoken_probability``). The verdict is always one
        of the commands: Whisper's nearest phrase when Whisper is loaded (``guess`` is true when
        its transcript is far from all 50, so the page calls it the closest command), otherwise
        the first model's best phrase; each model says whether it agrees.
    """
    processed, facts = process_audio(samples, sample_rate)
    if processed is None:
        return {"ok": False, "message": facts["message"]}
    phrases = {p["phrase_id"]: p for p in phrase_table(dataset)}
    texts = {pid: p["text"] for pid, p in phrases.items()}
    out: dict[str, Any] = {"ok": True, "clip": facts, "signal": signal_views(processed, facts["sample_rate"]),
                           "translate": bool(translate), "whisper": None, "models": [], "verdict": None}

    if whisper is not None:
        start = time.perf_counter()
        heard = whisper.predict(np.asarray(samples), int(sample_rate), k=TOP_K, translate=translate, detect=True)
        code, spoken = heard.get("language") or "", heard.get("spoken_language") or ""
        out["whisper"] = {**run_label("whisper_small"), "transcript": heard["transcript"].strip(),
                          "language": code, "language_name": language_name(code) if code else "",
                          # the language Whisper hears in the clip (asked in both modes; demo only)
                          "spoken_language": spoken, "spoken_language_name": language_name(spoken) if spoken else "",
                          "spoken_probability": heard.get("spoken_probability"),
                          "top": heard["top"], "rejected": bool(heard["rejected"]),
                          "ms": round(1000 * (time.perf_counter() - start))}
        best = heard["top"][0]
        out["verdict"] = {"source": "whisper_small", "rejected": bool(heard["rejected"]),
                          "guess": bool(heard["rejected"]), **best,
                          "category": phrases.get(best["phrase_id"], {}).get("category", "")}

    for run, recognizer in models:
        start = time.perf_counter()
        top = recognise(samples, sample_rate, recognizer, texts)
        out["models"].append({**run_label(run), "top": top, "ms": round(1000 * (time.perf_counter() - start))})
    if out["verdict"] is None and out["models"] and out["models"][0]["top"]:
        best = out["models"][0]["top"][0]
        out["verdict"] = {"source": out["models"][0]["run"], "rejected": False, "guess": False, **best,
                          "category": phrases.get(best["phrase_id"], {}).get("category", "")}
    for model in out["models"]:
        verdict = out["verdict"]
        model["agrees"] = bool(verdict and model["top"] and model["top"][0]["phrase_id"] == verdict["phrase_id"])
    return out


# ---------------------------------------------------------------- the website

def build_app(model_paths: Sequence[str | Path] | None = None, recognizers: Sequence[tuple[str, Any]] | None = None,
              whisper: Any = None, load_whisper: bool = False, device: str | None = None,
              samples: str | Path | None = None):
    """The website (built, not started).

    Args:
        model_paths: Saved models to load (default: :func:`default_models`).
        recognizers: Already loaded ``(run name, recogniser)`` pairs; overrides ``model_paths``
            (used by the tests).
        whisper: An already loaded ``WhisperRecognizer`` (used by the tests).
        load_whisper: Load Whisper in the background after start-up (a 1 GB download the first time).
        device: ``cuda``, ``mps`` or ``cpu`` for wav2vec 2.0 and Whisper (default: best available).
        samples: Folder of test clips with a ``clips.csv`` (:func:`sample_clips`); ``""`` for none.

    Returns:
        A FastAPI app: ``/`` (the page), ``/static`` (its files), ``/api/meta`` (phrases, models,
        results, test clips), ``/samples/<file>`` (a test clip) and ``POST /api/analyse`` (the
        audio bytes in the request body).
    """
    from fastapi import FastAPI
    from fastapi.concurrency import run_in_threadpool
    from fastapi.responses import FileResponse, JSONResponse
    from fastapi.staticfiles import StaticFiles

    notes: list[str] = []
    if recognizers is None:
        recognizers = []
        for path in (default_models() if model_paths is None else model_paths):
            recognizer, status = load_model(path, device)
            if recognizer is None:
                notes.append(status)
            else:
                recognizers.append((run_of(path), recognizer))
    state = {"whisper": whisper, "whisper_status": "ready" if whisper is not None else "off"}
    lock = threading.Lock()  # one clip at a time: the models are not thread-safe

    def warm_up() -> None:
        try:
            from support.inference import WhisperRecognizer

            phrases = [{"phrase_id": p["phrase_id"], "text": p["text"]} for p in phrase_table()]
            state["whisper"] = WhisperRecognizer(phrases, device=device)
            state["whisper_status"] = "ready"
        except Exception as err:  # noqa: BLE001 - e.g. no network for the first download
            state["whisper_status"] = "error"
            notes.append(f"Whisper could not be loaded: {err}")

    if load_whisper and whisper is None:
        state["whisper_status"] = "loading"
        threading.Thread(target=warm_up, daemon=True).start()

    course, team = {}, []
    try:
        cfg = load_config()
        course = {k: v for k, v in (cfg.get("course") or {}).items() if v not in (None, "")}
        team = [m["name"] for m in cfg.get("team") or []]
    except Exception:  # noqa: BLE001 - the footer is optional
        pass

    samples_dir, clips = (None, []) if samples == "" else sample_clips(samples)
    listed = {clip["file"] for clip in clips}

    app = FastAPI(title=APP_NAME, docs_url=None, redoc_url=None)
    app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")

    @app.get("/")
    def index():
        return FileResponse(WEB_DIR / "index.html", headers={"Cache-Control": "no-store"})

    @app.get("/api/meta")
    def meta():
        results = results_overview()
        accuracy = {r["run"]: r["unseen"] for r in results}
        loaded = [{**run_label(run), "unseen": accuracy.get(run)} for run, _ in recognizers]
        return {"name": APP_NAME, "dataset": DATASET, "phrases": phrase_table(), "models": loaded,
                "whisper": {**run_label("whisper_small"), "status": state["whisper_status"],
                            "unseen": accuracy.get("whisper_small")},
                "results": results, "notes": notes, "course": course, "team": team, "samples": clips}

    @app.get("/samples/{file}")
    def sample(file: str):
        if samples_dir is None or file not in listed:  # only the files of clips.csv, never another path
            return JSONResponse({"ok": False, "message": "No such test clip."}, status_code=404)
        return FileResponse(samples_dir / file)

    @app.post("/api/analyse")
    async def analyse_clip(request: Request, translate: int = 0):
        data = await request.body()
        if not data:
            return JSONResponse({"ok": False, "message": "No audio was sent."}, status_code=400)
        if len(data) > MAX_UPLOAD_BYTES:
            return JSONResponse({"ok": False, "message": "The file is larger than 20 MB."}, status_code=413)

        def work():
            try:
                samples, rate = read_audio_bytes(data)
            except ValueError as err:
                return {"ok": False, "message": str(err)}
            with lock:
                return analyse(samples, rate, recognizers, state["whisper"], translate=bool(translate))

        result = await run_in_threadpool(work)
        result["whisper_status"] = state["whisper_status"]
        return result

    return app


# ---------------------------------------------------------------- reproducible check of audio files

def check_files(paths: list[str], model_paths: list[str], expect: list[str] | None = None,
                use_whisper: bool = False, translate: bool | Sequence[bool] = False,
                device: str | None = None) -> "pd.DataFrame":
    """Run the demo's recognisers on audio files, as a reproducible record of a live check.

    Args:
        paths: Audio files (e.g. your own recordings).
        model_paths: Saved models, as for ``--model``.
        expect: The phrase ID each file should be, in the same order (optional); ``none`` for
            a clip that is not one of the commands.
        use_whisper: Also run zero-shot Whisper.
        translate: Whisper detects the language and translates to English (demo only); one
            value for all files or one per file.
        device: ``cuda``, ``mps`` or ``cpu`` (default: best available).

    Returns:
        One row per file and recogniser: ``file, recognizer, expected, phrase_id, text,
        score, correct`` (the best phrase only); Whisper rows also have ``transcript``,
        ``whisper_language`` (the language Whisper used for the transcript), ``spoken_language``
        and ``spoken_probability`` (the language it hears in the clip) and ``rejected`` (the
        transcript is too far from all phrases: the page then shows "not one of the 50
        commands"). For a clip whose expected answer is ``none``, ``correct`` is whether
        Whisper rejected it, and empty for the saved models, which always name a command.
    """
    import pandas as pd

    from support.inference import read_input as read_audio  # also reads MP3 and the sound of a video

    texts = phrase_texts()
    recognisers = []
    for path in model_paths:
        rec, status = load_model(path, device)
        if rec is None:
            raise ValueError(status)
        recognisers.append((run_of(path), rec))
    whisper = None
    if use_whisper:
        from support.inference import WhisperRecognizer

        whisper = WhisperRecognizer([{"phrase_id": k, "text": v} for k, v in texts.items()], device=device)
    per_file = [translate] * len(paths) if isinstance(translate, bool) else list(translate)
    rows = []
    for i, file in enumerate(paths):
        samples, rate = read_audio(file)
        expected = expect[i] if expect else ""
        for name, rec in recognisers:
            best = rec.predict(samples, rate, k=1, texts=texts)[0]
            rows.append({"file": Path(file).name, "recognizer": name, "expected": expected,
                         "phrase_id": best["phrase_id"], "text": best["text"], "score": round(best["score"], 4)})
        if whisper is not None:
            heard = whisper.predict(samples, rate, k=1, translate=per_file[i], detect=True)
            best = heard["top"][0]
            rows.append({"file": Path(file).name, "recognizer": "whisper_small", "expected": expected,
                         "phrase_id": best["phrase_id"], "text": best["text"], "score": round(best["score"], 4),
                         "transcript": heard["transcript"].strip(), "whisper_language": heard.get("language", ""),
                         "spoken_language": heard.get("spoken_language") or "",
                         "spoken_probability": heard.get("spoken_probability"),
                         "rejected": bool(heard["rejected"])})
    table = pd.DataFrame(rows)

    def correct(row) -> Any:
        if not expect:
            return ""
        if row["expected"] == NOT_A_COMMAND:
            return bool(row["rejected"]) if row["recognizer"] == "whisper_small" else ""
        return row["phrase_id"] == row["expected"]

    table["correct"] = table.apply(correct, axis=1) if len(table) else ""
    return table


def check_list(clips_csv: str | Path, model_paths: list[str], use_whisper: bool = False,
               device: str | None = None) -> "pd.DataFrame":
    """:func:`check_files` for a list of clips with different voices and languages.

    Args:
        clips_csv: A CSV next to the audio files with the columns ``file, expected`` and
            optionally ``voice, language, spoken, mode`` (``mode`` ``any``: Whisper detects the
            language and translates, otherwise English), e.g. the ``clips.csv`` written by
            ``docs/sources/demo_video/get_real_voices.py``.

    Returns:
        The :func:`check_files` table with the clip's ``voice, language, spoken, mode, kind`` in
        front. When the list names the language of each clip, Whisper's rows also have
        ``language_right``: whether the language it heard (``spoken_language``) is that one.
    """
    import pandas as pd

    clips = pd.read_csv(clips_csv).fillna("")
    folder = Path(clips_csv).parent
    modes = clips["mode"] if "mode" in clips.columns else pd.Series(["english"] * len(clips))
    table = check_files([str(folder / f) for f in clips["file"]], model_paths, list(clips["expected"]), use_whisper,
                        [m == "any" for m in modes], device)
    described = [c for c in ("voice", "language", "spoken", "mode", "kind") if c in clips.columns]
    merged = table.merge(clips[["file", *described]], on="file", how="left")
    merged = merged[["file", *described, *[c for c in table.columns if c != "file"]]]
    if "language" in merged.columns and "spoken_language" in merged.columns:
        def language_right(row) -> Any:
            if row["recognizer"] != "whisper_small" or not row["language"] or not isinstance(row["spoken_language"], str):
                return ""
            return language_name(row["spoken_language"]) == str(row["language"]).split(" (")[0]

        merged["language_right"] = merged.apply(language_right, axis=1)
    return merged


def main() -> None:
    """Start the website, or with ``--check`` run its models on audio files."""
    parser = argparse.ArgumentParser(description=f"{APP_NAME}: the live demo of the project (a local website).")
    parser.add_argument("--port", type=int, default=7860, help="local port (default: 7860)")
    parser.add_argument("--host", default="127.0.0.1", help="address to listen on (default: this computer only)")
    parser.add_argument("--model", default=None, nargs="+",
                        help="saved models: .joblib files or wav2vec 2.0 folders (default: the first fine-tuned and "
                             "the first traditional model found in outputs/models/)")
    parser.add_argument("--device", default=None, help="cuda, mps or cpu (default: best available)")
    parser.add_argument("--samples", default=None, metavar="FOLDER",
                        help="test clips offered on the page: a folder with a clips.csv (default: outputs/real_voices "
                             "or outputs/demo_voices if present)")
    parser.add_argument("--no-whisper", action="store_true", help="do not load Whisper (it is a 1 GB download)")
    parser.add_argument("--check", nargs="+", default=None, metavar="WAV",
                        help="do not start the website: recognise these files and print the result")
    parser.add_argument("--check-list", default=None, metavar="CSV",
                        help="like --check, for the clips listed in a CSV (file, expected, voice, language, mode)")
    parser.add_argument("--expect", nargs="+", default=None, help="with --check: the phrase ID of each file")
    parser.add_argument("--whisper", action="store_true", help="with --check: also run zero-shot Whisper")
    parser.add_argument("--translate", action="store_true",
                        help="with --check --whisper: detect the language and translate to English (demo only)")
    parser.add_argument("--out", default=None, help="with --check: also save the table as CSV here")
    args = parser.parse_args()

    if args.check or args.check_list:
        if args.check and args.expect and len(args.expect) != len(args.check):
            parser.error("give one --expect phrase ID per --check file")
        models = args.model if args.model is not None else default_models()
        if args.check_list:
            table = check_list(args.check_list, models, args.whisper, args.device)
        else:
            table = check_files(args.check, models, args.expect, args.whisper, args.translate, args.device)
        print(table.to_string(index=False))
        if args.out:
            Path(args.out).parent.mkdir(parents=True, exist_ok=True)
            table.to_csv(args.out, index=False)
            print(f"saved: {args.out}")
        return

    import uvicorn

    app = build_app(args.model, load_whisper=not args.no_whisper, device=args.device, samples=args.samples)
    print(f"{APP_NAME} is running: http://{args.host}:{args.port}  (Ctrl+C stops it)")
    uvicorn.run(app, host=args.host, port=args.port, log_level="warning")


if __name__ == "__main__":
    main()
