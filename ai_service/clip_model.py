"""CLIP image encoder shared by indexing and search."""
from functools import lru_cache

import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "clip-ViT-B-32"
EMBEDDING_DIM = 512


@lru_cache(maxsize=1)
def get_model() -> SentenceTransformer:
    """Load the model once and reuse it."""
    return SentenceTransformer(MODEL_NAME)


def encode_images(images) -> np.ndarray:
    """Return one normalized 512-d vector per RGB image."""
    return get_model().encode(
        images,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=False,
    )
