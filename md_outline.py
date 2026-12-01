#!/usr/bin/env python3
"""Make and maintain Markdown tables of contents."""

import argparse
import codecs
import difflib
from contextlib import nullcontext
from pathlib import Path
import stat
import sys

from outline_scan import headings
from outline_toc import render_toc
from outline_update import prepare_update, write_updated


def maintain(path, render, check):
    info = path.stat() if check else path.lstat()
    if not stat.S_ISREG(info.st_mode):
        raise ValueError("expected a regular file")
    raw = path.read_bytes()
    source = raw.decode("utf-8-sig")
    updated = prepare_update(source, render)
    if updated == source:
        return 0
    if check:
        print(f"{path}: table of contents is stale", file=sys.stderr)
        diff = difflib.unified_diff(source.splitlines(), updated.splitlines(),
                                    fromfile=str(path), tofile=f"{path} (generated)", lineterm="")
        for line in diff:
            print(line)
        return 1
    prefix = codecs.BOM_UTF8 if raw.startswith(codecs.BOM_UTF8) else b""
    write_updated(path, raw, prefix + updated.encode("utf-8"))
    print(f"Updated {path}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", metavar="FILE",
                        help="Markdown file, or multiple named files with --check or --update")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--check", action="store_true", help="show a diff and exit 1 for a stale table")
    modes.add_argument("--update", action="store_true", help="refresh the table between md-outline markers")
    parser.add_argument("--format", choices=("plain", "markdown"),
                        help="preview a plain outline (default) or a linked Markdown list")
    parser.add_argument("--min-depth", type=int, choices=range(1, 7),
                        help="first level to include (default: 2 for managed tables, 1 for previews)")
    parser.add_argument("--max-depth", type=int, choices=range(1, 7), default=6,
                        help="deepest heading level to include (default: 6)")
    args = parser.parse_args(argv)
    managed = args.check or args.update
    first = args.min_depth if args.min_depth is not None else (2 if managed else 1)
    if first > args.max_depth:
        parser.error("--min-depth must be at most --max-depth")
    if managed:
        if args.format == "plain":
            parser.error("managed tables use the markdown format")
        if not args.files or "-" in args.files:
            parser.error("--check and --update need named files")

        def render(source):
            return render_toc(headings(source.splitlines()), first, args.max_depth)

        status = 0
        for filename in args.files:
            try:
                status = max(status, maintain(Path(filename), render, args.check))
            except (OSError, ValueError) as error:
                print(f"{filename}: {error}", file=sys.stderr)
                status = 2
        return status

    if len(args.files) > 1:
        parser.error("preview one file at a time")
    filename = args.files[0] if args.files else "-"
    try:
        source = nullcontext(sys.stdin) if filename == "-" else open(filename, encoding="utf-8-sig")
        with source as lines:
            if args.format == "markdown":
                sys.stdout.write(render_toc(headings(lines), first, args.max_depth))
            else:
                for level, text in headings(lines, args.max_depth):
                    if level >= first:
                        print("  " * (level - 1) + "- " + text)
    except (OSError, ValueError) as error:
        parser.exit(2, f"md-outline: {error}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
