"""Search similar products for one image using pgvector."""
import sys
from pathlib import Path

from ai_service.clip_model import encode_images
from ai_service.database import connect, search_similar
from ai_service.image_processor import load_image


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python -m scripts.search_db <image_path>")
    image = load_image(Path(sys.argv[1]).read_bytes())
    vector = encode_images([image])[0]

    with connect() as connection:
        results = search_similar(connection, vector)

    for rank, (external_id, title, similarity) in enumerate(results, 1):
        print(f"{rank}. {similarity:.3f} {external_id} {title[:60]}")


if __name__ == "__main__":
    main()
