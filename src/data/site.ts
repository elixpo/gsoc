/**
 * Site-wide facts. Change them here only, so every page stays consistent.
 */
export const SITE_URL = "https://gsoc.elixpo.com";
export const SITE_NAME = "Elixpo GSoC";

/** Launch gate. Read at build time; anything other than "true" keeps the site out of search engines. */
export const SITE_LAUNCHED = process.env.NEXT_PUBLIC_SITE_LAUNCHED === "true";

export const CONTACT_EMAIL = "gsoc@elixpo.com"; // TODO confirm the mailbox is live and monitored before launch.
export const GITHUB_ORG_URL = "https://github.com/elixpo";
export const DISCUSSIONS_URL = "https://github.com/orgs/elixpo/discussions";
/**
 * The single switch for the public channel. GitHub Discussions is the primary
 * public channel: introductions, one thread per idea and warm-up results.
 * Set to true once Discussions are enabled with those categories; every page
 * (contributor guide, warm-up, idea pages, FAQ, contact, footer) follows, and
 * scripts/check_site.py checks the wording against it. While false, the
 * programme email is the main channel and pages say Discussions opens soon.
 */
export const DISCUSSIONS_OPEN: boolean = true;
/** A thread in the org Discussions (source repository elixpo/elixpo). */
export const discussionUrl = (number: number) => `${DISCUSSIONS_URL}/${number}`;
/** The pinned starting threads, featured on the home page and the contributor guide. */
export const START_THREADS = [
  { number: 98, label: "Welcome", text: "How this space works and where to begin" },
  { number: 89, label: "Introduce yourself", text: "Say who you are and which idea interests you" },
  { number: 90, label: "Warm-up results", text: "Post what happened when you tried a warm-up" },
];
/** One Discussions thread per idea, by idea slug. scripts/check_site.py checks that every idea has one. */
export const IDEA_DISCUSSIONS: Record<string, number> = {
  "lixblogs-read-access-policy": 91,
  "accessible-lixsketch-canvas": 92,
  "lixsketch-agent-editing": 93,
  "crumb-sandbox": 94,
  "crumb-connector-contract": 95,
  "oreo-badge-simulator": 96,
  "falera-update-trust": 97,
  "lixblogs-markdown-converter": 111,
};
/** What Discussions is for, once open. */
const DISCUSSIONS_PURPOSE = "GitHub Discussions is where applicants introduce themselves, ask about the ideas and share warm-up results.";
const DISCUSSIONS_SOON = "GitHub Discussions for GSoC 2027 opens soon.";
/** Footer note, under the programme email. */
export const DISCUSSIONS_NOTE = DISCUSSIONS_OPEN ? DISCUSSIONS_PURPOSE : `${DISCUSSIONS_SOON} Until then, write to ${CONTACT_EMAIL}.`;
/** The same fact, for places that already give the email address. */
export const DISCUSSIONS_NOTE_SHORT = DISCUSSIONS_OPEN ? DISCUSSIONS_PURPOSE : DISCUSSIONS_SOON;
/** Label of the Discussions link in the footer. */
export const DISCUSSIONS_LINK_LABEL = DISCUSSIONS_OPEN ? "GitHub Discussions" : "GitHub Discussions (opens soon)";
const EMAIL_LINK = `[${CONTACT_EMAIL}](mailto:${CONTACT_EMAIL})`;
const DISCUSSIONS_LINK = `[GitHub Discussions](${DISCUSSIONS_URL})`;
/**
 * Channel wording for content/, written inline as `{{name}}` (src/lib/content.ts).
 * - `discussions`: the status sentence.
 * - `ask-channel`: where questions about an idea or the code go (a link).
 * - `write-to`: the same, as the start of a sentence.
 * - `warm-up-results`: where warm-up notes go, as the end of a sentence.
 */
export const CHANNEL_FACTS: Record<string, string> = {
  discussions: DISCUSSIONS_OPEN
    ? `[GitHub Discussions](${DISCUSSIONS_URL}) is where applicants introduce themselves, ask about the ideas and share warm-up results.`
    : `${DISCUSSIONS_SOON.replace(".", ";")} until then, email is the main channel.`,
  "ask-channel": DISCUSSIONS_OPEN ? DISCUSSIONS_LINK : EMAIL_LINK,
  "write-to": DISCUSSIONS_OPEN ? `Post in ${DISCUSSIONS_LINK}` : `Write to ${EMAIL_LINK}`,
  "warm-up-results": DISCUSSIONS_OPEN ? `post the notes in the idea's thread in ${DISCUSSIONS_LINK}` : `send the notes to ${EMAIL_LINK}`,
};
/**
 * Elixpo's Discord server, for quick help. null renders nothing.
 * Never the only or the primary channel: technical questions and decisions stay in Discussions.
 */
