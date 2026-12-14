"""The presentations as PowerPoint files (tasks T27, T28): ``others/final_presentation.pptx`` and
``others/update_presentation.pptx``.

The course asks for a PPTX file whose every slide has a footer with the group number and the
names of all members. The slides themselves are written once, in ``docs/sources/slides.template.html``
(numbers filled from ``results/`` by ``support/presentation.py``, which also writes the footer on
every slide from the ``course`` and ``team`` sections of the config). This module turns the
rendered ``docs/sources/slides.pdf`` into a PPTX with one full-size picture per slide, so the PowerPoint
file always shows exactly the slides of the PDF.

Needs ``pdftoppm`` (Poppler: ``brew install poppler`` / ``apt install poppler-utils``).

Usage::

    python -m support.presentation      # fill the slides from results/ and render docs/sources/slides.pdf
    python -m support.slides_pptx       # docs/sources/slides.pdf -> others/final_presentation.pptx
    python -m support.slides_pptx --update   # docs/sources/update_slides.pdf -> others/update_presentation.pptx
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from support.config import PROJECT_ROOT, load_config

SLIDE_WIDTH_PX, SLIDE_HEIGHT_PX = 1280, 720      # the size of one slide in docs/sources/slides.template.html
EMU_PER_PX = 9525                                # PowerPoint units per CSS pixel (96 dpi)


def footer_text(cfg: dict[str, Any] | None = None) -> str:
    """The footer of every slide: ``Group <n> · <name> · <name> …`` from the config.

    A group number that is not filled in yet is shown as ``TBD``.
    """
    cfg = cfg if cfg is not None else load_config()
    group = (cfg.get("course") or {}).get("group")
    names = [member["name"] for member in cfg.get("team") or []]
    return " · ".join([f"Group {group if group not in (None, '') else 'TBD'}"] + names)


def pdf_to_images(pdf: Path, out_dir: Path, scale: float = 2.0, quality: int = 88) -> list[Path]:
    """One JPEG per page of ``pdf``, in page order.

    Raises:
        RuntimeError: If ``pdftoppm`` is not installed.
    """
    tool = shutil.which("pdftoppm")
    if tool is None:
        raise RuntimeError("pdftoppm not found: install Poppler (brew install poppler / apt install poppler-utils)")
    out_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run([tool, "-jpeg", "-jpegopt", f"quality={quality}", "-scale-to-x", str(int(SLIDE_WIDTH_PX * scale)),
                    "-scale-to-y", str(int(SLIDE_HEIGHT_PX * scale)), str(pdf), str(out_dir / "slide")],
                   check=True, capture_output=True, timeout=300)
    return sorted(out_dir.glob("slide*.jpg"), key=lambda p: int(p.stem.split("-")[-1]))


def images_to_pptx(images: list[Path], out: Path, notes: str = "") -> Path:
    """A 16:9 presentation with one full-size picture per slide.

    Args:
        images: The slide pictures, in order.
        out: The ``.pptx`` file to write.
        notes: Text stored in every slide's notes (the footer text, so it can also be searched).
    """
    from pptx import Presentation
    from pptx.util import Emu

    if not images:
        raise ValueError("no slide images")
    deck = Presentation()
    deck.slide_width, deck.slide_height = Emu(SLIDE_WIDTH_PX * EMU_PER_PX), Emu(SLIDE_HEIGHT_PX * EMU_PER_PX)
    blank = deck.slide_layouts[6]
    for image in images:
        slide = deck.slides.add_slide(blank)
        slide.shapes.add_picture(str(image), 0, 0, width=deck.slide_width, height=deck.slide_height)
        if notes:
            slide.notes_slide.notes_text_frame.text = notes
    out.parent.mkdir(parents=True, exist_ok=True)
    deck.save(str(out))
    return out


def build(pdf: str | Path = "docs/sources/slides.pdf", out: str | Path = "others/final_presentation.pptx",
          cfg: dict[str, Any] | None = None) -> Path:
    """``docs/sources/slides.pdf`` → ``others/final_presentation.pptx``; returns the file written."""
    pdf = PROJECT_ROOT / pdf if not Path(pdf).is_absolute() else Path(pdf)
    out = PROJECT_ROOT / out if not Path(out).is_absolute() else Path(out)
    if not pdf.exists():
        raise FileNotFoundError(f"{pdf} does not exist: run python -m support.presentation first")
    with tempfile.TemporaryDirectory() as tmp:
        return images_to_pptx(pdf_to_images(pdf, Path(tmp)), out, footer_text(cfg))


def main() -> None:
    """Write the final presentation as a PPTX file."""
    parser = argparse.ArgumentParser(description="docs/sources/slides.pdf -> others/final_presentation.pptx")
    parser.add_argument("--pdf", default="docs/sources/slides.pdf", help="the rendered slides (default: docs/sources/slides.pdf)")
    parser.add_argument("--out", default="others/final_presentation.pptx", help="the PPTX file to write")
    parser.add_argument("--update", action="store_true",
                        help="the project update slides: docs/sources/update_slides.pdf -> others/update_presentation.pptx")
    args = parser.parse_args()
    if args.update:
        args.pdf, args.out = "docs/sources/update_slides.pdf", "others/update_presentation.pptx"
    out = build(args.pdf, args.out)
    print(f"saved: {out.relative_to(PROJECT_ROOT) if out.is_relative_to(PROJECT_ROOT) else out} "
          f"({out.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
