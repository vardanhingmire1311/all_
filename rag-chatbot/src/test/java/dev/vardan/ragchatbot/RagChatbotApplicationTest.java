package dev.vardan.ragchatbot;

import static org.junit.jupiter.api.Assertions.assertNotNull;

import org.junit.jupiter.api.Test;
import org.springframework.ai.chat.model.ChatModel;
import org.springframework.ai.embedding.EmbeddingModel;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.bean.override.mockito.MockitoBean;

@SpringBootTest(properties = {
        "spring.ai.openai.api-key=test-key-not-real",
        "OPENAI_API_KEY=test-key-not-real"
})
class RagChatbotApplicationTest {

    @MockitoBean
    ChatModel chatModel;

    @MockitoBean
    EmbeddingModel embeddingModel;

    @Autowired
    RagService ragService;

    @Test
    void contextLoadsWithoutCallingOpenAi() {
        assertNotNull(ragService);
    }
}
