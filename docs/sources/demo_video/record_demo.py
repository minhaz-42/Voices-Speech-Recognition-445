"""Record the Earshot demo site (``python app.py``) as a captioned one-minute screen video (T27).

Drives the real site in Chrome with Playwright: it uploads test clips spoken by different voices,
first English accents, then other languages with "Any language" switched on, and shows the
detected command of each, the session table, the signal panels and the results chart. Captions
replace narration. It writes the raw browser video and ``events.json`` (when each clip was
uploaded and answered); ``edit_demo.py`` then cuts the processing waits and lays the clips on the
soundtrack, so every voice is heard while its answer appears.

Every number in a caption is read from the repository at recording time: the accuracies from the
site's own ``/api/meta`` (``results/``) and the totals of the clip check from
``results/demo_voices/system_voices.csv``. The script also compares every answer on screen with
that table and stops with an error if one differs, so the video cannot disagree with the file.

Needs Playwright, which is not in requirements.txt (only this script uses it)::

    pip install playwright && python -m playwright install ffmpeg
    python docs/sources/demo_video/make_voices.py outputs/demo_voices          # the test clips (macOS voices)
    python app.py --check-list outputs/demo_voices/clips.csv --whisper --out results/demo_voices/system_voices.csv
    python app.py --port 7863                                            # in another terminal
    python docs/sources/demo_video/record_demo.py http://127.0.0.1:7863/ outputs/demo_video outputs/demo_voices
    python docs/sources/demo_video/edit_demo.py outputs/demo_video outputs/demo_voices others/demo_video.mp4

Chrome must be installed. It runs as a normal window placed off-screen, because headless
recording can show half-repainted frames after scrolling.
"""

import csv
import json
import sys
import time
from pathlib import Path

import soundfile as sf
from playwright.sync_api import sync_playwright

URL, OUT, CLIPS = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
CHECK = Path(sys.argv[4]) if len(sys.argv) > 4 else Path("results/demo_voices/system_voices.csv")
W, H, BAND = 1280, 800, 80          # the caption band takes the bottom 80 px
SHOWN = ["english-us", "english-uk", "english-india", "spanish", "german", "bengali", "chinese"]  # `name` in clips.csv
LEAD = 0.30                         # seconds between the upload and the first sound in the edit
HOLD = 2.9                          # seconds each answer stays on screen

SETUP_JS = """
() => {
  const style = document.createElement('style');
  style.textContent = `
    body { padding-bottom: %(band)dpx; }
    .listen { min-height: calc(100vh - 56px - %(band)dpx); }
    html { scroll-behavior: auto !important; overflow-anchor: none; }
    #demo-caption { position: fixed; left: 0; right: 0; bottom: 0; height: %(band)dpx; z-index: 99999;
      display: flex; align-items: center; justify-content: center; text-align: center; padding: 0 40px;
      background: #17191c; color: #f5f1e8; font: 500 22px/1.3 "IBM Plex Sans", "Segoe UI", Arial, sans-serif; }
    #demo-caption b { color: #ff8a6f; font-weight: 600; }
    #demo-caption span { opacity: .72; font-weight: 400; }`;
  document.head.appendChild(style);
  const bar = document.createElement('div');
  bar.id = 'demo-caption';
  document.body.appendChild(bar);
}
""" % {"band": BAND}


