"""Take the picture of the demo website used in the report, the slides and the README (T27).

Opens the running site, presses one of the real voices, waits for the answer and saves the
three steps of the page (the voices, the detected command with the language heard, and the
answer of each recogniser) as ``images/demo_site.png``. Nothing is staged: the picture shows what the site answered.

Usage (the site must be running and Whisper ready; needs Playwright and Chrome, like ``record_demo.py``)::

    python app.py --port 7863                                            # in another terminal
    python docs/sources/demo_video/screenshot.py http://127.0.0.1:7863/ images/demo_site.png [voice-1]
"""

import io
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

URL, OUT = sys.argv[1], sys.argv[2]
VOICE = sys.argv[3] if len(sys.argv) > 3 else "voice-1"   # `name` in clips.csv
W, H, WIDTH = 1440, 1000, 1280                           # the browser window and the saved width

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True,
                                args=["--mute-audio", "--autoplay-policy=no-user-gesture-required"])
    page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
    page.goto(URL)
    page.wait_for_selector(".sample")
    if page.evaluate("fetch('/api/meta').then(r => r.json()).then(m => m.whisper.status)") != "ready":
        raise SystemExit("Whisper is not ready yet: wait until the site shows it as ready.")
    page.add_style_tag(content="html { scroll-behavior: auto !important; } .top, .models-note { display: none; }")
    page.evaluate("window.scrollTo({top: document.querySelector('#try').getBoundingClientRect().top + window.scrollY - 12,"
                  " behavior: 'instant'})")
    page.evaluate("(n) => document.querySelector(`.sample[data-name=\"${n}\"]`).click()", VOICE)
    page.wait_for_function("document.querySelectorAll('#log-body tr').length > 0", timeout=120000)
    page.wait_for_timeout(1200)
    bottom = page.evaluate("document.querySelector('.panel-models').getBoundingClientRect().bottom")
    shot = page.screenshot(clip={"x": 0, "y": 0, "width": W, "height": min(H, bottom + 18)})
    browser.close()

image = Image.open(io.BytesIO(shot)).convert("RGB")
image = image.resize((WIDTH, round(image.height * WIDTH / image.width)), Image.LANCZOS)
image.save(OUT, optimize=True)
print(f"saved: {OUT} ({image.width}x{image.height})")
