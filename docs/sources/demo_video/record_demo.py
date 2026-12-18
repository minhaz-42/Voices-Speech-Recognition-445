"""Record the demo website (``python app.py``) as a narrated one-minute screen video (T27).

The video tells one short story, and the voice-over carries it:

1. the question (can a computer recognise a command from a voice it has never heard?) and what
   the demo website is, over the start page;
2. the three steps of the site, and that the voices are real people who are not in our data;
3. three real voices (``outputs/real_voices``, see ``get_real_voices.py``): a man and a woman
   speaking a command in English, and a German speaker. For each, the site plays the voice and
   shows the command it detected, the language it heard and the answer of each recogniser;
4. the measured result on speakers never heard in training, over the results chart;
5. where the code and the results are.

``SCRIPT`` below is the whole text. The commands and numbers in it are filled in from the
repository (the clip check and ``results/all_results.csv``), and while recording the script
compares them, and every answer and language on screen, with the site: if anything differs it
stops, so the video cannot say or show something the files do not.

The three voices are examples: they were chosen among the clips whose command Whisper finds and
whose language it names with confidence. What every recogniser answers for all the clips, right
or wrong, is in ``results/demo_voices/real_voices.csv``, and the last caption says so.

The voice-over (``narration.py``) is your own recordings when you pass a folder with ``01.wav``,
``02.wav``, … (for example lines generated with a voice of elevenlabs.io: ``--script-only``
writes the lines to record), otherwise an ElevenLabs voice when a key is set, otherwise the macOS
voice. It never speaks while a real voice is heard, and when it would make the video longer than
a minute it is sped up a little.

Needs Playwright, which is not in requirements.txt (only this script uses it)::

    pip install playwright && python -m playwright install ffmpeg
    python docs/sources/demo_video/get_real_voices.py outputs/real_voices      # the real voices
    python app.py --check-list outputs/real_voices/clips.csv --whisper --out results/demo_voices/real_voices.csv
    python docs/sources/demo_video/record_demo.py --script-only outputs/demo_video/voice_lines.txt   # the lines to record
    python app.py --port 7863                                            # in another terminal
    python docs/sources/demo_video/record_demo.py http://127.0.0.1:7863/ outputs/demo_video outputs/real_voices \
        [--narration <folder with 01.wav, 02.wav, …>]
    python docs/sources/demo_video/edit_demo.py outputs/demo_video outputs/real_voices others/demo_video.mp4

Chrome must be installed. It runs as a normal window placed off-screen, because headless
recording can show half-repainted frames after scrolling; its sound is muted (the voices are
added by ``edit_demo.py``).
"""

import argparse
import csv
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from narration import Narration  # noqa: E402  (the module next to this script)

ROOT = Path(__file__).resolve().parents[3]
W, H, BAND = 1440, 900, 92          # recorded larger and scaled to 1280x800; the caption band takes the bottom
SHOWN = ["voice-1", "voice-2", "voice-15"]   # `name` in clips.csv: a man, a woman, a German speaker
HOLD = 1.6                          # seconds each answer stays on screen at least
PAUSE = 0.35                        # seconds of quiet after each line of the voice-over
LIMIT = 59.0                        # seconds the recording may last (edit_demo.py fills it up to 59.5)
SURE = 0.5                          # as in support/web/app.js: below this the site calls the language unclear

