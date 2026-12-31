package dev.vardan.chatpdf;

import java.io.IOException;
import java.util.List;
import java.util.Map;

import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

@RestController
@RequestMapping("/api")
public class PdfChatController {

    private final PdfChatService pdfChatService;

    public PdfChatController(PdfChatService pdfChatService) {
        this.pdfChatService = pdfChatService;
    }

    @PostMapping(path = "/pdfs", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public Map<String, Object> upload(@RequestParam("file") MultipartFile file) throws IOException {
        String filename = file.getOriginalFilename();
        if (filename == null || !filename.toLowerCase().endsWith(".pdf")) {
            throw new IllegalArgumentException("Only PDF uploads are supported");
        }
        int chunks = pdfChatService.ingestPdf(filename, file.getBytes());
        return Map.of("filename", filename, "chunks", chunks, "files", pdfChatService.filenames());
    }

    @PostMapping("/chat")
    public ChatResponseBody chat(@RequestBody ChatRequest request) {
        return pdfChatService.chat(
                request == null ? null : request.conversationId(),
                request == null ? null : request.question());
    }

    @GetMapping("/chat/{conversationId}")
    public Map<String, List<ChatTurn>> history(@PathVariable String conversationId) {
        return Map.of("messages", pdfChatService.history(conversationId));
    }

    @ExceptionHandler(IllegalArgumentException.class)
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    public Map<String, String> badRequest(IllegalArgumentException ex) {
        return Map.of("error", ex.getMessage());
    }

    @ExceptionHandler(IllegalStateException.class)
    @ResponseStatus(HttpStatus.CONFLICT)
    public Map<String, String> conflict(IllegalStateException ex) {
        return Map.of("error", ex.getMessage());
    }
}
