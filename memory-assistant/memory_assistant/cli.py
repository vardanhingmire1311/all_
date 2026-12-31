from __future__ import annotations

import argparse
import os

from memory_assistant.assistant import MemoryAssistant
from memory_assistant.llm import OpenAIChatModel
from memory_assistant.store import MemoryStore


def main() -> None:
    parser = argparse.ArgumentParser(description="Chat with a memory-enabled assistant.")
    parser.add_argument("--user", default="default")
    parser.add_argument("--db", default=os.getenv("MEMORY_DB", "memory.db"))
    parser.add_argument("--clear", action="store_true")
    args = parser.parse_args()

    store = MemoryStore(args.db)
    if args.clear:
        deleted = store.clear(args.user)
        print(f"Cleared {deleted} stored messages for {args.user}.")
        return

    assistant = MemoryAssistant(OpenAIChatModel(), store)
    print("Memory assistant. Type /quit to exit, /history to review memory.")
    while True:
        try:
            message = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if message in {"/quit", "/exit"}:
            break
        if message == "/history":
            for turn in store.history(args.user):
                print(f"{turn.role}: {turn.content}")
            continue
        if not message:
            continue
        print("Assistant:", assistant.chat(args.user, message))


if __name__ == "__main__":
    main()
