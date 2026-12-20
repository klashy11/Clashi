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

"""Search the public web with DuckDuckGo's HTML page. No API key."""

from __future__ import annotations

import html
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser


class SearchError(RuntimeError):
    """Raised when web search cannot return results."""


class _ResultParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.results: list[dict[str, str]] = []
        self._in_link = False
        self._href = ""
        self._text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "a":
            return
        attributes = dict(attrs)
        css = attributes.get("class") or ""
        href = attributes.get("href") or ""
        if "result__a" in css and href:
            self._in_link = True
            self._href = href
            self._text = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self._in_link:
            title = html.unescape("".join(self._text)).strip()
            url = _unwrap_duckduckgo_url(self._href)
            if title and url:
                self.results.append({"title": title, "url": url})
            self._in_link = False

    def handle_data(self, data: str) -> None:
        if self._in_link:
            self._text.append(data)


def _unwrap_duckduckgo_url(href: str) -> str:
    parsed = urllib.parse.urlparse(href)
    query = urllib.parse.parse_qs(parsed.query)
    if "uddg" in query and query["uddg"]:
        return query["uddg"][0]
    if href.startswith("http://") or href.startswith("https://"):
        return href
    return ""


def search_web(query: str, limit: int = 5, timeout_seconds: int = 20) -> list[dict[str, str]]:
    """Return up to `limit` public search results for `query`."""
    cleaned = query.strip()
    if not cleaned:
        raise SearchError("search query must not be empty")
    if limit < 1:
        raise SearchError("limit must be at least 1")

    url = "https://html.duckduckgo.com/html/?" + urllib.parse.urlencode({"q": cleaned})
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "ClashiLocalAssistant/1.0"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
            page = response.read().decode("utf-8", errors="replace")
    except urllib.error.URLError as exc:
        raise SearchError(f"Web search failed: {exc.reason}") from exc

    parser = _ResultParser()
    parser.feed(page)
    if not parser.results:
        raise SearchError("Web search returned no results")
    return parser.results[:limit]
