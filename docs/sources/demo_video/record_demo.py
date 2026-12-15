"""Record the Earshot demo site (``python app.py``) as a captioned one-minute screen video (T27).

Drives the real site in Chrome with Playwright. It presses four of the real voices the site
offers (``outputs/real_voices``, see ``get_real_voices.py``): three people speaking a command in
English and one speaking German. For each, the site plays the voice and shows the command it
detected, the language it heard and the answer of each recogniser. Then the session table, the
signal panels and the results chart. A voice-over explains each step in plain words, with the
same words as captions. The script writes the raw browser video and ``events.json`` (when each
voice was pressed and answered and when each line of the voice-over starts); ``edit_demo.py``
then lays the voices and the voice-over on the soundtrack.

The voice-over is a computer voice (macOS ``say``, voice ``NARRATOR``); it never speaks while one
of the real voices is heard. To narrate it yourselves, record each line listed in
``<output folder>/narration/lines.json`` as ``<number>.wav`` into a folder and pass that folder
as the fifth argument: those recordings are used instead, and the video is paced to them.

The four voices are examples: they were chosen among the clips whose command Whisper finds and
whose language it names with confidence. What every recogniser answers for all the clips,
right or wrong, is in ``results/demo_voices/real_voices.csv``, and the last caption says so.

Every number in a caption is read from the repository at recording time (the accuracies from
the site's own ``/api/meta``, that is ``results/``). The script also compares every answer and
language on screen with the clip check and stops with an error if one differs, so the video
cannot disagree with the file.

Needs Playwright, which is not in requirements.txt (only this script uses it)::

    pip install playwright && python -m playwright install ffmpeg
    python docs/sources/demo_video/get_real_voices.py outputs/real_voices      # the real voices
    python app.py --check-list outputs/real_voices/clips.csv --whisper --out results/demo_voices/real_voices.csv
    python app.py --port 7863                                            # in another terminal
    python docs/sources/demo_video/record_demo.py http://127.0.0.1:7863/ outputs/demo_video outputs/real_voices \
        [results/demo_voices/real_voices.csv [folder with your own narration]]
    python docs/sources/demo_video/edit_demo.py outputs/demo_video outputs/real_voices others/demo_video.mp4

Chrome must be installed. It runs as a normal window placed off-screen, because headless
recording can show half-repainted frames after scrolling; its sound is muted (the voices are
added by ``edit_demo.py``).
"""

import csv
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

import soundfile as sf
from playwright.sync_api import sync_playwright

URL, OUT, CLIPS = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
CHECK = Path(sys.argv[4]) if len(sys.argv) > 4 else Path("results/demo_voices/real_voices.csv")
OWN_NARRATION = Path(sys.argv[5]) if len(sys.argv) > 5 else None
W, H, BAND = 1440, 900, 92          # recorded larger and scaled to 1280x800; the caption band takes the bottom
SHOWN = ["voice-1", "voice-2", "voice-5", "voice-15"]   # `name` in clips.csv
HOLD = 2.0                          # seconds each answer stays on screen at least
NARRATOR, RATE = "Samantha", 182    # the macOS voice of the voice-over and its words per minute
PAUSE = 0.35                        # seconds of quiet after each line of the voice-over
SURE = 0.5                          # as in support/web/app.js: below this the site calls the language unclear

SETUP_JS = """
() => {
  const style = document.createElement('style');
  style.textContent = `
    html { scroll-behavior: auto !important; overflow-anchor: none; }
    body { padding-bottom: %(band)dpx; }
    .models-note { display: none; }
    body.demo-studio .top { display: none; }       /* the three steps then fit above the caption */
    #demo-caption { position: fixed; left: 0; right: 0; bottom: 0; height: %(band)dpx; z-index: 99999;
      display: flex; align-items: center; justify-content: center; text-align: center; padding: 0 44px;
      background: #040a3d; color: #fff; border-top: 4px solid #1167d6;
      font: 600 25px/1.3 "Plus Jakarta Sans", "Inter", Arial, sans-serif; letter-spacing: -0.015em; }
    #demo-caption b { color: #7cc6ff; font-weight: 800; }
    #demo-caption span { color: #c8cff5; font-weight: 500; font-size: 20px; letter-spacing: 0; }`;
  document.head.appendChild(style);
  const bar = document.createElement('div');
  bar.id = 'demo-caption';
  document.body.appendChild(bar);
}
""" % {"band": BAND}


def language_of(code: str) -> str:
    """English name of a Whisper language code, as the site shows it."""
    from transformers.models.whisper.tokenization_whisper import LANGUAGES

    return LANGUAGES.get(code, code).title()


