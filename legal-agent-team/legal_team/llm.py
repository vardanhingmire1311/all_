from __future__ import annotations

import os
from typing import Protocol

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


class ChatModel(Protocol):
    def complete(self, system: str, user: str) -> str: ...


class OpenAIChatModel:
    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        key = (api_key or os.getenv("OPENAI_API_KEY") or "").strip()
        if not key:
            raise RuntimeError("Set OPENAI_API_KEY before running the legal team.")
        self.model = (model or os.getenv("OPENAI_MODEL") or "gpt-4o-mini").strip()
        self.client = OpenAI(api_key=key)

    def complete(self, system: str, user: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            temperature=0.2,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        )
        return (response.choices[0].message.content or "").strip()
