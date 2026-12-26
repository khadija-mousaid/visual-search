package com.example.visualsearch;

public record SimilarProduct(String externalId, String title, String category,
                             double similarity, String imageUrl) {
}
