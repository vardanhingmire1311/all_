# Chat with PDF

Upload a PDF and ask follow-up questions about it. The app extracts page text, stores chunk embeddings, retrieves the closest passages, and answers with filename and page citations. Conversation memory keeps earlier turns so later questions can refer to them.

This is a Java port using Spring Boot and Spring AI.

Adapted from awesome-llm-apps by Shubham Saboo (Apache-2.0):
[rag_tutorials/qwen_local_rag](https://github.com/Shubhamsaboo/awesome-llm-apps/tree/main/rag_tutorials/qwen_local_rag)

The original app chats with local documents, including PDFs, and cites sources. This port keeps that document-chat flow and replaces the local Ollama/Qdrant stack with Spring AI, OpenAI, and an in-memory vector store.

## What it does

- Upload a PDF
- Extract text page by page
- Retrieve relevant chunks for each question
- Answer with page citations
- Remember the conversation for follow-up questions

## Tech

- Java 21, Spring Boot 4.2, Spring AI 2.1
- OpenAI chat + embeddings
- In-memory vector store and sliding conversation window

## Run

```bash
cd chat-with-pdf
cp .env.example .env
export $(grep -v '^#' .env | xargs)
mvn spring-boot:run
```

Open [http://localhost:8081](http://localhost:8081).

```bash
curl -F "file=@notes.pdf" http://localhost:8081/api/pdfs
curl -H "Content-Type: application/json" \
  -d '{"question":"What is the main finding?"}' \
  http://localhost:8081/api/chat
```

## Tests

Tests mock the LLM and use local hash embeddings. No API key is required.

```bash
cd chat-with-pdf
mvn -q test
```
