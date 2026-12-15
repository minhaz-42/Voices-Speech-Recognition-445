"""The voice-over of the demo video: one sound file per line (T27).

Three sources, in this order:

1. **Your own recordings.** A folder with ``01.wav``, ``02.wav``, … (the numbers of
   ``lines.json``): a line that has a recording there uses it.
2. **ElevenLabs**, when a key is available: the environment variable ``ELEVENLABS_API_KEY``, or a
   line ``ELEVENLABS_API_KEY=…`` in the file ``.env`` in the repository root (``.env`` is never
   committed). The voice is ``ELEVENLABS_VOICE`` (default ``Brian``, a male narrator; any voice
   name of your account works), looked up by name in the account's voice list; when the name is
   not found, the first male voice of the list is used. Each line is made with the line before
   and after it as context, so the voice-over sounds like one reading.
3. **macOS ``say``** (voice ``Samantha``): the fallback without a key.

Only the text of the voice-over is sent to ElevenLabs, nothing else. The key is read, never
written or printed.

Try a line on its own::

    python docs/sources/demo_video/narration.py "This is Earshot." outputs/demo_video/try.wav
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

import soundfile as sf

ROOT = Path(__file__).resolve().parents[3]
API = "https://api.elevenlabs.io/v1"
ELEVEN_VOICE = os.environ.get("ELEVENLABS_VOICE", "Brian")
ELEVEN_MODEL = os.environ.get("ELEVENLABS_MODEL", "eleven_multilingual_v2")
SETTINGS = {"stability": 0.5, "similarity_boost": 0.75, "style": 0.0, "use_speaker_boost": True}
SAY_VOICE, SAY_RATE = "Samantha", 182
# spellings that make `say` pronounce a term; ElevenLabs reads the usual spelling
RESPELL = {"M F C C": "MFCC"}


def eleven_key() -> str | None:
    """The ElevenLabs key from the environment or from ``.env`` in the repository root, or ``None``."""
    key = os.environ.get("ELEVENLABS_API_KEY")
    env = ROOT / ".env"
    if not key and env.is_file():
        for line in env.read_text(encoding="utf-8").splitlines():
            name, _, value = line.partition("=")
            if name.strip() == "ELEVENLABS_API_KEY" and value.strip():
                key = value.strip().strip("'\"")
    return key or None


def _call(path: str, key: str, body: dict | None = None) -> bytes:
    """One request to ElevenLabs; an error names the reason without showing the key."""
    data = json.dumps(body).encode("utf-8") if body is not None else None
    request = urllib.request.Request(f"{API}{path}", data=data, headers={
        "xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg" if body else "application/json"})
    try:
        return urllib.request.urlopen(request, timeout=120).read()
    except urllib.error.HTTPError as err:
        detail = err.read().decode("utf-8", "replace")[:300]
        raise SystemExit(f"ElevenLabs refused the request ({err.code}): {detail}") from None


def eleven_voice(key: str, wanted: str = ELEVEN_VOICE) -> tuple[str, str]:
    """``(voice ID, voice name)``: the account's voice called ``wanted``, else its first male voice."""
    voices = json.loads(_call("/voices", key))["voices"]
    for voice in voices:
        if voice["name"].lower().startswith(wanted.lower()):
            return voice["voice_id"], voice["name"]
    for voice in voices:
        if (voice.get("labels") or {}).get("gender") == "male":
            return voice["voice_id"], voice["name"]
    raise SystemExit(f"no voice called {wanted!r} and no male voice in the account; it has: "
                     + ", ".join(v["name"] for v in voices))


class Narration:
    """The lines of the voice-over and their sound files (WAV, in ``folder``)."""

    def __init__(self, folder: Path, own: Path | None = None, speed: float = 1.0):
        self.folder, self.own, self.speed, self.texts = Path(folder), own, speed, []
        self.lines: list[dict] = []
        self.key = eleven_key()
        self.voice = eleven_voice(self.key) if self.key else None
        self.source = f"ElevenLabs, voice {self.voice[1]}" if self.voice else f"macOS say, voice {SAY_VOICE}"
        if own is not None and Path(own).is_dir() and any(Path(own).glob("[0-9][0-9].wav")):
            note = Path(own) / "voice.txt"                # who speaks in the folder, e.g. "ElevenLabs, voice Brian"
            self.source = note.read_text(encoding="utf-8").strip() if note.exists() else "your own recordings"
        self.folder.mkdir(parents=True, exist_ok=True)

    def add(self, text: str) -> int:
        """Note one line; returns its number (the sound is made by :meth:`make`)."""
        self.texts.append(text)
        return len(self.texts)

    def _eleven(self, number: int, target: Path) -> None:
        spoken = [self._respell(t) for t in self.texts]
        body = {"text": spoken[number - 1], "model_id": ELEVEN_MODEL,
                "voice_settings": {**SETTINGS, "speed": round(min(1.2, max(0.7, self.speed)), 2)}}
        if number > 1:
            body["previous_text"] = " ".join(spoken[max(0, number - 3):number - 1])
        if number < len(spoken):
            body["next_text"] = spoken[number]
        mp3 = target.with_suffix(".mp3")
        mp3.write_bytes(_call(f"/text-to-speech/{self.voice[0]}?output_format=mp3_44100_128", self.key, body))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3), "-ac", "1", "-ar", "44100",
                        # cut the silence ElevenLabs leaves before and after a line, so the pacing is exact
                        "-af", "silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
                               "silenceremove=start_periods=1:start_threshold=-50dB,areverse", str(target)], check=True)
        mp3.unlink()

    @staticmethod
    def _respell(text: str) -> str:
        for old, new in RESPELL.items():
            text = text.replace(old, new)
        return text

    def make(self) -> "Narration":
        """Make the sound of every line: your recording, else ElevenLabs, else ``say``."""
        self.lines = []
        for number, text in enumerate(self.texts, start=1):
            target = self.folder / f"{number:02d}.wav"
            own = self.own / f"{number:02d}.wav" if self.own else None
            if own is not None and own.exists():
                if abs(self.speed - 1.0) < 0.005:
                    shutil.copyfile(own, target)
                else:   # a recording cannot be made again: play it a little faster, at the same pitch
                    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(own), "-af", f"atempo={self.speed:.3f}",
                                    str(target)], check=True)
                source = "your recording"
            elif self.voice:
                self._eleven(number, target)
                source = self.source
            elif shutil.which("say"):
                subprocess.run(["say", "-v", SAY_VOICE, "-r", str(round(SAY_RATE * self.speed)), "-o", str(target),
                                "--data-format=LEI16@44100", text], check=True)
                source = self.source
            else:
                raise SystemExit("the voice-over needs an ElevenLabs key, macOS `say`, or your own recordings")
            self.lines.append({"number": number, "text": text, "file": target.name, "source": source,
                               "seconds": round(sf.info(target).duration, 3)})
        (self.folder / "lines.json").write_text(json.dumps(self.lines, indent=1, ensure_ascii=False), encoding="utf-8")
        return self

    def seconds(self, number: int) -> float:
        return self.lines[number - 1]["seconds"]

    def total(self) -> float:
        return sum(line["seconds"] for line in self.lines)


if __name__ == "__main__":
    text, out = sys.argv[1], Path(sys.argv[2])
    voice = Narration(out.parent / "_try")
    voice.add(text)
    voice.make()
    shutil.copyfile(voice.folder / "01.wav", out)
    print(f"{out}: {voice.seconds(1):.2f} s ({voice.source})")
