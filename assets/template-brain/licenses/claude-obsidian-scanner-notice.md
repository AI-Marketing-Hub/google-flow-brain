# claude-obsidian link scanner


- Project: <https://github.com/AgriciDaniel/claude-obsidian>
- Upstream file: `claude_obsidian/markdown_links.py` at commit `2e54556`
- License: MIT (same author as Brainstein)
- Copied unchanged, with one added helper (`wikilink_bodies`), to:
  `brainstein/markdown_links.py`, `brainstein-brain/scripts/_markdown_links.py`
  and `scripts/_markdown_links.py` in every generated brain.
- License text:

```text
MIT License

Copyright (c) 2026 AgriciDaniel (AI Marketing Hub)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Brainstein license

See [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE) at the repository root.
Brainstein itself is distributed under the **Apache License 2.0**. The
notices above apply to the listed build-time and optional rendering
tooling and to the adapted file, which retain their own upstream licenses.

Prior to the relicense, Brainstein surfaces were in a mixed state
(`LICENSE` file: Proprietary; marketing metadata: MIT). The current
release resolves that state — every Brainstein surface (LICENSE,
metadata, plugin manifests, skill frontmatter, doctrine) is now
aligned on Apache 2.0. See [CHANGELOG.md](CHANGELOG.md) for the
relicense entry.

## Verification

`brainstein audit-brain` checks that this file is non-empty (≥200 bytes) as
part of the brand & legal rubric category (item `C7.2`).
