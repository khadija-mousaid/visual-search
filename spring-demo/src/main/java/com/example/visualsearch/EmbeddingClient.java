package com.example.visualsearch;

import java.io.IOException;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.MediaType;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.stereotype.Component;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.web.client.RestClient;
import org.springframework.web.multipart.MultipartFile;

/** Calls the FastAPI service to turn an image into a vector. */
@Component
public class EmbeddingClient {

    private record EmbeddingResponse(String model, float[] embedding) {
    }

    private final RestClient restClient;

    public EmbeddingClient(@Value("${app.ai-service-url}") String baseUrl) {
        // Plain HTTP/1.1 client, which uvicorn handles without protocol upgrade
        this.restClient = RestClient.builder()
                .baseUrl(baseUrl)
                .requestFactory(new SimpleClientHttpRequestFactory())
                .build();
    }

    public float[] embed(MultipartFile file) throws IOException {
        var body = new LinkedMultiValueMap<String, Object>();
        body.add("file", new ByteArrayResource(file.getBytes()) {
            @Override
            public String getFilename() {
                return "query-image";
            }
        });

        return restClient.post()
                .uri("/embeddings")
                .contentType(MediaType.MULTIPART_FORM_DATA)
                .body(body)
                .retrieve()
                .body(EmbeddingResponse.class)
                .embedding();
    }
}
