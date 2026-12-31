package com.streamreco.backend.auth;

import tools.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@SpringBootTest
@AutoConfigureMockMvc
class AuthControllerTests {

    @Autowired
    private MockMvc mvc;

    @Autowired
    private ObjectMapper json;

    private String credentials(String email, String password) throws Exception {
        return json.writeValueAsString(new AuthController.Credentials(email, password));
    }

    @Test
    void inscriptionPuisConnexion() throws Exception {
        String email = "test-" + System.nanoTime() + "@example.com";

        mvc.perform(post("/api/auth/register")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(credentials(email, "motdepasse123")))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.token").isNotEmpty());

        mvc.perform(post("/api/auth/login")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(credentials(email, "motdepasse123")))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.token").isNotEmpty());
    }

    @Test
    void mauvaisMotDePasseRefuse() throws Exception {
        String email = "test2-" + System.nanoTime() + "@example.com";
        mvc.perform(post("/api/auth/register")
                .contentType(MediaType.APPLICATION_JSON)
                .content(credentials(email, "motdepasse123")));

        mvc.perform(post("/api/auth/login")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(credentials(email, "mauvaismotdepasse")))
                .andExpect(status().isUnauthorized());
    }

    @Test
    void recommandationsSansJetonRefusees() throws Exception {
        mvc.perform(get("/api/recommendations/1"))
                .andExpect(status().isUnauthorized());
    }
}