export const CHAT_URL: string | null = "https://discord.gg/j22vEqEy4b";
export const CHAT_LABEL = "Chat (Discord)";
export const CHAT_NOTE =
  "For quick help, with a channel per project and one for warm-ups; post a pull request in #review-requests when it is ready. The Code of Conduct applies. Technical questions and decisions go to GitHub Discussions so everyone can find them.";
/** Shown on /contact/, /warm-up/, /contributing/ and in the contributor guide with `<!-- shared: chat -->`; empty while CHAT_URL is null. */
export const CHAT_MARKDOWN = CHAT_URL ? `**${CHAT_LABEL}:** [join the server](${CHAT_URL}). ${CHAT_NOTE}` : "";
export const CODE_OF_CONDUCT_URL = "https://github.com/elixpo/elixpo/blob/main/CODE_OF_CONDUCT.md";
export const GSOC_TIMELINE_URL = "https://developers.google.com/open-source/gsoc/timeline";
export const GSOC_URL = "https://summerofcode.withgoogle.com/";
export const ELIXPO_URL = "https://elixpo.com";
/** The shared Elixpo GSoC logo (the mentor and mentee pandas), used everywhere on this site. */
export const ELIXPO_LOGO_URL = `${SITE_URL}/logo.png`;
/** Date the Elixpo GitHub organisation was created (content/pages/about.md). */
export const ELIXPO_FOUNDING_DATE = "2024-02-24";
/** Elixpo's MSME (Udyam) registration with the Government of India, and the public page to verify it. */
export const UDYAM_NUMBER = "UDYAM-WB-07-0152337";
export const UDYAM_VERIFY_URL = "https://udyamregistration.gov.in/Udyam_Verify.aspx";
// TODO: link the source repository (github.com/elixpo/gsoc) from the footer once it is public.

export const STATUS_BANNER =
  "Elixpo is applying to be a mentoring organisation for Google Summer of Code 2027. Organisation applications run 18 January – 2 February 2027, and Google publishes the accepted organisations on 18 February.";
/** Intended intake, stated at the top of the ideas list as Google's mentor guide asks. */
export const CAPACITY_STATEMENT = "In 2027 we plan to mentor one contributor, so every accepted contributor gets two mentors' full attention.";
/** The same plan, stated in the home hero. */
export const HOME_CAPACITY_SENTENCE = "In 2027 we plan to mentor one contributor, so every accepted contributor gets two mentors' full attention: a primary and a backup mentor on every project.";
/** Mentors on every idea: one primary, one backup. */
export const MENTORS_PER_IDEA = 2;
/** Contributors Elixpo plans to mentor in 2027. */
export const PLANNED_CONTRIBUTORS = 1;

/**
 * The credential strip under the home hero. Verified facts only, worded as in
 * elixpo/content/history.json (which wins on any conflict); each links to its
 * public record where one exists.
 */
export const HOME_CREDENTIALS = [
  {
    label: "Hacktoberfest 2024 & 2025",
    detail: "maintainer-led participation",
    href: "/about/#community-and-mentoring-record",
  },
  {
    label: "47 pull requests merged",
    detail: "Hacktoberfest 2025, from 24 GitHub accounts",
    href: "https://github.com/elixpo/elixpo_chapter/pulls?q=is%3Apr+is%3Amerged+label%3Ahacktoberfest+merged%3A2025-10-01..2025-10-31",
  },
  { label: "Organisation since 2024", detail: "github.com/elixpo", href: "https://github.com/elixpo" },
  { label: "Two mentors per idea", detail: "primary and backup", href: "/mentors/" },
] as const;
/** Required wherever the GSoC name or logo appears: shown in the footer of every page. */
export const GSOC_TRADEMARK_NOTICE =
  "Google Summer of Code and the GSoC logo are trademarks of Google LLC. Elixpo is applying as a mentoring organisation and is not affiliated with or endorsed by Google.";
/** Google's unmodified horizontal logo, downloaded from developers.google.com/open-source/gsoc/resources/downloads. */
export const GSOC_LOGO = { src: "/brand/gsoc/GSoC-Horizontal.png", width: 920, height: 147, alt: "Google Summer of Code logo" } as const;
export const RESPONSE_EXPECTATION = "Mentors aim to reply within 48 hours on weekdays.";
/** Label shown above the unmodified GSoC logo. */
export const GSOC_LOGO_LABEL = "Elixpo is applying to";

