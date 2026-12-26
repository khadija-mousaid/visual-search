"""PostgreSQL + pgvector access."""
import os

import psycopg
from pgvector.psycopg import register_vector

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://visual:visual_local@127.0.0.1:5433/visual_search",
)


def connect() -> psycopg.Connection:
    return psycopg.connect(DATABASE_URL)


def search_similar(connection, vector, top_k=5):
    """Return the closest products as (external_id, title, similarity)."""
    register_vector(connection)
    # <=> is the cosine distance, so similarity = 1 - distance
    return connection.execute(
        """
        SELECT external_id, title, 1 - (image_embedding <=> %(v)s) AS similarity
        FROM product_embeddings
        ORDER BY image_embedding <=> %(v)s
        LIMIT %(k)s
        """,
        {"v": vector, "k": top_k},
    ).fetchall()
