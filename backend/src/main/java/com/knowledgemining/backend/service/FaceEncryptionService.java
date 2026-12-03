
package com.knowledgemining.backend.service;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import javax.crypto.Cipher;
import javax.crypto.spec.GCMParameterSpec;
import javax.crypto.spec.SecretKeySpec;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.util.Base64;

@Service
public class FaceEncryptionService {

    private static final String ALGORITHM = "AES/GCM/NoPadding";
    private static final int IV_LENGTH = 12;
    private static final int TAG_LENGTH = 128;

    private final SecretKeySpec secretKey;
    private final SecureRandom secureRandom = new SecureRandom();

    public FaceEncryptionService(
            @Value("${app.face.encryption-key}") String encodedKey) {

        byte[] keyBytes = Base64.getDecoder().decode(encodedKey);

        if (keyBytes.length != 32) {
            throw new IllegalArgumentException(
                "Face encryption key must be 32 bytes (256 bits)."
            );
        }

        this.secretKey = new SecretKeySpec(keyBytes, "AES");
    }

    public String encrypt(String plainText) throws Exception {

        byte[] iv = new byte[IV_LENGTH];
        secureRandom.nextBytes(iv);

        Cipher cipher = Cipher.getInstance(ALGORITHM);

        cipher.init(
            Cipher.ENCRYPT_MODE,
            secretKey,
            new GCMParameterSpec(TAG_LENGTH, iv)
        );

        byte[] encrypted = cipher.doFinal(
            plainText.getBytes(StandardCharsets.UTF_8)
        );

        byte[] combined = new byte[iv.length + encrypted.length];

        System.arraycopy(iv, 0, combined, 0, iv.length);
        System.arraycopy(
            encrypted, 0, combined, iv.length, encrypted.length
        );

        return Base64.getEncoder().encodeToString(combined);
    }

    public String decrypt(String encryptedText) throws Exception {

        byte[] combined = Base64.getDecoder().decode(encryptedText);

        if (combined.length <= IV_LENGTH) {
            throw new IllegalArgumentException("Invalid encrypted data.");
        }

        byte[] iv = new byte[IV_LENGTH];
        byte[] encrypted = new byte[combined.length - IV_LENGTH];

        System.arraycopy(combined, 0, iv, 0, IV_LENGTH);
        System.arraycopy(
            combined, IV_LENGTH, encrypted, 0, encrypted.length
        );

        Cipher cipher = Cipher.getInstance(ALGORITHM);

        cipher.init(
            Cipher.DECRYPT_MODE,
            secretKey,
            new GCMParameterSpec(TAG_LENGTH, iv)
        );

        return new String(
            cipher.doFinal(encrypted),
            StandardCharsets.UTF_8
        );
    }
}
