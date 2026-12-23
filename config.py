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

"""Load local assistant settings from .env and the process environment."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parent
ENV_PATH = ROOT / ".env"

LOCAL_HOSTS = {"127.0.0.1", "localhost", "::1"}


def _parse_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def _read(name: str, file_values: dict[str, str], default: str) -> str:
    if name in os.environ and os.environ[name] != "":
        return os.environ[name]
    if name in file_values and file_values[name] != "":
        return file_values[name]
    return default


def _read_int(name: str, file_values: dict[str, str], default: int) -> int:
    raw = _read(name, file_values, str(default))
    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer, got {raw!r}") from exc


def _read_float(name: str, file_values: dict[str, str], default: float) -> float:
    raw = _read(name, file_values, str(default))
    try:
        return float(raw)
    except ValueError as exc:
        raise ValueError(f"{name} must be a number, got {raw!r}") from exc


def _resolve_path(raw: str) -> Path:
    path = Path(raw).expanduser()
    if not path.is_absolute():
        path = ROOT / path
    return path


@dataclass(frozen=True)
class Settings:
    ollama_host: str
    ollama_port: int
    ollama_model: str
    ollama_timeout_seconds: int
    ollama_keep_alive: str
    ollama_temperature: float
    ollama_num_ctx: int
    piper_bin: str
    piper_voice: str
    piper_timeout_seconds: int
    tts_output_dir: Path
    memory_db_path: Path
    memory_max_turns: int
    system_prompt: str
    file_roots: list[Path]
    scripts_dir: Path
    discord_bot_token: str
    openwebui_host: str
    openwebui_port: int

    @property
    def openwebui_base_url(self) -> str:
        host = self.openwebui_host
        if ":" in host and not host.startswith("["):
            host = f"[{host}]"
        return f"http://{host}:{self.openwebui_port}"

    @property
    def ollama_base_url(self) -> str:
        host = self.ollama_host
        if ":" in host and not host.startswith("["):
            host = f"[{host}]"
        return f"http://{host}:{self.ollama_port}"


def load_settings(env_path: Path | None = None) -> Settings:
    """Return settings. Process environment wins over .env, then defaults."""
    file_values = _parse_env_file(env_path or ENV_PATH)
    host = _read("OLLAMA_HOST", file_values, "127.0.0.1")
    if host not in LOCAL_HOSTS:
        raise ValueError(
            "OLLAMA_HOST must be a local address: 127.0.0.1, localhost, or ::1"
        )
    openwebui_host = _read("OPENWEBUI_HOST", file_values, "127.0.0.1")
    if openwebui_host not in LOCAL_HOSTS:
        raise ValueError(
            "OPENWEBUI_HOST must be a local address: 127.0.0.1, localhost, or ::1"
        )
    roots_raw = _read("FILE_ROOTS", file_values, str(ROOT))
    file_roots = [_resolve_path(part.strip()) for part in roots_raw.split(os.pathsep) if part.strip()]

    return Settings(
        ollama_host=host,
        ollama_port=_read_int("OLLAMA_PORT", file_values, 11434),
        ollama_model=_read("OLLAMA_MODEL", file_values, "qwen3:30b-local"),
        ollama_timeout_seconds=_read_int("OLLAMA_TIMEOUT_SECONDS", file_values, 120),
        ollama_keep_alive=_read("OLLAMA_KEEP_ALIVE", file_values, "30m"),
        ollama_temperature=_read_float("OLLAMA_TEMPERATURE", file_values, 0.7),
        ollama_num_ctx=_read_int("OLLAMA_NUM_CTX", file_values, 8000),
        piper_bin=_read("PIPER_BIN", file_values, ""),
        piper_voice=_read("PIPER_VOICE", file_values, ""),
        piper_timeout_seconds=_read_int("PIPER_TIMEOUT_SECONDS", file_values, 60),
        tts_output_dir=_resolve_path(_read("TTS_OUTPUT_DIR", file_values, "data/speech")),
        memory_db_path=_resolve_path(
            _read("MEMORY_DB_PATH", file_values, "data/memory.sqlite3")
        ),
        memory_max_turns=_read_int("MEMORY_MAX_TURNS", file_values, 12),
        system_prompt=_read(
            "SYSTEM_PROMPT",
            file_values,
            "أجب دائمًا بنفس لغة سؤال المستخدم. إذا كان السؤال بالعربي أجب بالعربي فقط. "
            "إذا كان بالإنجليزي أجب بالإنجليزي فقط. لا تخلط اللغتين إلا إذا طُلب ذلك صراحة.",
        ),
        file_roots=file_roots,
        scripts_dir=_resolve_path(_read("SCRIPTS_DIR", file_values, "scripts")),
        discord_bot_token=_read("DISCORD_BOT_TOKEN", file_values, ""),
        openwebui_host=openwebui_host,
        openwebui_port=_read_int("OPENWEBUI_PORT", file_values, 8080),
    )
