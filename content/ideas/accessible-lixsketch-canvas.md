---
title: Accessible LixSketch canvas
slug: accessible-lixsketch-canvas
order: 6
theme: Accessibility
size_hours: 175
difficulty: Intermediate
primary_mentor: divyanshuj91
backup_mentor: ez-vivek
repository: https://github.com/elixpo/sketch.elixpo
setup: https://github.com/elixpo/sketch.elixpo/blob/main/README.md
summary: Make the LixSketch infinite canvas usable from the keyboard and with screen readers, and prove it with keyboard-only end-to-end tests in CI.
in_short: Make the LixSketch drawing canvas usable for people who use only a keyboard or a screen reader, and add tests that prove it.
skills:
  - JavaScript and DOM
  - ARIA and WCAG
  - Playwright
related_issues:
  - "213 Canvas accessibility baseline"
  - "244 Accessible canvas scene model (merged)"
---

## Description

LixSketch's infinite canvas is SVG drawn with rough.js. The toolbar and menus
are accessible, but the canvas is not. Once a shape is selected with the
mouse, some keyboard commands already work: arrow-key nudging, layer order and
label editing (`packages/lixsketch/src/core/CanvasCommands.js`).

A first step has landed:
[#244](https://github.com/elixpo/sketch.elixpo/pull/244) added a tested
accessible scene model (`packages/lixsketch/src/core/SceneAccessibilityModel.js`:
names, roles, frame and arrow relationships, reading order) and a baseline
(`docs/accessibility-canvas-baseline.md`). It is not connected to the canvas
yet. Shapes still cannot be reached or selected from the keyboard, the canvas
has no focus order, nothing on it is announced to screen readers, and there
is no way to connect shapes without a mouse.

This fails WCAG success criteria 2.1.1, 2.4.3, 2.4.7, 4.1.2 and 4.1.3.
The project is to wire that model into the canvas, not to write it again: a
proposal should build on the baseline and say how focus, ARIA and
announcements will follow the model as the scene changes. The scene model here and the agent
scene model in [LixSketch collaborative agent
editing](/ideas/lixsketch-agent-editing/) describe the same scene, so a
proposal should also say where they can share code.

**Impact.** People who cannot use a mouse, and people who use a screen reader,
cannot use the canvas today. This project makes the canvas usable for them
and adds automated tests so that it stays usable.

## Expected outcomes

- People who use only a keyboard, or a screen reader, can find, create,
  connect and edit shapes on the canvas, not only use the toolbar.
- The canvas stays understandable to assistive technology as a diagram
  changes, including through undo/redo and live collaboration.
- Automated tests keep the canvas accessible after the project ends.

## Stretch goals

- Keyboard access to the command palette for canvas actions.
- A text outline view of a diagram.
- A high-contrast theme.

## Out of scope

- The docs editor (BlockNote is already accessible).
- Freehand drawing.
- The landing pages.

## How success is measured

- Shapes, frames and connections can be reached, selected, moved, resized,
  connected and labelled from the keyboard.
- Screen readers are told about selections, connections and edits, and an
  accessible shape tree stays in sync with the scene.
- Zero serious axe violations on the canvas.
- At least 8 keyboard-only end-to-end scenarios pass in CI with Playwright,
  such as building a three-node flowchart.
- NVDA and VoiceOver test scripts exist.
- A WCAG checklist is mapped to the tests.

## Milestones

1. **Design document (weeks 1–2).** How the scene model from #244 drives
   canvas focus, ARIA roles and a live announcer; the keyboard map for
   reaching, selecting, moving and connecting shapes; and the test plan. Done
   when the mentors approve it on #213.
2. **Focus and roles (weeks 3–5).** The scene model is connected to the
   canvas: shapes, frames and connections get roles, names and a focus order
   that follows the model's reading order. Done when a screen reader can move
   through a three-shape diagram and hear each shape's name and role.
3. **Keyboard editing (weeks 5–8).** Reach, select, move, resize, label and
   connect shapes without a mouse. Done when a three-node flowchart can be
   built from the keyboard alone.
4. **Announcements (weeks 8–9).** A live announcer for selections, edits,
   connections, undo and redo, and changes arriving from collaborators. Done
   when each is announced once, in tests.
5. **Tests and checklist (weeks 10–12).** At least 8 keyboard-only Playwright
   scenarios and an axe check in CI, NVDA and VoiceOver scripts, and a WCAG
   checklist mapped to the tests. Done when CI runs them with zero serious
   axe violations on the canvas.

## Warm-up tasks

1. Set up LixSketch locally from the README and open the canvas.
2. Attempt to draw and connect three shapes using only the keyboard, then with
   a screen reader. Record each point at which you cannot continue, then
   {{warm-up-results}}.
3. Read `packages/lixsketch/src/core/SceneAccessibilityModel.js` and the
   baseline in `docs/accessibility-canvas-baseline.md`, then find where shapes
   are rendered in `packages/lixsketch/src/` and where the model would hook in.
4. Take an [open, unassigned issue labelled `warm-up`](https://github.com/elixpo/sketch.elixpo/issues?q=is%3Aissue+is%3Aopen+label%3Awarm-up+no%3Aassignee) in LixSketch, open a pull request, and respond to review
   until it is merged or closed. Don't open a pull request that implements
   this idea itself before the programme: discuss designs on #213 instead.

## Terms used on this page

- **Canvas**: the area where you draw and connect shapes.
- **SVG, rough.js**: SVG is a format for drawing shapes in web pages. rough.js
  is a library that draws them with a hand-drawn look.
- **Screen reader**: software that reads the screen aloud, used by blind and
  low-vision people. NVDA and VoiceOver are two common screen readers.
- **Focus**: the element on the page that the keyboard is acting on.
- **ARIA**: HTML attributes that tell screen readers what an element is and
  what state it is in.
- **WCAG**: the Web Content Accessibility Guidelines, the standard rules for
  accessible websites. Each numbered "success criterion" is one rule.
- **Accessible shape tree**: a structure, not shown on screen, that describes
  the shapes on the canvas to screen readers.
- **Live announcer**: a part of the page that tells screen readers when
  something changes.
- **Playwright**: a tool that controls a real browser to run tests.
- **axe**: a tool that checks web pages for accessibility problems
  automatically.
- **End-to-end test**: a test that uses the app the way a person would, from
  start to finish.
- **CI**: tests that run automatically on every proposed change.
- **Command palette**: a search box that lets you run any command by typing
  its name. LixSketch already has one.
- **Scene model**: a description of the shapes on the canvas and how they
  relate, kept separate from how they are drawn.
