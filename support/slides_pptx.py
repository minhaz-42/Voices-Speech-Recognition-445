"""The presentations as PowerPoint files, plus a PDF copy of each (tasks T27, T28):
``others/final_presentation.pptx`` + ``.pdf`` and ``others/update_presentation.pptx`` + ``.pdf``.

The course asks for a PPTX file whose every slide has a footer with the group number and the
names of all members. The slides themselves are written once, in ``docs/sources/slides.template.html``
(numbers filled from ``results/`` by ``support/presentation.py``, which also writes the footer on
every slide from the ``course`` and ``team`` sections of the config). This module turns the
rendered ``docs/sources/slides.pdf`` into a PPTX with one full-size picture per slide, so the
PowerPoint file always shows exactly the slides of the PDF, and puts a copy of that PDF next to it.

The PPTX is kept as plain as possible so that PowerPoint, Keynote, Google Slides and LibreOffice
all open it: a 16:9 page, one picture per slide, no speaker-notes pages (Keynote refuses to open a
file whose notes pages were written by python-pptx) and no thumbnail or printer settings.

Needs ``pdftoppm`` (Poppler: ``brew install poppler`` / ``apt install poppler-utils``).

Usage::

    python -m support.presentation      # fill the slides from results/ and render docs/sources/slides.pdf
    python -m support.slides_pptx       # -> others/final_presentation.pptx and others/final_presentation.pdf
    python -m support.slides_pptx --update   # -> others/update_presentation.pptx and .pdf
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path
from typing import Any

from support.config import PROJECT_ROOT, load_config

SLIDE_WIDTH_PX, SLIDE_HEIGHT_PX = 1280, 720      # the size of one slide in docs/sources/slides.template.html
EMU_PER_PX = 9525                                # PowerPoint units per CSS pixel (96 dpi)
# parts of python-pptx's default template that no slide uses; some apps stumble over them
UNUSED_PARTS = ("docProps/thumbnail.jpeg", "ppt/printerSettings/printerSettings1.bin")


def footer_text(cfg: dict[str, Any] | None = None) -> str:
    """The footer of every slide: ``Group <n> · <name> · <name> …`` from the config.

    A group number that is not filled in yet is shown as ``TBD``.
    """
    cfg = cfg if cfg is not None else load_config()
    group = (cfg.get("course") or {}).get("group")
    names = [member["name"] for member in cfg.get("team") or []]
    return " · ".join([f"Group {group if group not in (None, '') else 'TBD'}"] + names)


def pdf_to_images(pdf: Path, out_dir: Path, scale: float = 1.5, quality: int = 90) -> list[Path]:
    """One JPEG per page of ``pdf``, in page order (1920 x 1080 by default).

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


def _strip_unused_parts(path: Path) -> None:
    """Rewrite the PPTX without ``UNUSED_PARTS``, their content-type entries and their relationships."""
    with zipfile.ZipFile(path) as src:
        items = [(info, src.read(info.filename)) for info in src.infolist() if info.filename not in UNUSED_PARTS]
    cleaned = []
    for info, data in items:
        if info.filename == "[Content_Types].xml":
            text = data.decode("utf-8")
            text = text.replace('<Default Extension="bin" ContentType="application/vnd.openxmlformats-officedocument.'
                                'presentationml.printerSettings"/>', "")
            data = text.encode("utf-8")
        elif info.filename.endswith(".rels"):
            text = data.decode("utf-8")
            for part in UNUSED_PARTS:
                name = part.split("/")[-1]
                start = text.find(name)
                while start != -1:
                    a, b = text.rfind("<Relationship ", 0, start), text.find("/>", start) + 2
                    text = text[:a] + text[b:]
                    start = text.find(name)
            data = text.encode("utf-8")
        cleaned.append((info.filename, data))
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as out:
        for name, data in cleaned:   # [Content_Types].xml stays the first entry, as Office expects
            out.writestr(name, data)


