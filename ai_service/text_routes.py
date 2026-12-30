"""Text features (member 4), served by the shared FastAPI app."""
from functools import lru_cache

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer

from ai_service.text_processor import analyser, nettoyer

# Multilingual text encoder: French queries can match English titles
TEXT_MODEL = "sentence-transformers/clip-ViT-B-32-multilingual-v1"
router = APIRouter()


class TextRequest(BaseModel):
    text: str


@lru_cache(maxsize=1)
def get_text_model() -> SentenceTransformer:
    return SentenceTransformer(TEXT_MODEL)


def encode_texts(texts):
    return get_text_model().encode(texts, normalize_embeddings=True)


@router.post("/text-embeddings")
def text_embedding(request: TextRequest):
    text = nettoyer(request.text)
    if not text:
        raise HTTPException(status_code=400, detail="Requête vide")
    return {"model": TEXT_MODEL, "embedding": encode_texts([text])[0].tolist()}


@router.get("/analyser")
def analyse_description(texte: str):
    return analyser(texte)
