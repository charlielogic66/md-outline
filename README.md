# md-outline

Keep a Markdown table of contents in sync with the document it describes. When a heading is renamed, `md-outline --check` shows the stale link in a diff. Run `--update` to refresh the list in place.

<!-- md-outline:start -->

- [Try it](#try-it)
- [Keep a table up to date](#keep-a-table-up-to-date)
- [Use it in a pipeline](#use-it-in-a-pipeline)
- [Development](#development)

<!-- md-outline:end -->

## Try it

From the cloned repository, preview a linked table for the workflow guide. Python 3.8 or later is sufficient.

```sh
python3 md_outline.py --format markdown --min-depth 2 docs/workflow.md
```

To install the `md-outline` command in a virtual environment, run:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
md-outline --help
```

## Keep a table up to date

Put these two comments on separate lines where the table should appear. The generated list goes between them.

```markdown
<!-- md-outline:start -->
<!-- md-outline:end -->
```

```sh
md-outline --update README.md
md-outline --check README.md
```

Try renaming a section and running the second command again. The diff shows both the old link and its replacement. The check exits with status 1 until the document is updated. You can pass several files in a single check.

## Use it in a pipeline

The default output is a plain outline. Choose `--format markdown` for links or `--max-depth 2` to leave out lower-level sections.

```sh
printf '# Cookbook\n## Bread\n### Mixing\n' | md-outline --max-depth 2
```

```text
- Cookbook
  - Bread
```

For examples with duplicate headings, file-format details, and a CI check, see the [workflow guide](docs/workflow.md).

## Development

The tests use Python's standard library. The second command checks the actual tables published in this repository.

```sh
python3 -m unittest -v
python3 md_outline.py --check README.md docs/workflow.md
```
