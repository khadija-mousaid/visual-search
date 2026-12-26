import io
import unittest

from PIL import Image

from ai_service.image_processor import InvalidImageError, load_image


def make_bytes(image_format, size=(100, 100), mode="RGB"):
    buffer = io.BytesIO()
    Image.new(mode, size).save(buffer, format=image_format)
    return buffer.getvalue()


class LoadImageTest(unittest.TestCase):
    def test_valid_png_is_converted_to_rgb(self):
        self.assertEqual(load_image(make_bytes("PNG", mode="RGBA")).mode, "RGB")

    def test_unsupported_format_is_rejected(self):
        with self.assertRaises(InvalidImageError):
            load_image(make_bytes("GIF"))

    def test_invalid_file_is_rejected(self):
        with self.assertRaises(InvalidImageError):
            load_image(b"this is not an image")

    def test_truncated_image_is_rejected(self):
        with self.assertRaises(InvalidImageError):
            load_image(make_bytes("PNG")[:60])

    def test_tiny_image_is_rejected(self):
        with self.assertRaises(InvalidImageError):
            load_image(make_bytes("PNG", size=(10, 10)))


if __name__ == "__main__":
    unittest.main()
