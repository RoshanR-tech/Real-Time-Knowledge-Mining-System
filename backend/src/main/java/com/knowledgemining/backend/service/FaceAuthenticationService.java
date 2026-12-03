
package com.knowledgemining.backend.service;

import com.knowledgemining.backend.entity.User;
import com.knowledgemining.backend.repository.UserRepository;

import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpMethod;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Service;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import org.springframework.web.client.RestTemplate;

import java.util.Arrays;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@Service
public class FaceAuthenticationService {

    private static final String FACE_API =
            "http://127.0.0.1:8001/face/extract";

    private static final double THRESHOLD = 0.363;

    private final RestTemplate restTemplate;
    private final UserRepository userRepository;
    private final FaceEncryptionService encryptionService;

    public FaceAuthenticationService(
            RestTemplate restTemplate,
            UserRepository userRepository,
            FaceEncryptionService encryptionService) {

        this.restTemplate = restTemplate;
        this.userRepository = userRepository;
        this.encryptionService = encryptionService;
    }

    // EXTRACT FACE EMBEDDING FROM FASTAPI
    private List<Double> extractEmbedding(byte[] imageBytes) {

        ByteArrayResource imageResource = new ByteArrayResource(imageBytes) {
            @Override
            public String getFilename() {
                return "face.jpg";
            }
        };

        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.MULTIPART_FORM_DATA);

        MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
        body.add("image", imageResource);

        HttpEntity<MultiValueMap<String, Object>> request =
                new HttpEntity<>(body, headers);

        ResponseEntity<Map> response = restTemplate.exchange(
                FACE_API,
                HttpMethod.POST,
                request,
                Map.class
        );

        Map<?, ?> result = response.getBody();

        if (result == null ||
                !Boolean.TRUE.equals(result.get("success"))) {
            throw new IllegalStateException("Face extraction failed.");
        }

        Object embeddingObject = result.get("embedding");

        if (!(embeddingObject instanceof List<?> values)
                || values.isEmpty()) {
            throw new IllegalStateException(
                    "Invalid face embedding received."
            );
        }

        return values.stream()
                .map(value -> ((Number) value).doubleValue())
                .collect(Collectors.toList());
    }

    // CONVERT EMBEDDING TO JSON
    private String embeddingToJson(List<Double> embedding) {

        return embedding.stream()
                .map(String::valueOf)
                .collect(Collectors.joining(",", "[", "]"));
    }

    // CONVERT JSON BACK TO EMBEDDING
    private List<Double> jsonToEmbedding(String json) {

        String cleaned = json.trim();

        if (!cleaned.startsWith("[") ||
                !cleaned.endsWith("]")) {
            throw new IllegalArgumentException(
                    "Invalid stored face embedding."
            );
        }

        String values = cleaned.substring(
                1, cleaned.length() - 1
        ).trim();

        if (values.isEmpty()) {
            throw new IllegalArgumentException(
                    "Stored face embedding is empty."
            );
        }

        return Arrays.stream(values.split(","))
                .map(String::trim)
                .map(Double::parseDouble)
                .collect(Collectors.toList());
    }

    // ENROLL FACE
    public Map<String, Object> enrollFace(
            Long userId,
            byte[] imageBytes) throws Exception {

        User user = userRepository.findById(userId)
                .orElseThrow(() ->
                        new IllegalArgumentException("User not found.")
                );

        List<Double> embedding = extractEmbedding(imageBytes);

        String json = embeddingToJson(embedding);

        String encrypted = encryptionService.encrypt(json);

        user.setFaceEmbeddingEncrypted(encrypted);
        user.setFaceEnrolled(true);

        userRepository.save(user);

        return Map.of(
                "success", true,
                "message", "Face enrolled successfully.",
                "userId", userId
        );
    }

    // VERIFY FACE FOR A SPECIFIC USER
    public Map<String, Object> verifyFace(
            Long userId,
            byte[] imageBytes) throws Exception {

        User user = userRepository.findById(userId)
                .orElseThrow(() ->
                        new IllegalArgumentException("User not found.")
                );

        if (!user.isFaceEnrolled()
                || user.getFaceEmbeddingEncrypted() == null) {

            throw new IllegalStateException(
                    "No face has been enrolled for this user."
            );
        }

        String decrypted = encryptionService.decrypt(
                user.getFaceEmbeddingEncrypted()
        );

        List<Double> storedEmbedding = jsonToEmbedding(decrypted);
        List<Double> newEmbedding = extractEmbedding(imageBytes);

        double similarity = cosineSimilarity(
                storedEmbedding,
                newEmbedding
        );

        boolean authenticated = similarity >= THRESHOLD;

        return Map.of(
                "success", true,
                "authenticated", authenticated,
                "similarity", Math.round(similarity * 10000.0) / 10000.0,
                "threshold", THRESHOLD,
                "message", authenticated
                        ? "Face verification successful."
                        : "Face does not match."
        );
    }

    // IDENTIFY USER BY FACE
    public Map<String, Object> identifyFace(
            byte[] imageBytes) throws Exception {

        List<Double> newEmbedding = extractEmbedding(imageBytes);

        List<User> users = userRepository.findAll();

        for (User user : users) {

            if (!user.isFaceEnrolled()
                    || user.getFaceEmbeddingEncrypted() == null
                    || user.getFaceEmbeddingEncrypted().isBlank()) {
                continue;
            }

            String decrypted = encryptionService.decrypt(
                    user.getFaceEmbeddingEncrypted()
            );

            List<Double> storedEmbedding = jsonToEmbedding(decrypted);

            double similarity = cosineSimilarity(
                    storedEmbedding,
                    newEmbedding
            );

            if (similarity >= THRESHOLD) {

                return Map.of(
                        "success", true,
                        "authenticated", true,
                        "id", user.getId(),
                        "name", user.getName(),
                        "email", user.getEmail(),
                        "role", user.getRole() == null
                                ? "USER" : user.getRole(),
                        "similarity",
                        Math.round(similarity * 10000.0) / 10000.0,
                        "message", "Face identification successful."
                );
            }
        }

        return Map.of(
                "success", true,
                "authenticated", false,
                "message", "No matching enrolled face found."
        );
    }

    // COSINE SIMILARITY
    private double cosineSimilarity(
            List<Double> first,
            List<Double> second) {

        if (first.size() != second.size() || first.isEmpty()) {
            throw new IllegalArgumentException(
                    "Invalid face embeddings."
            );
        }

        double dot = 0;
        double normFirst = 0;
        double normSecond = 0;

        for (int i = 0; i < first.size(); i++) {

            dot += first.get(i) * second.get(i);

            normFirst += first.get(i) * first.get(i);

            normSecond += second.get(i) * second.get(i);
        }

        if (normFirst == 0 || normSecond == 0) {
            throw new IllegalArgumentException(
                    "Invalid face embedding values."
            );
        }

        return dot / (
                Math.sqrt(normFirst) * Math.sqrt(normSecond)
        );
    }
}
