"""Create the table and insert the catalog embeddings."""
import json
from pathlib import Path

import numpy as np
from pgvector.psycopg import register_vector

from ai_service.database import connect

CATALOG_PATH = Path("data/products_with_images.jsonl")
EMBEDDINGS_PATH = Path("embeddings/image_embeddings.npz")
SCHEMA_PATH = Path("database/schema.sql")


def main():
    with CATALOG_PATH.open(encoding="utf-8") as lines:
        catalog = {p["external_id"]: p for p in map(json.loads, lines)}
    index = np.load(EMBEDDINGS_PATH)

    rows = []
    for external_id, vector in zip(index["external_ids"], index["vectors"]):
        product = catalog[str(external_id)]
        category = product.get("category", "Amazon_Fashion")
        rows.append((str(external_id), product["title"], product["image_path"],
                     vector, category))

    with connect() as connection:
        connection.execute(SCHEMA_PATH.read_text(encoding="utf-8"))
        register_vector(connection)
        with connection.cursor() as cursor:
            # Upsert, so the script can be run again without duplicates
            cursor.executemany(
                """
                INSERT INTO product_embeddings
                    (external_id, title, image_path, image_embedding, category)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (external_id) DO UPDATE SET
                    title = EXCLUDED.title,
                    image_path = EXCLUDED.image_path,
                    image_embedding = EXCLUDED.image_embedding,
                    category = EXCLUDED.category
                """,
                rows,
            )
        total = connection.execute("SELECT count(*) FROM product_embeddings").fetchone()[0]

    print(f"Rows in database: {total}")


if __name__ == "__main__":
    main()
