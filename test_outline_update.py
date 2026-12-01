import os
from pathlib import Path
import stat
import tempfile
import unittest
from unittest.mock import patch

from outline_update import END, START, prepare_update, write_updated


class MarkerTests(unittest.TestCase):
    def test_renders_without_stale_headings_and_preserves_surrounding_lines(self):
        prefix = "# Hello\n\n" + START + "\r\n"
        suffix = END + "\r\n\r\n## 新章"
        expected_input = prefix + suffix
        seen = []

        def render(source):
            seen.append(source)
            return "- [Hello](#hello)\n  - [新章](#新章)\n"

        result = prepare_update(prefix + "# stale heading\r\n" + suffix, render)
        self.assertEqual(result, prefix + "\r\n- [Hello](#hello)\r\n  - [新章](#新章)\r\n\r\n" + suffix)
        self.assertEqual(prepare_update(result, render), result)
        self.assertEqual(seen, [expected_input, expected_input])

    def test_fenced_and_indented_sample_markers_are_ignored(self):
        example = f"````md\n{START}\n```\n{END}\n````\n    {START}\n    {END}\n"
        src = example + START + "\n" + END
        self.assertEqual(prepare_update(src, lambda _: "toc\n"), example + START + "\n\ntoc\n\n" + END)

    def test_empty_outline_removes_stale_material(self):
        self.assertEqual(prepare_update(START + "\rold\r" + END, lambda _: ""), START + "\r" + END)

    def test_invalid_regions_fail_before_callback(self):
        for content in ("", START, END, END + "\n" + START,
                        "\n".join((START, START, END)), "\n".join((START, END, START, END)),
                        f"~~~\n{START}\n{END}\n~~~"):
            with self.subTest(content=content), self.assertRaisesRegex(ValueError, "expected one"):
                prepare_update(content, lambda _: self.fail("called render with invalid region"))


class FileTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name, "README.md")
        self.path.write_bytes(b"before")

    def test_write_and_noop(self):
        self.path.chmod(0o640)
        self.assertTrue(write_updated(self.path, b"before", b"after"))
        self.assertEqual(self.path.read_bytes(), b"after")
        self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o640)
        unchanged = self.path.stat()
        self.assertFalse(write_updated(self.path, b"after", b"after"))
        self.assertEqual(self.path.stat().st_mtime_ns, unchanged.st_mtime_ns)
        self.assertEqual(self.path.stat().st_ino, unchanged.st_ino)

    def test_input_changed(self):
        with self.assertRaisesRegex(OSError, "changed"):
            write_updated(self.path, b"other", b"after")
        self.assertEqual(self.path.read_bytes(), b"before")

    def test_write_failure_leaves_file_untouched(self):
        with patch("outline_update.os.replace", side_effect=OSError("write failure")):
            with self.assertRaises(OSError):
                write_updated(self.path, b"before", b"after")
        self.assertEqual(self.path.read_bytes(), b"before")
        self.assertEqual(list(self.path.parent.glob(".md-outline-*")), [])

    def test_readonly_file(self):
        self.path.chmod(0o444)
        with self.assertRaises(PermissionError):
            write_updated(self.path, b"before", b"after")
        self.assertEqual(self.path.read_bytes(), b"before")

    def test_linked_files(self):
        link = self.path.with_name("linked.md")
        try:
            link.symlink_to(self.path)
        except OSError:
            self.skipTest("symlinks unavailable on this filesystem")
        with self.assertRaises(OSError):
            write_updated(link, b"before", b"after")
        link.unlink()
        os.link(self.path, link)
        with self.assertRaises(OSError):
            write_updated(self.path, b"before", b"after")
        self.assertEqual(link.read_bytes(), b"before")


if __name__ == "__main__":
    unittest.main()
