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

"""Store recent chat turns in a local SQLite file."""

from __future__ import annotations

import sqlite3
from pathlib import Path


class MemoryError(RuntimeError):
    """Raised when the local memory database cannot be used."""


class ConversationMemory:
    """Keep the latest turns on disk.

    Input: role and message text.
    Output: recent messages ready to send to the model.
    """

    def __init__(self, db_path: Path, max_turns: int) -> None:
        if max_turns < 1:
            raise MemoryError("max_turns must be at least 1")
        self._db_path = db_path
        self._max_messages = max_turns * 2
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def append(self, role: str, content: str) -> None:
        if role not in {"user", "assistant"}:
            raise MemoryError("role must be user or assistant")
        text = content.strip()
        if not text:
            raise MemoryError("content must not be empty")
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO messages (role, content) VALUES (?, ?)",
                (role, text),
            )
            connection.execute(
                """
                DELETE FROM messages
                WHERE id NOT IN (
                    SELECT id FROM messages ORDER BY id DESC LIMIT ?
                )
                """,
                (self._max_messages,),
            )

    def history(self) -> list[dict[str, str]]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT role, content FROM messages ORDER BY id ASC"
            ).fetchall()
        return [{"role": role, "content": content} for role, content in rows]

    def clear(self) -> None:
        with self._connect() as connection:
            connection.execute("DELETE FROM messages")

    def _init_db(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

    def _connect(self) -> sqlite3.Connection:
        try:
            connection = sqlite3.connect(self._db_path)
        except sqlite3.Error as exc:
            raise MemoryError(f"Cannot open memory database: {exc}") from exc
        connection.execute("PRAGMA journal_mode=WAL")
        return connection
