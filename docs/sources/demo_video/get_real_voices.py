"""Download the real voices of the demo: people speaking commands, a speech on video and a song (T27).

Nothing here is synthetic and nothing is dataset audio of TenVoices:

- **Nine volunteers** of the SLURP dataset (Bastianelli et al., EMNLP 2020), each speaking one of
  the 50 commands word for word into a headset microphone. Audio licence: CC BY-NC 4.0, so the
  clips may be used in this non-commercial course video with credit. The recordings were picked
  from the dataset's own lists before any model heard them: one recording per command, nine
  different speakers (women and men, native and non-native English speakers, as encoded in the
  dataset's speaker IDs). Read one by one from the copy ``qmeeus/slurp`` on Hugging Face.
- **Three public-domain recordings** from Wikimedia Commons that are *not* commands: a video of
  President Kennedy's speech at Rice University (NASA, 1962), the words of Neil Armstrong on the
  Moon (NASA, 1969) and a song, "America the Beautiful" (United States Navy Band). A few seconds
  are cut from each, to show that a voice is heard in a video or in music too and that the demo
  says so when what it hears is not one of the 50 commands.

``clips.csv`` lists every clip: what is said, the command it should be recognised as (``none``
for the three clips that are not commands), the speaker, the source and the licence.

Usage (needs ffmpeg and an internet connection; the audio is not kept in git)::

    python docs/sources/demo_video/get_real_voices.py outputs/real_voices

    python app.py --check-list outputs/real_voices/clips.csv --whisper --device cpu \
        --out results/demo_voices/real_voices.csv            # what every recogniser answers, as a table
"""

import csv
import json
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

AGENT = "tenvoices-demo/1.0 (university course project)"
HF_COPY = "qmeeus/slurp"
SLURP_CREDIT = "SLURP dataset (Bastianelli et al., 2020), audio CC BY-NC 4.0, zenodo.org/records/4274930"

# name, SLURP sentence ID, split, number of the recording in the dataset's list, speaker ID, expected phrase ID
SLURP = [
    ("voice-1", 1450, "train", 11, "ME-151", "FSC41"),   # turn the lights on
    ("voice-2", 369, "test", 0, "FE-141", "FSC25"),      # switch off the lights
    ("voice-3", 4390, "train", 1, "FO-219", "FSC33"),    # turn down the volume
    ("voice-4", 5413, "test", 0, "FE-249", "FSC18"),     # play the music
    ("voice-5", 4411, "train", 0, "FO-372", "FSC23"),    # stop the music
    ("voice-6", 2360, "devel", 2, "ME-144", "FSC44"),    # turn the volume up
    ("voice-7", 2465, "train", 13, "MO-446", "FSC29"),   # switch the lights off
    ("voice-8", 188, "devel", 32, "MO-494", "FSC50"),    # volume up
    ("voice-9", 330, "train", 2, "FO-413", "FSC20"),     # quieter
]

COMMONS = "https://upload.wikimedia.org/wikipedia/commons/"
# name, file on Wikimedia Commons, start (s), length (s), output file, kind, speaker, what is said, credit
PUBLIC_DOMAIN = [
    ("kennedy-video", "d/d0/President_Kennedy_speech_on_the_space_effort_at_Rice_University%2C_September_12%2C_1962.ogv",
     519.3, 3.4, "Kennedy - We choose to go to the Moon.mp4", "video", "A speech on video, 1962",
     "We choose to go to the Moon",
     "President John F. Kennedy at Rice University; NASA, public domain: commons.wikimedia.org/wiki/File:President_Kennedy_speech_on_the_space_effort_at_Rice_University,_September_12,_1962.ogv"),
    ("armstrong", "d/dd/Armstrong_Small_Step.ogg", 15.4, 3.0, "Armstrong - one small step.wav", "speech",
     "From the Moon, 1969", "That's one small step for man",
     "Neil Armstrong, Apollo 11; NASA, public domain: commons.wikimedia.org/wiki/File:Armstrong_Small_Step.ogg"),
    ("navy-song", "0/0e/America_the_Beautiful_%28male_vocalist%29_-_United_States_Navy_Band.opus", 61.8, 5.9,
     "Navy Band - America the Beautiful.wav", "music", "US Navy Band, a song",
     "America! America!",
     "United States Navy Band, singer Courtney Williams; public domain: commons.wikimedia.org/wiki/File:America_the_Beautiful_(male_vocalist)_-_United_States_Navy_Band.opus"),
]
COLUMNS = ["file", "name", "voice", "language", "mode", "spoken", "expected", "meaning", "kind", "source", "licence",
           "credit"]
