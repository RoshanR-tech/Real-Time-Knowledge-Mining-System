
package com.knowledgemining.backend.controller;

import com.knowledgemining.backend.service.AIService;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

import java.util.Map;

@RestController
@RequestMapping("/api/ai")
@CrossOrigin(origins = "*")
public class AIController {

    private final AIService aiService;

    public AIController(AIService aiService) {
        this.aiService = aiService;
    }

    @GetMapping("/summary")
    public Map<String, Object> summary() {
        return aiService.getSummary();
    }

    @GetMapping("/knowledge")
    public Map<String, Object> knowledge() {
        return aiService.getKnowledge();
    }

    @GetMapping("/anomalies")
    public Map<String, Object> anomalies() {
        return aiService.getAnomalies();
    }

    @PostMapping("/chat")
    public Map<String, Object> chat(
            @RequestBody Map<String, Object> request) {

        Object messageValue = request.get("message");

        if (messageValue == null || messageValue.toString().trim().isEmpty()) {
            throw new ResponseStatusException(
                HttpStatus.BAD_REQUEST,
                "Chat message cannot be empty"
            );
        }

        String message = messageValue.toString().trim();

        return aiService.chat(message);
    }
}
