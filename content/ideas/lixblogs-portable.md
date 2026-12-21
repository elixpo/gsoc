---
title: "Portable LixBlogs: import from anywhere, export everything"
slug: lixblogs-portable
order: 4
theme: Content formats, data portability
size_hours: 175
difficulty: Intermediate
primary_mentor: divyanshuj91
backup_mentor: dasouvik122005
repository: https://github.com/elixpo/blogs.elixpo
setup: https://github.com/elixpo/blogs.elixpo/blob/main/README.md
summary: Import blogs from WordPress, Ghost and Medium into LixBlogs, and export everything back out, with fidelity measured on a public round-trip corpus.
in_short: Let writers move their blog into LixBlogs from WordPress, Ghost or Medium, and take everything out again, with tests that prove nothing is lost on the way.
skills:
  - JavaScript and Node
  - Parsing (XML, HTML, Markdown)
  - Data modelling and test design
  - Command-line tools
related_issues:
  - "686 Portable LixBlogs: import from WordPress, Ghost and Medium, export everything"
  - "640 One Markdown converter for LixBlogs, with a round-trip corpus"
---

## Description

LixBlogs is Elixpo's blogging platform, with a block editor (LixEditor), a
command-line tool (`lixblogs`) and a public API. A writer who wants to move
an existing blog to LixBlogs has to copy each post by hand, and a writer who
wants to leave cannot take their work with them. The CLI's commands
(`packages/lixblogs-cli/src/commands/`) have no import, and no route exports
a writer's data.

The pieces to build on exist:

- the Markdown converter shared by the editor and the CLI
  ([#640](https://github.com/elixpo/blogs.elixpo/issues/640));
- media upload through `/api/v1/media/upload`;
- each post's `canonical_url`, which can keep the original address of an
  imported post.

This project adds `lixblogs import` and a matching API for WordPress (WXR),
Ghost (JSON) and Medium (HTML export) archives, and a complete export of a
writer's posts, media and collections, with round-trip fidelity measured on
a public, licence-clean corpus.

**Impact.** Writers can bring years of work with them and are never locked
in. The work teaches parsing, data modelling and measuring fidelity, skills
that apply to any content system.

## Expected outcomes

- `lixblogs import` and an API turn WordPress, Ghost and Medium exports into
  LixEditor posts, re-uploading media and keeping original URLs.
- Re-running an import never creates duplicates, and a dry run shows what
  would change.
- A writer can export every post, media file and collection, and importing
  that export restores the same posts.
- Fidelity is measured on a public corpus in CI, and anything that cannot be
  converted is reported, never dropped silently.

The project is **175 hours**: the corpus and metric, three importers, media
and idempotency, and export. An experienced applicant may propose an
extended **350-hour** version, which adds Substack and Hashnode importers,
importing comments into moderation, a redirect map and a static-site export.

## Stretch goals

- An import command in the VS Code extension.
- A redirect map from old URLs to the new posts.
- Importing comments into the moderation queue.

## Out of scope

- Live sync with another platform.
- Importing paid subscribers, memberships or payments; anything about tiers
  or pricing.
- Changes to the editor's block format.

## How success is measured

- A licence-clean corpus of at least 60 posts across the three sources runs
  in CI without keys.
- At least 95% of blocks match on the WordPress corpus, and at least 90% on
  Ghost and Medium.
- Unsupported elements are listed in an import report.
- Re-importing the same archive creates no duplicates.
- Importing an export restores the same blocks.
- All tests run locally and in CI without Elixpo secrets.

## Milestones

1. **Design, corpus and metric (weeks 1–2).** The design document, a
   licence-clean corpus of at least 60 posts across WordPress, Ghost and
   Medium, and a block-level fidelity scorer. Done when the mentors approve
   the design on #686 and the corpus runs in CI without keys.
2. **WordPress importer (weeks 3–5).** WXR posts, tags, images, code blocks
   and Gutenberg blocks into LixEditor blocks. Done when at least 95% of
   blocks match on the WordPress corpus.
3. **Ghost and Medium importers (weeks 6–7).** Done when at least 90% of
   blocks match, and unsupported elements are reported rather than dropped.
4. **Media and idempotency (weeks 8–9).** Media re-uploaded through the API,
   `canonical_url` set, and a dry-run mode. Done when re-importing an archive
   creates no duplicates.
5. **Export (weeks 10–12).** Markdown with front matter plus media in a zip,
   from the CLI and from the account, and the documentation. Done when
   importing an export restores the same blocks.

Extended version (350 hours) adds two milestones: Substack and Hashnode
importers with comment import into moderation; and a redirect map with a
static-site export.

## Warm-up tasks

1. Set up LixBlogs locally from the README and run the existing tests in
   `tests/`. No private keys are needed. If a step asks for a secret, report
   it as a setup issue (see
   [configuration and access](/contributor-guide/#configuration-and-access)).
2. Read `packages/lixblogs-cli/src/content/markdown.js` and describe how
   Markdown becomes LixEditor blocks today.
3. Export a small blog from WordPress, Ghost or Medium (or use a public
   sample), and list which of its elements have no obvious LixEditor block,
   then {{warm-up-results}}.
4. Take an [open, unassigned issue labelled `warm-up`](https://github.com/elixpo/blogs.elixpo/issues?q=is%3Aissue+is%3Aopen+label%3Awarm-up+no%3Aassignee) in LixBlogs, open a pull
   request, and respond to review until it is merged or closed.

## Terms used on this page

- **Import, export**: bringing a blog's content in from another platform, and
  taking it out again.
- **WXR**: WordPress's export format, an XML file.
- **Block editor, blocks**: an editor where each paragraph, image or code
  sample is a separate block. LixEditor is the LixBlogs block editor.
- **Front matter**: the title, date and other details written at the top of
  a Markdown file.
- **Corpus**: a fixed collection of sample posts used for testing.
- **Fidelity**: how much of a post survives a conversion unchanged.
- **Round trip**: converting something and back again, to check nothing was
  lost.
- **Idempotent**: running it twice has the same result as running it once.
- **Dry run**: showing what would happen without changing anything.
- **Canonical URL**: the original address of a post.
- **CLI**: a command-line tool. Here it is `lixblogs`.
- **CI**: tests that run automatically on every proposed change.
