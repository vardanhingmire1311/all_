package dev.vardan.ragchatbot;

import java.util.List;

public record RagAnswer(String answer, List<RetrievedChunk> sources) {
}
