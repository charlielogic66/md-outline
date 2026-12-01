# Working with long Markdown files

<!-- md-outline:start -->

- [Preview before editing](#preview-before-editing)
- [Update existing documents](#update-existing-documents)
- [Catch a stale link in CI](#catch-a-stale-link-in-ci)
- [Compare two revisions](#compare-two-revisions)
- [Heading support](#heading-support)

<!-- md-outline:end -->

## Preview before editing

A preview works on any Markdown file, including standard input. For example, two platforms can each have their own section called `Install`.

```sh
printf '## Linux\n### Install\n## macOS\n### Install\n' | md-outline --format markdown
```

```markdown
- [Linux](#linux)
  - [Install](#install)
- [macOS](#macos)
  - [Install](#install-1)
```

Section links are assigned in document order. A heading hidden by a depth filter still occupies its anchor. For a document headed by a single title, use `--min-depth 2` in a linked preview to match the default of a managed table.

## Update existing documents

A managed document needs exactly one start comment and one end comment. Place them outside code fences. If you have a hand-written table, wrap just that list between the comments. Everything between the comments will be regenerated.

```sh
md-outline --update README.md docs/workflow.md
```

Repeat the same depth options for updates and checks. For example, add `--max-depth 3` to both commands when you want the table to stop at third-level headings. Each named file is processed independently. An update preserves the original UTF-8 BOM and the text outside the marked region.

## Catch a stale link in CI

After checking out your repository, run the same command you use locally.

```sh
md-outline --check README.md docs/workflow.md
```

| Exit status | Meaning |
| --- | --- |
| 0 | All checked tables are current. |
| 1 | At least one table needs an update. The proposed diff is on standard output. |
| 2 | A file, marker pair or command-line option needs attention. Diagnostics are on standard error. |

## Compare two revisions

`md-outline --compare BEFORE.md AFTER.md` reports added and removed heading fragments with source line numbers. You can pipe one version from `git show` by passing `-` as that input. Add `--json` to get structured results. The command checks every supported heading level because a filtered-out heading can still affect the suffix of a later duplicate.

Exit 1 means a previously generated heading fragment is missing. New fragments and a changed label on a surviving fragment are reported for review and do not by themselves fail the check. Exit 2 indicates an input or usage error. A manual HTML anchor may keep an old URL working. Compare the rendered page when a heading has one.

## Heading support

The reader recognizes top-level ATX headings starting with one to six hash marks. It skips fenced code blocks, indented code, empty headings, and Setext headings. Linked lists handle common inline code, emphasis, inline links, Unicode and repeated headings. Custom HTML anchors and reference-link resolution are outside the supported subset. For a heading with unusual markup, confirm the fragment in the service that renders your document.
