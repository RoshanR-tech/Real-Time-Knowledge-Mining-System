
package com.knowledgemining.backend.controller;

import com.knowledgemining.backend.service.FaceAuthenticationService;

import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.util.Map;

@RestController
@RequestMapping("/api/face")
public class FaceAuthenticationController {

    private final FaceAuthenticationService faceService;

    public FaceAuthenticationController(
            FaceAuthenticationService faceService) {
        this.faceService = faceService;
    }

    // ENROLL FACE
    @PostMapping(
            value = "/enroll",
            consumes = MediaType.MULTIPART_FORM_DATA_VALUE
    )
    public ResponseEntity<?> enrollFace(
            @RequestParam Long userId,
            @RequestParam MultipartFile image) throws Exception {

        return ResponseEntity.ok(
                faceService.enrollFace(userId, image.getBytes())
        );
    }

    // VERIFY FACE FOR A KNOWN USER
    @PostMapping(
            value = "/verify",
            consumes = MediaType.MULTIPART_FORM_DATA_VALUE
    )
    public ResponseEntity<?> verifyFace(
            @RequestParam Long userId,
            @RequestParam MultipartFile image) throws Exception {

        Map<String, Object> result =
                faceService.verifyFace(userId, image.getBytes());

        return ResponseEntity.ok(result);
    }

    // IDENTIFY USER BY FACE
    @PostMapping(
            value = "/identify",
            consumes = MediaType.MULTIPART_FORM_DATA_VALUE
    )
    public ResponseEntity<?> identifyFace(
            @RequestParam MultipartFile image) throws Exception {

        Map<String, Object> result =
                faceService.identifyFace(image.getBytes());

        return ResponseEntity.ok(result);
    }
}
