---
title: "LixBlogs on the Fediverse: ActivityPub and Webmention"
slug: lixblogs-fediverse
order: 3
theme: Open protocols, federation
size_hours: 175
difficulty: Hard
primary_mentor: dasouvik122005
backup_mentor: Circuit-Overtime
repository: https://github.com/elixpo/blogs.elixpo
setup: https://github.com/elixpo/blogs.elixpo/blob/main/README.md
summary: Make public LixBlogs writers and organisations followable from Mastodon and the fediverse, and bring replies back as moderated comments.
in_short: Let people on Mastodon and other fediverse servers follow LixBlogs writers and see their new posts, and bring their replies back to LixBlogs as comments that a moderator approves.
skills:
  - JavaScript and Node
  - HTTP, JSON-LD and open protocols (ActivityPub, WebFinger)
  - Cryptographic signatures (HTTP Signatures)
  - Cloudflare Workers, D1 and queues (helpful)
  - Test design
related_issues:
  - "685 LixBlogs on the Fediverse: ActivityPub, WebFinger and Webmention"
---

## Description

LixBlogs is Elixpo's blogging platform, built on Next.js and Cloudflare
(D1, Workers, R2 and Durable Objects). Readers can follow a writer inside
LixBlogs or through RSS, but not from the fediverse, the network of
Mastodon and thousands of other servers that speak ActivityPub. There is no
ActivityPub, WebFinger or Webmention code in the repository today.

The building blocks are there:

- `app/feed.xml/route.js` already publishes only public posts, through
  `indexableBlogSql` in `lib/indexability.js`, which leaves out drafts,
  unlisted, secret and private-organisation posts.
- Posts have a `canonical_url` (migration 0058), so a federated copy can
  point back to the original.
- Comments go through a moderation queue (migration 0059), which can receive
  replies from the fediverse.
- `worker/cron` can drive a delivery outbox.

One rule holds throughout: **only posts that `lib/indexability.js` treats as
publicly indexable ever leave the platform.** Drafts, unlisted, secret and
private-organisation posts never federate.

[Fedify](https://fedify.dev), an MIT-licensed ActivityPub framework, supports
Cloudflare Workers (with Workers KV and queue adapters) and has a Next.js
middleware. A proposal may build on it or argue for another approach.

**Impact.** Writers reach readers where they already are, and LixBlogs joins
an open social web instead of a closed one. The work teaches open protocols,
request signing and reliable delivery at the edge.

## Expected outcomes

- Every public writer and organisation can be found with WebFinger and
  followed from Mastodon.
- New, edited and deleted public posts are delivered to followers as signed
  ActivityPub activities, with retries.
- Follows, unfollows and replies are received, verified and, for replies,
  placed in the existing moderation queue; Webmentions arrive the same way.

The project is **175 hours**: discovery, outbox and delivery, a verified
inbox, and replies into moderation. An experienced applicant may propose an
extended **350-hour** version, which adds likes and boosts as metrics,
account moves and aliases, organisations as groups, outbound Webmention and
an end-to-end browser test suite.

## Stretch goals

- Fediverse author attribution on shared links (`fediverse:creator`).
- Showing a post's fediverse replies under it, once approved.
- Blocking whole instances from the moderation tools.

## Out of scope

- Following other fediverse accounts from LixBlogs (a reader timeline).
- Federating drafts, unlisted, secret or private-organisation posts.
- Running a Mastodon server.
- Anything about tiers, pricing or paid features.

## How success is measured

- WebFinger and actor documents resolve for public writers and
  organisations, and return 404 for secret or private-organisation authors,
  in fixture tests.
- A two-instance local test delivers a new post, verifies its signature,
  retries on server errors, and sends a Delete when a post is unpublished.
- Unsigned or forged inbox requests are rejected by a negative test suite.
- A reply from the fediverse appears only after a moderator approves it.
- A Mastodon account on a mentor-run staging instance follows a LixBlogs
  writer and sees a new post, recorded as a fixture.
- All tests run locally and in CI without Elixpo secrets.

## Milestones

1. **Design and discovery (weeks 1–2).** The design document, then
   `/.well-known/webfinger` and actor documents for writers and
   organisations, with keys generated into local D1. The design must cover
   how the inbox and well-known endpoints stay reachable behind Cloudflare's
   bot challenge, which today blocks automated requests to blogs.elixpo.com.
   Done when the mentors approve the design on #685 and fixture tests
   resolve `acct:user@host`, with 404 for secret and private-organisation
   authors.
2. **Outbox and delivery (weeks 3–5).** An outbox collection; Create, Update
   and Delete for public posts as Article objects; a signed delivery queue
   with retries on D1 and `worker/cron` or Cloudflare Queues. Done when the
   two-instance test delivers and retries, and unpublishing sends Delete.
3. **Inbox (weeks 6–7).** Follow, Undo and Accept, with HTTP Signature
   verification and safe fetching of remote actors. Done when follower counts
   are right in tests and forged or unsigned requests are rejected.
4. **Replies and Webmention (weeks 8–10).** Replies and Webmentions become
   pending comments in the moderation queue. Done when nothing appears
   without approval and instance and actor blocks work.
5. **Interoperability and documentation (weeks 11–12).** A run against a
   staging instance and a developer guide. Done when a Mastodon account
   follows a writer and sees a new post, recorded as a fixture.

Extended version (350 hours) adds two milestones: likes and boosts as
metrics with account moves and organisation groups; and outbound Webmention
with an end-to-end browser test suite.

## Warm-up tasks

1. Set up LixBlogs locally from the README and run the existing tests in
   `tests/`. No private keys are needed. If a step asks for a secret, report
   it as a setup issue (see
   [configuration and access](/contributor-guide/#configuration-and-access)).
2. Read `app/feed.xml/route.js` and `lib/indexability.js`, and describe which
   posts the RSS feed includes and why.
3. Read the ActivityPub and WebFinger specifications and summarise, in your
   own words, what happens between a Mastodon server and LixBlogs when someone
   follows a writer, then {{warm-up-results}}.
4. Take an [open, unassigned issue labelled `warm-up`](https://github.com/elixpo/blogs.elixpo/issues?q=is%3Aissue+is%3Aopen+label%3Awarm-up+no%3Aassignee) in LixBlogs, open a pull
   request, and respond to review until it is merged or closed.

## Terms used on this page

- **Fediverse**: the network of independent social servers, such as Mastodon,
  that can talk to each other.
- **ActivityPub**: the open standard those servers use to follow accounts and
  share posts.
- **Actor**: an account in ActivityPub, here a writer or an organisation.
- **Inbox, outbox**: where an actor receives activities and where it
  publishes them.
- **WebFinger**: a lookup that turns `@writer@blogs.elixpo.com` into the
  writer's actor document.
- **Webmention**: a simple standard for one website to tell another that it
  linked to or replied to a page.
- **HTTP Signatures**: signing a web request with a key so the receiver can
  check who sent it.
- **JSON-LD**: the JSON format ActivityPub messages use.
- **Indexable**: a post that is public and may appear in search engines and
  feeds.
- **Moderation queue**: where new comments wait for approval.
- **Cloudflare Workers, D1, Queues**: Cloudflare's serverless code, database
  and message queue, which LixBlogs runs on.
- **Bot challenge**: a check Cloudflare shows to automated visitors, which
  can block other servers' requests.
- **CI**: tests that run automatically on every proposed change.
