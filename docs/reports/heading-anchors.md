# How many README heading links does md-outline get right?

**Compatibility report · December 1, 2026 · md-outline 0.3.0**

Across six pinned public READMEs, GitHub rendered 50 addressable headings. md-outline emitted 42 links and **all 42 resolved** to generated GitHub heading fragments. **Eight headings were missing from the outline.** All eight used Setext syntax, where the title sits above a line of equals signs or hyphens. For a document that uses this style throughout, the command can return an empty outline.

## Results by document

Each link opens the exact README revision used. The counts are for that one document per project. The six projects were chosen before collecting the rendered fragments. This is a small compatibility sample, and each heading contributes one count.

| Public README | Addressable on GitHub | Emitted by md-outline | Matched in that document |
| --- | ---: | ---: | ---: |
| [pandas-dev/pandas](https://github.com/pandas-dev/pandas/blob/2f8a5c46573458a94accaaed8f533b53b49bf4d3/README.md) | 13 | 13 | 13 |
| [numpy/numpy](https://github.com/numpy/numpy/blob/41eca088616efe2a4030b299397602f395ddf566/README.md) | 2 | 0 | 0 |
| [psf/requests](https://github.com/psf/requests/blob/3c7baaa05ab4aa49cc819ce3a819d260de19c157/README.md) | 4 | 4 | 4 |
| [akfamily/akshare](https://github.com/akfamily/akshare/blob/4b9270c778d5c88a046dd33aaaf2eed866bd5c04/README.md) | 18 | 18 | 18 |
| [github/markup](https://github.com/github/markup/blob/8ea04e1d97aac7007563e4d31edd42fb376cf620/README.md) | 6 | 0 | 0 |
| [rust-lang/rust](https://github.com/rust-lang/rust/blob/852931e6d0b2fc1b2f3f353f1f004b77cc02409f/README.md) | 7 | 7 | 7 |
| **Total** | **50** | **42** | **42** |

For NumPy the two missed sections were “Code of Conduct” and “Call for Contributions.” Its image-only title also has a rendered heading, but GitHub gives it an empty fragment. We excluded it from the addressable count. The six missed headings in `github/markup` include “Installation” and “Usage.” These omissions account for the entire gap between link precision (42/42) and heading coverage (42/50). Neither metric tests whether a reader lands on the intended paragraph when two sections have the same title.

## A Chinese README with a badge in its heading

The [XueQiuSuperSpider README](https://github.com/decaywood/XueQiuSuperSpider/blob/07aaf4fc905640913eadedbcb8c46d699c8d92b0/README.md) was kept separate from the six-project sample. GitHub renders eight addressable headings there. Version 0.2.0 emitted eight links and seven matched. Its License heading contains an inline link and an image badge written as raw HTML. The old parser accidentally included tag attributes in the fragment. GitHub's actual fragment ends with a hyphen, `#license-`, reflecting the space after the title text.

We used that mismatch to change the parser. It now skips inline HTML tags during fragment generation, preserves visible text and spaces, and keeps markup written inside backticks literal. The same case now matches **8/8**. This is a regression result on the document that motivated the fix. [Source heading, line 396](https://github.com/decaywood/XueQiuSuperSpider/blob/07aaf4fc905640913eadedbcb8c46d699c8d92b0/README.md#L396) · [Earlier measurements](anchor-benchmark-v020.json) · [Current measurements](anchor-benchmark.json)

## What the upstream tests check

The slug stage uses the Unicode character-removal data from the ISC-licensed `github-slugger` 2.0.0 release. All **78/78** upstream fixtures pass when replayed in order, including duplicate-name handling. These fixtures start with text already extracted from a heading. The README experiment also exercises the earlier steps of finding headings and interpreting inline Markdown. [Attribution and fixture replay](../github-slugger.md)

## Reproduce the measurements

The [benchmark script](../../tools/benchmark_anchors.py) pins each commit and Git blob. It requests the raw README and the GitHub-rendered HTML for the same revision, verifies the raw Git blob ID, then extracts GitHub's generated heading permalinks. It compares the two lists as multisets within each document. The JSON records omitted and unresolved fragments and a digest of the ordered rendered reference. The HTML rendering service may change even for a fixed commit.

Use a clone containing the 0.2.0 commit (`90920939`) to reproduce both versions. The first run saves the exact inputs, and the next run uses the same cached files. If the anonymous API quota is exhausted, add `--gh gh` to the first command to use a signed-in GitHub CLI.

```sh
python3 tools/benchmark_anchors.py --cache-dir /tmp/md-outline-study --output /tmp/current.json
python3 tools/benchmark_anchors.py --v020 --offline --cache-dir /tmp/md-outline-study --output /tmp/previous.json
diff -u docs/reports/anchor-benchmark.json /tmp/current.json
diff -u docs/reports/anchor-benchmark-v020.json /tmp/previous.json
```

For a practical example of reviewing a documentation edit, see the [article on lost heading links (中文)](../articles/when-a-heading-link-disappears.md).
