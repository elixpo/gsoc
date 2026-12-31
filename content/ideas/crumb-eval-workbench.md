---
title: "Crumb Evaluation Workbench: keyless, comparable agent evals"
slug: crumb-eval-workbench
order: 2
theme: Rust, Python, agent evaluation
size_hours: 175
difficulty: Hard
primary_mentor: Circuit-Overtime
backup_mentor: ez-vivek
repository: https://github.com/elixpo/crumb.elixpo
setup: https://github.com/elixpo/crumb.elixpo/blob/main/docs/NEWCOMERS.md
summary: Let Crumb's agent evals run with no API key through the real harness, say when two runs cannot be compared, and check every pull request in CI.
in_short: Make it possible to test Crumb's AI agent end to end without paying for a model, and to tell a real bug in Crumb apart from a model just having a bad day.
skills:
  - Python
  - Rust
  - Test design
  - CI (GitHub Actions)
related_issues:
  - "741 Crumb Evaluation Workbench: keyless, comparable agent evals"
  - "742 M1: Evaluation contract and design"
  - "744 M3: Keyless runs through the real harness"
  - "746 M5: Keyless CI on pull requests, and docs"
  - "719 Offline regression tests for eval result comparison (warm-up)"
---

## Description

Crumb is Elixpo's self-hosted agent harness and natural-language terminal,
written in Rust and packaged in Debian. Its agent evals in `evals/` run the
real `crumb` binary on 48 scenarios, each in a throwaway folder, and grade
only the outcome: files written, commands that must pass, what the answer
says, and the tokens spent.

That is useful, but three things hold it back today:

- **Every run needs a paid model.** `evals/run.py` calls the configured
  provider (Pollinations by default) with a real key, so a contributor without
  one cannot run a single scenario end to end.
- **Pull requests are never checked by it.**
  `.github/workflows/evals.yml` runs weekly or by hand, with a secret.
- **Comparisons don't say when runs differ.** `evals/compare.py` prints both
  runs' Crumb version, model, settings and repeat count, but compares any two
  files anyway. It has no machine-readable output and cannot gate a change.

So when a scenario starts failing, nobody can quickly tell a bug in Crumb's
own pipeline (the harness, the tools, the grader) from model noise.

This project builds a **keyless path through the real harness**: a scripted
model that the real `crumb` binary can use, so a small, representative set of
scenarios runs with no key and no network. On top of it come a versioned
scenario and result format (older result files keep loading), comparisons
that say when two runs cannot be compared, and a pull-request CI job proven
by a seeded regression.

Prior work to study: the scripted provider inside the harness tests
(`crates/crumb-harness/src/lib.rs`) and `MockProvider` in `crates/crumb-llm`,
plus the eval history in [#218](https://github.com/elixpo/crumb.elixpo/pull/218),
[#455](https://github.com/elixpo/crumb.elixpo/pull/455),
[#517](https://github.com/elixpo/crumb.elixpo/pull/517) and
[#561](https://github.com/elixpo/crumb.elixpo/pull/561). The milestones in
[#741](https://github.com/elixpo/crumb.elixpo/issues/741) are reserved for
this project; please do not implement them before the programme. Tests of
today's behaviour and new scenarios remain normal work.

**Impact.** Crumb changes fast. A keyless, comparable eval path lets every
contributor check their change end to end for free, and lets maintainers trust
that a red result means a real regression.

## Expected outcomes

- A small keyless scenario set runs through the real `crumb` binary and
  grader with no key and no network.
- A versioned scenario and result format; every older result file still loads.
- `compare.py` says when runs cannot be compared, gives JSON output, and has
  an opt-in gate that never passes on missing or incompatible input.
- A pull-request CI job runs the keyless set, and a seeded regression makes it
  fail.

The project is **175 hours**. An experienced applicant may propose an extended
**350-hour** version: portable scenario packs on Linux and macOS, and careful
reporting across repeated live runs (milestones #747 and #748).

## Stretch goals

- A short report in the pull request that lists the scenarios that changed
  result.

## Out of scope

- Claims that a scripted run measures a model's skill: it checks Crumb's
  pipeline, not the model.
- A hosted leaderboard or dashboard, and any paid service.
- Collecting real users' prompts.
- Running untrusted scenario code safely: scenarios execute commands in a
  throwaway folder and are not a sandbox.

## How success is measured

- From a clean checkout, the documented keyless command passes with no key
  and no network, and every failure names the scenario and the reason.
- The keyless set covers a successful tool interaction, a failing tool and a
  failing provider.
- Fixtures of every existing result format load, and invalid input fails with
  a clear message.
- Tests cover each kind of incompatible comparison, and the gate's pass, fail
  and refuse cases.
- On pull requests, a seeded regression fixture fails the CI job and its
  control passes. The live-model workflow stays opt-in and never receives
  secrets on fork pull requests.
- A mentor follows the new docs from a clean checkout to write a scenario and
  read a comparison.

## Milestones

1. **Evaluation contract and design (weeks 1–2).** Inventory scenarios, check
   types and result formats; write `docs/development/evals.md` with a
   versioned format, comparability rules and the choice of keyless seam.
   Done when the mentors approve it on #741.
2. **Versioned format (weeks 3–4).** `run.py` validates and writes versioned
   files; one loader reads every older shape. Done when fixtures of every
   format load and invalid ones fail clearly.
3. **Keyless runs through the real harness (weeks 4–7).** A scripted model the
   real `crumb` binary can use, and a keyless scenario set. Done when it
   passes from a clean checkout with no key.
4. **Comparable results and an opt-in gate (weeks 7–10).** Mismatch reports,
   JSON output and a gate that refuses missing or incompatible input. Done
   when tests cover each case.
5. **Keyless CI and docs (weeks 10–12).** A pull-request job, a seeded
   regression and its control, and a docs walkthrough. Done when the seeded
   regression fails CI and a mentor completes the walkthrough.

Extended version (350 hours) adds two milestones: portable scenario packs on
Linux and macOS (#747), and careful reporting across repeated live runs
(#748).

## Warm-up tasks

1. Build Crumb and run its test suite from a clean checkout, following
   `docs/NEWCOMERS.md`. The tests use a mock model provider, so no API key is
   needed.
2. Run `python3 evals/run.py --list` (it needs no key), then read
   `evals/compare.py` and describe what it does when two result files used
   different models or settings.
3. Find where the harness tests script a model's replies, and sketch how the
   real `crumb` binary could use the same idea, then {{warm-up-results}}.
4. Take an [open, unassigned issue labelled `warm-up`](https://github.com/elixpo/crumb.elixpo/issues?q=is%3Aissue+is%3Aopen+label%3Awarm-up+no%3Aassignee) in Crumb, open a pull request, and
   respond to review until it is merged or closed.

## Terms used on this page

- **Agent harness**: a program that runs AI agents and controls what they may
  do. **Self-hosted** means you run it on your own computer.
- **Eval, scenario**: a test that gives the agent a real task and checks the
  result.
- **Grader**: the code that decides whether a scenario passed.
- **Keyless**: runs without an API key for a paid AI model.
- **Scripted model**: a pretend AI model that follows a script, used in tests.
- **Regression**: something that used to work and now fails.
- **Gate**: a check that blocks a change when it fails.
- **Crate**: a Rust package.
- **CI**: tests that run automatically on every proposed change.
