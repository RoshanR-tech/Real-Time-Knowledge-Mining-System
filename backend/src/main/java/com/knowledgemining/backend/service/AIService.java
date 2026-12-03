
package com.knowledgemining.backend.service;

import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Service
public class AIService {

    private final RestTemplate restTemplate;

    private static final String AI_SERVICE_URL =
            "http://127.0.0.1:8001";

    public AIService(RestTemplate restTemplate) {
        this.restTemplate = restTemplate;
    }

    // Get dataset summary
    public Map<String, Object> getSummary() {
        return restTemplate.getForObject(
                AI_SERVICE_URL + "/summary",
                Map.class
        );
    }

    // Get knowledge
    public Map<String, Object> getKnowledge() {
        return restTemplate.getForObject(
                AI_SERVICE_URL + "/knowledge",
                Map.class
        );
    }

    // Get anomalies
    public Map<String, Object> getAnomalies() {
        return restTemplate.getForObject(
                AI_SERVICE_URL + "/anomalies",
                Map.class
        );
    }

    // Send chat message to Python AI service
    public Map<String, Object> chat(String message) {

        Map<String, Object> request = new HashMap<>();

        request.put("message", message);
        request.put("history", List.of());

        return restTemplate.postForObject(
                AI_SERVICE_URL + "/ai/chat",
                request,
                Map.class
        );
    }
}
