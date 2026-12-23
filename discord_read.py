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

"""Read Discord servers and channels the configured bot can already see."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any


API_BASE = "https://discord.com/api/v10"


class DiscordError(RuntimeError):
    """Raised when Discord cannot be read with the configured bot."""


class DiscordReader:
    """Read-only Discord client.

    The bot can only see servers and channels its token is allowed to read.
    This module never sends messages.
    """

    def __init__(self, token: str, timeout_seconds: int = 20) -> None:
        self._token = token.strip()
        self._timeout_seconds = timeout_seconds

    def configured(self) -> bool:
        return bool(self._token)

    def list_guilds(self) -> list[dict[str, str]]:
        data = self._get("/users/@me/guilds")
        if not isinstance(data, list):
            raise DiscordError("Discord guild list was not a list")
        guilds: list[dict[str, str]] = []
        for item in data:
            if isinstance(item, dict) and item.get("id") and item.get("name"):
                guilds.append({"id": str(item["id"]), "name": str(item["name"])})
        return guilds

    def list_channels(self, guild_id: str) -> list[dict[str, str]]:
        data = self._get(f"/guilds/{guild_id}/channels")
        if not isinstance(data, list):
            raise DiscordError("Discord channel list was not a list")
        channels: list[dict[str, str]] = []
        for item in data:
            if not isinstance(item, dict):
                continue
            # 0 = text channel, 5 = announcement channel
            if item.get("type") in {0, 5} and item.get("id") and item.get("name"):
                channels.append({"id": str(item["id"]), "name": str(item["name"])})
        return channels

    def search_messages(self, channel_id: str, query: str, limit: int = 50) -> list[dict[str, str]]:
        cleaned = query.strip().lower()
        if not cleaned:
            raise DiscordError("search text must not be empty")
        data = self._get(f"/channels/{channel_id}/messages?limit={min(limit, 100)}")
        if not isinstance(data, list):
            raise DiscordError("Discord message list was not a list")
        matches: list[dict[str, str]] = []
        for item in data:
            if not isinstance(item, dict):
                continue
            content = str(item.get("content") or "")
            if cleaned not in content.lower():
                continue
            author = item.get("author") if isinstance(item.get("author"), dict) else {}
            matches.append(
                {
                    "id": str(item.get("id") or ""),
                    "author": str(author.get("username") or "unknown"),
                    "content": content,
                }
            )
        return matches

    def _get(self, path: str) -> Any:
        if not self._token:
            raise DiscordError("DISCORD_BOT_TOKEN is not set")
        request = urllib.request.Request(
            f"{API_BASE}{path}",
            headers={
                "Authorization": f"Bot {self._token}",
                "User-Agent": "ClashiLocalAssistant/1.0",
                "Accept": "application/json",
            },
            method="GET",
        )
        try:
            with urllib.request.urlopen(request, timeout=self._timeout_seconds) as response:
                raw = response.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            raise DiscordError(f"Discord HTTP {exc.code}") from exc
        except urllib.error.URLError as exc:
            raise DiscordError(f"Cannot reach Discord: {exc.reason}") from exc
        try:
            return json.loads(raw)
        except json.JSONDecodeError as exc:
            raise DiscordError("Discord returned invalid JSON") from exc