def totals(check: Path) -> dict[str, str]:
    """``correct/total`` of the clip check per recogniser and mode, e.g. ``{"whisper_small:any": "6/8"}``."""
    out: dict[str, list[int]] = {}
    with open(check, encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            key = f"{row['recognizer']}:{row['mode']}"
            done = out.setdefault(key, [0, 0])
            done[0] += row["correct"].strip().lower() == "true"
            done[1] += 1
    return {key: f"{a}/{b}" for key, (a, b) in out.items()}


def recorded_answers(check: Path) -> dict[tuple[str, str], str]:
    """``{(file, recogniser): phrase ID}`` of the clip check."""
    with open(check, encoding="utf-8") as handle:
        return {(row["file"], row["recognizer"]): row["phrase_id"] for row in csv.DictReader(handle)}


def main() -> None:
    with open(CLIPS / "clips.csv", encoding="utf-8") as handle:
        listed = {row["name"]: row for row in csv.DictReader(handle)}
    expected = recorded_answers(CHECK)
    differences: list[str] = []
    clips = [listed[name] for name in SHOWN if name in listed]
    check = totals(CHECK)
    events: dict = {"clips": []}

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=False,
                                    args=["--window-position=-3000,0", f"--window-size={W + 20},{H + 100}",
                                          # the window is off-screen: keep Chrome from slowing its page down
                                          "--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding",
                                          "--disable-background-timer-throttling"])
        ctx = browser.new_context(viewport={"width": W, "height": H}, device_scale_factor=1,
                                  record_video_dir=str(OUT), record_video_size={"width": W, "height": H})
        t0 = time.monotonic()
        now = lambda: round(time.monotonic() - t0, 3)
        page = ctx.new_page()

        state = {"release": 0.0}

        def hold_answer(route):
            """Let the answer through only after the voice has been heard in full."""
            response = route.fetch()
            time.sleep(max(0.0, state["release"] - time.monotonic()))
            route.fulfill(response=response)

        page.route("**/api/analyse*", hold_answer)
        page.goto(URL)
        page.wait_for_selector(".bar-row")
        meta = page.evaluate("fetch('/api/meta').then(r => r.json())")
        if meta["whisper"]["status"] != "ready":
            raise SystemExit("Whisper is not ready yet: wait until the site's start page shows it as ready.")
        accuracy = {r["run"]: f"{100 * r['unseen']:.1f}%" for r in meta["results"] if r["unseen"] is not None}
        on_screen = ["whisper_small", *[m["run"] for m in meta["models"]]]   # the order of the rows of answers
        page.evaluate(SETUP_JS)
        page.wait_for_timeout(1200)
        cap = lambda html: page.evaluate("(h) => { document.getElementById('demo-caption').innerHTML = `<div>${h}</div>`; }", html)
        # jump, do not glide: a gliding scroll is drawn unevenly while the models keep the processor busy
        scroll = lambda selector: page.evaluate(
            "(s) => window.scrollTo({top: document.querySelector(s).getBoundingClientRect().top + window.scrollY - 64,"
            " behavior: 'instant'})", selector)

        def play(clip: dict, number: int) -> None:
            seconds = sf.info(CLIPS / clip["file"]).duration
            meaning = f" <span>= {clip['meaning']}</span>" if clip["meaning"] else ""
            cap(f"Voice {number} &middot; <b>{clip['language']}</b>: &ldquo;{clip['spoken']}&rdquo;{meaning}")
            page.wait_for_timeout(350)
            before = page.locator("#log-body tr").count()
            state["release"] = time.monotonic() + LEAD + seconds + 0.25
            page.set_input_files("#file", str(CLIPS / clip["file"]))
            uploaded = now()
            page.wait_for_function("(n) => document.querySelectorAll('#log-body tr').length > n", arg=before,
                                   timeout=120000)
            events["clips"].append({"file": clip["file"], "uploaded": uploaded, "answered": now(),
                                    "seconds": round(seconds, 3)})
            shown = page.eval_on_selector_all("#model-list li .m-answer small", "els => els.map(e => e.textContent)")
            for recogniser, phrase_id in zip(on_screen, shown):
                if expected.get((clip["file"], recogniser)) != phrase_id:
                    differences.append(f"{clip['file']} / {recogniser}: the site shows {phrase_id}, {CHECK.name} has "
                                       f"{expected.get((clip['file'], recogniser))}")
            page.wait_for_timeout(int(HOLD * 1000))

        events["start"] = now()
        cap("<b>Earshot</b> &middot; the TenVoices demo: which of 50 spoken commands was said? "
            "<span>Test clips: system text-to-speech voices.</span>")
        page.wait_for_timeout(4300)

        english = [c for c in clips if c["mode"] != "any"]
        others = [c for c in clips if c["mode"] == "any"]
        for number, clip in enumerate(english, start=1):
            play(clip, number)

        cap("Now <b>any language</b>: Whisper detects it and translates the speech to English, then matches")
        page.click('button[data-mode="any"]')
        page.wait_for_timeout(2300)
        for number, clip in enumerate(others, start=len(english) + 1):
            play(clip, number)

        languages = len({c["language"].split(" (")[0] for c in clips})
        cap(f"{len(clips)} voices, {languages} languages: what Whisper heard and the command detected for each")
        scroll("#log")
        page.wait_for_timeout(4200)

        cap("What the models receive: waveform, log-mel spectrogram and MFCCs of the last clip")
        scroll("#signal")
        page.wait_for_timeout(3600)

        cap(f"On speakers never heard in training: Whisper <b>{accuracy.get('whisper_small', 'TBD')}</b>, fine-tuned "
            f"wav2vec&nbsp;2.0 <b>{accuracy.get('w2v2_15ep', 'TBD')}</b>, Random Forest <b>{accuracy.get('random_forest', 'TBD')}</b>")
        scroll("#results")
        page.wait_for_timeout(4300)

        cap(f"All test clips: Whisper found the command in <b>{check.get('whisper_small:english', '?')}</b> English "
            f"and <b>{check.get('whisper_small:any', '?')}</b> other-language clips<br>"
            "<span>github.com/minhaz-42/Voices-Speech-Recognition-445</span>")
        page.wait_for_timeout(3800)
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
