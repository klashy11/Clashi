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

"""Search public sources that do not need an API key.

DuckDuckGo's instant-answer API is tried first. If it returns nothing useful,
Wikipedia's public search API is used as a fallback.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


class SearchError(RuntimeError):
    """Raised when web search cannot return results."""


def _get_json(url: str, timeout_seconds: int) -> Any:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "ClashiLocalAssistant/1.0", "Accept": "application/json"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
            raw = response.read().decode("utf-8")
    except urllib.error.URLError as exc:
        raise SearchError(f"Web search failed: {exc.reason}") from exc
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise SearchError("Search service returned invalid JSON") from exc


def _add(results: list[dict[str, str]], title: str, url: str, seen: set[str]) -> None:
    clean_title = title.strip()
    clean_url = url.strip()
    if not clean_title or not clean_url or clean_url in seen:
        return
    seen.add(clean_url)
    results.append({"title": clean_title, "url": clean_url})


def _from_duckduckgo(query: str, limit: int, timeout_seconds: int) -> list[dict[str, str]]:
    url = "https://api.duckduckgo.com/?" + urllib.parse.urlencode(
        {"q": query, "format": "json", "no_html": "1", "skip_disambig": "1"}
    )
    data = _get_json(url, timeout_seconds)
    if not isinstance(data, dict):
        return []

    results: list[dict[str, str]] = []
    seen: set[str] = set()
    heading = str(data.get("Heading") or query)
    abstract_url = str(data.get("AbstractURL") or "")
    if abstract_url:
        _add(results, heading, abstract_url, seen)

    for item in data.get("Results") or []:
        if isinstance(item, dict):
            _add(results, str(item.get("Text") or ""), str(item.get("FirstURL") or ""), seen)

    for item in data.get("RelatedTopics") or []:
        if len(results) >= limit:
            break
        if isinstance(item, dict) and item.get("FirstURL"):
            _add(results, str(item.get("Text") or ""), str(item.get("FirstURL") or ""), seen)
        elif isinstance(item, dict):
            for nested in item.get("Topics") or []:
                if isinstance(nested, dict):
                    _add(
                        results,
                        str(nested.get("Text") or ""),
                        str(nested.get("FirstURL") or ""),
                        seen,
                    )
    return results[:limit]


def _from_wikipedia(query: str, limit: int, timeout_seconds: int) -> list[dict[str, str]]:
    url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(
        {
            "action": "opensearch",
            "search": query,
            "limit": str(limit),
            "namespace": "0",
            "format": "json",
        }
    )
    data = _get_json(url, timeout_seconds)
    if not isinstance(data, list) or len(data) < 4:
        return []
    titles = data[1] if isinstance(data[1], list) else []
    links = data[3] if isinstance(data[3], list) else []
    results: list[dict[str, str]] = []
    for title, link in zip(titles, links):
        if title and link:
            results.append({"title": str(title), "url": str(link)})
    return results[:limit]


def search_web(query: str, limit: int = 5, timeout_seconds: int = 20) -> list[dict[str, str]]:
    """Return up to `limit` public search results for `query`."""
    cleaned = query.strip()
    if not cleaned:
        raise SearchError("search query must not be empty")
    if limit < 1:
        raise SearchError("limit must be at least 1")

    results = _from_duckduckgo(cleaned, limit, timeout_seconds)
    if not results:
        results = _from_wikipedia(cleaned, limit, timeout_seconds)
    if not results:
        raise SearchError("Web search returned no results")
    return results
