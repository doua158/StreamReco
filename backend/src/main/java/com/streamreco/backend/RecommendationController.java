package com.streamreco.backend;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.http.HttpStatusCode;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestClient;
import org.springframework.web.server.ResponseStatusException;

import java.util.List;

@RestController
public class RecommendationController {

    record Film(int id, String titre, List<String> genres, Double note, String affiche) {}

    record Recommendations(int user_id, List<Film> films) {}

    private final RestClient fastApi;

    public RecommendationController(@Value("${fastapi.url:http://localhost:8000}") String url) {
        this.fastApi = RestClient.create(url);
    }

    @GetMapping("/api/recommendations/{userId}")
    public Recommendations recommendations(@PathVariable int userId) {
        return fastApi.get()
                .uri("/recommendations/{id}", userId)
                .retrieve()
                .onStatus(HttpStatusCode::is4xxClientError, (request, response) -> {
                    throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Utilisateur inconnu");
                })
                .body(Recommendations.class);
    }
}