class Narration:
    """The voice-over: one sound file per line, made before the recording starts."""

    def __init__(self, folder: Path, own: Path | None = None):
        self.folder, self.own, self.lines = folder, own, []
        folder.mkdir(parents=True, exist_ok=True)

    def add(self, text: str) -> int:
        """Prepare one line; returns its number. Your own ``<number>.wav`` is used if it exists."""
        number = len(self.lines) + 1
        target = self.folder / f"{number:02d}.wav"
        own = self.own / f"{number:02d}.wav" if self.own else None
        if own is not None and own.exists():
            shutil.copyfile(own, target)
        elif shutil.which("say"):
            subprocess.run(["say", "-v", NARRATOR, "-r", str(RATE), "-o", str(target), "--data-format=LEI16@44100", text],
                           check=True)
        else:
            raise SystemExit("the voice-over needs macOS `say`, or your own recordings (see the top of this file)")
        self.lines.append({"number": number, "text": text, "file": target.name, "seconds": round(sf.info(target).duration, 3)})
        return number

    def seconds(self, number: int) -> float:
        return self.lines[number - 1]["seconds"]

    def save(self) -> None:
        (self.folder / "lines.json").write_text(json.dumps(self.lines, indent=1, ensure_ascii=False), encoding="utf-8")


def spoken_number(text: str) -> str:
    """``"92.8%"`` -> ``"92.8 percent"``, for the voice-over."""
    return text.replace("%", " percent")


