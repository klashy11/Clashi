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

"""Register the local tool file in Open WebUI after the admin signs in.

Credentials come from OPENWEBUI_EMAIL and OPENWEBUI_PASSWORD. This script does
not reset passwords and does not print the password.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

from config import load_settings


ROOT = Path(__file__).resolve().parent
TOOL_ID = "clashi_local_tools"


def _request(url: str, payload: dict | None = None, token: str = "") -> dict:
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, data=body, headers=headers, method="GET" if body is None else "POST")
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            raw = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Open WebUI HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Cannot reach Open WebUI: {exc.reason}") from exc
    data = json.loads(raw) if raw else {}
    if not isinstance(data, dict):
        raise RuntimeError("Open WebUI returned a non-object reply")
    return data


def main() -> int:
    settings = load_settings()
    email = os.environ.get("OPENWEBUI_EMAIL", "").strip()
    password = os.environ.get("OPENWEBUI_PASSWORD", "")
    if not email or not password:
        print(
            "Set OPENWEBUI_EMAIL and OPENWEBUI_PASSWORD in the environment, then run again. "
            "The password is not stored in the repository."
        )
        return 1

    base = settings.openwebui_base_url
    try:
        login = _request(f"{base}/api/v1/auths/signin", {"email": email, "password": password})
        token = str(login.get("token") or "")
        if not token:
            raise RuntimeError("Open WebUI login did not return a token")
        content = (ROOT / "openwebui_tool.py").read_text(encoding="utf-8")
        _request(
            f"{base}/api/v1/tools/create",
            {
                "id": TOOL_ID,
                "name": "Clashi local tools",
                "content": content,
                "meta": {"description": "Local web, file, Discord, and approved-script tools"},
            },
            token=token,
        )
    except (RuntimeError, json.JSONDecodeError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print("Open WebUI tool registered: Clashi local tools")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
