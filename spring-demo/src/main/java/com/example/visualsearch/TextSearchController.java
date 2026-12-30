package com.example.visualsearch;

import java.util.Arrays;
import java.util.List;
import java.util.Map;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestClient;
import org.springframework.web.server.ResponseStatusException;

/** Text search and comparison (member 4), on the shared catalog. */
@RestController
public class TextSearchController {

    public record Result(String id, String nom, String description, double score, String imageUrl) {
    }

    private record Embedding(float[] embedding) {
    }

    private final JdbcTemplate jdbc;
    private final RestClient aiService;

    public TextSearchController(JdbcTemplate jdbc, @Value("${app.ai-service-url}") String url) {
        this.jdbc = jdbc;
        this.aiService = RestClient.builder()
                .baseUrl(url)
                .requestFactory(new SimpleClientHttpRequestFactory())
                .build();
    }

    @GetMapping("/api/recherche")
    public List<Result> search(@RequestParam String q, @RequestParam(defaultValue = "5") int k,
                               @RequestParam(defaultValue = "") String category) {
        if (q.isBlank() || k < 1 || k > 50) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST);
        }
        float[] embedding = aiService.post()
                .uri("/text-embeddings")
                .contentType(MediaType.APPLICATION_JSON)
                .body(Map.of("text", q))
                .retrieve()
                .body(Embedding.class)
                .embedding();
        String vector = Arrays.toString(embedding);
        return jdbc.query("""
                SELECT external_id, title, category,
                       1 - (image_embedding <=> ?::vector) AS score
                FROM product_embeddings
                WHERE (? = '' OR category = ?)
                ORDER BY image_embedding <=> ?::vector
                LIMIT ?
                """, (row, index) -> new Result(row.getString("external_id"),
                        row.getString("title"), row.getString("category"), row.getDouble("score"),
                        "/images/" + row.getString("external_id") + ".jpg"),
                vector, category, category, vector, k);
    }

    @GetMapping("/api/comparer")
    public Map<String, Object> compare(@RequestParam String id1, @RequestParam String id2) {
        var rows = jdbc.queryForList("""
                SELECT a.title AS produit1, b.title AS produit2,
                       1 - (a.text_embedding <=> b.text_embedding) AS similarite
                FROM product_embeddings a, product_embeddings b
                WHERE a.external_id = ? AND b.external_id = ?
                """, id1, id2);
        if (rows.isEmpty()) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND);
        }
        return rows.get(0);
    }
}
