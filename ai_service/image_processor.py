"""Image validation and preparation, shared by indexing and the future API."""
import io

from PIL import Image, ImageOps, UnidentifiedImageError

ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
MAX_BYTES = 10 * 1024 * 1024  # 10 MB
MIN_SIDE = 32
MAX_PIXELS = 25_000_000


class InvalidImageError(ValueError):
    """Raised when a file cannot be used as a product image."""


def load_image(data: bytes) -> Image.Image:
    """Validate raw bytes and return an upright RGB image."""
    if not data:
        raise InvalidImageError("Empty file")
    if len(data) > MAX_BYTES:
        raise InvalidImageError("File is too large")

    try:
        image = Image.open(io.BytesIO(data))

        if image.format not in ALLOWED_FORMATS:
            raise InvalidImageError(f"Unsupported format: {image.format}")

        width, height = image.size
        if min(width, height) < MIN_SIDE:
            raise InvalidImageError("Image is too small")
        if width * height > MAX_PIXELS:
            raise InvalidImageError("Image has too many pixels")

        image.load()  # Decode all pixels to detect truncated files
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as error:
        raise InvalidImageError("Corrupted or unreadable image") from error

    # Apply the camera rotation, then force three color channels
    return ImageOps.exif_transpose(image).convert("RGB")
