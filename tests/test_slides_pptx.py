"""Tests for support/slides_pptx.py: the footer text and the PPTX built from slide pictures."""

import tempfile
import unittest
from pathlib import Path

from PIL import Image

from support import slides_pptx as sp


class TestFooter(unittest.TestCase):
    def test_group_and_names_from_the_config(self):
        cfg = {"course": {"group": 7}, "team": [{"name": "A One"}, {"name": "B Two"}]}
        self.assertEqual(sp.footer_text(cfg), "Group 7 · A One · B Two")

    def test_missing_group_is_tbd(self):
        self.assertEqual(sp.footer_text({"course": {"group": None}, "team": [{"name": "A One"}]}), "Group TBD · A One")
        self.assertEqual(sp.footer_text({"team": []}), "Group TBD")


class TestPptx(unittest.TestCase):
    def test_one_full_size_picture_per_slide(self):
        from pptx import Presentation

        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            images = []
            for i, colour in enumerate(["#102030", "#405060", "#708090"]):
                path = tmp / f"slide-{i + 1}.jpg"
                Image.new("RGB", (320, 180), colour).save(path)
                images.append(path)
            out = sp.images_to_pptx(images, tmp / "deck.pptx", title="Deck", footer="Group 7 · A One")
            deck = Presentation(str(out))
            self.assertEqual(len(deck.slides), 3)
            self.assertEqual((deck.slide_width, deck.slide_height), (1280 * sp.EMU_PER_PX, 720 * sp.EMU_PER_PX))
            self.assertEqual((deck.core_properties.title, deck.core_properties.subject), ("Deck", "Group 7 · A One"))
            for slide in deck.slides:
                picture = slide.shapes[0]
                self.assertEqual((picture.left, picture.top), (0, 0))
                self.assertEqual((picture.width, picture.height), (deck.slide_width, deck.slide_height))
                self.assertFalse(slide.has_notes_slide)   # notes pages written by python-pptx make Keynote refuse the file
                self.assertIn("Group 7 · A One", picture._element.nvPicPr.cNvPr.get("descr"))

    def test_package_is_plain(self):
        """No notes pages, thumbnail or printer settings; a 16:9 page without the template's 4:3 type."""
        import zipfile

        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            Image.new("RGB", (320, 180), "#102030").save(tmp / "slide-1.jpg")
            out = sp.images_to_pptx([tmp / "slide-1.jpg"], tmp / "deck.pptx")
            with zipfile.ZipFile(out) as package:
                names = package.namelist()
                self.assertEqual(names[0], "[Content_Types].xml")
                self.assertFalse([n for n in names if "notes" in n.lower() or n in sp.UNUSED_PARTS])
                every_text = "".join(package.read(n).decode("utf-8") for n in names if n.endswith((".xml", ".rels")))
                self.assertNotIn("printerSettings", every_text)
                self.assertNotIn("thumbnail", every_text)
                self.assertNotIn('type="screen4x3"', package.read("ppt/presentation.xml").decode("utf-8"))

    def test_build_copies_the_pdf(self):
        if not sp.shutil.which("pdftoppm"):
            self.skipTest("pdftoppm is not installed")
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            Image.new("RGB", (1280, 720), "#204060").save(tmp / "slides.pdf")
            out = sp.build(tmp / "slides.pdf", tmp / "out" / "deck.pptx", cfg={"team": []}, title="Deck")
            self.assertTrue(out.exists())
            self.assertEqual((tmp / "out" / "deck.pdf").read_bytes(), (tmp / "slides.pdf").read_bytes())

    def test_no_images_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                sp.images_to_pptx([], Path(tmp) / "deck.pptx")

    def test_missing_pdf_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                sp.build(Path(tmp) / "missing.pdf", Path(tmp) / "deck.pptx", cfg={"team": []})


if __name__ == "__main__":
    unittest.main()
