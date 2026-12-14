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
            out = sp.images_to_pptx(images, tmp / "deck.pptx", notes="Group 7 · A One")
            deck = Presentation(str(out))
            self.assertEqual(len(deck.slides), 3)
            self.assertEqual((deck.slide_width, deck.slide_height), (1280 * sp.EMU_PER_PX, 720 * sp.EMU_PER_PX))
            for slide in deck.slides:
                picture = slide.shapes[0]
                self.assertEqual((picture.left, picture.top), (0, 0))
                self.assertEqual((picture.width, picture.height), (deck.slide_width, deck.slide_height))
                self.assertEqual(slide.notes_slide.notes_text_frame.text, "Group 7 · A One")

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
