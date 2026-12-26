import io
import unittest
from unittest.mock import patch

import numpy as np
from fastapi.testclient import TestClient
from PIL import Image

from ai_service.main import app


def make_bytes(image_format):
    buffer = io.BytesIO()
    Image.new("RGB", (100, 100)).save(buffer, format=image_format)
    return buffer.getvalue()


class ApiTest(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def post(self, data):
        return self.client.post("/embeddings", files={"file": ("image", data)})

    def test_health(self):
        self.assertEqual(self.client.get("/health").status_code, 200)

    def test_valid_image_returns_512_values(self):
        # The model is replaced by a fake vector to keep the test fast
        with patch("ai_service.main.encode_images", return_value=np.zeros((1, 512))):
            response = self.post(make_bytes("PNG"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()["embedding"]), 512)

    def test_unsupported_format(self):
        self.assertEqual(self.post(make_bytes("GIF")).status_code, 415)

    def test_invalid_file(self):
        self.assertEqual(self.post(b"not an image").status_code, 400)


if __name__ == "__main__":
    unittest.main()
