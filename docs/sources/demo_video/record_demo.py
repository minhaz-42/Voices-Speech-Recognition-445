"""Record the Earshot demo site (``python app.py``) as a captioned one-minute screen video (T27).

Drives the real site in Chrome with Playwright. It presses the real voices of the site one after
the other (``outputs/real_voices``, see ``get_real_voices.py``): four people speaking a command,
then a speech on video and a song, which are not commands. For each the site plays the voice and
shows the detected command and the answer of each recogniser. Then the session table, the
signal panels and the results chart. Captions in plain words replace narration. The script
writes the raw browser video and ``events.json`` (when each voice was pressed and answered);
``edit_demo.py`` then lays the voices on the soundtrack, so each one is heard while it is shown.

Every number in a caption is read from the repository at recording time: the accuracies from the
site's own ``/api/meta`` (``results/``) and the totals of the clip check from
``results/demo_voices/real_voices.csv``. The script also compares every answer on screen with
that table and stops with an error if one differs, so the video cannot disagree with the file.

Needs Playwright, which is not in requirements.txt (only this script uses it)::

    pip install playwright && python -m playwright install ffmpeg
    python docs/sources/demo_video/get_real_voices.py outputs/real_voices      # the real voices
    python app.py --check-list outputs/real_voices/clips.csv --whisper --out results/demo_voices/real_voices.csv
    python app.py --port 7863                                            # in another terminal
    python docs/sources/demo_video/record_demo.py http://127.0.0.1:7863/ outputs/demo_video outputs/real_voices
    python docs/sources/demo_video/edit_demo.py outputs/demo_video outputs/real_voices others/demo_video.mp4

Chrome must be installed. It runs as a normal window placed off-screen, because headless
recording can show half-repainted frames after scrolling; its sound is muted (the voices are
added by ``edit_demo.py``).
"""

import csv
import json
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

URL, OUT, CLIPS = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
CHECK = Path(sys.argv[4]) if len(sys.argv) > 4 else Path("results/demo_voices/real_voices.csv")
W, H, BAND = 1440, 900, 92          # recorded larger and scaled to 1280x800; the caption band takes the bottom
SHOWN = ["voice-1", "voice-2", "voice-3", "voice-4", "kennedy-video", "navy-song"]   # `name` in clips.csv
HOLD = 2.4                          # seconds each answer stays on screen
NAMES = {"whisper_small": "Whisper", "w2v2_15ep": "our wav2vec 2.0", "w2v2_15ep_noise": "our wav2vec 2.0",
         "random_forest": "Random Forest", "svm": "SVM", "knn": "k-NN", "w2v2_probe": "the linear probe"}

SETUP_JS = """
() => {
  const style = document.createElement('style');
  style.textContent = `
    html { scroll-behavior: auto !important; overflow-anchor: none; }
    body { padding-bottom: %(band)dpx; }
    .models-note { display: none; }
    #demo-caption { position: fixed; left: 0; right: 0; bottom: 0; height: %(band)dpx; z-index: 99999;
      display: flex; align-items: center; justify-content: center; text-align: center; padding: 0 44px;
      background: #0b1033; color: #fff; border-top: 5px solid #ffb703;
      font: 600 25px/1.28 "Bricolage Grotesque", "IBM Plex Sans", Arial, sans-serif; letter-spacing: -0.01em; }
    #demo-caption b { color: #ffb703; font-weight: 800; }
    #demo-caption span { color: #c5cbf5; font-weight: 500; font-size: 21px; }
    #demo-caption .ok { color: #3ddc97; font-weight: 800; }
    #demo-caption .no { color: #ff8fa3; font-weight: 800; }`;
  document.head.appendChild(style);
  const bar = document.createElement('div');
  bar.id = 'demo-caption';
  document.body.appendChild(bar);
}
""" % {"band": BAND}


