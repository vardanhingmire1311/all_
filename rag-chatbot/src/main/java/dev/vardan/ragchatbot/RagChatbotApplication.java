package dev.vardan.ragchatbot;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * PharmaQuery-style RAG chatbot.
 * Adapted from awesome-llm-apps by Shubham Saboo (Apache-2.0):
 * https://github.com/Shubhamsaboo/awesome-llm-apps/tree/main/rag_tutorials/rag_chain
 */
@SpringBootApplication
public class RagChatbotApplication {

    public static void main(String[] args) {
        SpringApplication.run(RagChatbotApplication.class, args);
    }
}
