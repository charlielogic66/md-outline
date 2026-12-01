import unittest

from outline_toc import iter_anchors, render_toc


class LinkedOutlineTests(unittest.TestCase):
    def test_unicode_and_basic_inline_markup(self):
        headings = [(1, "Été &amp; 春天!"), (2, "**Set up** [C++](cpp.md)"), (2, "_Using_ `field_id`")]
        self.assertEqual(render_toc(headings), (
            "- [Été &amp; 春天!](#été--春天)\n"
            "  - [Set up C++](#set-up-c)\n"
            "  - [Using field\\_id](#using-field_id)\n"
        ))

    def test_explicit_and_generated_suffixes_share_a_namespace(self):
        headings = [(1, "A"), (1, "a-1"), (1, "A"), (1, "A-1")]
        self.assertEqual(render_toc(headings), (
            "- [A](#a)\n- [a-1](#a-1)\n- [A](#a-2)\n- [A-1](#a-1-1)\n"
        ))

    def test_filter_uses_full_document_for_ids_and_hierarchy(self):
        headings = [(1, "Setup"), (3, "Setup"), (5, "Notes"), (4, "Steps"), (1, "Next"), (4, "Steps")]
        self.assertEqual(render_toc(headings, min_depth=2, max_depth=4), (
            "- [Setup](#setup-1)\n  - [Steps](#steps)\n- [Steps](#steps-1)\n"
        ))

    def test_caption_is_text_with_no_nested_link(self):
        headings = [(1, r"[the *guide*](docs/guide_(draft).md) and \[v2\]")]
        self.assertEqual(render_toc(headings), "- [the guide and \\[v2\\]](#the-guide-and-v2)\n")

    def test_unanchorable_label_and_empty_outline(self):
        self.assertEqual(render_toc([(1, "!!!")]), "- !!!\n")
        self.assertEqual(render_toc(iter(())), "")
        self.assertEqual(render_toc([(1, "Top")], min_depth=2), "")

    def test_code_preserves_underscores_and_html_entities(self):
        self.assertEqual(render_toc([(2, "`_x_ &lt;`")]), "- [\\_x\\_ &amp;lt;](#_x_-lt)\n")

    def test_anchor_inspection_retains_the_source(self):
        self.assertEqual(list(iter_anchors([(2, "**Road‿map** ²"), (2, "Road‿map ²")])), [
            (2, "**Road‿map** ²", "Road‿map ²", "road‿map-"),
            (2, "Road‿map ²", "Road‿map ²", "road‿map--1"),
        ])

    def test_unicode_filter_handles_supplementary_letters_and_alphabetic_symbols(self):
        self.assertEqual(render_toc([(1, "ⓣ 𐐀𓀀😄")]), "- [ⓣ 𐐀𓀀😄](#ⓣ-𐐨𓀀)\n")
        self.assertEqual(render_toc([(2, "!!!"), (2, "!!!")]), "- !!!\n- !!!\n")

    def test_html_badge_attributes_do_not_contribute_heading_text(self):
        badge = '<a href="guide"><img alt="build > 4" src="badge.svg" /></a>'
        samples = [(2, "Release " + badge), (2, "A <span title='x > y'>**bold**</span> item")]
        self.assertEqual([(label, fragment) for _, _, label, fragment in iter_anchors(samples)], [
            ("Release ", "release-"), ("A bold item", "a-bold-item"),
        ])

    def test_tag_shaped_literals_code_and_uri_autolinks_keep_their_text(self):
        samples = [(2, r"\<em>"), (2, "`<strong>`"), (2, "1 < 3"), (2, "<https://example.org/>")]
        labels = [label for _, _, label, _ in iter_anchors(samples)]
        self.assertEqual(labels, ["<em>", "<strong>", "1 < 3", "<https://example.org/>"])

    def test_rejects_impossible_depth_range(self):
        with self.assertRaises(ValueError):
            render_toc([], min_depth=4, max_depth=2)


if __name__ == "__main__":
    unittest.main()
