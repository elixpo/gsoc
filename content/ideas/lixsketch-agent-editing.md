---
title: "LixSketch agent editing: concurrent edits that merge"
slug: lixsketch-agent-editing
order: 5
theme: Concurrent editing, agents
size_hours: 175
difficulty: Intermediate
primary_mentor: dasouvik122005
backup_mentor: divyanshuj91
repository: https://github.com/elixpo/sketch.elixpo
setup: https://github.com/elixpo/sketch.elixpo/blob/main/README.md
summary: Let two editors change one LixSketch diagram at once, rebasing stale MCP patches through the existing OT engine, with scene diffs and bound arrows.
in_short: Make it safe for two editors, such as a person and an AI assistant, to change the same LixSketch diagram at once without one overwriting the other.
skills:
  - JavaScript
  - Data structures for merging changes
  - Graph basics
  - Test design
related_issues:
  - "235 LixSketch collaborative agent editing: rebase, diffs and a diagram benchmark"
  - "237 Estimate MCP text bounds instead of a fixed box (done)"
  - "224 mcp-file-store test fails on Windows (done)"
---

## Description

LixSketch is a collaborative canvas for sketches, diagrams and documents. Its
npm package, `@elixpo/lixsketch`, includes an MCP server
(`packages/lixsketch/src/mcp/`) with eight tools over stdio, such as
`canvas_get`, `canvas_apply_patch`, `canvas_preview` and `lixscript_apply`,
plus revision checks and dry runs. It works for one agent drawing alone. It
does not yet handle two editors changing the same diagram at once, the
classic concurrent-editing problem:

- One stale revision rejects the whole patch (`applyScenePatch` in
  `scene.js`), even when the agent and the person touched different shapes.
- There is no way to ask what changed since a revision, so the agent must
  read the whole scene again.
- Arrows added through `canvas_apply_patch` carry no shape bindings, and
  `lixscript_apply` resolves connections to fixed points, so arrows detach
  when a shape moves.
- Nothing measures how well an agent draws a diagram.

LixSketch already solves concurrent editing for people in live rooms: an
operational-transformation engine,
`packages/lixsketch/src/core/collab/OT.js`, merges edits property by
property, with tests. The MCP path does not use it. This project connects
the two: stale MCP patches are rebased through `OT.js`, not through a new
merge algorithm.

**Impact.** Agents are becoming collaborators on documents and diagrams, and
most canvas tools treat them as one-shot generators. Safe concurrent editing
and an open, keyless benchmark make LixSketch a place where a person and an
agent can really work on the same diagram, and give others a way to measure
agents that draw.

## Expected outcomes

- Human and agent edits to the same diagram both apply when they touch
  different shapes, and real conflicts come back as clear, per-shape errors.
- Agents can ask what changed since a revision, and arrows stay attached to
  their shapes through headless edits.
- Extended version (350 hours): a keyless diagram benchmark, scored structurally, measures
  how well any MCP client draws.

The project is **175 hours**: rebase through `OT.js`, `canvas_diff` and bound
arrows. An experienced applicant may propose an extended **350-hour**
version, which adds the benchmark.

## Stretch goals

- The agent joins a live room as a peer, so its edits arrive as OT
  operations that people see as they happen.
- Auto-layout through an existing library such as ELK or dagre.
- A benchmark report page that compares runs over time.

## Out of scope

- Remote or hosted MCP endpoints.
- Changes to the live collaboration server, or a new merge algorithm
  alongside `OT.js`.
- Align and distribute (community issue #298).
- Training or fine-tuning models.

## How success is measured

- A stale patch is transformed through `OT.js` against the operations since
  its revision: non-overlapping edits apply, and real conflicts are reported
  per shape, backed by property-based tests.
- `canvas_diff(sinceRevision)` returns what changed, and moving a shape keeps
  its bound arrows attached, in headless tests.
- Extended version (350 hours): about 30 diagram tasks are scored on the headless scene
  (required edges present, no overlapping shapes, labels inside their shapes,
  edge crossings), and the benchmark runs without any API key against
  recorded or scripted agent output.
- Existing MCP tests still pass, and the new tests run with `node --test`.

## Milestones

1. **Design document (weeks 1–2).** How MCP patch operations map onto `OT.js`
   operations, the shape of `canvas_diff`, and the binding model
   (`startAttachmentID`, `endAttachmentID`). Done when the mentors approve it
   on #235 and it says which parts of `OT.js` are reused.
2. **Rebase (weeks 3–5).** When a patch's revision is stale,
   `applyScenePatch` transforms it against the operations since then instead
   of rejecting it, with a bounded revision log. Done when property-based
   tests show non-overlapping edits always apply and conflicts are reported
   per shape.
3. **`canvas_diff(sinceRevision)` (weeks 6–7).** A new MCP tool backed by the
   same log. Done when the diff equals the scene change in tests.
4. **Bound arrows (weeks 8–10).** `canvas_apply_patch` and `lixscript_apply`
   keep arrow bindings, and moving a shape updates its arrows headlessly.
   Done when binding tests pass, coordinated with the copy-and-paste binding
   work in the editor.
5. **Docs and hardening (weeks 11–12).** The MCP documentation and the
   LixScript guide for models are updated. Done when all tests pass on Linux
   and Windows.

Extended version (350 hours) adds the keyless benchmark of about 30 diagram
tasks.

## Warm-up tasks

1. Set up LixSketch locally from the README and run the MCP tests in
   `packages/lixsketch/test/`. No private keys are needed.
2. Read `packages/lixsketch/src/mcp/scene.js` and
   `packages/lixsketch/src/core/collab/OT.js`, and describe how a patch is
   applied, when it is rejected, and how `transform()` resolves two edits to
   the same shape, then {{warm-up-results}}.
3. Take an [open, unassigned issue labelled `warm-up`](https://github.com/elixpo/sketch.elixpo/issues?q=is%3Aissue+is%3Aopen+label%3Awarm-up+no%3Aassignee) in LixSketch, open a pull request, and
   respond to review until it is merged or closed.

## Terms used on this page

- **Canvas**: the area where you draw and connect shapes.
- **MCP (Model Context Protocol)**: a standard way for AI agents to use
  tools. An **MCP server** offers those tools.
- **stdio**: talking to a program through its standard input and output.
- **Scene**: the saved description of every shape on a canvas.
- **Patch**: a list of changes to apply to the scene.
- **Revision**: a version number that goes up with every change.
- **Rebase, three-way merge**: combining two sets of changes made to the same
  starting version.
- **Operational transformation (OT)**: a way to merge concurrent edits by
  adjusting each one to account for the others. LixSketch's live rooms use
  it.
- **Diff**: the list of what changed between two versions.
- **Binding**: an arrow's link to the shape it starts or ends at.
- **Headless**: running without a window or browser, for automated tests.
- **Benchmark**: a fixed set of tasks used to measure and compare results.
- **Property-based tests**: tests that generate many inputs automatically.
- **ELK, dagre**: libraries that lay out graphs and diagrams automatically.
- **CI**: tests that run automatically on every proposed change.
