---
title: "Crumb Sandbox: one policy for everything an agent runs"
slug: crumb-sandbox
order: 2
theme: Rust, agent security
size_hours: 175
difficulty: Hard
primary_mentor: Circuit-Overtime
backup_mentor: ez-vivek
repository: https://github.com/elixpo/crumb.elixpo
setup: https://github.com/elixpo/crumb.elixpo/blob/main/docs/NEWCOMERS.md
summary: Give Crumb one capability policy for every process an agent starts, enforce it for MCP servers, skills and hooks, and prove it with an escape suite in CI.
in_short: Make sure everything a Crumb agent starts, from shell commands to plug-in servers, can only touch the files and network it is allowed to, and prove it with tests that try to break out.
skills:
  - Rust
  - Operating-system security (Landlock, seccomp, Seatbelt)
  - Test design
related_issues:
  - "326 Crumb Sandbox: one capability policy for everything an agent spawns"
  - "296 Sandbox agent shell commands on Linux (Landlock write confinement)"
  - "508 macOS Seatbelt write confinement for agent commands (merged)"
  - "489 Outbound network allowlist: shell baseline shipped, remaining work reserved"
  - "329 evals/run.py: list scenarios without running them"
---

## Description

Crumb is Elixpo's self-hosted agent harness and natural-language terminal,
written in Rust: 29 crates and over 700 tests, packaged in Debian. An agent
in Crumb starts many kinds of child processes: shell commands, external MCP
servers, skills, hooks and delegated agent work.

