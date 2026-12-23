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

"""List and read text files inside approved folders only."""

from __future__ import annotations

from pathlib import Path


class FileAccessError(RuntimeError):
    """Raised when a path is outside the approved folders or cannot be read."""


def _resolved_roots(roots: list[Path]) -> list[Path]:
    resolved: list[Path] = []
    for root in roots:
        path = root.expanduser().resolve()
        if path not in resolved:
            resolved.append(path)
    if not resolved:
        raise FileAccessError("No approved file folders are configured")
    return resolved


def resolve_allowed(path_text: str, roots: list[Path]) -> Path:
    """Return a real path only when it stays inside an approved folder."""
    if not path_text.strip():
        raise FileAccessError("path must not be empty")
    candidate = Path(path_text).expanduser()
    if not candidate.is_absolute():
        candidate = roots[0] / candidate
    resolved = candidate.resolve()
    for root in _resolved_roots(roots):
        if resolved == root or root in resolved.parents:
            return resolved
    raise FileAccessError(f"Path is outside the approved folders: {path_text}")


def list_files(path_text: str, roots: list[Path], limit: int = 100) -> list[str]:
    target = resolve_allowed(path_text or ".", roots)
    if not target.exists():
        raise FileAccessError(f"Path not found: {target}")
    if target.is_file():
        return [str(target)]
    names: list[str] = []
    for child in sorted(target.iterdir(), key=lambda item: item.name.lower()):
        names.append(child.name + ("/" if child.is_dir() else ""))
        if len(names) >= limit:
            break
    return names


def read_text_file(path_text: str, roots: list[Path], max_chars: int = 8000) -> str:
    target = resolve_allowed(path_text, roots)
    if not target.is_file():
        raise FileAccessError(f"Not a file: {target}")
    try:
        text = target.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise FileAccessError(f"File is not UTF-8 text: {target}") from exc
    except OSError as exc:
        raise FileAccessError(f"Cannot read file: {exc}") from exc
    if len(text) > max_chars:
        return text[:max_chars] + "\n...[truncated]"
    return text
