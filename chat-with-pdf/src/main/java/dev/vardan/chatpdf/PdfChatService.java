package dev.vardan.chatpdf;

import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CopyOnWriteArrayList;

import org.springframework.ai.document.Document;
import org.springframework.ai.reader.pdf.PagePdfDocumentReader;
import org.springframework.ai.transformer.splitter.TokenTextSplitter;
import org.springframework.ai.vectorstore.SearchRequest;
import org.springframework.ai.vectorstore.VectorStore;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;

@Service
public class PdfChatService {

    static final String SYSTEM_PROMPT = """
            You answer questions about uploaded PDF documents.
            Use only the retrieved excerpts. Cite the filename and page number when you use a passage.
            If the excerpts do not contain the answer, say the PDF does not cover it.
            Keep answers concise and use prior turns only to resolve follow-up questions.
            """;

    private final VectorStore vectorStore;
    private final LlmClient llmClient;
    private final int topK;
    private final int memoryWindow;
    private final TokenTextSplitter splitter;
    private final List<String> filenames = new CopyOnWriteArrayList<>();
    private final Map<String, List<ChatTurn>> conversations = new ConcurrentHashMap<>();

    public PdfChatService(
            VectorStore vectorStore,
            LlmClient llmClient,
            @Value("${pdf.top-k:4}") int topK,
            @Value("${pdf.memory-window:12}") int memoryWindow) {
        this.vectorStore = vectorStore;
        this.llmClient = llmClient;
        this.topK = topK;
        this.memoryWindow = memoryWindow;
        this.splitter = TokenTextSplitter.builder()
                .withChunkSize(160)
                .withChunkOverlap(30)
                .withMinChunkSizeChars(30)
                .build();
    }

    public int ingestPdf(String filename, byte[] pdfBytes) throws IOException {
        if (pdfBytes == null || pdfBytes.length == 0) {
            throw new IllegalArgumentException("PDF content is empty");
        }
        String source = StringUtils.hasText(filename) ? filename : "document.pdf";
        ByteArrayResource resource = new ByteArrayResource(pdfBytes) {
            @Override
            public String getFilename() {
                return source;
            }
        };
        List<Document> pages = new PagePdfDocumentReader(resource).read();
        List<Document> labeled = new ArrayList<>();
        for (Document page : pages) {
            page.getMetadata().put("source", source);
            labeled.add(page);
        }
        List<Document> chunks = splitter.apply(labeled);
        if (chunks.isEmpty()) {
            throw new IllegalArgumentException("No readable text found in " + source);
        }
        vectorStore.add(chunks);
        filenames.add(source);
        return chunks.size();
    }

    public int ingestText(String filename, int page, String text) {
        if (!StringUtils.hasText(text)) {
            throw new IllegalArgumentException("Document text is empty");
        }
        String source = StringUtils.hasText(filename) ? filename : "notes.pdf";
        Document document = new Document(text, Map.of(
                "source", source,
                "file_name", source,
                "page_number", page));
        List<Document> chunks = splitter.apply(List.of(document));
        vectorStore.add(chunks);
        filenames.add(source);
        return chunks.size();
    }

    public ChatResponseBody chat(String conversationId, String question) {
        if (!StringUtils.hasText(question)) {
            throw new IllegalArgumentException("Question is required");
        }
        if (filenames.isEmpty()) {
            throw new IllegalStateException("Upload a PDF before starting a chat");
        }
        String id = StringUtils.hasText(conversationId) ? conversationId : UUID.randomUUID().toString();
        List<ChatTurn> history = conversations.computeIfAbsent(id, key -> new CopyOnWriteArrayList<>());

        List<Document> hits = vectorStore.similaritySearch(
                SearchRequest.builder().query(question.trim()).topK(topK).build());
        List<Citation> citations = new ArrayList<>();
        StringBuilder excerpts = new StringBuilder();
        for (Document hit : hits) {
            Citation citation = toCitation(hit);
            citations.add(citation);
            excerpts.append("[")
                    .append(citation.filename())
                    .append(" p.")
                    .append(citation.page() == null ? "?" : citation.page())
                    .append("] ")
                    .append(hit.getText())
                    .append("\n\n");
        }

        String userPrompt = """
                Retrieved excerpts:
                %s
                Question:
                %s
                """.formatted(excerpts.toString().trim(), question.trim());

        String answer = llmClient.complete(SYSTEM_PROMPT, List.copyOf(history), userPrompt);
        remember(history, new ChatTurn("user", question.trim()));
        remember(history, new ChatTurn("assistant", answer));
        return new ChatResponseBody(id, answer, citations);
    }

    public List<ChatTurn> history(String conversationId) {
        return List.copyOf(conversations.getOrDefault(conversationId, List.of()));
    }

    public List<String> filenames() {
        return List.copyOf(filenames);
    }

    private void remember(List<ChatTurn> history, ChatTurn turn) {
        history.add(turn);
        while (history.size() > memoryWindow) {
            history.remove(0);
        }
    }

    private static Citation toCitation(Document document) {
        Object filename = document.getMetadata().getOrDefault("source",
                document.getMetadata().getOrDefault("file_name", "unknown"));
        Object page = document.getMetadata().get("page_number");
        Integer pageNumber = null;
        if (page instanceof Number number) {
            pageNumber = number.intValue();
        } else if (page != null) {
            try {
                pageNumber = Integer.parseInt(page.toString());
            } catch (NumberFormatException ignored) {
                pageNumber = null;
            }
        }
        String excerpt = document.getText();
        if (excerpt != null && excerpt.length() > 280) {
            excerpt = excerpt.substring(0, 280) + "...";
        }
        return new Citation(filename.toString(), pageNumber, excerpt, document.getScore());
    }
}