# The voice-over, line by line: (key, text). {command1} … are the commands the clip check found for
# the three voices, {whisper} and {ours} the accuracies on unseen speakers from results/all_results.csv.
SCRIPT = [
    ("question", "Can a computer recognise a spoken command, from a voice it has never heard?"),
    ("earshot", "This is the demo website of our project."),
    ("people", "It knows fifty smart-home commands. These voices are real people, and none of them is in our training data."),
    ("pre0", "Listen."),
    ("post0", "The system hears English, and finds the command: {command0}."),
    ("pre1", "Another voice."),
    ("post1", "Three recognisers answer: Whisper, our own fine-tuned network, and a classic model."),
    ("pre2", "And in {language2}."),
    ("post2", "It names the language, translates it, and finds: {command2}."),
    ("results", "On speakers it never heard, Whisper is right {whisper} percent of the time, and our fine-tuned network, {ours} percent."),
    ("end", "The code and every result are on GitHub."),
]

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
  // only the script scrolls: a mouse wheel, trackpad or key press on the recording window is ignored
  const stop = (e) => e.preventDefault();
  for (const type of ['wheel', 'touchmove']) window.addEventListener(type, stop, {passive: false, capture: true});
  window.addEventListener('keydown', (e) => { if ([' ', 'PageDown', 'PageUp', 'ArrowDown', 'ArrowUp', 'Home', 'End'].includes(e.key)) e.preventDefault(); }, true);
  window.scrollTo(0, 0);
}
""" % {"band": BAND}


def language_of(code: str) -> str:
    """English name of a Whisper language code, as the site shows it."""
    from transformers.models.whisper.tokenization_whisper import LANGUAGES

    return LANGUAGES.get(code, code).title()


def read_rows(path: Path) -> list[dict[str, str]]:
    with open(path, encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def unseen_accuracy(results: Path, dataset: str = "fsc") -> dict[str, str]:
    """``{run: "98.7"}``: accuracy on unseen speakers in percent, from ``results/all_results.csv``."""
    return {row["run"]: f"{100 * float(row['unseen_accuracy']):.1f}" for row in read_rows(results)
            if row["dataset"] == dataset and row["unseen_accuracy"]}


def script_lines(clips: list[dict], expected: dict, accuracy: dict[str, str]) -> list[tuple[str, str]]:
    """The voice-over with the commands and numbers of the repository filled in."""
    values = {"whisper": accuracy["whisper_small"], "ours": accuracy["w2v2_15ep"]}
    for index, clip in enumerate(clips):
        values[f"command{index}"] = expected[(clip["file"], "whisper_small")]["text"]
        values[f"language{index}"] = clip["language"]
    return [(key, text.format(**values)) for key, text in SCRIPT]


def main() -> None:
    parser = argparse.ArgumentParser(description="Record the narrated demo video of the demo website.")
    parser.add_argument("url", nargs="?", help="the running site, e.g. http://127.0.0.1:7863/")
    parser.add_argument("out", nargs="?", default="outputs/demo_video", help="folder for the raw recording")
    parser.add_argument("clips", nargs="?", default="outputs/real_voices", help="folder of the real voices (clips.csv)")
    parser.add_argument("--check", default="results/demo_voices/real_voices.csv", help="the clip check")
    parser.add_argument("--results", default="results/all_results.csv", help="the results table")
    parser.add_argument("--narration", default=None, help="folder with your own 01.wav, 02.wav, … of the voice-over")
    parser.add_argument("--script-only", metavar="FILE", default=None,
                        help="write the lines of the voice-over to FILE (one per line) and stop")
    args = parser.parse_args()
    out, clips_dir, check_path = Path(args.out), Path(args.clips), Path(args.check)

    listed = {row["name"]: row for row in read_rows(clips_dir / "clips.csv")}
    rows = read_rows(check_path)
    expected = {(row["file"], row["recognizer"]): row for row in rows}
    clips = [listed[name] for name in SHOWN]
    accuracy = unseen_accuracy(ROOT / args.results)
    lines = script_lines(clips, expected, accuracy)
    if args.script_only:
        Path(args.script_only).parent.mkdir(parents=True, exist_ok=True)
        Path(args.script_only).write_text("\n".join(text for _, text in lines) + "\n", encoding="utf-8")
        words = sum(len(text.split()) for _, text in lines)
        print(f"{len(lines)} lines, {words} words -> {args.script_only}")
        return
    if not args.url:
        parser.error("give the address of the running site, or --script-only FILE")

    import soundfile as sf
    from playwright.sync_api import sync_playwright

    differences: list[str] = []
    events: dict = {"clips": [], "size": [W, H]}

    # the voice-over, made before the recording starts and sped up a little if the minute would be exceeded
    voice = Narration(out / "narration", Path(args.narration) if args.narration else None)
    line = {key: voice.add(text) for key, text in lines}
    # everything that is not voice-over: the real voices, the pauses and the short waits between the steps
    other = sum(sf.info(clips_dir / clip["file"]).duration + 0.95 for clip in clips) + PAUSE * len(lines) + 2.0
    voice.make()
    if voice.total() + other > LIMIT:
        voice.speed = min(1.15, 1.02 * voice.total() / (LIMIT - other))
        print(f"voice-over {voice.total():.1f} s is too long for one minute: sped up by {voice.speed:.2f}", flush=True)
        voice.make()
    print(f"voice-over: {voice.source}, {voice.total():.1f} s in {len(voice.lines)} lines", flush=True)
    events["narration"], events["narrator"] = [], voice.source

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=False,
                                    args=["--window-position=-3000,0", f"--window-size={W + 20},{H + 100}",
                                          "--mute-audio", "--autoplay-policy=no-user-gesture-required",
                                          # the window is off-screen: keep Chrome from slowing its page down
                                          "--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding",
                                          "--disable-background-timer-throttling"])
        ctx = browser.new_context(viewport={"width": W, "height": H}, device_scale_factor=1,
                                  record_video_dir=str(out), record_video_size={"width": W, "height": H})
        t0 = time.monotonic()
        now = lambda: round(time.monotonic() - t0, 3)
        page = ctx.new_page()
        page.goto(args.url)
        page.wait_for_selector(".bar-row")
        page.wait_for_selector(".sample")
        meta = page.evaluate("fetch('/api/meta').then(r => r.json())")
        if meta["whisper"]["status"] != "ready":
            raise SystemExit("Whisper is not ready yet: wait until the site shows it as ready.")
        on_site = {r["run"]: f"{100 * r['unseen']:.1f}" for r in meta["results"] if r["unseen"] is not None}
        for run in ("whisper_small", "w2v2_15ep", "random_forest"):
            if on_site.get(run) != accuracy.get(run):
                differences.append(f"accuracy of {run}: the site shows {on_site.get(run)}, the results table {accuracy.get(run)}")
        page.evaluate(SETUP_JS)
        page.wait_for_timeout(1400)
        cap = lambda html: page.evaluate("(h) => { document.getElementById('demo-caption').innerHTML = `<div>${h}</div>`; }", html)
        # jump, do not glide: a gliding scroll is drawn unevenly while the models keep the processor busy
        scroll = lambda selector, gap=70: page.evaluate(
            "([s, g]) => window.scrollTo({top: document.querySelector(s).getBoundingClientRect().top + window.scrollY - g,"
            " behavior: 'instant'})", [selector, gap])

        def speak(key: str, at_least: float = 0.0) -> None:
            """Start a line of the voice-over now and wait until it has been said."""
            number = line[key]
            events["narration"].append({"file": f"narration/{number:02d}.wav", "at": now()})
            page.wait_for_timeout(int(1000 * max(at_least, voice.seconds(number) + PAUSE)))

        def play(index: int, intro: str, after: str) -> None:
            """One real voice: the line before it, the voice, then the answer with the line after it."""
            clip = clips[index]
            cap(intro)
            speak(f"pre{index}", 0.5)                    # the voice-over stops before the real voice starts
            before = page.locator("#log-body tr").count()
            pressed = now()
            page.evaluate("(n) => document.querySelector(`.sample[data-name=\"${n}\"]`).click()", clip["name"])
            page.wait_for_function("(n) => document.querySelectorAll('#log-body tr').length > n", arg=before,
                                   timeout=120000)
            events["clips"].append({"file": clip["file"], "pressed": pressed, "answered": now()})
            # what the page shows for each recogniser, the language and the command, compared with the saved check
            shown = page.eval_on_selector_all(".model-card", "els => els.map(e => [e.dataset.run, e.dataset.phrase])")
            for run, phrase_id in shown:
                row = expected.get((clip["file"], run))
                if row is None or row["phrase_id"] != phrase_id:
                    differences.append(f"{clip['file']} / {run}: the site shows {phrase_id}, {check_path.name} has "
                                       f"{row and row['phrase_id']}")
            language = page.evaluate("() => { const c = document.querySelector('#verdict-chips .is-lang');"
                                     " return c ? c.dataset.language : ''; }")
            saved = expected.get((clip["file"], "whisper_small"), {})
            should = language_of(saved.get("spoken_language", "")) if float(saved.get("spoken_probability") or 0) >= SURE else "unclear"
            if language != should or language != clip["language"]:
                differences.append(f"{clip['file']}: the site hears {language}, {check_path.name} has {should}, "
                                   f"the voice-over says {clip['language']}")
            command = page.inner_text("#phrase")
            if command != saved.get("text"):
                differences.append(f"{clip['file']}: the site detects {command}, the voice-over says {saved.get('text')}")
            cap(after.format(language=language, command=command))
            page.wait_for_timeout(250)
            speak(f"post{index}", HOLD)

        events["start"] = now()
        cap("Can a computer recognise a spoken command from <b>a voice it has never heard</b>?")
        page.wait_for_timeout(300)
        speak("question", 3.0)
        cap("This is the <b>demo website</b> of our project")
        speak("earshot", 2.5)

        page.evaluate("document.body.classList.add('demo-studio')")
        scroll("#try", 10)
        cap("It knows <b>50 smart-home commands</b> &middot; the voices are <b>real people</b>, not in our training data<br>"
            "<span>Recordings: SLURP dataset and Tatoeba (CC BY-NC 4.0)</span>")
        speak("people", 3.0)

        play(0, f"A real voice: <b>&ldquo;{clips[0]['spoken']}&rdquo;</b>",
             "The system hears <b>{language}</b> and finds the command <b>&ldquo;{command}&rdquo;</b>")
        play(1, f"Another real voice: <b>&ldquo;{clips[1]['spoken']}&rdquo;</b>",
             "Three recognisers answer: <b>Whisper</b> &middot; our fine-tuned <b>wav2vec&nbsp;2.0</b> &middot; a classic <b>Random Forest</b>")
        play(2, f"And in <b>{clips[2]['language']}</b>: &ldquo;{clips[2]['spoken']}&rdquo; <span>= {clips[2]['meaning']}</span>",
             "It names the language (<b>{language}</b>), translates it and finds <b>&ldquo;{command}&rdquo;</b>")

        page.evaluate("document.body.classList.remove('demo-studio')")
        cap(f"On speakers never heard in training: Whisper <b>{accuracy['whisper_small']}%</b> &middot; our fine-tuned "
            f"wav2vec&nbsp;2.0 <b>{accuracy['w2v2_15ep']}%</b>")
        scroll("#results", 76)
        speak("results", 4.0)

        n_clips = len({row["file"] for row in rows})
        credit = " &middot; voice-over: ElevenLabs (elevenlabs.io)" if "ElevenLabs" in voice.source else ""
        cap("<b>github.com/minhaz-42/Voices-Speech-Recognition-445</b><br>"
            f"<span>code, results of every model, and every answer for all {n_clips} real clips{credit}</span>")
        speak("end", 2.5)
        page.wait_for_timeout(500)
        events["end"] = now()
        video = page.video
        ctx.close()
        events["video"] = str(video.path())
        (out / "events.json").write_text(json.dumps(events, indent=1), encoding="utf-8")
        browser.close()
    print(json.dumps(events["clips"], indent=1))
    if differences:
        raise SystemExit("The site differs from the files; run app.py --check-list again, then re-record:\n  "
                         + "\n  ".join(differences))
    print(f"every answer on screen matches {check_path}")


if __name__ == "__main__":
    main()
