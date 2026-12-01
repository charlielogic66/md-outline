import json
import unittest

from outline_compare import compare_documents, format_comparison


class ComparisonTests(unittest.TestCase):
    def test_reports_original_order_and_line_numbers_for_both_revisions(self):
        before = "# Intro\n\n## Quick start\n## FAQ\n"
        after = "# Intro\n\nMore about the project.\n\n## Start here\n"
        result = compare_documents(before, after)
        self.assertEqual(result["before_count"], 3)
        self.assertEqual(result["after_count"], 2)
        self.assertEqual(result["removed"], [
            {"fragment": "quick-start", "label": "Quick start", "line": 3},
            {"fragment": "faq", "label": "FAQ", "line": 4},
        ])
        self.assertEqual(result["added"], [{"fragment": "start-here", "label": "Start here", "line": 5}])
        self.assertEqual(result["changed_labels"], [])
        self.assertEqual(json.loads(json.dumps(result)), result)
        formatted = format_comparison(result)
        self.assertIn('#quick-start  (before line 3, "Quick start")', formatted)
        self.assertIn('#start-here  (after line 5, "Start here")', formatted)
        self.assertTrue(formatted.endswith("\n"))

    def test_detects_reused_fragments_with_different_labels(self):
        result = compare_documents("## Start!\n## Start?\n", "## Start?\n## Start!\n")
        self.assertEqual(result["removed"], [])
        self.assertEqual(result["added"], [])
        self.assertEqual([row["fragment"] for row in result["changed_labels"]], ["start", "start-1"])
        first = result["changed_labels"][0]
        self.assertEqual(first["before"]["label"], "Start!")
        self.assertEqual(first["after"]["label"], "Start?")

    def test_moving_or_reformatting_a_heading_preserves_its_link(self):
        result = compare_documents("# API\n\n## Setup\n", "### Setup\n\n# **API**\n")
        self.assertEqual(result["removed"], [])
        self.assertEqual(result["added"], [])
        self.assertEqual(result["changed_labels"], [])

    def test_ignores_fenced_examples_and_unusable_anchors(self):
        left = "\ufeff# 中文\r\n~~~markdown\r\n## Fake\r\n~~~\r\n# !!!\r\n# Added later\r\n"
        result = compare_documents(left, "# 中文\n")
        self.assertEqual(result["before_count"], 2)
        self.assertEqual(result["after_count"], 1)
        self.assertEqual(result["removed"], [{"fragment": "added-later", "label": "Added later", "line": 6}])

    def test_repeated_headings_lose_only_non_surviving_suffix(self):
        result = compare_documents("## A\n## A\n## A-1\n", "## A\n## A-1\n")
        self.assertEqual([row["fragment"] for row in result["removed"]], ["a-1-1"])
        self.assertEqual(result["added"], [])
        changed = result["changed_labels"]
        self.assertEqual([row["fragment"] for row in changed], ["a-1"])
        self.assertEqual((changed[0]["before"]["label"], changed[0]["after"]["label"]), ("A", "A-1"))

    def test_empty(self):
        result = compare_documents("", "Paragraph with no heading.\n")
        self.assertEqual(result, {"before_count": 0, "after_count": 0, "added": [],
                                  "removed": [], "changed_labels": []})


if __name__ == "__main__":
    unittest.main()
