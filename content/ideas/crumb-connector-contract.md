---
title: Crumb connector contract and offline conformance kit
slug: crumb-connector-contract
order: 5
theme: Rust, agent security
size_hours: 175
difficulty: Hard
primary_mentor: ez-vivek
backup_mentor: Circuit-Overtime
repository: https://github.com/elixpo/crumb.elixpo
setup: https://github.com/elixpo/crumb.elixpo/blob/main/README.md
summary: Design a versioned, scoped contract for Crumb connectors to external accounts, with an offline conformance kit that proves a connector behaves correctly.
in_short: Design a safe, standard way for Crumb to connect to outside accounts such as GitHub, and build tests that prove each connection only does what it is allowed to do.
skills:
  - Rust (traits, async)
  - HTTP and OAuth basics
  - Test design
related_issues:
  - "254 Crumb connector contract and offline conformance kit"
  - "29 Plan professional productivity connectors"
  - "30 Plan GitHub connector for repository workflows"
  - "31 Plan storage connectors for media workflows"
---

## Description

Crumb is Elixpo's self-hosted Rust agent harness: 29 crates, over 700
tests, and packaged in Debian. Skills already have a signed, verified
manifest with a conformance test. Crumb now reaches outside accounts through
remote MCP servers: OAuth sign-in, tokens kept in the OS keyring
([#451](https://github.com/elixpo/crumb.elixpo/pull/451)), GitHub sign-in by
device flow ([#500](https://github.com/elixpo/crumb.elixpo/pull/500)), and an
approval prompt before remote tools run
([#420](https://github.com/elixpo/crumb.elixpo/pull/420)). The native GitHub
tools still exist alongside them.

That is the plumbing, not the guarantee. There is still no versioned contract
for declaring what a connector may do, no split between read approval and
write approval, and no way to prove that a connector does only what it
declares. The earlier connector plans, linked under
Material and since closed, said not to implement connectors until that
contract was stable.

An outside contributor is already mapping Crumb's GitHub tools and sketching
the contract in the open on
[#254](https://github.com/elixpo/crumb.elixpo/issues/254). Design discussion
there is welcome now; the implementation is kept for the programme.

**Impact.** When an agent can reach a user's accounts, it must do only what
the user has allowed, and credentials must stay protected. A shared, tested
contract makes that guarantee explicit and unblocks the planned connectors.

## Expected outcomes

- Crumb has one versioned contract that every connector to an outside
  account follows: what it may do, how its credentials are kept, and when
  the user must approve.
- An offline conformance kit proves, without secrets or network access,
  that a connector does only what it declares.
- The GitHub connector (the GitHub MCP server and the native GitHub tools)
  becomes the reference on the contract for every later connector.

## Stretch goals

- A second reference connector (storage, #31).
- Declaring scopes and effects at `crumb mcp add` time for any remote
  MCP server.
- A `crumb connector doctor` command.

## Out of scope

- New connectors beyond the GitHub reference.
- OAuth sign-in and keyring storage themselves; they already exist.
- Marketplace UI.
- New LLM providers.
- Sandboxing the processes connectors start; that is the
  [Crumb Sandbox](/ideas/crumb-sandbox/) idea.

## How success is measured

- The connector manifest declares scopes and an effects classification, and
  the existing marketplace crate validates it.
- Read approval is separate from write approval in Crumb's approval flow,
  and revoked or expired tokens fail closed.
- The kit uses fake HTTP servers, recorded fixtures and the existing mock LLM
  provider, and covers scope enforcement, fail-closed handling of revoked or
  expired tokens, redaction and cancellation.
- The kit runs in CI on Linux, macOS and Windows with no secrets.
- Negative tests prove that undeclared scopes are denied.
- The GitHub connector passes the kit and the existing GitHub tests still
  pass.
- The design document is merged before the midterm.

## Warm-up tasks

1. Build Crumb and run its test suite from a clean checkout, following the
   README. The tests use a mock LLM provider, so no API key is required.
2. Read the `crumb-marketplace` crate and describe how skill manifests are
   verified today.
3. Read the connector planning issues linked under Material and the design
   discussion on #254, and summarise the requirements in your own words, then
   {{warm-up-results}}.
4. Take an [open, unassigned issue labelled `warm-up`](https://github.com/elixpo/crumb.elixpo/issues?q=is%3Aissue+is%3Aopen+label%3Awarm-up+no%3Aassignee) in Crumb, open a pull request, and
   respond to review until it is merged or closed.

## Terms used on this page

- **Agent harness**: a program that runs AI agents and controls what they
  may do. **Self-hosted** means you run it on your own computer.
- **Crate**: a Rust package. **Trait**: Rust's way to describe what a type
  must be able to do.
- **Skill**: an add-on that gives Crumb a new ability.
- **Connector**: the part of Crumb that connects to an outside service, such
  as GitHub.
- **Contract**: a written, versioned agreement on how every connector must
  behave.
- **Manifest**: a file in which a connector says what it is and what it
  needs.
- **Scope**: one specific permission, such as "read issues" but not "delete
  repositories".
- **Effects classification**: labelling each action by what it can change,
  for example read-only or write.
- **Credentials, tokens**: the secret keys that let a program act on your
  account.
- **OS keyring**: the secure password store built into your operating
  system.
- **OAuth**: a common way for an app to get limited access to your account
  without your password.
- **MCP server**: a program that offers tools to AI agents through the Model
  Context Protocol.
- **Conformance kit**: a set of automated tests that every connector must
  pass.
- **Fake HTTP server, recorded fixtures**: pretend versions of outside
  services and saved example responses, so tests run without the internet.
- **Mock LLM provider**: a pretend AI model used in tests, so you need no API
  key.
- **Fail-closed**: when something goes wrong, such as an expired token,
  access is refused rather than allowed.
- **Redaction**: hiding secrets from logs and output.
- **CI**: tests that run automatically on every proposed change.
