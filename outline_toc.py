"""Generate Markdown section links from ATX headings."""

import html
import re
import string

from outline_slug_table import REMOVE


# Interpret common inline markup before generating fragments. Code spans and
# backslash escapes contribute literal text, including underscores.
TAG_NAME = r"[A-Za-z][A-Za-z0-9-]*"
ATTRIBUTE_VALUE = r"""(?:"[^"]*"|'[^']*'|[^\s"'=<>`]+)"""
ATTRIBUTE = r"[ \t]+[A-Za-z_:][A-Za-z0-9_.:-]*(?:[ \t]*=[ \t]*" + ATTRIBUTE_VALUE + r")?"
TAG = r"(?:<" + TAG_NAME + "(?:" + ATTRIBUTE + r")*[ \t]*/?>|</" + TAG_NAME + r"[ \t]*>)"

INLINE = re.compile(
    r"\\(?P<escape>[" + re.escape(string.punctuation) + r"])"
    r"|(?<!`)(?P<ticks>`+)(?!`)(?P<code>.*?)(?<!`)(?P=ticks)(?!`)"
    r"|(?P<tag>" + TAG + r")"
    r"|!?\[(?P<label>(?:\\.|[^\[\]\\])*)\]\((?:\\.|[^()\\]|\([^()]*\))*\)"
    r"|(?<!\w)(?P<underscore>_{1,3})(?![\s_])(?P<under>.+?)(?<![\s_])(?P=underscore)(?!\w)"
    r"|(?P<marker>\*{1,3}|~~)(?!\s)(?P<emphasis>.+?)(?<!\s)(?P=marker)"
)
MARKDOWN_LABEL = re.compile(r"([\\\[\]*_`~])")


def _display_text(text):
    parts = []
    end = 0
    for token in INLINE.finditer(text):
        parts.append(html.unescape(text[end:token.start()]))
        if token.group("escape") is not None:
            parts.append(token.group("escape"))
        elif token.group("code") is not None:
            code = token.group("code")
            if code.startswith(" ") and code.endswith(" ") and code.strip(" "):
                code = code[1:-1]
            parts.append(code)
        elif token.group("tag") is None:
            group = token.lastgroup
            parts.append(_display_text(token.group(group)))
        end = token.end()
    parts.append(html.unescape(text[end:]))
    return "".join(parts)


def _fragment(label, used):
    base = REMOVE.sub("", label.lower()).replace(" ", "-")
    fragment = base
    while fragment in used:
        used[base] += 1
        fragment = "{}-{}".format(base, used[base])
    used[fragment] = 0
    return fragment if base else ""


def iter_anchors(headings):
    """Yield (level, source text, visible label, fragment) in document order."""
    used = {}
    for level, text in headings:
        label = _display_text(text)
        yield level, text, label, _fragment(label, used)


def render_toc(headings, min_depth=1, max_depth=6):
    """Return linked bullets with GitHub-style fragments for common Markdown."""
    if not 1 <= min_depth <= max_depth <= 6:
        raise ValueError("heading depths must satisfy 1 <= min_depth <= max_depth <= 6")
    ancestors = []
    lines = []
    for level, _, label, fragment in iter_anchors(headings):
        while ancestors and ancestors[-1] >= level:
            ancestors.pop()
        if min_depth <= level <= max_depth:
            safe = MARKDOWN_LABEL.sub(r"\\\1", html.escape(label, quote=False))
            entry = "[{}](#{})".format(safe, fragment) if fragment else safe
            lines.append("  " * len(ancestors) + "- " + entry + "\n")
            ancestors.append(level)
    return "".join(lines)
