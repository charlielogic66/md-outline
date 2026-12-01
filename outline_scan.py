"""Read headings and control comments from lines outside fenced code blocks."""

import re


FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
HEADING = re.compile(r"^ {0,3}(#{1,6})(?=[ \t]|$)(.*)$")
TRAILING_HASHES = re.compile(r"[ \t]+#+[ \t]*$")


def unfenced_lines(lines):
    """Yield zero-based line numbers and content without the line terminator."""
    fence = ""
    for index, line in enumerate(lines):
        line = line.rstrip("\r\n")
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip(" \t"):
                fence = ""
            continue
        if marker and not (marker[1][0] == "`" and "`" in marker[2]):
            fence = marker[1]
            continue
        yield index, line


def headings_with_lines(lines, max_depth=6):
    """Yield (line number, level, text) for each top-level ATX heading."""
    for index, line in unfenced_lines(lines):
        heading = HEADING.match(line)
        if heading and len(heading[1]) <= max_depth:
            text = TRAILING_HASHES.sub("", heading[2]).strip(" \t")
            if text:
                yield index + 1, len(heading[1]), text


def headings(lines, max_depth=6):
    """Yield (level, text) pairs from top-level ATX headings."""
    for _, level, text in headings_with_lines(lines, max_depth):
        yield level, text
