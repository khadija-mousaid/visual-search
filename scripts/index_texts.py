"""Compute the text embedding of every product already in the database."""
from pgvector.psycopg import register_vector

from ai_service.database import connect
from ai_service.text_processor import nettoyer
from ai_service.text_routes import encode_texts

BATCH_SIZE = 64


def main():
    with connect() as connection:
        # Separate column: image_embedding is never modified
        connection.execute(
            "ALTER TABLE product_embeddings "
            "ADD COLUMN IF NOT EXISTS text_embedding vector(512)")
        register_vector(connection)
        rows = connection.execute(
            "SELECT external_id, title FROM product_embeddings").fetchall()

        for start in range(0, len(rows), BATCH_SIZE):
            batch = rows[start:start + BATCH_SIZE]
            vectors = encode_texts([nettoyer(title) for _, title in batch])
            with connection.cursor() as cursor:
                cursor.executemany(
                    "UPDATE product_embeddings SET text_embedding = %s "
                    "WHERE external_id = %s",
                    [(v, i) for v, (i, _) in zip(vectors, batch)])
            print(f"{start + len(batch)}/{len(rows)} encoded")


if __name__ == "__main__":
    main()
