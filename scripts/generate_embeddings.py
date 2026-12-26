"""Compute the visual embedding of every catalog image."""
import json
from pathlib import Path

import numpy as np

from ai_service.clip_model import EMBEDDING_DIM, encode_images
from ai_service.image_processor import load_image

INPUT_PATH = Path("data/products_with_images.jsonl")
OUTPUT_PATH = Path("embeddings/image_embeddings.npz")
BATCH_SIZE = 32


def main():
    with INPUT_PATH.open(encoding="utf-8") as lines:
        products = [json.loads(line) for line in lines]

    batches = []
    for start in range(0, len(products), BATCH_SIZE):
        batch = products[start:start + BATCH_SIZE]
        images = [load_image(Path(p["image_path"]).read_bytes()) for p in batch]
        batches.append(encode_images(images))
        print(f"{start + len(batch)}/{len(products)} encoded")

    vectors = np.vstack(batches).astype("float32")
    assert vectors.shape == (len(products), EMBEDDING_DIM)
    assert np.allclose(np.linalg.norm(vectors, axis=1), 1.0, atol=1e-4)

    OUTPUT_PATH.parent.mkdir(exist_ok=True)
    ids = np.array([p["external_id"] for p in products])
    np.savez(OUTPUT_PATH, external_ids=ids, vectors=vectors)
    print(f"Saved {vectors.shape} to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
