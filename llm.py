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

"""Talk to a local Ollama server over HTTP."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

from config import Settings


class LLMError(RuntimeError):
    """Raised when the local model server cannot answer."""


class OllamaClient:
    """Small client for Ollama's local chat API.

    Input: chat messages as {"role": "...", "content": "..."}.
    Output: the assistant reply text.
    """

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def ping(self) -> dict[str, Any]:
        """Return Ollama version info from the local server."""
        return self._request("GET", "/api/version")

    def chat(self, messages: list[dict[str, str]]) -> str:
        if not messages:
            raise LLMError("chat() needs at least one message")

        payload = {
            "model": self._settings.ollama_model,
            "messages": messages,
            "stream": False,
            "keep_alive": self._settings.ollama_keep_alive,
            "options": {
                "temperature": self._settings.ollama_temperature,
                "num_ctx": self._settings.ollama_num_ctx,
            },
        }
        data = self._request("POST", "/api/chat", payload)
        message = data.get("message")
        if not isinstance(message, dict):
            raise LLMError("Ollama reply did not include a message object")
        content = message.get("content")
        if not isinstance(content, str) or not content.strip():
            raise LLMError("Ollama reply was empty")
        return content.strip()

    def _request(
        self,
        method: str,
        path: str,
        payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        url = f"{self._settings.ollama_base_url}{path}"
        body = None if payload is None else json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            url,
            data=body,
            method=method,
            headers={"Content-Type": "application/json", "Accept": "application/json"},
        )
        try:
            with urllib.request.urlopen(
                request, timeout=self._settings.ollama_timeout_seconds
            ) as response:
                raw = response.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise LLMError(f"Ollama HTTP {exc.code}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise LLMError(
                f"Cannot reach local Ollama at {self._settings.ollama_base_url}: {exc.reason}"
            ) from exc

        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise LLMError("Ollama returned invalid JSON") from exc
        if not isinstance(data, dict):
            raise LLMError("Ollama returned a non-object JSON reply")
        return data