/**
 * Configuration and access: one source for the explanation shown on
 * /contributor-guide/, /operations/ and /faq/. Markdown pages include it with
 * the line `<!-- shared: configuration-and-access -->` (see src/lib/content.ts).
 * Elixpo keeps configuration encrypted with SOPS; there are no .env example files.
 */
export const CONFIG_ACCESS_HEADING = "Configuration and access";
export const CONFIG_ACCESS_ANCHOR = "/contributor-guide/#configuration-and-access";
export const CONFIG_ACCESS_MARKDOWN = [
  "- **Before acceptance.** The warm-up tasks and the core of every idea run locally without decrypting any Elixpo configuration. Local databases, fixtures and fake services stand in for real ones; features that need real services are skipped or mocked. The [warm-up page](/warm-up/) gives the commands for each project.",
  "- **Encrypted configuration.** Elixpo uses [SOPS](https://github.com/getsops/sops) to keep configuration encrypted in its repositories. Do not try to decrypt configuration or commit it. If setup asks you for a secret, report it as a setup issue in the repository.",
  "- **After acceptance.** The organisation administrators grant SOPS access scoped to what the project needs, for example integration tests or a staging environment, and revoke it when the programme ends. Never share keys. Access follows the [Code of Conduct](/code-of-conduct/) and the commitment on the [agreements page](/agreements/).",
].join("\n");
/**
 * Capacity and cover: one statement shown on /mentors/ and /operations/ with
 * the line `<!-- shared: capacity-and-cover -->` under a "Capacity and cover" heading.
 */
export const CAPACITY_COVER_HEADING = "Capacity and cover";
export const CAPACITY_COVER_MARKDOWN = [
  "- **February 2027.** Ayushman Bhattacharya, the lead organisation administrator, sits the GATE examination in February 2027. He is also a maintainer of [Pollinations](https://github.com/pollinations/pollinations) and a proposed mentor in its own application to Google Summer of Code 2027.",
  "- **Who covers.** During that period Vivek Yadav, organisation administrator, covers deadlines and communication with Google, and the backup mentor on each of Ayushman's ideas answers questions and reviews pull requests.",
  "- **Two mentors per contributor.** Every contributor has a primary and a backup mentor, so no project depends on one person.",
  "- **Backup mentors prepare.** Each backup mentor commits to ramping up in their idea's codebase before the programme starts: setting it up, reading the code the idea touches and reviewing pull requests there.",
].join("\n");
/** Short form for idea pages, next to the README link (followed by a link to CONFIG_ACCESS_ANCHOR). */
export const SETUP_NOTE = "Set up from the README; no private keys needed.";

/** Date the content was last reviewed; used for the sitemap. */
export const CONTENT_REVIEWED = "2026-11-22";

/**
 * Primary navigation in three groups, shown with a hairline spacer between
 * them, then Contact as a button at the end. "Codebases" is the /projects/
 * page (the route keeps its name so existing links work).
 * Every other page is listed in the header's "More" menu (MORE_GROUPS, derived
 * from SITE_MAP and LEGAL_PAGES), in the footer site map and in contextual links.
 */
export const NAV_GROUPS = [
  {
    label: "Explore",
    items: [
      { href: "/ideas/", label: "Ideas" },
      { href: "/projects/", label: "Codebases" },
      { href: "/mentors/", label: "Mentors" },
    ],
  },
  {
    label: "Apply",
    items: [
      { href: "/contributor-guide/", label: "Get involved" },
      { href: "/proposal/", label: "Proposal" },
      { href: "/timeline/", label: "Timeline" },
    ],
  },
  { label: "Help", items: [{ href: "/faq/", label: "FAQ" }] },
] as const;
export type NavItem = { readonly href: string; readonly label: string };
export const NAV: readonly NavItem[] = NAV_GROUPS.flatMap((group): readonly NavItem[] => group.items);
export const NAV_CONTACT = { href: "/contact/", label: "Contact" } as const;

/** Headings of the header's "More" menu, in display order. */
export const MORE_GROUP_LABELS = ["Apply", "About the programme", "Policies"] as const;
export type MoreGroup = (typeof MORE_GROUP_LABELS)[number];

/**
 * One page. `menu` is its group in the header's "More" menu and `short` its
 * label there; pages in the main navigation (and Home and Contact) need neither.
 */
export type SiteMapEntry = {
  readonly href: string;
  readonly label: string;
  readonly about: string;
  readonly menu?: MoreGroup;
  readonly short?: string;
};

