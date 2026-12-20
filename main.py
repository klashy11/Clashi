# MIT License
# Copyright (c) 2026 Khaled
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

"""Command-line entry point for the local Arabic assistant."""

from __future__ import annotations

import argparse
import sys

from config import Settings, load_settings
from discord_read import DiscordError, DiscordReader
from files import FileAccessError, list_files, read_text_file
from llm import LLMError, OllamaClient
from memory import ConversationMemory, MemoryError
from scripts import ScriptError, list_scripts, run_script
from search import SearchError, search_web
from tts import PiperTTS, TTSError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Chat with a local Ollama model and optional local Piper speech."
    )
    parser.add_argument("--once", help="Send one message and exit")
    parser.add_argument(
        "--speak",
        action="store_true",
        help="Write a WAV file with Piper when Piper paths are configured",
    )
    parser.add_argument(
        "--clear-memory",
        action="store_true",
        help="Delete saved conversation turns and exit",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check that local Ollama answers, then exit",
    )
    return parser


def ask(
    text: str,
    settings: Settings,
    client: OllamaClient,
    memory: ConversationMemory,
    speaker: PiperTTS,
    speak: bool,
) -> str:
    memory.append("user", text)
    messages = [{"role": "system", "content": settings.system_prompt}]
    messages.extend(memory.history())
    reply = client.chat(messages)
    memory.append("assistant", reply)
    if speak:
        wav_path = speaker.synthesize(reply)
        if wav_path is None:
            print("Speech skipped: set PIPER_BIN and PIPER_VOICE in .env to enable Piper.")
        else:
            print(f"Speech saved: {wav_path}")
    return reply


def handle_command(text: str, settings: Settings) -> str:
    parts = text.split(maxsplit=2)
    command = parts[0]
    try:
        if command == "/search" and len(parts) >= 2:
            query = text.split(maxsplit=1)[1]
            results = search_web(query)
            return "\n".join(f"{item['title']} — {item['url']}" for item in results)
        if command == "/files":
            path = parts[1] if len(parts) > 1 else "."
            names = list_files(path, settings.file_roots)
            return "\n".join(names) if names else "(empty)"
        if command == "/read" and len(parts) >= 2:
            return read_text_file(parts[1], settings.file_roots)
        if command == "/discord":
            guilds = DiscordReader(settings.discord_bot_token).list_guilds()
            if not guilds:
                return "No Discord servers are visible to this bot."
            return "\n".join(f"{item['name']} ({item['id']})" for item in guilds)
        if command == "/scripts":
            names = list_scripts(settings.scripts_dir)
            return "\n".join(names) if names else "(no scripts)"
        if command == "/run" and len(parts) >= 2:
            name = parts[1]
            answer = input(f"Approve running {name}? Type yes to approve: ").strip().lower()
            return run_script(settings.scripts_dir, name, approved=answer == "yes")
        return "Commands: /search, /files, /read, /discord, /scripts, /run, /clear, /exit"
    except (SearchError, FileAccessError, DiscordError, ScriptError) as exc:
        return f"Error: {exc}"


def run(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        settings = load_settings()
        memory = ConversationMemory(settings.memory_db_path, settings.memory_max_turns)
        client = OllamaClient(settings)
        speaker = PiperTTS(settings)

        if args.clear_memory:
            memory.clear()
            print("Memory cleared.")
            return 0

        if args.check:
            info = client.ping()
            version = info.get("version", "unknown")
            print(f"Ollama is reachable at {settings.ollama_base_url} (version {version}).")
            print(f"Model: {settings.ollama_model}")
            return 0

        if args.once:
            print(ask(args.once, settings, client, memory, speaker, args.speak))
            return 0

        print("Local assistant ready. Type a message, or /exit to quit.")
        while True:
            try:
                text = input("> ").strip()
            except EOFError:
                print()
                return 0
            if not text:
                continue
            if text in {"/exit", "/quit"}:
                return 0
            if text == "/clear":
                memory.clear()
                print("Memory cleared.")
                continue
            if text.startswith("/"):
                print(handle_command(text, settings))
                continue
            print(ask(text, settings, client, memory, speaker, args.speak))
    except (LLMError, TTSError, MemoryError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(run())
