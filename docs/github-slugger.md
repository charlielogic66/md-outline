# Heading anchor data

The character removal table in `outline_slug_table.py` comes from **github-slugger 2.0.0**, released under the ISC license. The upstream generator uses Unicode 13.0 properties. We evaluate its JavaScript expression for each code point and group the results into ranges for Python's regular-expression engine. The application loads that checked-in table. Node.js is used only to regenerate it. [Upstream expression](https://github.com/Flet/github-slugger/blob/3461c4350868329c8530904d170358bca1d31448/regex.js) · [Upstream generation logic](https://github.com/Flet/github-slugger/blob/3461c4350868329c8530904d170358bca1d31448/script/generate-regex.js) · [License](../LICENSE.github-slugger)

To regenerate the table and compare the slug calculation with the upstream fixture suite, run from this repository:

```sh
git clone --depth 1 --branch 2.0.0 https://github.com/Flet/github-slugger.git /tmp/github-slugger-2.0.0
node tools/generate_slug_table.mjs /tmp/github-slugger-2.0.0
python3 tools/check_slug_fixtures.py /tmp/github-slugger-2.0.0
git diff --exit-code -- outline_slug_table.py LICENSE.github-slugger
```

The two tools verify their upstream input file hashes. The fixture command passes visible heading strings to the collision-aware slug function in the original fixture order. Markdown heading parsing and conversion to visible text happen earlier in md-outline. Lowercasing uses the Python runtime's Unicode data. Headings whose base fragment is empty appear as plain bullets in a generated table. [Upstream fixtures](https://github.com/Flet/github-slugger/blob/3461c4350868329c8530904d170358bca1d31448/test/fixtures.json)
