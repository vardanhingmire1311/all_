package dev.vardan.ragchatbot;

/**
 * Narrow chat boundary so unit tests can stub the model without calling OpenAI.
 */
public interface LlmClient {

    String complete(String systemPrompt, String userPrompt);
}
