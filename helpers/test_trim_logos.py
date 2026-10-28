import tempfile
import unittest
from pathlib import Path

from PIL import Image

from helpers.trim_logos import trim_logo


class TrimLogoTests(unittest.TestCase):
    def test_crops_borders_and_preserves_faint_pixels(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.png"
            destination = Path(directory) / "cropped.png"
            image = Image.new("RGBA", (10, 8))
            image.putpixel((2, 3), (100, 50, 25, 1))
            image.putpixel((6, 5), (200, 100, 50, 255))
            image.save(source)
            original = source.read_bytes()
            self.assertEqual(trim_logo(source, destination), ((10, 8), (5, 3), "trimmed"))
            with Image.open(destination) as cropped:
                self.assertEqual(cropped.tobytes(), image.crop((2, 3, 7, 6)).tobytes())
            self.assertEqual(source.read_bytes(), original)

    def test_opaque_and_palette_images(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.png"
            Image.new("RGB", (4, 3), "white").save(source)
            self.assertEqual(trim_logo(source, source), ((4, 3), (4, 3), "unchanged"))
            image = Image.new("P", (4, 3), 0)
            image.putpixel((2, 1), 1)
            image.save(source, transparency=0)
            self.assertEqual(trim_logo(source, source), ((4, 3), (1, 1), "trimmed"))

    def test_fully_transparent_image_is_skipped(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "empty.png"
            destination = Path(directory) / "cropped.png"
            Image.new("RGBA", (4, 3)).save(source)
            self.assertEqual(trim_logo(source, destination), ((4, 3), (4, 3), "fully transparent; skipped"))
            self.assertFalse(destination.exists())


if __name__ == "__main__":
    unittest.main()