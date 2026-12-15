"""Take the picture of the Earshot site used in the report, the slides and the README (T27).

Opens the running site, presses the first real voice, waits for the answer and saves the three
steps of the page (the voices, the detected command, the answer of each recogniser) as
``images/earshot.png``. Nothing is staged: the picture shows what the site answered.

Usage (the site must be running and Whisper ready; needs Playwright and Chrome, like ``record_demo.py``)::

    python app.py --port 7863                                            # in another terminal
    python docs/sources/demo_video/screenshot.py http://127.0.0.1:7863/ images/earshot.png
"""

import io
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

URL, OUT = sys.argv[1], sys.argv[2]
W, H, TOP, WIDTH = 1440, 900, 62, 1280   # the browser window, the height of the site's top bar, the saved width

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True,
                                args=["--mute-audio", "--autoplay-policy=no-user-gesture-required"])
    page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
    page.goto(URL)
    page.wait_for_selector(".sample")
    if page.evaluate("fetch('/api/meta').then(r => r.json()).then(m => m.whisper.status)") != "ready":
        raise SystemExit("Whisper is not ready yet: wait until the site shows it as ready.")
    page.add_style_tag(content="html { scroll-behavior: auto !important; } .models-note { display: none; }")
    page.evaluate("window.scrollTo({top: document.querySelector('#try').getBoundingClientRect().top + window.scrollY - 72,"
                  " behavior: 'instant'})")
    page.evaluate("document.querySelector('.sample').click()")
    page.wait_for_function("document.querySelectorAll('#log-body tr').length > 0", timeout=120000)
    page.wait_for_timeout(1200)
    bottom = page.evaluate("document.querySelector('.panel-models').getBoundingClientRect().bottom")
    shot = page.screenshot(clip={"x": 0, "y": TOP, "width": W, "height": min(H - TOP, bottom - TOP + 14)})
    browser.close()

image = Image.open(io.BytesIO(shot)).convert("RGB")
image = image.resize((WIDTH, round(image.height * WIDTH / image.width)), Image.LANCZOS)
image.save(OUT, optimize=True)
print(f"saved: {OUT} ({image.width}x{image.height})")