/**
 * Every page, with a plain one-line description. Used for the footer site map
 * and the "What next?" block at the end of each page. Pages list their next
 * steps in their frontmatter (`next:`), by route.
 */
export const SITE_MAP: readonly SiteMapEntry[] = [
  { href: "/", label: "Home", about: "Elixpo's plans for Google Summer of Code 2027." },
  { href: "/ideas/", label: "Project ideas", about: "The eight project ideas, with size, difficulty and mentors." },
  { href: "/projects/", label: "Codebases", about: "The four codebases the ideas belong to." },
  { href: "/contributor-guide/", label: "Get involved", about: "How to prepare and apply, step by step." },
  { href: "/warm-up/", label: "Warm-up", menu: "Apply", about: "Set up each project without keys: commands, checks and known limitations." },
  { href: "/proposal/", label: "Proposal template", about: "The sections every proposal must contain." },
  { href: "/selection/", label: "Selection criteria", menu: "Apply", short: "How we select", about: "How mentors evaluate applications." },
  { href: "/ai-policy/", label: "AI policy", menu: "Apply", about: "Permitted use of AI tools, and what you must disclose." },
  { href: "/timeline/", label: "Timeline", about: "The official GSoC 2027 dates and what each stage means." },
  { href: "/mentors/", label: "Mentors", about: "Mentors, the organisation administrators and the programme coordinator." },
  { href: "/operations/", label: "How we run the programme", menu: "About the programme", short: "How we run it", about: "Weekly cadence, mentor cover, evaluations, escalation and what happens after the programme." },
  { href: "/faq/", label: "FAQ", about: "Answers to common questions." },
  { href: "/glossary/", label: "Glossary", menu: "About the programme", about: "Definitions of the terms used on this site." },
  { href: "/contact/", label: "Contact", about: "Public channels and the programme email address." },
  { href: "/agenda/", label: "Our agenda", menu: "About the programme", about: "Why Elixpo takes part, what it ships, how it decides and what it commits to contributors." },
  { href: "/why-elixpo/", label: "Why Elixpo for GSoC", menu: "About the programme", short: "Why Elixpo", about: "Short, evidence-linked answers for programme reviewers." },
  { href: "/about/", label: "About Elixpo", menu: "About the programme", about: "Elixpo's community and mentoring record, with sources." },
];

/**
 * Legal and community pages, in this order, in the footer of every page.
 * They are in the footer and the header's "More" menu, not the main navigation.
 */
export const LEGAL_PAGES: readonly SiteMapEntry[] = [
  { href: "/privacy/", label: "Privacy", menu: "Policies", about: "What this site and the programme do with personal information." },
  { href: "/terms/", label: "Terms of service", menu: "Policies", about: "Licences, trademarks and the terms for using this site." },
  { href: "/code-of-conduct/", label: "Code of Conduct", menu: "Policies", about: "How everyone in the programme is expected to behave, and how to report a concern." },
  { href: "/contributing/", label: "Contributing", menu: "Policies", about: "How to suggest ideas, fix this site and contribute to the projects." },
  { href: "/agreements/", label: "Agreements", menu: "About the programme", about: "The commitment every mentor and administrator signs, with signed copies as they are completed." },
];

/** Every page with its own entry: the site map, then the legal and community pages. */
export const ALL_PAGES: readonly SiteMapEntry[] = [...SITE_MAP, ...LEGAL_PAGES];

/**
 * The header's "More" menu: every page that is not in the main navigation
 * (nor Home or Contact), grouped by its `menu` field. A page without one
 * falls into the last group, so no page is ever left out of the header.
 */
const OUTSIDE_MORE = new Set<string>(["/", NAV_CONTACT.href, ...NAV.map((item) => item.href)]);
export const MORE_GROUPS = MORE_GROUP_LABELS.map((label) => ({
  label,
  items: ALL_PAGES.filter((page) => !OUTSIDE_MORE.has(page.href))
    .filter((page) => (page.menu ?? MORE_GROUP_LABELS[MORE_GROUP_LABELS.length - 1]) === label)
    .map((page) => ({ href: page.href, label: page.short ?? page.label })),
})).filter((group) => group.items.length > 0);
export const MORE_ROUTES: readonly string[] = MORE_GROUPS.flatMap((group) => group.items.map((item) => item.href));

export function siteMapEntry(href: string): SiteMapEntry {
  const entry = ALL_PAGES.find((item) => item.href === href);
  if (!entry) throw new Error(`Unknown page "${href}". Add it to SITE_MAP in src/data/site.ts.`);
  return entry;
}