def main() -> None:
    with open(CLIPS / "clips.csv", encoding="utf-8") as handle:
        listed = {row["name"]: row for row in csv.DictReader(handle)}
    with open(CHECK, encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    expected = {(row["file"], row["recognizer"]): row for row in rows}
    differences: list[str] = []
    clips = [listed[name] for name in SHOWN if name in listed]
    events: dict = {"clips": [], "size": [W, H]}

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=False,
                                    args=["--window-position=-3000,0", f"--window-size={W + 20},{H + 100}",
                                          "--mute-audio", "--autoplay-policy=no-user-gesture-required",
                                          # the window is off-screen: keep Chrome from slowing its page down
                                          "--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding",
                                          "--disable-background-timer-throttling"])
        ctx = browser.new_context(viewport={"width": W, "height": H}, device_scale_factor=1,
                                  record_video_dir=str(OUT), record_video_size={"width": W, "height": H})
        t0 = time.monotonic()
        now = lambda: round(time.monotonic() - t0, 3)
        page = ctx.new_page()
        page.goto(URL)
        page.wait_for_selector(".bar-row")
        page.wait_for_selector(".sample")
        meta = page.evaluate("fetch('/api/meta').then(r => r.json())")
        if meta["whisper"]["status"] != "ready":
            raise SystemExit("Whisper is not ready yet: wait until the site shows it as ready.")
        accuracy = {r["run"]: f"{100 * r['unseen']:.1f}%" for r in meta["results"] if r["unseen"] is not None}

        # the voice-over, written from the same files as the captions; made before the recording is used
        voice = Narration(OUT / "narration", OWN_NARRATION)
        line = {"intro": voice.add("This is Earshot. It listens to a voice, and tells which of fifty smart home commands was said."),
                "people": voice.add("The voices are real people. None of them is in our training data.")}
        for index, clip in enumerate(clips):
            saved = expected[(clip["file"], "whisper_small")]
            said = saved["text"]                                    # the command the check found (compared on screen below)
            person = clip["voice"].split(",")[0].lower()
            if clip.get("mode") == "any":
                line[f"pre{index}"] = voice.add(f"And a {clip['language']} speaker.")
                line[f"post{index}"] = voice.add(f"Earshot hears {clip['language']}, translates it, and detects: {said}.")
            else:
                line[f"pre{index}"] = voice.add(f"A {person} says:" if index == 0 else f"A {person}:" if index == 1 else f"Another {person}:")
                line[f"post{index}"] = voice.add(f"Earshot hears English, and detects: {said}." if index == 0 else f"Detected: {said}.")
        line["log"] = voice.add("Here is every voice, with what Whisper wrote down.")
        line["signal"] = voice.add("The models receive the sound wave, its spectrogram, and M F C C features.")
        line["results"] = voice.add(
            f"On speakers never heard in training: Whisper, {spoken_number(accuracy.get('whisper_small', ''))}. "
            f"Our wave to vec, {accuracy.get('w2v2_15ep', '').rstrip('%')}. "
            f"Random Forest, {accuracy.get('random_forest', '').rstrip('%')}.")
        line["end"] = voice.add("The code and every result are on GitHub.")
        voice.save()
        events["narration"] = []

        def speak(key: str, at_least: float = 0.0) -> None:
            """Start a line of the voice-over now and wait until it has been said."""
            number = line[key]
            events["narration"].append({"file": f"narration/{number:02d}.wav", "at": now()})
            page.wait_for_timeout(int(1000 * max(at_least, voice.seconds(number) + PAUSE)))

        page.evaluate(SETUP_JS)
        page.wait_for_timeout(1400)
        cap = lambda html: page.evaluate("(h) => { document.getElementById('demo-caption').innerHTML = `<div>${h}</div>`; }", html)
        # jump, do not glide: a gliding scroll is drawn unevenly while the models keep the processor busy
        scroll = lambda selector, gap=70: page.evaluate(
            "([s, g]) => window.scrollTo({top: document.querySelector(s).getBoundingClientRect().top + window.scrollY - g,"
            " behavior: 'instant'})", [selector, gap])

        def play(clip: dict, intro: str, index: int) -> None:
            cap(intro)
            speak(f"pre{index}", 0.6)                    # the voice-over stops before the real voice starts
            before = page.locator("#log-body tr").count()
            pressed = now()
            page.evaluate("(n) => document.querySelector(`.sample[data-name=\"${n}\"]`).click()", clip["name"])
            page.wait_for_function("(n) => document.querySelectorAll('#log-body tr').length > n", arg=before,
                                   timeout=120000)
            events["clips"].append({"file": clip["file"], "pressed": pressed, "answered": now()})
            # what the page shows for each recogniser and the language, compared with the saved check
            shown = page.eval_on_selector_all(".model-card", "els => els.map(e => [e.dataset.run, e.dataset.phrase])")
            for run, phrase_id in shown:
                row = expected.get((clip["file"], run))
                if row is None or row["phrase_id"] != phrase_id:
                    differences.append(f"{clip['file']} / {run}: the site shows {phrase_id}, {CHECK.name} has "
                                       f"{row and row['phrase_id']}")
            language = page.evaluate("() => { const c = document.querySelector('#verdict-chips .is-lang');"
                                     " return c ? c.dataset.language : ''; }")
            saved = expected.get((clip["file"], "whisper_small"), {})
            should = language_of(saved.get("spoken_language", "")) if float(saved.get("spoken_probability") or 0) >= SURE else "unclear"
            if language != should:
                differences.append(f"{clip['file']}: the site hears {language}, {CHECK.name} has {should}")
            command = page.inner_text("#phrase")
            if command != saved.get("text"):
                differences.append(f"{clip['file']}: the site detects {command}, the voice-over says {saved.get('text')}")
            if clip.get("mode") == "any":
                cap(f"Earshot hears <b>{language}</b>, translates it and detects <b>&ldquo;{command}&rdquo;</b>")
            else:
                cap(f"Earshot hears <b>{language}</b> and detects <b>&ldquo;{command}&rdquo;</b>")
            page.wait_for_timeout(250)
            speak(f"post{index}", HOLD)

        events["start"] = now()
        cap("<b>Earshot</b> listens to a voice and tells which of <b>50 smart-home commands</b> was said")
        page.wait_for_timeout(300)
        speak("intro", 3.5)

        page.evaluate("document.body.classList.add('demo-studio')")
        scroll("#try", 10)
        cap("The voices are <b>real people</b>, not our team and not from our training data<br>"
            "<span>Recordings: SLURP dataset and Tatoeba (CC BY-NC 4.0)</span>")
        speak("people", 2.4)

        for index, clip in enumerate(clips):
            if clip.get("mode") == "any":
                play(clip, f"Real voice {index + 1}, in <b>{clip['language']}</b>: &ldquo;{clip['spoken']}&rdquo; "
                           f"<span>= {clip['meaning']}</span>", index)
            else:
                who = clip["voice"].split(",")[0].lower()
                play(clip, f"Real voice {index + 1} &middot; a {who} says: <b>&ldquo;{clip['spoken']}&rdquo;</b>", index)

        page.evaluate("document.body.classList.remove('demo-studio')")
        cap("Every voice of this video: what was said, the language heard, what Whisper wrote down, the command")
        scroll("#log", 84)
        speak("log", 3.0)

        cap("What the recognisers receive: the sound wave, its spectrogram and the MFCC features")
        scroll("#signal", 76)
        speak("signal", 2.6)

        cap(f"On speakers never heard in training: Whisper <b>{accuracy.get('whisper_small', 'TBD')}</b>, our fine-tuned "
            f"wav2vec&nbsp;2.0 <b>{accuracy.get('w2v2_15ep', 'TBD')}</b>, Random Forest <b>{accuracy.get('random_forest', 'TBD')}</b>")
        scroll("#results", 76)
        speak("results", 4.0)

        n_clips = len({row["file"] for row in rows})
        cap("<b>github.com/minhaz-42/Voices-Speech-Recognition-445</b><br>"
            f"<span>code, results of every model, and every answer for all {n_clips} real clips "
            "(results/demo_voices/real_voices.csv)</span>")
        speak("end", 3.0)
        page.wait_for_timeout(600)
        events["end"] = now()
        video = page.video
        ctx.close()
        events["video"] = str(video.path())
        (OUT / "events.json").write_text(json.dumps(events, indent=1), encoding="utf-8")
        browser.close()
    print(json.dumps(events["clips"], indent=1))
    if differences:
        raise SystemExit("The site's answers differ from the clip check; run app.py --check-list again, then "
                         "re-record:\n  " + "\n  ".join(differences))
    print(f"every answer on screen matches {CHECK}")


if __name__ == "__main__":
    main()
