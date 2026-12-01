#!/usr/bin/env python3
"""Print an outline of a Markdown document's ATX headings."""

import argparse
from contextlib import nullcontext
import re
import sys


FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
HEADING = re.compile(r"^ {0,3}(#{1,6})(?=[ \t]|$)(.*)$")
TRAILING_HASHES = re.compile(r"[ \t]+#+[ \t]*$")


def headings(lines, max_depth=6):
    """Yield (level, text) pairs from top-level ATX headings."""
    fence = ""
    for line in lines:
        line = line.rstrip("\r\n")
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip(" \t"):
                fence = ""
            continue
        if marker and not (marker[1][0] == "`" and "`" in marker[2]):
            fence = marker[1]
            continue

        heading = HEADING.match(line)
        if heading and len(heading[1]) <= max_depth:
            text = TRAILING_HASHES.sub("", heading[2]).strip(" \t")
            if text:
                yield len(heading[1]), text


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", default="-", help="UTF-8 Markdown file (default: stdin)")
    parser.add_argument("--max-depth", type=int, choices=range(1, 7), default=6,
                        help="deepest heading level to include (default: 6)")
    args = parser.parse_args(argv)
    try:
        source = nullcontext(sys.stdin) if args.file == "-" else open(args.file, encoding="utf-8-sig")
        with source as lines:
            for level, text in headings(lines, args.max_depth):
                print("  " * (level - 1) + "- " + text)
    except (OSError, UnicodeError) as error:
        parser.exit(1, f"md-outline: {error}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
