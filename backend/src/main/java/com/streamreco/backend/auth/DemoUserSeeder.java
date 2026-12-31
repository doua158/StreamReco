package com.streamreco.backend.auth;

import com.streamreco.backend.user.User;
import com.streamreco.backend.user.UserRepository;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.CommandLineRunner;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Component;

/** Crée le compte de démo au démarrage, pour parcourir les utilisateurs MovieLens sans s'inscrire. */
@Component
public class DemoUserSeeder implements CommandLineRunner {

    private final UserRepository users;
    private final PasswordEncoder encoder;
    private final String demoEmail;
    private final String demoPassword;

    public DemoUserSeeder(UserRepository users, PasswordEncoder encoder,
                           @Value("${app.demo.email}") String demoEmail,
                           @Value("${app.demo.password}") String demoPassword) {
        this.users = users;
        this.encoder = encoder;
        this.demoEmail = demoEmail;
        this.demoPassword = demoPassword;
    }

    @Override
    public void run(String... args) {
        if (!users.existsByEmail(demoEmail)) {
            users.save(new User(demoEmail, encoder.encode(demoPassword)));
        }
    }
}
