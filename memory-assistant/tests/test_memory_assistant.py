from pathlib import Path

import pytest

from memory_assistant.assistant import MemoryAssistant
from memory_assistant.store import MemoryStore


class FakeModel:
    def __init__(self) -> None:
        self.seen_history: list[list[str]] = []

    def complete(self, system: str, history, user: str) -> str:
        facts = [turn.content for turn in history if turn.role == "user"]
        self.seen_history.append(facts)
        if "my name is" in user.lower():
            name = user.split("is", 1)[-1].strip(" .")
            return f"Nice to meet you, {name}."
        if "what's my name" in user.lower() or "what is my name" in user.lower():
            for fact in facts:
                if "my name is" in fact.lower():
                    return "Your name is " + fact.split("is", 1)[-1].strip(" .") + "."
            return "I do not know your name yet."
        return "Got it."


def test_store_persists_across_instances(tmp_path: Path):
    db = tmp_path / "memory.db"
    first = MemoryStore(db)
    first.add("u1", "user", "My name is Bob")
    first.add("u1", "assistant", "Nice to meet you, Bob.")

    second = MemoryStore(db)
    history = second.history("u1")
    assert [turn.content for turn in history] == ["My name is Bob", "Nice to meet you, Bob."]


def test_assistant_remembers_name_across_restart(tmp_path: Path):
    db = tmp_path / "memory.db"
    model = FakeModel()
    assistant = MemoryAssistant(model, MemoryStore(db))
    assistant.chat("demo", "My name is Bob")

    restarted = MemoryAssistant(model, MemoryStore(db))
    reply = restarted.chat("demo", "What's my name?")
    assert reply == "Your name is Bob."
    assert model.seen_history[-1] == ["My name is Bob"]


def test_users_have_separate_memory(tmp_path: Path):
    store = MemoryStore(tmp_path / "memory.db")
    assistant = MemoryAssistant(FakeModel(), store)
    assistant.chat("alice", "My name is Alice")
    assistant.chat("bob", "My name is Bob")
    assert store.history("alice")[0].content == "My name is Alice"
    assert store.history("bob")[0].content == "My name is Bob"


def test_clear_removes_only_one_user(tmp_path: Path):
    store = MemoryStore(tmp_path / "memory.db")
    store.add("alice", "user", "hello")
    store.add("bob", "user", "hi")
    assert store.clear("alice") == 1
    assert store.history("alice") == []
    assert len(store.history("bob")) == 1


def test_blank_message_rejected(tmp_path: Path):
    assistant = MemoryAssistant(FakeModel(), MemoryStore(tmp_path / "memory.db"))
    with pytest.raises(ValueError):
        assistant.chat("demo", "  ")
