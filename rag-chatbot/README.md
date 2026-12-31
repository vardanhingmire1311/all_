# PharmaQuery RAG Chatbot

A retrieval-augmented generation chatbot that answers pharmaceutical research questions from uploaded PDFs. Documents are chunked, embedded, and stored in an in-memory vector store. Each question retrieves the closest passages and asks the chat model to answer only from that context.

This is a Java port using Spring Boot and Spring AI.

Adapted from awesome-llm-apps by Shubham Saboo (Apache-2.0):
[rag_tutorials/rag_chain](https://github.com/Shubhamsaboo/awesome-llm-apps/tree/main/rag_tutorials/rag_chain)

## What it does

- Upload one or more research PDFs
- Split pages into overlapping token chunks
- Embed chunks with OpenAI embeddings
- Retrieve the top matching passages for a question
- Generate a grounded answer and return the source chunks

## Tech

- Java 21, Spring Boot 4.2, Spring AI 2.1
- OpenAI chat + embeddings
- In-memory `SimpleVectorStore`
- PDF text extraction with Spring AI `PagePdfDocumentReader`

## Run

```bash
cd rag-chatbot
cp .env.example .env
# put a real OPENAI_API_KEY in the environment
export $(grep -v '^#' .env | xargs)
mvn spring-boot:run
```

Open [http://localhost:8080](http://localhost:8080).

API:

```bash
curl -F "file=@paper.pdf" http://localhost:8080/api/documents
curl -H "Content-Type: application/json" \
  -d '{"question":"What are the AI applications in drug discovery?"}' \
  http://localhost:8080/api/ask
```

## Tests

Tests stub the chat model and use deterministic local embeddings. They do not need an API key.

```bash
cd rag-chatbot
mvn -q test
```

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `OPENAI_API_KEY` | empty | Required to run the live app |
| `OPENAI_MODEL` | `gpt-4o-mini` | Chat model |
| `OPENAI_EMBEDDING_MODEL` | `text-embedding-3-small` | Embedding model |
