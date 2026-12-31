package dev.vardan.chatpdf;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.ByteArrayOutputStream;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;

import org.apache.pdfbox.pdmodel.PDDocument;
import org.apache.pdfbox.pdmodel.PDPage;
import org.apache.pdfbox.pdmodel.PDPageContentStream;
import org.apache.pdfbox.pdmodel.font.PDType1Font;
import org.apache.pdfbox.pdmodel.font.Standard14Fonts;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.ai.vectorstore.SimpleVectorStore;

class PdfChatServiceTest {

    private PdfChatService service;
    private List<List<ChatTurn>> seenHistory;
    private AtomicInteger calls;

    @BeforeEach
    void setUp() {
        seenHistory = new ArrayList<>();
        calls = new AtomicInteger();
        LlmClient stub = (system, history, user) -> {
            seenHistory.add(List.copyOf(history));
            calls.incrementAndGet();
            return "Cited answer " + calls.get();
        };
        service = new PdfChatService(
                SimpleVectorStore.builder(new HashEmbeddingModel()).build(),
                stub,
                3,
                12);
    }

    @Test
    void rejectsChatBeforeUpload() {
        assertThrows(IllegalStateException.class, () -> service.chat(null, "What is this paper about?"));
    }

    @Test
    void returnsPageCitationsFromPdf() throws Exception {
        byte[] pdf = samplePdf("The trial enrolled 240 patients and reported fewer hospitalizations.");
        service.ingestPdf("trial.pdf", pdf);

        ChatResponseBody response = service.chat(null, "How many patients were enrolled?");

        assertEquals("Cited answer 1", response.answer());
        assertFalse(response.citations().isEmpty());
        assertEquals("trial.pdf", response.citations().get(0).filename());
        assertEquals(1, response.citations().get(0).page());
        assertTrue(response.citations().get(0).excerpt().toLowerCase().contains("240"));
    }

    @Test
    void keepsConversationMemoryAcrossTurns() {
        service.ingestText("handbook.pdf", 2, "Remote employees receive a laptop stipend of 800 dollars.");
        ChatResponseBody first = service.chat("conv-1", "What is the laptop stipend?");
        ChatResponseBody second = service.chat(first.conversationId(), "Who is eligible?");

        assertEquals("conv-1", second.conversationId());
        assertEquals(2, seenHistory.size());
        assertTrue(seenHistory.get(0).isEmpty());
        assertEquals(2, seenHistory.get(1).size());
        assertEquals("user", seenHistory.get(1).get(0).role());
        assertEquals(4, service.history("conv-1").size());
    }

    @Test
    void rejectsBlankQuestion() {
        service.ingestText("handbook.pdf", 1, "Office hours are 9 to 5.");
        assertThrows(IllegalArgumentException.class, () -> service.chat("x", " "));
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
