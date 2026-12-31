from __future__ import annotations

import json
import os
from typing import Protocol

from dotenv import load_dotenv
from openai import OpenAI

from travel_agent.models import Itinerary

load_dotenv()


class ChatModel(Protocol):
    def complete(self, system: str, user: str) -> str: ...


class OpenAIChatModel:
    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        key = (api_key or os.getenv("OPENAI_API_KEY") or "").strip()
        if not key:
            raise RuntimeError("Set OPENAI_API_KEY before running the travel agent.")
        self.model = (model or os.getenv("OPENAI_MODEL") or "gpt-4o-mini").strip()
        self.client = OpenAI(api_key=key)

    def complete(self, system: str, user: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            temperature=0.3,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        )
        return (response.choices[0].message.content or "").strip()


def parse_itinerary(raw: str) -> Itinerary:
    text = raw.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.startswith("json"):
            text = text[4:]
        text = text.strip()
    return Itinerary.model_validate(json.loads(text))
