---
title: "LixBlogs Markdown converter: one round trip for every path"
slug: lixblogs-markdown-converter
order: 8
theme: Content formats
size_hours: 90
difficulty: Intermediate
primary_mentor: divyanshuj91
backup_mentor: dasouvik122005
repository: https://github.com/elixpo/blogs.elixpo
setup: https://github.com/elixpo/blogs.elixpo/blob/main/README.md
summary: Replace the separate Markdown import and export paths in LixBlogs with one converter, proven by a round-trip fixture corpus that runs in npm test.
in_short: Make a LixBlogs post turn into Markdown and back the same way everywhere, on the website and in the command-line tool, and prove it with tests.
skills:
  - JavaScript
  - Parsing and tree transforms
  - Test design
  - React (a little)
related_issues:
  - "640 One Markdown converter for LixBlogs, with a round-trip corpus"
  - "274 Markdown task lists render as plain bullets"
  - "282 Render legacy bullet task markers as checklists"
  - "135 Build the LixBlogs CLI, OAuth device login, and agent skill suite"
---

## Description

LixBlogs stores each post as BlockNote block JSON, including LixBlogs' own
blocks such as Mermaid diagrams and checklists. Markdown goes in and out
through separate paths that share no code:

- **Import in the web editor:** `parseMarkdownToBlocks()` in
  `src/components/Editor/markdownToBlocks.js` (286 lines), called from
  `src/components/Editor/BlogEditor.jsx`. `tests/markdownMermaid.test.mjs`
  covers part of it.
- **Import and export in the CLI:** `markdownToBlocks()` and
  `blocksToMarkdown()` in `packages/lixblogs-cli/src/content/markdown.js`
  (116 lines), used by the `blog` commands.
- **Export in the web app, the `@elixpo/lixeditor` package and the VS Code
  extension:** BlockNote's generic `blocksToMarkdownLossy()`, in
  `BlogEditor.jsx`, `src/views/WritePage.jsx`,
  `packages/lixeditor/src/editor/LixEditor.jsx` and
  `packages/vscode-lixeditor/webview/editor-src.jsx`. It does not know
  LixBlogs' own blocks.

So the same post can export differently from the website and from the CLI,
and a post written in Markdown can import differently in each. Earlier bugs
here were fixed one path at a time (#274, #282).

**Impact.** Writers can move posts between the editor, the CLI and their own
files without losing checklists or diagrams, and every later fix to Markdown
handling is made once, with a test that proves it.

## Expected outcomes

- ==One dependency-light converter== (Markdown to blocks and blocks to
  Markdown) used by the web editor import, the web export and the CLI, with
  the old paths removed.
- A fixture corpus of about 40 Markdown and block JSON pairs: headings,
  nested lists, checklists, code, Mermaid, tables, images, links, quotes,
  inline styles and LixBlogs' own blocks. Each fixture says whether the round
  trip is exact or what is lost.
- Round-trip tests that run in `npm test`, and a short page on what survives
  a round trip and what does not.

The project is **90 hours**. If time runs short, the corpus and one shared
import path are a complete result on their own.

## Stretch goals

- Front matter (title, subtitle, tags) on export and import.
- Use the converter in `@elixpo/lixeditor`'s `getMarkdown()`.

## Out of scope

- New block types.
- HTML or PDF export, and import from other platforms.
- Who can read or export a post: that is the
  [LixBlogs Access Policy](/ideas/lixblogs-read-access-policy/) idea (#559).
- The CLI's JSON output contract (#563).

## How success is measured

- Every fixture in the corpus passes.
- The web export, the CLI export and the editor import give the same result
  on every fixture.
- Checklists and Mermaid diagrams survive a round trip.
- The tests run with `npm test`, with no API key or secret.

## Warm-up tasks

1. Set up LixBlogs locally from the README and run `npm test`. No private
   keys are needed.
2. Convert the same short post (a heading, a checklist and a Mermaid block)
   with `parseMarkdownToBlocks()` and with the CLI's `markdownToBlocks()`, and
   describe the differences, then {{warm-up-results}}.
3. Take an [open, unassigned issue labelled `warm-up`](https://github.com/elixpo/blogs.elixpo/issues?q=is%3Aissue+is%3Aopen+label%3Awarm-up+no%3Aassignee) in LixBlogs, open a pull request, and respond to review
   until it is merged or closed.

## Terms used on this page

- **Markdown**: a plain-text format for writing formatted text.
- **Block JSON**: the editor's saved description of a post, one block per
  paragraph, list item, diagram and so on.
- **BlockNote**: the open-source editor LixBlogs is built on.
- **Round trip**: converting a post to Markdown and back again.
- **Fixture corpus**: a fixed set of example inputs and expected outputs used
  by the tests.
- **CLI**: the LixBlogs command-line tool.
- **Mermaid**: a text format for diagrams.
