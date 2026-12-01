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
