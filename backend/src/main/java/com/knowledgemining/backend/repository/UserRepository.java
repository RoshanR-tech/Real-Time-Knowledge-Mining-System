
package com.knowledgemining.backend.repository;

import com.knowledgemining.backend.entity.User;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface UserRepository extends JpaRepository<User, Long> {

    Optional<User> findByEmail(String email);

    boolean existsByEmail(String email);

    // Find all users who have enrolled their face
    List<User> findByFaceEnrolledTrue();
}
