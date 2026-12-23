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

"""Speak text with a local Piper binary. No network calls."""

from __future__ import annotations

import subprocess
import time
from pathlib import Path

from config import Settings


class TTSError(RuntimeError):
    """Raised when local speech synthesis fails."""


class PiperTTS:
    """Call a user-installed Piper executable.

    Input: reply text.
    Output: path to a WAV file, or None when Piper is not configured.
    """

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def configured(self) -> bool:
        return bool(self._settings.piper_bin and self._settings.piper_voice)

    def synthesize(self, text: str) -> Path | None:
        cleaned = text.strip()
        if not cleaned:
            raise TTSError("synthesize() needs non-empty text")
        if not self.configured():
            return None

        binary = Path(self._settings.piper_bin).expanduser()
        voice = Path(self._settings.piper_voice).expanduser()
        if not binary.is_file():
            raise TTSError(f"Piper binary not found: {binary}")
        if not voice.is_file():
            raise TTSError(f"Piper voice not found: {voice}")

        self._settings.tts_output_dir.mkdir(parents=True, exist_ok=True)
        output_path = self._settings.tts_output_dir / f"reply-{int(time.time() * 1000)}.wav"
        command = [
            str(binary),
            "--model",
            str(voice),
            "--output_file",
            str(output_path),
        ]
        try:
            completed = subprocess.run(
                command,
                input=cleaned,
                text=True,
                capture_output=True,
                timeout=self._settings.piper_timeout_seconds,
                check=False,
            )
        except subprocess.TimeoutExpired as exc:
            raise TTSError("Piper timed out") from exc
        except OSError as exc:
            raise TTSError(f"Could not start Piper: {exc}") from exc

        if completed.returncode != 0:
            detail = (completed.stderr or completed.stdout or "").strip()
            raise TTSError(f"Piper failed with code {completed.returncode}: {detail}")
        if not output_path.is_file() or output_path.stat().st_size == 0:
            raise TTSError("Piper finished without writing a WAV file")
        return output_path
