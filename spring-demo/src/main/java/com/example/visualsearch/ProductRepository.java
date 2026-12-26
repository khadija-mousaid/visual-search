package com.example.visualsearch;

import java.util.Arrays;
import java.util.List;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

/** Similarity search with pgvector. */
@Repository
public class ProductRepository {

    private final JdbcTemplate jdbc;

    public ProductRepository(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public List<SimilarProduct> findSimilar(float[] embedding, int limit) {
        String vector = Arrays.toString(embedding); // pgvector reads "[x, y, ...]"
        String sql = """
                SELECT external_id, title,
                       1 - (image_embedding <=> ?::vector) AS similarity
                FROM product_embeddings
                ORDER BY image_embedding <=> ?::vector
                LIMIT ?
                """;
        return jdbc.query(sql, (row, index) -> new SimilarProduct(
                row.getString("external_id"),
                row.getString("title"),
                row.getDouble("similarity"),
                "/images/" + row.getString("external_id") + ".jpg"
        ), vector, vector, limit);
    }
}
