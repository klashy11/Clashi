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

"""Local tests that do not need a real Ollama or Piper install."""

from __future__ import annotations

import json
import os
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

import config
import main
from llm import OllamaClient
from memory import ConversationMemory
from tts import PiperTTS


class _FakeOllama(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        return

    def do_GET(self) -> None:
        if self.path != "/api/version":
            self.send_error(404)
            return
        self._send({"version": "test"})

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length).decode("utf-8"))
        if self.path != "/api/chat" or payload.get("model") != "qwen3:30b-local":
            self.send_error(400)
            return
        self._send({"message": {"role": "assistant", "content": "عاصمة قطر هي الدوحة."}})

    def _send(self, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class LocalAssistantTests(unittest.TestCase):
    def setUp(self) -> None:
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), _FakeOllama)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.port = self.server.server_address[1]
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.temp.cleanup()

    def _settings(self) -> config.Settings:
        env_file = self.root / ".env"
        env_file.write_text(
            "\n".join(
                [
                    "OLLAMA_HOST=127.0.0.1",
                    f"OLLAMA_PORT={self.port}",
                    "OLLAMA_MODEL=qwen3:30b-local",
                    f"MEMORY_DB_PATH={self.root / 'memory.sqlite3'}",
                    f"TTS_OUTPUT_DIR={self.root / 'speech'}",
                    "PIPER_BIN=",
                    "PIPER_VOICE=",
                ]
            ),
            encoding="utf-8",
        )
        with mock.patch.dict(os.environ, {}, clear=False):
            for key in (
                "OLLAMA_HOST",
                "OLLAMA_PORT",
                "OLLAMA_MODEL",
                "MEMORY_DB_PATH",
                "TTS_OUTPUT_DIR",
                "PIPER_BIN",
                "PIPER_VOICE",
            ):
                os.environ.pop(key, None)
            return config.load_settings(env_file)

    def test_chat_memory_and_cli(self) -> None:
        settings = self._settings()
        client = OllamaClient(settings)
        self.assertEqual(client.ping()["version"], "test")
        reply = client.chat([{"role": "user", "content": "ما عاصمة قطر؟"}])
        self.assertEqual(reply, "عاصمة قطر هي الدوحة.")

        memory = ConversationMemory(settings.memory_db_path, max_turns=2)
        memory.append("user", "مرحبا")
        memory.append("assistant", "أهلا")
        memory.append("user", "كيفك")
        memory.append("assistant", "بخير")
        memory.append("user", "سؤال ثالث")
        self.assertEqual(len(memory.history()), 4)

        speaker = PiperTTS(settings)
        self.assertFalse(speaker.configured())
        self.assertIsNone(speaker.synthesize("مرحبا"))

        with mock.patch("main.load_settings", return_value=settings):
            self.assertEqual(main.run(["--check"]), 0)
            self.assertEqual(main.run(["--once", "ما عاصمة قطر؟"]), 0)
            self.assertEqual(main.run(["--clear-memory"]), 0)

    def test_rejects_remote_ollama_host(self) -> None:
        env_file = self.root / "remote.env"
        env_file.write_text("OLLAMA_HOST=8.8.8.8\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            config.load_settings(env_file)


if __name__ == "__main__":
    unittest.main()
