# md-outline

Print the headings of a Markdown file as an indented list. Use it to skim a long README, review the structure of a draft, or send an outline through a shell pipeline.

## Quick start

With Python 3.8 or later, run the script directly. For example, to outline this README through its second heading level, run:

```sh
python3 md_outline.py --max-depth 2 README.md
```

```text
- md-outline
  - Quick start
  - What gets included
  - Tests
```

The command also reads from standard input:

```sh
printf '# Field notes\n## Day one\n### Weather\n' | python3 md_outline.py
```

## What gets included

Headings written with one to six leading hash marks keep their original order and inline Markdown. Each heading level adds two spaces of indentation. Blank headings, Setext headings (underlined with `=` or `-`), and headings inside fenced code blocks are skipped.

## Tests

```sh
python3 -m unittest -v
```