def check_rows(check: Path) -> list[dict[str, str]]:
    """The rows of the clip check (``app.py --check-list``)."""
    with open(check, encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def totals(rows: list[dict[str, str]]) -> dict[str, str]:
    """``correct of total`` per recogniser for the command clips, and ``whisper_small:none`` for the others."""
    out: dict[str, list[int]] = {}
    for row in rows:
        command = row.get("kind", "command") == "command"
        if not command and row["recognizer"] != "whisper_small":
            continue
        done = out.setdefault(row["recognizer"] if command else "whisper_small:none", [0, 0])
        done[0] += row["correct"].strip().lower() == "true"
        done[1] += 1
    return {key: f"{a} of {b}" for key, (a, b) in out.items()}


def main() -> None:
    with open(CLIPS / "clips.csv", encoding="utf-8") as handle:
        listed = {row["name"]: row for row in csv.DictReader(handle)}
    rows = check_rows(CHECK)
    expected = {(row["file"], row["recognizer"]): row for row in rows}
    check = totals(rows)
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
        runs = ["whisper_small", *[m["run"] for m in meta["models"]]]
        page.evaluate(SETUP_JS)
        page.wait_for_timeout(1200)
        cap = lambda html: page.evaluate("(h) => { document.getElementById('demo-caption').innerHTML = `<div>${h}</div>`; }", html)
        # jump, do not glide: a gliding scroll is drawn unevenly while the models keep the processor busy
        scroll = lambda selector, gap=70: page.evaluate(
            "([s, g]) => window.scrollTo({top: document.querySelector(s).getBoundingClientRect().top + window.scrollY - g,"
            " behavior: 'instant'})", [selector, gap])

        def play(clip: dict, intro: str) -> None:
            cap(intro)
            page.wait_for_timeout(600)
            before = page.locator("#log-body tr").count()
            pressed = now()
            page.evaluate("(f) => document.querySelector(`.sample[data-file=\"${f}\"]`).click()", clip["file"])
            page.wait_for_function("(n) => document.querySelectorAll('#log-body tr').length > n", arg=before,
                                   timeout=120000)
            answered = now()
            seconds = page.evaluate("() => { const v = document.getElementById('now-video');"
                                    " return (v && !v.hidden && isFinite(v.duration)) ? v.duration : null; }")
            events["clips"].append({"file": clip["file"], "pressed": pressed, "answered": answered, "video_s": seconds})
            # what the page shows for each recogniser, compared with the saved check
            shown = page.eval_on_selector_all(".model-card", "els => els.map(e => [e.dataset.run, e.dataset.phrase, e.dataset.rejected])")
            verdicts = []
            for run, phrase_id, rejected in shown:
                row = expected.get((clip["file"], run))
                if row is None or row["phrase_id"] != phrase_id or (run == "whisper_small" and (row["rejected"].lower() == "true") != (rejected == "1")):
                    differences.append(f"{clip['file']} / {run}: the site shows {phrase_id} (rejected {rejected}), "
                                       f"{CHECK.name} has {row and row['phrase_id']} (rejected {row and row.get('rejected')})")
                if clip["expected"] != "none":
                    right = phrase_id == clip["expected"] and rejected != "1"
                    verdicts.append(f"{NAMES.get(run, run)} <span class='{'ok' if right else 'no'}'>{'✓' if right else '✗'}</span>")
            if clip["expected"] == "none":
                heard = page.inner_text("#heard .said")
                cap(f"Whisper wrote down {heard}: <b>not a command</b>, and Earshot says so")
            else:
                cap("Right command? &nbsp; " + " &nbsp;·&nbsp; ".join(verdicts))
            page.wait_for_timeout(int(HOLD * 1000))

        events["start"] = now()
        cap("<b>Earshot</b> listens to a voice and tells which of <b>50 smart-home commands</b> was said")
        page.wait_for_timeout(4000)

        scroll("#try", 72)
        cap("The voices are <b>real people</b>, not our team and not from our training data<br>"
            "<span>Recordings: SLURP dataset (CC BY-NC 4.0); NASA and US Navy Band (public domain)</span>")
        page.wait_for_timeout(2500)

        number = 0
        for clip in clips:
            if clip["expected"] != "none":
                number += 1
                who = clip["voice"].split(",")[0].lower()
                play(clip, f"Real voice {number} &middot; a {who} says: <b>&ldquo;{clip['spoken']}&rdquo;</b>")
            elif clip.get("kind") == "video":
                play(clip, "Not a command: a <b>video</b> of President Kennedy, 1962")
            else:
                play(clip, "Not a command: a <b>song</b> by the US Navy Band")

        cap("Every voice of this video: what was said, what Whisper wrote down, the command detected")
        scroll("#log", 84)
        page.wait_for_timeout(3600)

        cap("What the recognisers receive: the sound wave, its spectrogram and the MFCC features")
        scroll("#signal", 76)
        page.wait_for_timeout(2700)

        cap(f"On speakers never heard in training: Whisper <b>{accuracy.get('whisper_small', 'TBD')}</b>, our fine-tuned "
            f"wav2vec&nbsp;2.0 <b>{accuracy.get('w2v2_15ep', 'TBD')}</b>, Random Forest <b>{accuracy.get('random_forest', 'TBD')}</b>")
        scroll("#results", 76)
        page.wait_for_timeout(3800)

        neural = next((run for run in runs if run.startswith("w2v2")), "")
        cap(f"All 12 real clips: Whisper found <b>{check.get('whisper_small', '?')}</b> commands and rejected "
            f"<b>{check.get('whisper_small:none', '?')}</b> non-commands; wav2vec&nbsp;2.0 <b>{check.get(neural, '?')}</b><br>"
            "<span>github.com/minhaz-42/Voices-Speech-Recognition-445</span>")
        page.wait_for_timeout(3900)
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
