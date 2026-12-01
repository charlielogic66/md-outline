"""Maintain a generated table of contents between explicit Markdown comments."""

from io import StringIO
import os
from pathlib import Path
import stat
import tempfile

from outline_scan import unfenced_lines


START = "<!-- md-outline:start -->"
END = "<!-- md-outline:end -->"


def prepare_update(text, render):
    """Render against the document without the old TOC, preserving all surrounding text."""
    lines = list(StringIO(text, newline=""))
    markers = [(index, line) for index, line in unfenced_lines(lines) if line in (START, END)]
    if [line for _, line in markers] != [START, END]:
        raise ValueError(f"expected one {START} followed by one {END}, each on its own line")

    start, end = (index for index, _ in markers)
    prefix, suffix = "".join(lines[:start + 1]), "".join(lines[end:])
    # The opening marker always has a line ending since it precedes the closing marker.
    newline = lines[start][len(START):]
    generated = render(prefix + suffix).rstrip("\n")
    body = newline + generated.replace("\n", newline) + newline * 2 if generated else ""
    return prefix + body + suffix


def file_version(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def write_updated(path, old_bytes, new_bytes):
    """Atomically replace a regular file whose bytes still match the original input."""
    path = Path(path)
    original = path.lstat()
    if not stat.S_ISREG(original.st_mode) or original.st_nlink != 1:
        raise OSError(f"{path}: updating requires a regular file with no other links")

    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(path, flags), "rb") as source:
        if file_version(os.fstat(source.fileno())) != file_version(original) or source.read() != old_bytes:
            raise OSError(f"{path}: file changed since it was read")
    if new_bytes == old_bytes:
        return False
    if not original.st_mode & 0o222 or not os.access(path, os.W_OK):
        raise PermissionError(f"{path}: file is read-only")

    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".md-outline-", delete=False) as output:
            temporary = Path(output.name)
            output.write(new_bytes)
            output.flush()
            os.chmod(temporary, stat.S_IMODE(original.st_mode))
            os.fsync(output.fileno())
        if file_version(path.lstat()) != file_version(original):
            raise OSError(f"{path}: file changed during the update")
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return True
