package dev.vardan.chatpdf;

import java.util.List;

public record ChatResponseBody(String conversationId, String answer, List<Citation> citations) {
}
