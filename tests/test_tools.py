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

"""Tests for file, script, and Discord guards."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from discord_read import DiscordError, DiscordReader
from files import FileAccessError, list_files, read_text_file
from scripts import ScriptError, list_scripts, run_script


class ToolGuardTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.scripts = self.root / "scripts"
        self.scripts.mkdir()
        (self.root / "note.txt").write_text("hello local file", encoding="utf-8")
        (self.scripts / "show-time.py").write_text("print('ok')\n", encoding="utf-8")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_file_read_stays_inside_root(self) -> None:
        roots = [self.root]
        self.assertIn("note.txt", list_files(".", roots))
        self.assertEqual(read_text_file("note.txt", roots), "hello local file")
        with self.assertRaises(FileAccessError):
            read_text_file("../outside.txt", roots)

    def test_script_requires_approval(self) -> None:
        self.assertEqual(list_scripts(self.scripts), ["show-time.py"])
        with self.assertRaises(ScriptError):
            run_script(self.scripts, "show-time.py", approved=False)
        self.assertEqual(run_script(self.scripts, "show-time.py", approved=True), "ok")
        with self.assertRaises(ScriptError):
            run_script(self.scripts, "../note.txt", approved=True)

    def test_discord_requires_token(self) -> None:
        reader = DiscordReader("")
        self.assertFalse(reader.configured())
        with self.assertRaises(DiscordError):
            reader.list_guilds()


if __name__ == "__main__":
    unittest.main()
