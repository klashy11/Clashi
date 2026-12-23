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

"""Run a script from the approved scripts folder, and only after approval."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


class ScriptError(RuntimeError):
    """Raised when a script cannot be approved or run."""


ALLOWED_SUFFIXES = {".py", ".ps1", ".bat", ".cmd", ".sh"}


def list_scripts(scripts_dir: Path) -> list[str]:
    if not scripts_dir.is_dir():
        return []
    names: list[str] = []
    for child in sorted(scripts_dir.iterdir(), key=lambda item: item.name.lower()):
        if child.is_file() and child.suffix.lower() in ALLOWED_SUFFIXES:
            names.append(child.name)
    return names


def resolve_script(scripts_dir: Path, name: str) -> Path:
    cleaned = name.strip()
    if not cleaned or "/" in cleaned or "\\" in cleaned or cleaned in {".", ".."}:
        raise ScriptError("script name must be a file inside the scripts folder")
    path = (scripts_dir / cleaned).resolve()
    root = scripts_dir.resolve()
    if path.parent != root:
        raise ScriptError("script path escaped the scripts folder")
    if not path.is_file() or path.suffix.lower() not in ALLOWED_SUFFIXES:
        raise ScriptError(f"script not found: {cleaned}")
    return path


def run_script(scripts_dir: Path, name: str, approved: bool, timeout_seconds: int = 60) -> str:
    if not approved:
        raise ScriptError("script was not run because approval was not given")
    path = resolve_script(scripts_dir, name)
    suffix = path.suffix.lower()
    if suffix == ".py":
        command = [sys.executable, str(path)]
    elif suffix == ".ps1":
        command = ["powershell", "-NoProfile", "-File", str(path)]
    elif suffix in {".bat", ".cmd"}:
        command = ["cmd", "/c", str(path)]
    else:
        command = ["bash", str(path)]

    try:
        completed = subprocess.run(
            command,
            cwd=str(scripts_dir),
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise ScriptError("script timed out") from exc
    except OSError as exc:
        raise ScriptError(f"could not start script: {exc}") from exc

    output = (completed.stdout or "") + (completed.stderr or "")
    if completed.returncode != 0:
        raise ScriptError(f"script exited with {completed.returncode}: {output.strip()}")
    return output.strip() or "(no output)"
