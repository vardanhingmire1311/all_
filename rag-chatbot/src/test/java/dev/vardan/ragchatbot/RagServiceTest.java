package dev.vardan.ragchatbot;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.ByteArrayOutputStream;
import java.util.concurrent.atomic.AtomicReference;

import org.apache.pdfbox.pdmodel.PDDocument;
import org.apache.pdfbox.pdmodel.PDPage;
import org.apache.pdfbox.pdmodel.PDPageContentStream;
import org.apache.pdfbox.pdmodel.font.PDType1Font;
import org.apache.pdfbox.pdmodel.font.Standard14Fonts;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.ai.vectorstore.SimpleVectorStore;
import org.springframework.ai.vectorstore.VectorStore;

class RagServiceTest {

    private RagService ragService;
    private AtomicReference<String> lastUserPrompt;

    @BeforeEach
    void setUp() {
        VectorStore store = SimpleVectorStore.builder(new HashEmbeddingModel()).build();
        lastUserPrompt = new AtomicReference<>();
        LlmClient stub = (system, user) -> {
            lastUserPrompt.set(user);
            return "Grounded answer from retrieved context.";
        };
        ragService = new RagService(store, stub, 3);
    }

    @Test
    void rejectsBlankQuestion() {
        ragService.ingestText("trial.txt", "Aspirin inhibits cyclooxygenase enzymes in platelets.");
        assertThrows(IllegalArgumentException.class, () -> ragService.ask("  "));
    }

    @Test
    void rejectsQuestionBeforeAnyDocument() {
        IllegalStateException error = assertThrows(IllegalStateException.class,
                () -> ragService.ask("What is aspirin?"));
        assertTrue(error.getMessage().contains("Upload"));
    }

    @Test
    void retrievesRelevantChunkAndAsksMockedModel() {
        ragService.ingestText("aspirin.txt",
                "Aspirin is an NSAID that inhibits cyclooxygenase and reduces platelet aggregation.");
        ragService.ingestText("insulin.txt",
                "Insulin is a peptide hormone that lowers blood glucose by promoting cellular uptake.");

        RagAnswer answer = ragService.ask("How does aspirin affect platelets?");

        assertEquals("Grounded answer from retrieved context.", answer.answer());
        assertFalse(answer.sources().isEmpty());
        assertTrue(answer.sources().get(0).text().toLowerCase().contains("aspirin")
                || answer.sources().stream().anyMatch(chunk -> chunk.text().toLowerCase().contains("aspirin")));
        assertTrue(lastUserPrompt.get().contains("Question:"));
        assertTrue(lastUserPrompt.get().toLowerCase().contains("aspirin"));
    }

    @Test
    void indexesPdfPagesWithoutCallingARealModel() throws Exception {
        byte[] pdf = samplePdf("Metformin decreases hepatic glucose production in type 2 diabetes.");
        int chunks = ragService.ingestPdf("metformin.pdf", pdf);
        assertTrue(chunks >= 1);
        assertEquals(java.util.List.of("metformin.pdf"), ragService.ingestedSources());

        RagAnswer answer = ragService.ask("What does metformin do?");
        assertEquals("Grounded answer from retrieved context.", answer.answer());
        assertTrue(lastUserPrompt.get().toLowerCase().contains("metformin"));
    }

    private static byte[] samplePdf(String text) throws Exception {
        try (PDDocument document = new PDDocument(); ByteArrayOutputStream out = new ByteArrayOutputStream()) {
            PDPage page = new PDPage();
            document.addPage(page);
            try (PDPageContentStream content = new PDPageContentStream(document, page)) {
                content.beginText();
                content.setFont(new PDType1Font(Standard14Fonts.FontName.HELVETICA), 12);
                content.newLineAtOffset(50, 700);
                content.showText(text);
                content.endText();
            }
            document.save(out);
            return out.toByteArray();
        }
    }
}
