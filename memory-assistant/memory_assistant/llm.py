from __future__ import annotations

import os
from typing import Protocol

from dotenv import load_dotenv
from openai import OpenAI

from memory_assistant.store import Message

load_dotenv()


class ChatModel(Protocol):
    def complete(self, system: str, history: list[Message], user: str) -> str: ...


class OpenAIChatModel:
    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        key = (api_key or os.getenv("OPENAI_API_KEY") or "").strip()
        if not key:
            raise RuntimeError("Set OPENAI_API_KEY before running the memory assistant.")
        self.model = (model or os.getenv("OPENAI_MODEL") or "gpt-4o-mini").strip()
        self.client = OpenAI(api_key=key)

    def complete(self, system: str, history: list[Message], user: str) -> str:
        messages = [{"role": "system", "content": system}]
        for turn in history:
            if turn.role in {"user", "assistant"}:
                messages.append({"role": turn.role, "content": turn.content})
        messages.append({"role": "user", "content": user})
        response = self.client.chat.completions.create(
            model=self.model,
            temperature=0.3,
            messages=messages,
        )
        return (response.choices[0].message.content or "").strip()
