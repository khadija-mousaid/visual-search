package com.example.visualsearch;

import java.io.IOException;
import java.util.List;
import java.util.Map;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.ResourceAccessException;
import org.springframework.web.client.RestClientResponseException;
import org.springframework.web.multipart.MultipartFile;

@RestController
public class VisualSearchController {

    private final EmbeddingClient embeddingClient;
    private final ProductRepository productRepository;

    public VisualSearchController(EmbeddingClient embeddingClient, ProductRepository productRepository) {
        this.embeddingClient = embeddingClient;
        this.productRepository = productRepository;
    }

    @GetMapping("/api/categories")
    public List<String> categories() {
        return productRepository.findCategories();
    }

    @PostMapping("/api/visual-search")
    public List<SimilarProduct> search(
            @RequestParam("file") MultipartFile file,
            @RequestParam(name = "category", defaultValue = "") String category) throws IOException {
        float[] embedding = embeddingClient.embed(file);
        return productRepository.findSimilar(embedding, category, 5);
    }

    /** Keep the status of the AI service (400, 413, 415). */
    @ExceptionHandler(RestClientResponseException.class)
    public ResponseEntity<Map<String, String>> rejected(RestClientResponseException error) {
        return ResponseEntity.status(error.getStatusCode())
                .body(Map.of("detail", "Image refusée par le service IA"));
    }

    @ExceptionHandler(ResourceAccessException.class)
    public ResponseEntity<Map<String, String>> unavailable() {
        return ResponseEntity.status(503).body(Map.of("detail", "Service IA indisponible"));
    }
}
