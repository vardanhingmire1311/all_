package dev.vardan.ragchatbot;

import java.io.IOException;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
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
public class RagService {

    static final String SYSTEM_PROMPT = """
            You are a highly knowledgeable assistant specializing in pharmaceutical sciences.
            Answer the question based only on the following context.
            Use the provided context to answer accurately and concisely.
            Do not give information that is not mentioned in the context.
            If the context does not contain the answer, say that the uploaded documents do not cover it.
            """;

    private final VectorStore vectorStore;
    private final LlmClient llmClient;
    private final int topK;
    private final TokenTextSplitter splitter;
    private final List<String> ingestedSources = new CopyOnWriteArrayList<>();

    public RagService(
            VectorStore vectorStore,
            LlmClient llmClient,
            @Value("${rag.top-k:5}") int topK) {
        this.vectorStore = vectorStore;
        this.llmClient = llmClient;
        this.topK = topK;
        this.splitter = TokenTextSplitter.builder()
                .withChunkSize(180)
                .withChunkOverlap(40)
                .withMinChunkSizeChars(40)
                .build();
    }

    public int ingestPdf(String filename, byte[] pdfBytes) throws IOException {
        if (pdfBytes == null || pdfBytes.length == 0) {
            throw new IllegalArgumentException("PDF content is empty");
        }
        String source = StringUtils.hasText(filename) ? filename : "upload.pdf";
        ByteArrayResource resource = new ByteArrayResource(pdfBytes) {
            @Override
            public String getFilename() {
                return source;
            }
        };
        PagePdfDocumentReader reader = new PagePdfDocumentReader(resource);
        List<Document> pages = reader.read();
        return ingestDocuments(source, pages);
    }

    public int ingestText(String source, String text) {
        if (!StringUtils.hasText(text)) {
            throw new IllegalArgumentException("Document text is empty");
        }
        String name = StringUtils.hasText(source) ? source : "notes.txt";
        Document document = new Document(text, Map.of("source", name, "file_name", name));
        return ingestDocuments(name, List.of(document));
    }

    public RagAnswer ask(String question) {
        if (!StringUtils.hasText(question)) {
            throw new IllegalArgumentException("Question is required");
        }
        if (ingestedSources.isEmpty()) {
            throw new IllegalStateException("Upload at least one document before asking a question");
        }

        List<Document> hits = vectorStore.similaritySearch(
                SearchRequest.builder().query(question.trim()).topK(topK).build());
        List<RetrievedChunk> sources = new ArrayList<>();
        StringBuilder context = new StringBuilder();
        for (Document hit : hits) {
            String source = sourceName(hit);
            sources.add(new RetrievedChunk(source, hit.getText(), hit.getScore()));
            context.append("Source: ").append(source).append('\n')
                    .append(hit.getText()).append("\n\n");
        }

        String userPrompt = """
                Context:
                %s
                Question:
                %s
                """.formatted(context.toString().trim(), question.trim());

        String answer = llmClient.complete(SYSTEM_PROMPT, userPrompt);
        return new RagAnswer(answer, sources);
    }

    public List<String> ingestedSources() {
        return List.copyOf(new LinkedHashSet<>(ingestedSources));
    }

    private int ingestDocuments(String source, List<Document> documents) {
        List<Document> labeled = new ArrayList<>();
        for (Document document : documents) {
            Map<String, Object> metadata = document.getMetadata();
            metadata.put("source", source);
            labeled.add(document);
        }
        List<Document> chunks = splitter.apply(labeled);
        if (chunks.isEmpty()) {
            throw new IllegalArgumentException("No readable text found in " + source);
        }
        vectorStore.add(chunks);
        ingestedSources.add(source);
        return chunks.size();
    }

    private static String sourceName(Document document) {
        Object source = document.getMetadata().get("source");
        if (source == null) {
            source = document.getMetadata().get("file_name");
        }
        return source == null ? "unknown" : source.toString();
    }
}