GENDER = {"F": "Woman", "M": "Man"}
NATIVE = {"E": "native speaker", "O": "non-native speaker"}


def fetch(url: str, attempts: int = 4) -> bytes:
    """The bytes at ``url`` (a few attempts: the servers sometimes time out)."""
    for attempt in range(attempts):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": AGENT})
            return urllib.request.urlopen(request, timeout=120).read()
        except Exception as err:  # noqa: BLE001
            if attempt == attempts - 1:
                raise RuntimeError(f"cannot download {url}: {err}") from err
            time.sleep(3)
    return b""


def slurp_recording(slurp_id: int, split: str, number: int) -> tuple[str, bytes]:
    """``(sentence, WAV bytes)`` of one SLURP recording: the ``number``-th row of that sentence."""
    query = urllib.parse.urlencode({"dataset": HF_COPY, "config": "default", "split": split,
                                    "where": f'"slurp_id"={slurp_id}', "length": 100})
    rows = json.loads(fetch(f"https://datasets-server.huggingface.co/filter?{query}"))["rows"]
    row = rows[number]["row"]
    return row["sentence"], fetch(row["audio"][0]["src"])


def describe(speaker: str) -> str:
    """``"ME-151"`` -> ``"Man, native speaker"`` of English (the encoding of SLURP's speaker IDs)."""
    code = speaker.split("-")[0]
    return f"{GENDER.get(code[:-1], 'Speaker')}, {NATIVE.get(code[-1], 'speaker')}"


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "outputs/real_voices")
    cache = out / "_downloads"
    cache.mkdir(parents=True, exist_ok=True)
    if shutil.which("ffmpeg") is None:
        raise SystemExit("ffmpeg is needed to cut the public-domain clips")
    rows = []
    for name, slurp_id, split, number, speaker, expected in SLURP:
        label = name.replace("voice-", "Voice ")
        kept = sorted(out.glob(f"{label} - *.wav"))
        if kept:  # downloaded before: keep it
            file, sentence = kept[0].name, kept[0].stem.split(" - ", 1)[1]
        else:
            sentence, audio = slurp_recording(slurp_id, split, number)
            file = f"{label} - {sentence}.wav"
            (out / file).write_bytes(audio)
            time.sleep(0.5)
        rows.append([file, name, describe(speaker), "English", "english", sentence, expected, "", "command",
                     "SLURP dataset", "CC BY-NC 4.0", f"{SLURP_CREDIT}; sentence {slurp_id}, speaker {speaker}"])
        print(f"{name}: {sentence!r} ({describe(speaker)})", flush=True)
    for name, path, start, length, file, kind, speaker, spoken, credit in PUBLIC_DOMAIN:
        original = cache / urllib.parse.unquote(path.split("/")[-1])
        if not original.exists():
            original.write_bytes(fetch(COMMONS + path))
            time.sleep(2)
        cut = ["ffmpeg", "-y", "-loglevel", "error", "-ss", str(start), "-t", str(length), "-i", str(original)]
        if kind == "video":
            cut += ["-vf", "scale=640:-2", "-c:v", "libx264", "-preset", "slow", "-crf", "23", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "96k", "-ac", "1", "-movflags", "+faststart"]
        else:
            cut += ["-vn", "-ac", "1", "-ar", "44100", "-c:a", "pcm_s16le"]
        subprocess.run([*cut, str(out / file)], check=True)
        source = "US Navy Band" if kind == "music" else "NASA"
        rows.append([file, name, speaker, "English", "english", spoken, "none", "", kind, source, "public domain", credit])
        print(f"{name}: {spoken!r} ({kind})", flush=True)
    with open(out / "clips.csv", "w", newline="", encoding="utf-8") as handle:
        csv.writer(handle).writerows([COLUMNS, *rows])
    print(f"{len(rows)} clips and clips.csv in {out}")


if __name__ == "__main__":
    main()
