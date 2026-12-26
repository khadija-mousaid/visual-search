"""Search similar products for one image and show them in an HTML page."""
import html
import json
import sys
from pathlib import Path

import numpy as np

from ai_service.clip_model import encode_images
from ai_service.image_processor import load_image

CATALOG_PATH = Path("data/products_with_images.jsonl")
EMBEDDINGS_PATH = Path("embeddings/image_embeddings.npz")
RESULT_PATH = Path("data/search_results.html")
TOP_K = 5


def figure(path, caption):
    uri = Path(path).resolve().as_uri()
    return (f'<figure><img src="{uri}" width="220">'
            f"<figcaption>{html.escape(caption)}</figcaption></figure>")


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python -m scripts.search_demo <image_path>")
    query_path = Path(sys.argv[1])

    with CATALOG_PATH.open(encoding="utf-8") as lines:
        catalog = {p["external_id"]: p for p in map(json.loads, lines)}
    index = np.load(EMBEDDINGS_PATH)

    query = encode_images([load_image(query_path.read_bytes())])[0]
    # Vectors are normalized, so the dot product is the cosine similarity
    scores = index["vectors"] @ query
    best = np.argsort(scores)[::-1][:TOP_K]

    cards = [figure(query_path, "QUERY")]
    for rank, i in enumerate(best, 1):
        product = catalog[str(index["external_ids"][i])]
        print(f"{rank}. {scores[i]:.3f} {product['external_id']} {product['title'][:60]}")
        cards.append(figure(product["image_path"], f"{scores[i]:.3f} - {product['title']}"))

    RESULT_PATH.write_text(
        '<meta charset="utf-8"><style>figure{display:inline-block;width:220px;'
        'vertical-align:top}</style>' + "".join(cards),
        encoding="utf-8",
    )
    print(f"Open {RESULT_PATH}")


if __name__ == "__main__":
    main()
