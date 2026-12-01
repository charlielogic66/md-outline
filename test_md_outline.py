import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("md_outline.py")


def run(*args, stdin=""):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args], input=stdin,
        capture_output=True, text=True, encoding="utf-8",
    )


class OutlineTests(unittest.TestCase):
    def test_stdin_preserves_inline_text_and_heading_depth(self):
        result = run(stdin="# Field notes\n## 第一天 ##\n### *Weather*\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "- Field notes\n  - 第一天\n    - *Weather*\n")

    def test_file_and_max_depth(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory, "sample notes.md")
            source.write_text("# Trail\n### View\n## Camp\n", encoding="utf-8")
            result = run("--max-depth", "2", str(source))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "- Trail\n  - Camp\n")

    def test_mismatched_and_shorter_fences_do_not_close_a_block(self):
        result = run("-", stdin="\n".join([
            "# Start", "````md", "## example", "```", "# still code", "~~~",
            "# still code", "````", "~~~txt", "# example", "~~~", "# End",
        ]))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "- Start\n- End\n")

    def test_nonheadings_have_empty_output(self):
        result = run(stdin="Title\n=====\n\n    # indented code\n#tag\n##\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_managed_round_trip_including_heading_rename(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory, "Guide.md")
            source.write_bytes(
                b"\xef\xbb\xbf# Title\r\n<!-- md-outline:start -->\r\n<!-- md-outline:end -->\r\n## Setup\r\n"
            )
            stale = source.read_bytes()
            result = run("--check", str(source))
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn("+", result.stdout)
            self.assertEqual(source.read_bytes(), stale)
            self.assertEqual(run("--update", str(source)).returncode, 0)
            updated = source.read_bytes()
            self.assertIn(b"- [Setup](#setup)\r\n", updated)
            self.assertTrue(updated.startswith(b"\xef\xbb\xbf"))
            self.assertEqual(run("--check", str(source)).returncode, 0)
            source.write_bytes(updated.replace(b"## Setup", b"## Install"))
            result = run("--check", str(source))
            self.assertEqual(result.returncode, 1)
            self.assertIn("+- [Install](#install)", result.stdout)
            self.assertIn("-- [Setup](#setup)", result.stdout)

    def test_check_reports_multiple_files_and_invalid_markers(self):
        with tempfile.TemporaryDirectory() as directory:
            files = [Path(directory, name) for name in ("first.md", "second.md")]
            files[0].write_text("# No markers", encoding="utf-8")
            files[1].write_text("<!-- md-outline:start -->\n<!-- md-outline:end -->\n## Map\n", encoding="utf-8")
            result = run("--check", *(str(path) for path in files))
            self.assertEqual(result.returncode, 2, result.stderr)
            for path in files:
                self.assertIn(str(path), result.stderr)
            self.assertIn("[Map](#map)", result.stdout)

    def test_compare_subcommand_reports_old_line_and_rejects_double_stdin(self):
        with tempfile.TemporaryDirectory() as directory:
            after = Path(directory, "guide.md")
            after.write_text("# Guide\n## Install\n", encoding="utf-8")
            old = "# Guide\n\n## Setup\n"
            result = run("--compare", "-", str(after), "--json", stdin=old)
            self.assertEqual(result.returncode, 1, result.stderr)
            data = json.loads(result.stdout)
            self.assertEqual(data["removed"][0]["fragment"], "setup")
            self.assertEqual(data["removed"][0]["line"], 3)
            self.assertEqual(data["added"][0]["fragment"], "install")
            self.assertEqual(run("--compare", str(after), str(after)).returncode, 0)
            self.assertEqual(run("--compare", "-", "-").returncode, 2)
            self.assertEqual(run("--compare", str(after), str(after), "--min-depth", "2").returncode, 2)

    def test_bad_depth(self):
        result = run("--max-depth", "7")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            result = run(str(Path(directory, "missing.md")))
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(result.stderr)


if __name__ == "__main__":
    unittest.main()
