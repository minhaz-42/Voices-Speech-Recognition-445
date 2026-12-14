"""Make the test clips of the demo: commands spoken by different voices, in different languages (T27).

The clips are synthetic: they are spoken by the text-to-speech voices that come with macOS
(``say``), six English accents and eight other languages. They are not recordings of people and
not dataset audio, so they can be heard in the demo video. ``clips.csv`` lists, for every clip,
the voice, the language, the sentence spoken and the command it should be recognised as; the
expected command was fixed here before any model heard the clip.

Usage (macOS; a voice that is not installed is skipped and reported)::

    python docs/sources/demo_video/make_voices.py outputs/demo_voices

    python app.py --check-list outputs/demo_voices/clips.csv --whisper --device cpu \
        --out results/demo_voices/system_voices.csv        # what every recogniser answers, as a table

To test real voices instead, record WAV files yourself and list them in a ``clips.csv`` with the
same columns; ``app.py --check-list`` and ``record_demo.py`` only read that file.
"""

import csv
import subprocess
import sys
from pathlib import Path

# short name, voice, language, mode, sentence spoken, expected phrase ID, its English meaning
CLIPS = [
    ("english-us", "Samantha", "English (US)", "english", "turn the lights on", "FSC41", ""),
    ("english-uk", "Daniel", "English (UK)", "english", "turn off the music", "FSC35", ""),
    ("english-australia", "Karen", "English (Australia)", "english", "increase the temperature in the bedroom", "FSC11", ""),
    ("english-india", "Rishi", "English (India)", "english", "switch on the kitchen lights", "FSC28", ""),
    ("english-ireland", "Moira", "English (Ireland)", "english", "stop the music", "FSC23", ""),
    ("english-south-africa", "Tessa", "English (South Africa)", "english", "turn down the volume", "FSC33", ""),
    ("spanish", "Mónica", "Spanish", "any", "Apaga la música", "FSC35", "turn off the music"),
    ("french", "Thomas", "French", "any", "Augmente la température", "FSC09", "increase the temperature"),
    ("german", "Anna", "German", "any", "Stoppe die Musik", "FSC23", "stop the music"),
    ("hindi", "Lekha", "Hindi", "any", "संगीत बंद करो", "FSC35", "turn off the music"),
    ("bengali", "Piya", "Bengali", "any", "তাপমাত্রা বাড়াও", "FSC09", "increase the temperature"),
    ("japanese", "Kyoko", "Japanese", "any", "音楽を止めて", "FSC23", "stop the music"),
    ("arabic", "Majed", "Arabic", "any", "أوقف الموسيقى", "FSC23", "stop the music"),
    ("chinese", "Tingting", "Chinese (Mandarin)", "any", "把音乐关掉", "FSC35", "turn off the music"),
]
COLUMNS = ["file", "name", "voice", "language", "mode", "spoken", "expected", "meaning"]


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "outputs/demo_voices")
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for stem, voice, language, mode, spoken, expected, meaning in CLIPS:
        wav = out / f"{voice} - {language}.wav"
        done = subprocess.run(["say", "-v", voice, "-o", str(wav), "--data-format=LEI16@22050", spoken],
                              capture_output=True, text=True)
        if done.returncode != 0 or not wav.exists() or wav.stat().st_size < 2000:
            print(f"skipped {stem}: voice {voice} is not available ({done.stderr.strip()})")
            continue
        rows.append([wav.name, stem, voice, language, mode, spoken, expected, meaning])
    with open(out / "clips.csv", "w", newline="", encoding="utf-8") as handle:
        csv.writer(handle).writerows([COLUMNS, *rows])
    print(f"{len(rows)} clips and clips.csv in {out}")


if __name__ == "__main__":
    main()
