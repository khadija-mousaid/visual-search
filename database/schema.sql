CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS product_embeddings (
    external_id     TEXT PRIMARY KEY,      -- Amazon parent_asin
    product_id      BIGINT,                -- product.id, filled at integration
    title           TEXT NOT NULL,
    image_path      TEXT NOT NULL,
    image_embedding vector(512) NOT NULL
);

ALTER TABLE product_embeddings ADD COLUMN IF NOT EXISTS category TEXT;

ALTER TABLE product_embeddings ADD COLUMN IF NOT EXISTS text_embedding vector(512);
