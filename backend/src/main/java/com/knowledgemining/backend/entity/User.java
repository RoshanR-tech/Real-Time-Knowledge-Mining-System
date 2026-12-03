
package com.knowledgemining.backend.entity;

import jakarta.persistence.*;

@Entity
@Table(name = "users")
public class User {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String name;

    @Column(unique = true, nullable = false)
    private String email;

    private String password;

    private String role;

    // Face authentication fields
    @Column(name = "face_embedding_encrypted", columnDefinition = "TEXT")
    private String faceEmbeddingEncrypted;

    @Column(name = "face_enrolled", nullable = false)
    private boolean faceEnrolled = false;

    // Default constructor
    public User() {
    }

    // ID
    public Long getId() {
        return id;
    }

    public void setId(Long id) {
        this.id = id;
    }

    // Name
    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }

    // Email
    public String getEmail() {
        return email;
    }

    public void setEmail(String email) {
        this.email = email;
    }

    // Password
    public String getPassword() {
        return password;
    }

    public void setPassword(String password) {
        this.password = password;
    }

    // Role
    public String getRole() {
        return role;
    }

    public void setRole(String role) {
        this.role = role;
    }

    // Encrypted face embedding
    public String getFaceEmbeddingEncrypted() {
        return faceEmbeddingEncrypted;
    }

    public void setFaceEmbeddingEncrypted(String faceEmbeddingEncrypted) {
        this.faceEmbeddingEncrypted = faceEmbeddingEncrypted;
    }

    // Face enrollment status
    public boolean isFaceEnrolled() {
        return faceEnrolled;
    }

    public void setFaceEnrolled(boolean faceEnrolled) {
        this.faceEnrolled = faceEnrolled;
    }
}
