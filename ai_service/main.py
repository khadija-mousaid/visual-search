"""FastAPI service exposing the visual search features."""
import psycopg
from fastapi import FastAPI, File, HTTPException, Query, UploadFile

from ai_service.clip_model import EMBEDDING_DIM, MODEL_NAME, encode_images
from ai_service.database import connect, search_similar
from ai_service.image_processor import MAX_BYTES, InvalidImageError, load_image
from ai_service.text_routes import router as text_router

app = FastAPI(title="Visual Search Service", version="1.0.0")
app.include_router(text_router)


def embed_upload(file: UploadFile):
    """Validate an uploaded image and return its embedding."""
    try:
        image = load_image(file.file.read(MAX_BYTES + 1))
    except InvalidImageError as error:
        message = str(error)
        if message.startswith("Unsupported"):
            status = 415
        elif message == "File is too large":
            status = 413
        else:
            status = 400
        raise HTTPException(status_code=status, detail=message) from error
    return encode_images([image])[0]


@app.get("/health")
def health():
    return {"status": "ok", "model": MODEL_NAME, "dimension": EMBEDDING_DIM}


@app.post("/embeddings")
def create_embedding(file: UploadFile = File(...)):
    """Used by Spring Boot, which then queries pgvector itself."""
    vector = embed_upload(file)
    return {"model": MODEL_NAME, "embedding": vector.tolist()}


@app.post("/search")
def search(file: UploadFile = File(...), top_k: int = Query(5, ge=1, le=50)):
    """Standalone search, to test this module before integration."""
    vector = embed_upload(file)
    try:
        with connect() as connection:
            rows = search_similar(connection, vector, top_k)
    except psycopg.OperationalError as error:
        raise HTTPException(status_code=503, detail="Database unavailable") from error

    return {
        "results": [
            {"external_id": external_id, "title": title, "similarity": float(score)}
            for external_id, title, score in rows
        ]
    }
