"""Compare the generated heading fragments of two Markdown documents."""

from io import StringIO
import json

from outline_scan import headings_with_lines
from outline_toc import iter_anchors


def _sections(text):
    if text.startswith("\ufeff"):
        text = text[1:]
    headings = list(headings_with_lines(StringIO(text, newline="")))
    anchors = iter_anchors((level, raw) for _, level, raw in headings)
    sections = {}
    for (line, _, _), (_, _, label, fragment) in zip(headings, anchors):
        if fragment:
            sections[fragment] = {"fragment": fragment, "label": label, "line": line}
    return sections


def compare_documents(before_text, after_text):
    """Count nonempty section fragments and describe differences in document order."""
    before = _sections(before_text)
    after = _sections(after_text)
    return {
        "before_count": len(before),
        "after_count": len(after),
        "removed": [row for key, row in before.items() if key not in after],
        "added": [row for key, row in after.items() if key not in before],
        "changed_labels": [
            {"fragment": key, "before": row, "after": after[key]}
            for key, row in before.items()
            if key in after and row["label"] != after[key]["label"]
        ],
    }


def format_comparison(result):
    """Produce a line-oriented report suitable for a terminal or a CI log."""
    lines = [
        "Heading fragments: {} before, {} after".format(result["before_count"], result["after_count"]),
        "Removed: {} | Added: {} | Changed labels: {}".format(
            len(result["removed"]), len(result["added"]), len(result["changed_labels"])
        ),
    ]
    for group, revision in (("removed", "before"), ("added", "after")):
        for row in result[group]:
            label = json.dumps(row["label"], ensure_ascii=False)
            lines.append(f"{group:7} #{row['fragment']}  ({revision} line {row['line']}, {label})")
    for change in result["changed_labels"]:
        old = change["before"]
        new = change["after"]
        lines.append(
            f"label   #{change['fragment']}  "
            f"(before line {old['line']}, {json.dumps(old['label'], ensure_ascii=False)}) -> "
            f"(after line {new['line']}, {json.dumps(new['label'], ensure_ascii=False)})"
        )
    return "\n".join(lines) + "\n"
