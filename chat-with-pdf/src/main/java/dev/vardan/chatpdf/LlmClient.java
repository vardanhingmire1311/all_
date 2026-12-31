package dev.vardan.chatpdf;

import java.util.List;

public interface LlmClient {

    String complete(String systemPrompt, List<ChatTurn> history, String userPrompt);
}
