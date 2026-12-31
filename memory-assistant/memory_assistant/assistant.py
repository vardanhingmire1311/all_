from __future__ import annotations

from memory_assistant.llm import ChatModel
from memory_assistant.store import MemoryStore

SYSTEM_PROMPT = """
You are a helpful assistant with persistent memory.
Remember facts the user tells you and use them in later turns.
If you do not know something, say so. Keep replies concise.
""".strip()


class MemoryAssistant:
    def __init__(self, model: ChatModel, store: MemoryStore, history_limit: int = 20) -> None:
        self.model = model
        self.store = store
        self.history_limit = history_limit

    def chat(self, user_id: str, message: str) -> str:
        if not message.strip():
            raise ValueError("Message is required")
        history = self.store.history(user_id, limit=self.history_limit)
        reply = self.model.complete(SYSTEM_PROMPT, history, message.strip())
        self.store.add(user_id, "user", message.strip())
        self.store.add(user_id, "assistant", reply)
        return reply