def images_to_pptx(images: list[Path], out: Path, title: str = "", footer: str = "") -> Path:
    """A 16:9 presentation with one full-size picture per slide.

    Args:
        images: The slide pictures, in order.
        out: The ``.pptx`` file to write.
        title: The document title (file properties).
        footer: Stored as the document's subject and as each picture's description (alt text), so
            the group and the names can also be searched; no speaker-notes pages are written.
    """
    from pptx import Presentation
    from pptx.util import Emu

    if not images:
        raise ValueError("no slide images")
    deck = Presentation()
    deck.slide_width, deck.slide_height = Emu(SLIDE_WIDTH_PX * EMU_PER_PX), Emu(SLIDE_HEIGHT_PX * EMU_PER_PX)
    size = deck.part._element.find("{http://schemas.openxmlformats.org/presentationml/2006/main}sldSz")
    if size is not None and size.get("type"):          # the template says "screen4x3": wrong for a 16:9 page
        del size.attrib["type"]
    deck.core_properties.title = title
    deck.core_properties.subject = footer
    deck.core_properties.author = footer.split(" · ", 1)[-1] if " · " in footer else ""
    blank = deck.slide_layouts[6]
    for number, image in enumerate(images, start=1):
        slide = deck.slides.add_slide(blank)
        picture = slide.shapes.add_picture(str(image), 0, 0, width=deck.slide_width, height=deck.slide_height)
        picture.name = f"Slide {number}"
        picture._element.nvPicPr.cNvPr.set("descr", f"Slide {number} · {footer}" if footer else f"Slide {number}")
    out.parent.mkdir(parents=True, exist_ok=True)
    deck.save(str(out))
    _strip_unused_parts(out)
    return out


def build(pdf: str | Path = "docs/sources/slides.pdf", out: str | Path = "others/final_presentation.pptx",
          cfg: dict[str, Any] | None = None, title: str = "", copy_pdf: bool = True) -> Path:
    """``docs/sources/slides.pdf`` → ``others/final_presentation.pptx`` (and a copy of the PDF next to it).

    Returns:
        The PPTX file written.
    """
    pdf = PROJECT_ROOT / pdf if not Path(pdf).is_absolute() else Path(pdf)
    out = PROJECT_ROOT / out if not Path(out).is_absolute() else Path(out)
    if not pdf.exists():
        raise FileNotFoundError(f"{pdf} does not exist: run python -m support.presentation first")
    with tempfile.TemporaryDirectory() as tmp:
        images_to_pptx(pdf_to_images(pdf, Path(tmp)), out, title, footer_text(cfg))
    if copy_pdf:
        shutil.copyfile(pdf, out.with_suffix(".pdf"))
    return out


def main() -> None:
    """Write a presentation as a PPTX file and a PDF copy."""
    parser = argparse.ArgumentParser(description="docs/sources/slides.pdf -> others/final_presentation.pptx (+ .pdf)")
    parser.add_argument("--pdf", default="docs/sources/slides.pdf", help="the rendered slides (default: docs/sources/slides.pdf)")
    parser.add_argument("--out", default="others/final_presentation.pptx", help="the PPTX file to write")
    parser.add_argument("--update", action="store_true",
                        help="the project update slides: docs/sources/update_slides.pdf -> others/update_presentation.pptx")
    parser.add_argument("--no-pdf", action="store_true", help="do not put a copy of the PDF next to the PPTX")
    args = parser.parse_args()
    title = (load_config().get("course") or {}).get("title") or "Final presentation"
    if args.update:
        args.pdf, args.out, title = "docs/sources/update_slides.pdf", "others/update_presentation.pptx", f"{title} · Project Update"
    out = build(args.pdf, args.out, title=title, copy_pdf=not args.no_pdf)
    shown = out.relative_to(PROJECT_ROOT) if out.is_relative_to(PROJECT_ROOT) else out
    print(f"saved: {shown} ({out.stat().st_size / 1e6:.1f} MB)")
    if not args.no_pdf:
        print(f"saved: {shown.with_suffix('.pdf')}")


if __name__ == "__main__":
    main()