Only agent shell commands and background jobs are confined today. On Linux,
a Landlock ruleset limits their writes to the workspace, temporary folders
and the usual toolchain caches (`crates/crumb-tools/src/sandbox.rs`,
[#296](https://github.com/elixpo/crumb.elixpo/issues/296)); on macOS, a
Seatbelt profile does the same
([#508](https://github.com/elixpo/crumb.elixpo/pull/508)). Credential stores
are hidden and token variables are removed from their environment
([#499](https://github.com/elixpo/crumb.elixpo/pull/499)). Each of these is
its own set of flags, not a shared policy.

Crumb v2.5 added a shell-only network baseline through
[#688](https://github.com/elixpo/crumb.elixpo/pull/688), including modes and
a hostname allowlist for agent commands. It does not cover every spawn site
or enforce UDP and DNS rules. `docs/reference/spawned-processes.md` maps the
other processes, including MCP servers, skills, hooks and sub-agents. The
shared policy, confinement beyond shell commands, and remaining network work
in [#528](https://github.com/elixpo/crumb.elixpo/issues/528) are reserved for
this project; please do not implement those milestones before the programme.

No prior Landlock or seccomp experience is expected: warm-up task 2 is the
way in, and the mentors will pair on the first enforcement change.

Agent CLIs such as Codex already pair Landlock and seccomp on Linux with
Seatbelt profiles on macOS, and that is prior art to study. What Crumb needs
is **one policy shared by every kind of process an agent can start**, which
only the user's approval can widen.

**Impact.** People let agents run code on their own machines. A single,
tested policy for everything an agent starts turns "the agent probably won't
do that" into "the agent cannot do that", and the escape suite keeps it true
as Crumb grows.

## Expected outcomes

- One declarative, versioned capability policy (files read and write,
  network, processes) applies to shell commands, MCP servers, skills, hooks
  and sub-agents alike, and only explicit user approval widens it. The
  existing Landlock and Seatbelt confinement is generated from it.
- On Linux, MCP servers, skills, hooks and sub-agents run under the policy.
- An adversarial escape suite runs in CI with no API key and keeps the
  guarantees true, and `/permissions` reports what is really enforced.

The project is **175 hours**: the policy, Linux confinement for every spawn
site, the escape suite and honest reporting. An experienced applicant may
propose an extended **350-hour** version, which builds on the shell network
baseline: network rules for other spawn sites, UDP and DNS, and the policy's
read and network rules on macOS. See milestone #528 for the remaining work.

## Stretch goals

- Per-server policies for MCP servers declared in the marketplace
  catalogue.

## Out of scope

- Virtual machines or containers as the isolation layer.
- New tools or LLM providers.
- Windows enforcement beyond a documented fallback.

## How success is measured

- The policy format is documented and versioned, and every spawn site listed
  in `docs/reference/spawned-processes.md` goes through it.
- The existing sandbox tests pass unchanged after shell commands and the
  Seatbelt profile move onto the policy.
- On Linux, MCP servers, skills, hooks and sub-agents run confined, and the
  spawned-processes table says so.
- The escape suite (writes outside the workspace, persistence through tool
  caches, reading secrets) runs in CI on Linux. A scripted model drives the
  escape attempts, so no API key is needed; the scripted provider that exists
  inside the harness tests today is extracted into a reusable test component.
- `/permissions` and `crumb sandbox doctor` report the real enforcement state
  per platform and per spawn site, and never claim protection that is not
  there.
- Extended version (350 hours): network access is denied unless approved,
  including UDP and DNS and direct-IP bypasses, and the escape suite also runs
  on macOS.

## Milestones

1. **Policy design (weeks 1–2).** A versioned policy for file read and write,
   network and processes; merge rules for user, project and approval-widened
   grants; and every spawn site mapped to it. Deliverable:
   `docs/development/sandbox-policy.md`. Done when the mentors approve it on
   #326 and every row of `spawned-processes.md` is classified.
2. **Policy core (weeks 3–4).** A policy type and parser in `crumb-tools`; the
   sandbox launcher takes a policy instead of separate flags; shell commands
   and the Seatbelt profile are generated from it. Done when the existing
   sandbox tests pass unchanged.
3. **Confine every spawn site on Linux (weeks 4–7).** MCP servers, skills,
   hooks and sub-agents start under the policy. Done when the
   spawned-processes table says "yes" for each, and a test shows a confined
   MCP server cannot write outside the workspace.
4. **Escape suite (weeks 7–10).** Extract the scripted provider into a
   reusable test crate and add escape tests to CI. Done when every escape
   attempt fails on Linux CI with no API key.
5. **Honest reporting (weeks 10–12).** `/permissions` and `crumb sandbox
   doctor` show enforcement per platform and spawn site. Done when a machine
   without Landlock, or Windows, is reported as "not enforced".

Extended version (350 hours) adds two milestones: extend the existing shell
network baseline (#528), and apply the policy's read and network rules on
macOS with the escape suite on a macOS runner.

## Warm-up tasks

1. Build Crumb and run its test suite from a clean checkout, following
   `docs/NEWCOMERS.md`. The tests use a mock model provider, so no API key is
   needed.
2. Read `crates/crumb-tools/src/sandbox.rs` and
   `crates/crumb-mcp/src/client.rs`, and describe what each confines today.
3. Check which GitHub-hosted runners support Landlock and `sandbox-exec`, and
   share what you find, then {{warm-up-results}}.
4. Take an [open, unassigned issue labelled `warm-up`](https://github.com/elixpo/crumb.elixpo/issues?q=is%3Aissue+is%3Aopen+label%3Awarm-up+no%3Aassignee) in Crumb, open a pull request, and
   respond to review until it is merged or closed.

## Terms used on this page

- **Agent harness**: a program that runs AI agents and controls what they may
  do. **Self-hosted** means you run it on your own computer.
- **Crate**: a Rust package.
- **Child process, spawn**: a program started by another program.
- **MCP server**: a program that offers tools to AI agents through the Model
  Context Protocol.
- **Skill**: an add-on that gives Crumb a new ability.
- **Sandbox**: limits that stop a program from touching what it should not.
- **Capability policy**: the written rules for what a process may do.
- **Landlock, seccomp**: Linux kernel features that restrict which files and
  system calls a process may use.
- **Seatbelt** (`sandbox-exec`): the macOS sandbox.
- **TCP, UDP, DNS**: kinds of network traffic. DNS turns names into addresses.
- **Escape suite**: tests that try to break out of the sandbox and must fail.
- **Scripted model**: a pretend AI model that follows a script, used in tests.
- **CI**: tests that run automatically on every proposed change.
