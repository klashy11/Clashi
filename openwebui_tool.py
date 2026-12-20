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

"""Open WebUI tool wrapper. Import this file from Workspace > Tools after admin login."""

from __future__ import annotations

from config import load_settings
from discord_read import DiscordError, DiscordReader
from files import FileAccessError, list_files, read_text_file
from scripts import ScriptError, list_scripts, run_script
from search import SearchError, search_web


class Tools:
    """Read-only search tools, plus script runs that refuse without approval."""

    def search_web(self, query: str) -> str:
        """Search the public web and return titles with links."""
        try:
            results = search_web(query)
        except SearchError as exc:
            return f"Search failed: {exc}"
        return "\n".join(f"{item['title']} — {item['url']}" for item in results)

    def list_local_files(self, path: str = ".") -> str:
        """List files inside the approved folders."""
        settings = load_settings()
        try:
            names = list_files(path, settings.file_roots)
        except FileAccessError as exc:
            return f"File list failed: {exc}"
        return "\n".join(names) if names else "(empty)"

    def read_local_file(self, path: str) -> str:
        """Read one UTF-8 text file from the approved folders."""
        settings = load_settings()
        try:
            return read_text_file(path, settings.file_roots)
        except FileAccessError as exc:
            return f"File read failed: {exc}"

    def list_discord_servers(self) -> str:
        """List Discord servers the configured bot can read."""
        settings = load_settings()
        reader = DiscordReader(settings.discord_bot_token)
        try:
            guilds = reader.list_guilds()
        except DiscordError as exc:
            return f"Discord failed: {exc}"
        if not guilds:
            return "No Discord servers are visible to this bot."
        return "\n".join(f"{item['name']} ({item['id']})" for item in guilds)

    def search_discord_channel(self, channel_id: str, query: str) -> str:
        """Search recent messages in one Discord channel the bot can read."""
        settings = load_settings()
        reader = DiscordReader(settings.discord_bot_token)
        try:
            matches = reader.search_messages(channel_id, query)
        except DiscordError as exc:
            return f"Discord failed: {exc}"
        if not matches:
            return "No matching messages."
        return "\n".join(f"{item['author']}: {item['content']}" for item in matches)

    def list_approved_scripts(self) -> str:
        """List scripts that may run only after the user approves."""
        settings = load_settings()
        names = list_scripts(settings.scripts_dir)
        return "\n".join(names) if names else "(no scripts)"

    def run_approved_script(self, name: str, approved: bool = False) -> str:
        """Run one approved script. Refuses unless approved is true."""
        settings = load_settings()
        try:
            return run_script(settings.scripts_dir, name, approved=approved)
        except ScriptError as exc:
            return f"Script not run: {exc}"
