"""Download the real voices of the demo: recordings of people speaking the commands (T27).

Nothing here is synthetic and nothing is dataset audio of TenVoices:

- **Nine volunteers** of the SLURP dataset (Bastianelli et al., EMNLP 2020), each speaking one of
  the 50 commands word for word into a headset microphone. Audio licence: CC BY-NC 4.0, so the
  clips may be used in this non-commercial course video with credit. The recordings were picked
  from the dataset's own lists before any model heard them: one recording per command, nine
  different speakers (women and men, native and non-native English speakers, as encoded in the
  dataset's speaker IDs). Read one by one from the copy ``qmeeus/slurp`` on Hugging Face.
- **Six recordings in other languages** from Tatoeba (tatoeba.org), each a sentence that means
  one of the commands (German, Russian, French, Spanish, Japanese), for the "Any language" mode.
  Only contributors who chose a licence that allows reuse with credit were considered
  (CC BY-NC 4.0 and CC BY 4.0). The expected command of each was written down here before any
  model heard the clip.

``clips.csv`` lists every clip: what is said, the command it should be recognised as, the
speaker, the source and the licence. ``app.py --check-list`` runs every recogniser on all of
them. The column ``show`` says which clips the site offers as examples (``SHOWN`` below, chosen
after the check: the English voices and the other-language clips whose command Whisper finds);
the clips that are not shown stay in the list, so the check keeps every result.

Usage (needs an internet connection; the audio is not kept in git)::

    python docs/sources/demo_video/get_real_voices.py outputs/real_voices

    python app.py --check-list outputs/real_voices/clips.csv --whisper --device cpu \
        --out results/demo_voices/real_voices.csv            # what every recogniser answers, as a table
"""

import csv
import json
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

# name, Tatoeba audio ID, sentence ID, contributor, licence, language, what is said, its meaning, expected phrase ID
TATOEBA = [
    ("voice-10", 592998, 394165, "driini", "CC BY-NC 4.0", "German", "Dreh bitte die Lautstärke runter.",
     "please turn down the volume", "FSC33"),
    ("voice-11", 1264733, 11130873, "EugeneGS", "CC BY 4.0", "Russian", "Убавь громкости.",
     "turn down the volume", "FSC33"),
    ("voice-12", 397003, 352835, "Phoenix", "CC BY-NC 4.0", "French", "Éteins la lumière.",
     "switch off the light", "FSC25"),
    ("voice-13", 38244, 503616, "marcelostockle", "CC BY-NC 4.0", "Spanish", "Enciende la luz, por favor.",
     "turn the light on, please", "FSC41"),
    ("voice-14", 168661, 2858288, "huizi99", "CC BY-NC 4.0", "Japanese", "電気をつけてください。",
     "please turn the lights on", "FSC41"),
    ("voice-15", 717956, 2146734, "driini", "CC BY-NC 4.0", "German", "Drehe bitte die Lautstärke herunter!",
     "please turn down the volume", "FSC33"),
]

# The clips the site offers as examples (the others are only in the clip check). Chosen after the
# check: every English voice, and the other-language clips whose command Whisper finds.
SHOWN = {"voice-1", "voice-2", "voice-3", "voice-4", "voice-5", "voice-6", "voice-7", "voice-8", "voice-9",
         "voice-15", "voice-12", "voice-14"}   # German, French, Japanese

COLUMNS = ["file", "name", "voice", "language", "mode", "spoken", "expected", "meaning", "kind", "source", "licence",
           "credit", "show"]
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
    out.mkdir(parents=True, exist_ok=True)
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
                     "SLURP dataset", "CC BY-NC 4.0", f"{SLURP_CREDIT}; sentence {slurp_id}, speaker {speaker}",
                     "yes" if name in SHOWN else "no"])
        print(f"{name}: {sentence!r} ({describe(speaker)})", flush=True)
    for name, audio_id, sentence_id, author, licence, language, spoken, meaning, expected in TATOEBA:
        file = f"{name.replace('voice-', 'Voice ')} - {language}.mp3"
        if not (out / file).exists():
            (out / file).write_bytes(fetch(f"https://tatoeba.org/audio/download/{audio_id}"))
            time.sleep(1)
        rows.append([file, name, f"{language} speaker", language, "any", spoken.rstrip(".!"), expected, meaning, "command",
                     "Tatoeba", licence, f"Tatoeba, sentence {sentence_id}, audio by {author}, {licence}: "
                                         f"tatoeba.org/en/sentences/show/{sentence_id}",
                     "yes" if name in SHOWN else "no"])
        print(f"{name}: {spoken!r} ({language})", flush=True)
    with open(out / "clips.csv", "w", newline="", encoding="utf-8") as handle:
        csv.writer(handle).writerows([COLUMNS, *rows])
    print(f"{len(rows)} clips and clips.csv in {out} ({sum(r[-1] == 'yes' for r in rows)} shown on the site)")


if __name__ == "__main__":
    main()
