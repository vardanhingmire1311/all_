package dev.vardan.chatpdf;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * Chat-with-PDF application with page citations and conversation memory.
 * Adapted from awesome-llm-apps by Shubham Saboo (Apache-2.0):
 * https://github.com/Shubhamsaboo/awesome-llm-apps/tree/main/rag_tutorials/qwen_local_rag
 */
@SpringBootApplication
public class ChatWithPdfApplication {

    public static void main(String[] args) {
        SpringApplication.run(ChatWithPdfApplication.class, args);
    }
}
