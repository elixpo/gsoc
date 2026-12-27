"""Validate the exported GSoC site: crawl metadata, launch gate, links and content consistency.

Usage: python3 scripts/check_site.py out [--launched | --not-launched]

Without a flag, the expected gate state is read from NEXT_PUBLIC_SITE_LAUNCHED,
matching how the site itself is built.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import struct
import sys
from datetime import datetime, timezone
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

SITE_URL = "https://gsoc.elixpo.com"
SITEMAP_NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
STATIC_ROUTES = ["/", "/ideas/", "/projects/", "/mentors/", "/operations/", "/contributor-guide/", "/warm-up/", "/proposal/", "/selection/", "/ai-policy/", "/timeline/", "/faq/", "/glossary/", "/contact/", "/agenda/", "/why-elixpo/", "/about/",
                 "/privacy/", "/terms/", "/code-of-conduct/", "/contributing/", "/agreements/"]
# Footer legal and community row (src/data/site.ts LEGAL_PAGES), exactly in this order, on every page.
LEGAL_ROUTES = ["/privacy/", "/terms/", "/code-of-conduct/", "/contributing/", "/agreements/"]
LEGAL_LABELS = ["Privacy", "Terms of service", "Code of Conduct", "Contributing", "Agreements"]
SIZES = {90, 175, 350}
DIFFICULTIES = {"Easy", "Intermediate", "Hard"}
STATUS_BANNER = (
    "Elixpo is applying to be a mentoring organisation for Google Summer of Code 2027. "
    "Organisation applications run 18 January – 2 February 2027, and Google publishes the accepted organisations on 18 February."
)
CAPACITY = "In 2027 we plan to mentor two contributors, so every accepted contributor gets two mentors' full attention."
HOME_CAPACITY = "In 2027 we plan to mentor two contributors, so every accepted contributor gets two mentors' full attention: a primary and a backup mentor on every project."
# Home hero stats row: numerals and labels, in order (src/app/page.tsx).
HOME_STATS = [("2", "contributors planned for 2027"), ("6", "project ideas"), ("2", "mentors on every idea"), ("4", "codebases")]
# Credential strip under the home hero: verified facts from elixpo/content/history.json.
HOME_CREDENTIALS = [("Hacktoberfest 2024 & 2025", "maintainer-led participation"),
                    ("47 pull requests merged", "Hacktoberfest 2025, from 24 GitHub accounts"),
                    ("Organisation since 2024", "github.com/elixpo"),
                    ("Two mentors per idea", "primary and backup")]
# Analytics, tracking and cookie code. If any appears in the build, /privacy/ must not deny it.
TRACKING_PATTERNS = [re.compile(p, re.I) for p in (
    r"googletagmanager\.com", r"google-analytics\.com", r"\bgtag\(", r"plausible\.io", r"cloudflareinsights\.com",
    r"umami\.(is|js)", r"posthog", r"mixpanel", r"hotjar", r"segment\.(com|io)", r"matomo", r"clarity\.ms",
    r"document\.cookie\s*=", r"\blocalStorage\.setItem", r"\bsessionStorage\.setItem")]
PRIVACY_DENIALS = {
    "cookies": re.compile(r"does not set cookies|no cookies", re.I),
    "analytics": re.compile(r"no analytics|contains no analytics", re.I),
}
PRIVACY_EFFECTIVE = "Effective date: 29 October 2026."
# Google's brand rules: the trademark notice appears in the footer of every page.
DISCLAIMER = (
    "Google Summer of Code and the GSoC logo are trademarks of Google LLC. Elixpo is applying as a "
    "mentoring organisation and is not affiliated with or endorsed by Google."
)
GSOC_LOGO_SRC = "/brand/gsoc/GSoC-Horizontal.png"
GSOC_LOGO_ALT = "Google Summer of Code logo"
GSOC_LOGO_LABEL = "Elixpo is applying to"
GSOC_BRAND_FILES = ["GSoC-Horizontal.svg", "GSoC-Horizontal.png", "GSoC-Vertical.svg", "GSoC-Vertical.png", "GSoC-icon-192.png"]
# Evidence for the history on /about/ (from elixpo/content/history.json). Each must be linked.
HISTORY_EVIDENCE = [
    "https://github.com/elixpo/octabit",
    "https://github.com/elixpo",
    "https://github.com/elixpo/elixpo_chapter/pulls?q=is%3Apr+is%3Amerged+label%3Ahacktoberfest+merged%3A2024-10-01..2024-10-31",
    "https://github.com/elixpo/elixpo_chapter/pulls?q=is%3Apr+is%3Amerged+label%3Ahacktoberfest+merged%3A2025-10-01..2025-10-31",
    "https://github.com/orgs/elixpo/repositories",
    "https://elixpo.com/partnerships",
]
CONTACT = "gsoc@elixpo.com"
# GitHub Discussions is the primary public channel, behind one switch (src/data/site.ts DISCUSSIONS_OPEN).
# While it is false, pages say it opens soon; once true, they point applicants to it. Wording is checked against the switch.
def discussions_open() -> bool:
    match = re.search(r"export const DISCUSSIONS_OPEN(?:: boolean)? = (true|false);", Path("src/data/site.ts").read_text(encoding="utf-8"))
    assert match, "Could not read DISCUSSIONS_OPEN from src/data/site.ts"
    return match.group(1) == "true"


def chat_url() -> str | None:
    match = re.search(r"export const CHAT_URL: string \| null = (null|\"([^\"]+)\");", Path("src/data/site.ts").read_text(encoding="utf-8"))
    assert match, "Could not read CHAT_URL from src/data/site.ts"
    return match.group(2)


DISCUSSIONS_URL = "https://github.com/orgs/elixpo/discussions"
DISCUSSIONS_NOTE_CLOSED = "GitHub Discussions for GSoC 2027 opens soon."
DISCUSSIONS_NOTE_OPEN = "GitHub Discussions is where applicants introduce themselves, ask about the ideas and share warm-up results."
# Pages that name the public channel; each must carry the wording that matches the switch.
DISCUSSIONS_ROUTES = ["/contributor-guide/", "/warm-up/", "/faq/", "/contact/"]
CHAT_LABEL = "Chat (Discord)"
CHAT_NOTE = "For quick help, with a channel per project and one for warm-ups; post a pull request in #review-requests when it is ready. The Code of Conduct applies. Technical questions and decisions go to GitHub Discussions so everyone can find them."
CHAT_ROUTES = ["/contact/", "/contributor-guide/"]
# Wording that ties Discussions to Google's announcement; never used.
DISCUSSIONS_WAITING = [re.compile(r"Discussions[^.]{0,80}\b(once|when|after) Google announces", re.I), re.compile(r"opens with the 2027 dates", re.I)]
# Wording that presents Discussions as open now; checked in page text while the switch is false.
DISCUSSIONS_AS_OPEN = [
    re.compile(r"\b(ask|post|discuss|share|introduce yourself|open a discussion)\b[^.]{0,60}\bin (GitHub )?Discussions\b", re.I),
    re.compile(r"Ask in GitHub Discussions", re.I),
]
# Claims the site must never make, and links it must not contain yet.
FORBIDDEN_TEXT = [
    re.compile(r"\bElixpo (is|has been|was) (accepted|selected)\b", re.I),
    re.compile(r"\b(an|our|is an?) accepted (mentoring )?organi[sz]ation\b", re.I),
    re.compile(r"\bElixpo (is|has been) (participating|taking part) in\b", re.I),
    re.compile(r"\d+\+ (contributors|projects|users|mentors)", re.I),
    re.compile(r"\bElixpo\s*[×xX]\s*(GSoC|Google)", re.I),
    re.compile(r"\b(GSoC|Google Summer of Code|Google)( 2027)? partner", re.I),
    re.compile(r"\bglobal community\b", re.I),
]
# Self-deprecating framing the site no longer uses, checked in the raw HTML (text, metadata and JSON-LD).
FORBIDDEN_FRAMING = [
    re.compile(r"first[- ]time", re.I),
    re.compile(r"\bnew (mentoring )?organi[sz]ation\b", re.I),
    re.compile(r"\bnot (yet )?(mentored|taken part|participated) in\b", re.I),
    re.compile(r"\bpreparing to apply\b", re.I),
]
FORBIDDEN_LINKS = [re.compile(r"github\.com/elixpo/gsoc(?![\w.-])")]
# Main navigation (src/data/site.ts NAV_GROUPS), exactly in this order, in three groups
# (Ideas, Codebases, Mentors | Get involved, Proposal, Timeline | FAQ), then a fourth group with the
# "More" menu and Contact last, as a button. The order is checked outside the More panel.
# Each of these pages must mark its own link with aria-current="page".
NAV_ROUTES = ["/ideas/", "/projects/", "/mentors/", "/contributor-guide/", "/proposal/", "/timeline/", "/faq/", "/contact/"]
NAV_LABELS = ["Ideas", "Codebases", "Mentors", "Get involved", "Proposal", "Timeline", "FAQ", "Contact"]
NAV_GROUP_COUNT = 4
# Pages without a TL;DR (src/lib/content.ts TLDR_EXEMPT): the timeline is only the timeline and a call to action.
TLDR_EXEMPT = ["/timeline/"]
# Inner pages without a hero card: the timeline is only the dated timeline and a call to action.
HERO_CARD_EXEMPT = ["/timeline/"]
NOT_IN_NAV = ["/selection/", "/ai-policy/", "/glossary/", "/agenda/", "/about/", "/operations/", "/why-elixpo/", "/warm-up/"]
# The four codebases on /projects/ (content/projects/*.md).
PROJECT_REPOS = ["blogs.elixpo", "sketch.elixpo", "crumb.elixpo", "falera"]
IDEA_SECTIONS = ["Description", "Expected outcomes", "Stretch goals", "Out of scope", "How success is measured", "Milestones", "Material",
                 "Warm-up tasks", "Skills, size and mentors", "Terms used on this page"]
GSOC_TIMELINE_URL = "https://developers.google.com/open-source/gsoc/timeline"
GSOC_URL = "https://summerofcode.withgoogle.com/"
# Configuration and access (src/data/site.ts CONFIG_ACCESS_MARKDOWN): Elixpo keeps configuration encrypted with SOPS,
# applicants set up without keys, accepted contributors get scoped access. Shown on these pages.
CONFIG_ACCESS_ROUTES = ["/contributor-guide/", "/operations/", "/faq/"]
CONFIG_ACCESS_TEXT = [
    "The warm-up tasks and the core of every idea run locally without decrypting any Elixpo configuration.",
    "to keep configuration encrypted in its repositories. Do not try to decrypt configuration or commit it. "
    "If setup asks you for a secret, report it as a setup issue in the repository.",
    "The organisation administrators grant SOPS access scoped to what the project needs, for example integration tests "
    "or a staging environment, and revoke it when the programme ends. Never share keys.",
]
# Published principle on the home page; it stays true under SOPS.
NO_KEYS_PRINCIPLE = "set up locally without private Elixpo credentials"
# Sections a page must keep, by heading id (content/pages/*.md).
REQUIRED_SECTIONS = {
    "/contributor-guide/": ["why-contribute-to-elixpo", "what-each-project-is-for", "step-by-step", "configuration-and-access", "what-we-expect-from-you",
                            "what-you-can-expect-from-us", "communication-channels"],
    "/agenda/": ["what-elixpo-is", "what-we-want-google-summer-of-code-to-achieve", "what-we-ship-in-public",
                 "how-we-decide-what-to-approve", "money-and-commercial-interests", "care-for-contributors"],
    "/warm-up/": ["our-warm-up-policy", "lixblogs", "lixsketch", "crumb", "falera", "common-problems", "where-to-ask"],
    "/operations/": ["who-does-what", "the-programme-phase-by-phase", "communication", "mentor-operations", "configuration-and-access", "evaluations",
                     "escalation-and-conduct", "after-the-programme", "what-we-publish", "what-this-is-based-on"],
}
# How we run the programme: linked from these pages, and pointing to Google's rules and support address.
# Why Elixpo: each answer links its evidence; these must stay.
WHY_ELIXPO_LINKS = ["https://github.com/orgs/elixpo/repositories", "/projects/", "/mentors/", "/ideas/", "/contributor-guide/", "/selection/",
                    "/operations/", "/ai-policy/", "/agenda/#money-and-commercial-interests", "/about/#mentoring-experience", "/agreements/",
                    "mailto:gsoc@elixpo.com", HISTORY_EVIDENCE[3]]
OPERATIONS_LINKED_FROM = ["/mentors/", "/contributor-guide/", "/agenda/"]
OPERATIONS_LINKS = [GSOC_TIMELINE_URL, "https://developers.google.com/open-source/gsoc/help/responsibilities",
                    "https://summerofcode.withgoogle.com/rules", "mailto:gsoc-support@google.com", "/code-of-conduct/", "/agreements/"]
# Commitment status (src/data/agreements.ts COMMITMENT_STATUS_TEXT), shown on these pages.
COMMITMENT_PENDING = "Each organiser and mentor will sign the commitment by January 2027; signed copies appear on the agreements page as they are completed."
COMMITMENT_SIGNED = "Every organiser and mentor has signed the commitment; the signed copies are on the agreements page."
COMMITMENT_ROUTES = ["/why-elixpo/", "/mentors/", "/agreements/", "/operations/", "/contributor-guide/"]
COMMITMENT_OVERCLAIMS = [
    re.compile(r"\bsigns? (a|the) public commitment, published\b", re.I),
    re.compile(r"\bcommitments? (are |is )?published on the agreements page\b", re.I),
    re.compile(r"\bsigns? the commitments published\b", re.I),
    re.compile(r"\bscans are published here\.", re.I),
]
# Claims about money the evidence does not support (some hosted services have paid plans).
FORBIDDEN_COMMERCIAL = [
    re.compile(r"\bnothing (here |in elixpo )?is commercial\b", re.I),
    re.compile(r"\bElixpo (has|offers) no paid\b", re.I),
    re.compile(r"\b(every|all) (Elixpo )?(tools?|services?) (is|are) free\b", re.I),
]
TIMELINE_PHASES = ["Organisations apply", "Organisations are announced", "Contributors apply", "Community bonding", "Coding", "Evaluations"]
NUMBER_WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.meta: dict[str, list[str]] = {}
        self.links: dict[str, str] = {}
        self.hrefs: list[str] = []
        self.srcs: list[str] = []
        self.ids: set[str] = set()
        self.lang = ""
        self.title = ""
        self.h1 = 0
        self.json_ld: list[str] = []
        self.imgs_without_alt = 0
        self._in_title = False
        self._in_json = False
        self._in_script = False
        self._text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        if a.get("id"):
            self.ids.add(a["id"] or "")
        if tag == "html":
            self.lang = a.get("lang") or ""
        elif tag == "meta":
            key = a.get("name") or a.get("property")
            if key:
                self.meta.setdefault(key, []).append(a.get("content") or "")
        elif tag == "link" and a.get("rel"):
            self.links[a["rel"] or ""] = a.get("href") or ""
        elif tag == "title":
            self._in_title = True
        elif tag == "h1":
            self.h1 += 1
        elif tag == "a" and a.get("href"):
            self.hrefs.append(a["href"] or "")
        elif tag == "img":
            self.srcs.append(a.get("src") or "")
            if "alt" not in a:
                self.imgs_without_alt += 1
        elif tag == "script":
            self._in_script = True
            self._in_json = a.get("type") == "application/ld+json"

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        elif tag == "script":
            self._in_script = self._in_json = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data
        if self._in_json:
            self.json_ld.append(data)
        elif not self._in_script:
            self._text.append(data)

    @property
    def text(self) -> str:
        return re.sub(r"\s+", " ", html.unescape(" ".join(self._text)))


def first(meta: dict[str, list[str]], name: str) -> str:
    return meta.get(name, [""])[0]


def frontmatter(path: Path) -> dict[str, object]:
    source = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", source, re.S)
    assert match, f"{path}: no frontmatter"
    data: dict[str, object] = {}
    key = None
    for line in match.group(1).splitlines():
        item = re.match(r"^\s+-\s+(.*)$", line)
        if item and key:
            data[key].append(item.group(1).strip('"'))  # type: ignore[union-attr]
            continue
        pair = re.match(r"^([\w-]+):\s*(.*)$", line)
        if pair:
            key, value = pair.group(1), pair.group(2).strip()
            data[key] = [] if value in ("", "[]") else value.strip('"')
    return data


def people() -> dict[str, dict[str, object]]:
    source = Path("src/data/people.ts").read_text(encoding="utf-8")
    result = {}
    for block in re.findall(r"\{\s*name:(.*?)\n  \}", source, re.S):
        name = re.search(r'^\s*"([^"]+)"', block).group(1)  # type: ignore[union-attr]
        github = re.search(r'github: "([^"]+)"', block).group(1)  # type: ignore[union-attr]
        mentor = "isMentor: true" in block
        result[github] = {"name": name, "mentor": mentor}
    assert result, "Could not read src/data/people.ts"
    return result


def site_pages() -> list[str]:
    """Every route in SITE_MAP and LEGAL_PAGES (src/data/site.ts), in order."""
    source = Path("src/data/site.ts").read_text(encoding="utf-8")
    routes = []
    for name in ("SITE_MAP", "LEGAL_PAGES"):
        block = re.search(rf"export const {name}\b[^=]*= \[(.*?)\n\];", source, re.S)
        assert block, f"Could not read {name} from src/data/site.ts"
        routes += re.findall(r'\{ href: "([^"]+)"', block.group(1))
    assert routes, "Could not read the page list from src/data/site.ts"
    return routes


def png_size(path: Path) -> tuple[int, int]:
    header = path.read_bytes()[:24]
    assert header[1:4] == b"PNG" and header[12:16] == b"IHDR", f"{path} is not a PNG file"
    return struct.unpack(">II", header[16:24])


def route_file(site: Path, route: str) -> Path:
    return site / route.lstrip("/") / "index.html" if route.endswith("/") else site / route.lstrip("/")


def check_site(site: Path, launched: bool) -> list[str]:
    errors: list[str] = []

    def expect(condition: bool, message: str) -> None:
        if not condition:
            errors.append(message)

    open_discussions = discussions_open()
    chat = chat_url()

    team = people()
    mentors = {handle: info for handle, info in team.items() if info["mentor"]}
    ideas = [frontmatter(path) for path in sorted(Path("content/ideas").glob("*.md")) if path.name != "README.md"]
    ideas.sort(key=lambda idea: int(str(idea["order"])))
    idea_routes = [f"/ideas/{idea['slug']}/" for idea in ideas]
    # Participating projects (content/projects/*.md): product site and elixpo.com page, linked from /projects/ and each idea
    projects = [frontmatter(path) for path in sorted(Path("content/projects").glob("*.md"))]
    project_of = {str(project["repository"]): project for project in projects}
    routes = STATIC_ROUTES + idea_routes
    pages = site_pages()
    expect(sorted(pages) == sorted(STATIC_ROUTES), f"STATIC_ROUTES and src/data/site.ts disagree. Missing here: {sorted(set(pages) - set(STATIC_ROUTES))}; "
           f"missing in site.ts: {sorted(set(STATIC_ROUTES) - set(pages))}")
    # Pages listed in the header's "More" menu: every page except Home and the main navigation (incl. Contact)
    more_routes = {page for page in pages if page != "/" and page not in NAV_ROUTES}

    # Launch gate: robots.txt
    robots = (site / "robots.txt").read_text(encoding="utf-8").casefold()
    expect("user-agent: *" in robots, "robots.txt has no wildcard user-agent")
    if launched:
        expect("allow: /" in robots and "disallow: /" not in robots, "robots.txt should allow crawling when launched")
        expect(f"sitemap: {SITE_URL}/sitemap.xml" in robots, "robots.txt omits the sitemap when launched")
    else:
        expect("disallow: /" in robots, "robots.txt must disallow everything before launch")
        expect("sitemap:" not in robots, "robots.txt must not advertise the sitemap before launch")

    # Sitemap
    sitemap = ET.parse(site / "sitemap.xml")
    urls = {node.text for node in sitemap.findall(f"{SITEMAP_NS}url/{SITEMAP_NS}loc") if node.text}
    expected_urls = {f"{SITE_URL}{route}" for route in routes}
    expect(urls == expected_urls, f"Sitemap mismatch. Missing: {sorted(expected_urls - urls)}; extra: {sorted(urls - expected_urls)}")
    for route in pages + idea_routes:
        expect(f"{SITE_URL}{route}" in urls, f"sitemap.xml omits {route} (listed in src/data/site.ts or content/ideas)")

    # Idea content rules
    for idea in ideas:
        expect("env_example" not in idea, f"{idea['slug']}: remove env_example; configuration is encrypted with SOPS, not .env.example files")
        expect(int(str(idea["size_hours"])) in SIZES, f"{idea['slug']}: size must be 90 or 175")
        expect(idea["difficulty"] in DIFFICULTIES, f"{idea['slug']}: unknown difficulty {idea['difficulty']}")
        issues = idea.get("related_issues") or []
        expect(isinstance(issues, list) and len(issues) >= 1, f"{idea['slug']}: link at least one real issue in related_issues (the idea's discovery issue)")
        for role in ("primary_mentor", "backup_mentor"):
            expect(idea[role] in mentors, f"{idea['slug']}: {role} {idea[role]} is not a mentor in src/data/people.ts")

    parsed: dict[str, PageParser] = {}
    raw: dict[str, str] = {}
    for route in routes + ["/404.html"]:
        path = route_file(site, route)
        if not path.is_file():
            errors.append(f"Missing page for {route}: {path}")
            continue
        source = path.read_text(encoding="utf-8")
        page = PageParser()
        page.feed(source)
        parsed[route] = page
        raw[route] = source
        canonical = f"{SITE_URL}{route}"
        robots_meta = ", ".join(page.meta.get("robots", []))

        expect(page.lang == "en", f"{route}: <html lang> is not en")
        expect(page.h1 == 1, f"{route}: expected exactly one <h1>, found {page.h1}")
        expect('href="#main"' in path.read_text(encoding="utf-8") and "main" in page.ids, f"{route}: missing skip link target")
        expect(page.imgs_without_alt == 0, f"{route}: image without alt attribute")
        expect(STATUS_BANNER in page.text, f"{route}: status banner missing")
        expect(DISCLAIMER in page.text and CONTACT in page.text, f"{route}: footer disclaimer or contact missing")
        expect(".env.example" not in source, f"{route}: mentions .env.example; Elixpo keeps configuration encrypted with SOPS")
        for pattern in FORBIDDEN_TEXT:
            expect(not pattern.search(page.text), f"{route}: forbidden claim matches {pattern.pattern!r}")
        for pattern in FORBIDDEN_FRAMING:
            expect(not pattern.search(html.unescape(source)), f"{route}: framing the site no longer uses matches {pattern.pattern!r}")
        for href in page.hrefs:
            for pattern in FORBIDDEN_LINKS:
                expect(not pattern.search(href), f"{route}: link to a private repository: {href}")

        types = set()
        for block in page.json_ld:
            try:
                data = json.loads(block)
            except json.JSONDecodeError as error:
                errors.append(f"{route}: invalid JSON-LD: {error}")
                continue
            types.add(data.get("@type"))
            if data.get("@type") == "Organization":
                expect(data.get("url") == "https://elixpo.com" and bool(data.get("logo")) and data.get("foundingDate") == "2024-02-24"
                       and "https://github.com/elixpo" in data.get("sameAs", [])
                       and any(point.get("email") == CONTACT for point in data.get("contactPoint", [])),
                       f"{route}: Organization JSON-LD lacks url, logo, sameAs, foundingDate or contactPoint email")
        expect("Organization" in types, f"{route}: Organization JSON-LD missing")
        expect("WebSite" in types, f"{route}: WebSite JSON-LD missing")
        footer_html = re.search(r"<footer.*?</footer>", source, re.S)
        expect(bool(footer_html) and DISCLAIMER in html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", footer_html.group(0)))),
               f"{route}: GSoC trademark notice missing from the footer")
        legal = re.search(r'<nav[^>]*aria-labelledby="footer-legal-heading".*?</nav>', footer_html.group(0) if footer_html else "", re.S)
        legal_links = re.findall(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', legal.group(0) if legal else "", re.S)
        expect([href for href, _ in legal_links] == LEGAL_ROUTES and [html.unescape(re.sub(r"<[^>]+>", "", label)).strip() for _, label in legal_links] == LEGAL_LABELS,
               f"{route}: footer legal links are {legal_links}, expected {list(zip(LEGAL_ROUTES, LEGAL_LABELS))}")
        footer_source = footer_html.group(0) if footer_html else ""
        footer_text = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", footer_source)))
        expect(f'href="mailto:{CONTACT}"' in footer_source, f"{route}: footer lacks the mailto:{CONTACT} link")
        for pattern in DISCUSSIONS_WAITING:
            expect(not pattern.search(page.text), f"{route}: ties GitHub Discussions to Google's announcement ({pattern.pattern!r}); say it opens soon")
        if open_discussions:
            expect(DISCUSSIONS_NOTE_OPEN in footer_text and f'href="{DISCUSSIONS_URL}"' in footer_source,
                   f"{route}: footer must point applicants to GitHub Discussions (DISCUSSIONS_OPEN is true)")
            expect(DISCUSSIONS_NOTE_CLOSED not in page.text and "opens soon" not in page.text,
                   f"{route}: says GitHub Discussions opens soon, but DISCUSSIONS_OPEN is true")
        else:
            expect(DISCUSSIONS_NOTE_CLOSED in footer_text, f"{route}: footer lacks the note that GitHub Discussions opens soon")
            for pattern in DISCUSSIONS_AS_OPEN:
                expect(not pattern.search(page.text), f"{route}: presents GitHub Discussions as open now ({pattern.pattern!r})")
        if chat:
            expect(f'href="{html.escape(chat)}"' in footer_source and CHAT_LABEL in footer_text and CHAT_NOTE in footer_text,
                   f"{route}: footer lacks the Discord link and its note")
        else:
            expect("Discord" not in page.text, f"{route}: mentions Discord, but CHAT_URL is null")

        if route == "/404.html":
            expect("noindex" in robots_meta, "404 page must be noindex")
            continue

        expect(bool(page.title.strip()), f"{route}: missing <title>")
        title = page.title.strip()
        expect(len(title) <= 60, f"{route}: title is {len(title)} characters; keep it to 60 or fewer")
        if route != "/" and not route.startswith("/ideas/"):
            expect(title.endswith("· Elixpo GSoC"), f"{route}: title does not use the site template: {page.title!r}")
        description = first(page.meta, "description") or ""
        expect(70 <= len(description) <= 160, f"{route}: description is {len(description)} characters; keep it between 70 and 160")
        expect(page.links.get("canonical") == canonical, f"{route}: canonical is {page.links.get('canonical')!r}, expected {canonical}")
        expect(bool(first(page.meta, "description")), f"{route}: missing description")
        expect(first(page.meta, "og:url") == canonical, f"{route}: og:url is {first(page.meta, 'og:url')!r}")
        expect(first(page.meta, "twitter:card") == "summary_large_image", f"{route}: missing large Twitter card")
        image = first(page.meta, "og:image")
        image_file = site / image.removeprefix(SITE_URL).lstrip("/")
        expect(image.startswith(SITE_URL) and image_file.is_file(), f"{route}: og:image not exported: {image!r}")
        if image_file.is_file():
            declared = (first(page.meta, "og:image:width"), first(page.meta, "og:image:height"))
            actual = png_size(image_file)
            expect(declared == (str(actual[0]), str(actual[1])), f"{route}: og:image declares {declared[0]}x{declared[1]} but {image_file.name} is {actual[0]}x{actual[1]}")
        expect("/brand/gsoc/" not in image and "/brand/gsoc/" not in first(page.meta, "twitter:image"), f"{route}: the GSoC logo must not be used as a social card")
        expect(bool(first(page.meta, "twitter:title")) and bool(first(page.meta, "twitter:description")) and bool(first(page.meta, "twitter:image")), f"{route}: Twitter title, description or image missing")
        expect(bool(first(page.meta, "og:title")) and bool(first(page.meta, "og:description")), f"{route}: Open Graph title or description missing")
        expect(bool(first(page.meta, "theme-color")), f"{route}: theme-color missing")
        for rel in ("icon", "apple-touch-icon", "manifest"):
            expect(bool(page.links.get(rel)), f"{route}: <link rel={rel}> missing")
            expect("/brand/gsoc/" not in page.links.get(rel, ""), f"{route}: the GSoC logo must not be used as {rel}")
        verification = os.environ.get("NEXT_PUBLIC_GOOGLE_SITE_VERIFICATION", "").strip()
        if verification:
            expect(first(page.meta, "google-site-verification") == verification, f"{route}: Google site verification meta missing")
        else:
            expect("google-site-verification" not in page.meta, f"{route}: Google site verification meta present without NEXT_PUBLIC_GOOGLE_SITE_VERIFICATION")
        if route != "/":
            expect("BreadcrumbList" in types, f"{route}: BreadcrumbList JSON-LD missing")
        if launched:
            expect("noindex" not in robots_meta and "index" in robots_meta, f"{route}: should be indexable when launched (robots={robots_meta!r})")
        else:
            expect(robots_meta == "noindex, nofollow", f"{route}: must be noindex, nofollow before launch (robots={robots_meta!r})")

        if route == "/ideas/":
            expect("ItemList" in types, "/ideas/: ItemList JSON-LD missing")
        if route in idea_routes:
            expect("BreadcrumbList" in types, f"{route}: BreadcrumbList JSON-LD missing")
        if route in ("/faq/", "/why-elixpo/"):
            expect("FAQPage" in types, f"{route}: FAQPage JSON-LD missing")
        if route == "/about/":
            expect("AboutPage" in types, "/about/: AboutPage JSON-LD missing")
        if route == "/projects/":
            expect("CollectionPage" in types, "/projects/: CollectionPage JSON-LD missing")
            for block in page.json_ld:
                data = json.loads(block)
                if data.get("@type") == "CollectionPage":
                    items = [entry.get("item", {}) for entry in data.get("mainEntity", {}).get("itemListElement", [])]
                    repos = [item.get("codeRepository") for item in items if item.get("@type") == "SoftwareSourceCode" and item.get("programmingLanguage")]
                    expect(repos == [f"https://github.com/elixpo/{repo}" for repo in PROJECT_REPOS],
                           f"/projects/: SoftwareSourceCode items with codeRepository and programmingLanguage are {repos}")

    # Required sections and links to the agenda
    for route, ids in REQUIRED_SECTIONS.items():
        source = raw.get(route, "")
        for section in ids:
            expect(f'id="{section}"' in source, f"{route}: section #{section} missing")
    if "/contributor-guide/" in raw:
        expect('href="/agenda/"' in raw["/contributor-guide/"], "/contributor-guide/: does not link to /agenda/")
    if "/" in raw:
        expect('href="/agenda/"' in raw["/"] and "Read our agenda" in parsed["/"].text, "/: 'Read our agenda' link missing")
    if "/" in raw:
        actions = re.search(r'<div class="actions">(.*?)</div>', raw["/"], re.S)
        expect(bool(actions) and re.findall(r'href="([^"]+)"', actions.group(1) if actions else "")[-1:] == ["/why-elixpo/"]
               and "Why Elixpo for GSoC" in (actions.group(1) if actions else ""), "/: hero action 'Why Elixpo for GSoC' missing or not last")
    if "/why-elixpo/" in raw:
        source = raw["/why-elixpo/"]
        for target in WHY_ELIXPO_LINKS:
            expect(f'href="{target}"' in source, f"/why-elixpo/: evidence link missing: {target}")
        expect(len(re.findall(r'<h2 id="q-\d+">', source)) >= 10, "/why-elixpo/: fewer than ten questions")
    for route in OPERATIONS_LINKED_FROM:
        if route in raw:
            body = re.search(r"<main.*?</main>", raw[route], re.S)
            expect(bool(body and 'href="/operations/"' in body.group(0)), f"{route}: does not link to /operations/")
    if "/operations/" in raw:
        source, text = raw["/operations/"], parsed["/operations/"].text
        for target in OPERATIONS_LINKS:
            expect(f'href="{target}"' in source, f"/operations/: link missing: {target}")
        expect("Weekly progress report template" in text and re.search(r"<pre><code[^>]*>Week N", source) is not None,
               "/operations/: weekly progress report template missing")
    for route, page in parsed.items():
        for pattern in FORBIDDEN_COMMERCIAL:
            expect(not pattern.search(page.text), f"{route}: unsupported claim about money matches {pattern.pattern!r}")

    # Navigation: "What next?" block, footer site map, current page in the main nav
    for route in routes:
        source, page = raw.get(route), parsed.get(route)
        if not source or not page:
            continue
        # TL;DR row near the top of every page except /timeline/: a mono label and 3-6 numbered points
        # (content/**/*.md `tldr:`); the last point links back to the project ideas.
        tldr = re.search(r'<aside class="content tldr-wrap"[^>]*>\s*<div class="tldr">\s*<p class="tldr-label">TL;DR</p>\s*<ol>(.*?)</ol>', source, re.S)
        # Hero card (src/components/HeroCards.tsx) on every inner page except /timeline/; the home page keeps its own panel
        if route != "/":
            hero_header = re.search(r'<header class="[^"]*hero-card[^"]*".*?</header>', source, re.S)
            has_card = bool(hero_header and '<aside class="hero-panel hero-facts"' in hero_header.group(0))
            if route in HERO_CARD_EXEMPT:
                expect(not has_card, f"{route}: this page must not have a hero card")
            else:
                expect(has_card, f"{route}: hero card missing from the page hero")
        if route in TLDR_EXEMPT:
            expect('class="content tldr-wrap"' not in source, f"{route}: this page must not have a TL;DR")
        else:
            items = re.findall(r"<li>(.*?)</li>", tldr.group(1), re.S) if tldr else []
            expect(bool(tldr) and 3 <= len(items) <= 6, f"{route}: TL;DR row missing, not an ordered list, or not 3-6 items (found {len(items)})")
            if items:
                back = 'href="#' if route == "/ideas/" else 'href="/ideas/'
                expect(back in items[-1], f"{route}: the last TL;DR point must link to the project idea(s)")
            if tldr:
                expect(source.index(tldr.group(0)) < source.find('id="what-next"'), f"{route}: TL;DR row must come before the 'Next steps' block")
        expect('id="what-next"' in source and "Next steps" in page.text, f"{route}: 'Next steps' block missing")
        what_next = re.search(r'<nav[^>]*class="what-next".*?</nav>', source, re.S)
        expect(bool(what_next and re.search(r'href="/', what_next.group(0))), f"{route}: 'Next steps' block has no internal links")
        footer = re.search(r'<footer.*?</footer>', source, re.S)
        footer_links = set(re.findall(r'href="([^"]+)"', footer.group(0))) if footer else set()
        for target in STATIC_ROUTES:
            expect(target in footer_links, f"{route}: footer site map does not link to {target}")
        main_nav = re.search(r'<nav[^>]*aria-label="Main".*?</nav>', source, re.S)
        expect(bool(main_nav), f"{route}: main navigation missing")
        if main_nav:
            # The "More" menu: a native <details> (works without JavaScript) whose summary is the hamburger button
            details = re.findall(r'<details[^>]*class="nav-more"[^>]*>.*?</details>', main_nav.group(0), re.S)
            expect(len(details) == 1, f"{route}: the header must have exactly one 'More' menu inside <details class=\"nav-more\"> (found {len(details)})")
            more_hrefs: list[str] = []
            if details:
                summary = re.search(r"<summary([^>]*)>(.*?)</summary>", details[0], re.S)
                expect(bool(summary and 'aria-label="More pages"' in summary.group(1)), f"{route}: the More <summary> must have aria-label=\"More pages\"")
                expect(bool(summary and len(re.findall(r"<span></span>", summary.group(2))) == 3 and re.search(r">\s*More\s*<", summary.group(2))),
                       f"{route}: the More <summary> must hold three hamburger bars and the visible text 'More'")
                expect('class="nav-more-panel"' in details[0], f"{route}: the More panel is missing from <details>")
                more_hrefs = re.findall(r'href="([^"]+)"', details[0])
                expect(set(more_hrefs) == more_routes and len(more_hrefs) == len(more_routes),
                       f"{route}: the More panel must list each page outside the main navigation once. Missing: {sorted(more_routes - set(more_hrefs))}; "
                       f"extra: {sorted(set(more_hrefs) - more_routes)}")
                if route in more_routes:
                    expect(bool(re.search(rf'href="{re.escape(route)}"[^>]*aria-current="page"|aria-current="page"[^>]*href="{re.escape(route)}"', details[0])),
                           f"{route}: the More panel does not mark the current page with aria-current")
                    expect(bool(summary and 'data-current="true"' in summary.group(1)), f"{route}: the More button is not shown as active")
            # Main navigation proper: everything outside the More panel
            main_part = re.sub(r"<details.*?</details>", "", main_nav.group(0), flags=re.S)
            nav_hrefs = re.findall(r'href="([^"]+)"', main_part)
            expect(nav_hrefs == NAV_ROUTES, f"{route}: main navigation order is {nav_hrefs}, expected {NAV_ROUTES}")
            nav_labels = [html.unescape(re.sub(r"<[^>]+>", "", label)).strip() for label in re.findall(r"<a[^>]*>(.*?)</a>", main_part, re.S)]
            expect(nav_labels == NAV_LABELS, f"{route}: main navigation labels are {nav_labels}, expected {NAV_LABELS}")
            groups = re.findall(r'<ul aria-label="[^"]+"', main_part)
            spacers = re.findall(r'class="nav-spacer"', main_part)
            expect(len(groups) == NAV_GROUP_COUNT and len(spacers) == NAV_GROUP_COUNT - 1,
                   f"{route}: main navigation must have {NAV_GROUP_COUNT} labelled groups with spacers between them (found {len(groups)} groups, {len(spacers)} spacers)")
            expect(re.search(r'href="/faq/".*?class="nav-spacer".*?class="nav-more"', main_nav.group(0), re.S) is not None,
                   f"{route}: the More menu must sit in its own group, after a spacer following FAQ")
            more_at, faq_at, contact_at = main_nav.group(0).find('class="nav-more"'), main_nav.group(0).find('href="/faq/"'), main_nav.group(0).rfind('href="/contact/"')
            expect(0 <= faq_at < more_at < contact_at, f"{route}: the More menu must come after FAQ and before Contact")
            expect(re.search(r'class="nav-contact"[^>]*>\s*<a[^>]*href="/contact/"', main_part) is not None, f"{route}: Contact is not the button at the end of the main navigation")
            for target in NOT_IN_NAV:
                expect(f'href="{target}"' not in main_part, f"{route}: {target} belongs in the More menu, not the main navigation")
            # Every page is reachable from the header: brand (home), main navigation or the More panel
            site_header = re.search(r'<header class="site-header".*?</header>', source, re.S)
            header_links = set(re.findall(r'href="([^"]+)"', site_header.group(0))) if site_header else set()
            for target in pages:
                expect(target in header_links, f"{route}: {target} is not reachable from the header (main navigation or the More menu)")
        if main_nav and route in NAV_ROUTES:
            expect(re.search(rf'<a[^>]*href="{re.escape(route)}"[^>]*aria-current="page"|<a[^>]*aria-current="page"[^>]*href="{re.escape(route)}"', main_nav.group(0)) is not None,
                   f"{route}: main navigation does not mark the current page with aria-current")
        if main_nav and route in idea_routes:
            expect('aria-current="true"' in main_nav.group(0), f"{route}: 'Ideas' is not marked as the current section")

    # Home page: "Getting started" path and the GSoC explainer
    if "/" in raw:
        source, text = raw["/"], parsed["/"].text
        start = re.search(r'id="getting-started".*?</section>', source, re.S)
        expect(bool(start), "/: 'Getting started' section missing")
        if start:
            for target in ("/ideas/", "/warm-up/", "/contributor-guide/", "/proposal/"):
                expect(f'href="{target}"' in start.group(0), f"/: 'Getting started' does not link to {target}")
        expect("What is Google Summer of Code?" in text and f'href="{GSOC_URL}"' in source, "/: 'What is Google Summer of Code?' section or official link missing")

    # Home page: the GSoC logo, unmodified, labelled and separate from the Elixpo mark
    if "/" in raw:
        source = raw["/"]
        hero = re.search(r'<header class="home-hero[^"]*".*?</header>', source, re.S)
        expect(bool(hero), "/: home hero missing")
        if hero:
            logo = re.search(r'<img[^>]*src="' + re.escape(GSOC_LOGO_SRC) + r'"[^>]*>', hero.group(0))
            expect(bool(logo) and f'alt="{GSOC_LOGO_ALT}"' in (logo.group(0) if logo else ""), "/: GSoC logo with the right alt text missing from the hero")
            figure = re.search(r'<figure class="gsoc-mark">.*?</figure>', hero.group(0), re.S)
            expect(bool(figure and GSOC_LOGO_LABEL in figure.group(0)), f"/: GSoC logo is not labelled {GSOC_LOGO_LABEL!r}")
            expect(bool(figure) and "icon-192.png" not in figure.group(0) and "logo.png" not in figure.group(0), "/: the GSoC logo must not share a lockup with the Elixpo mark")
        expect("Track record" in parsed["/"].text and 'href="/about/"' in source, "/: 'Track record' section or link to /about/ missing")
        if hero:
            plain = lambda fragment: html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", fragment))).strip()
            # The hero states the plan in a plain sentence, not in a callout box
            lead = re.search(r'<p class="lead">(.*?)</p>', hero.group(0), re.S)
            expect(bool(lead) and HOME_CAPACITY in plain(lead.group(1) if lead else ""), f"/: hero lead must say {HOME_CAPACITY!r}")
            expect('class="capacity"' not in source, "/: the intake callout box is back; state the plan in the hero lead")
            # One panel: logo, stats row of numerals, note
            panel = re.search(r'<aside class="hero-panel".*?</aside>', hero.group(0), re.S)
            expect(bool(panel and '<figure class="gsoc-mark">' in panel.group(0)), "/: the GSoC logo is not in the hero panel")
            stats = re.search(r'<dl class="hero-stats">(.*?)</dl>', panel.group(0) if panel else "", re.S)
            cells = re.findall(r"<div><dt>(.*?)</dt><dd>(.*?)</dd></div>", stats.group(1) if stats else "", re.S)
            found = [(plain(dd), plain(dt)) for dt, dd in cells]
            expect(found == HOME_STATS, f"/: hero stats row is {found}, expected {HOME_STATS}")
            expect(bool(panel and 'class="hero-panel-note"' in panel.group(0) and "Google selects participating organisations" in panel.group(0)),
                   "/: the note about Google selecting organisations is missing from the hero panel")
            strip = re.search(r'<ul class="credentials"[^>]*>(.*?)</ul>', hero.group(0), re.S)
            items = [tuple(plain(part) for part in re.findall(r"<(?:a|span)[^>]*>(.*?)</(?:a|span)>", item, re.S))
                     for item in re.findall(r"<li>(.*?)</li>", strip.group(1) if strip else "", re.S)]
            expect(items == HOME_CREDENTIALS, f"/: credential strip is {items}, expected {HOME_CREDENTIALS}")
        start = re.search(r'id="getting-started".*?</section>', source, re.S)
        numbers = re.findall(r'<span class="cell-number"[^>]*>(\d+)</span>', start.group(0) if start else "")
        expect(bool(start and 'class="hairline-grid step-grid"' in start.group(0)) and numbers == ["01", "02", "03", "04"],
               f"/: 'Getting started' must be a numbered 01-04 step grid, found {numbers}")
    for name in GSOC_BRAND_FILES:
        path = site / "brand" / "gsoc" / name
        expect(path.is_file(), f"Missing GSoC brand file: {name}")
        if path.is_file():
            head = path.read_bytes()[:256]
            expect(head.startswith(b"\x89PNG") if name.endswith(".png") else b"<svg" in head, f"{name} is not a real {name.rsplit('.', 1)[-1].upper()} file")

    # About page: every history step links to its evidence; date precision is stated
    if "/about/" in raw:
        source, text = raw["/about/"], parsed["/about/"].text
        for url in HISTORY_EVIDENCE:
            expect(f'href="{html.escape(url)}"' in source or f'href="{url}"' in source, f"/about/: history evidence link missing: {url}")
        expect(text.count("Date precision:") >= 6, "/about/: date precision missing from history entries")
        expect("Community and mentoring record" in text and "Mentoring experience" in text, "/about/: 'Community and mentoring record' or 'Mentoring experience' section missing")
        expect("What this record does not show" not in text, "/about/: the removed self-critique section is back")
        expect("How Elixpo uses automation" in text and "elixpoo" in text, "/about/: 'How Elixpo uses automation' section (the elixpoo agent) missing")
        expect("Outside contributors in the participating projects" in text, "/about/: 'Outside contributors in the participating projects' section missing")
    # The public channel: wording on the pages that name it follows DISCUSSIONS_OPEN; Discord is only ever secondary
    for route in DISCUSSIONS_ROUTES:
        if route in parsed:
            text = parsed[route].text
            if open_discussions:
                expect(DISCUSSIONS_NOTE_OPEN in text and f'href="{DISCUSSIONS_URL}"' in raw[route], f"{route}: must point applicants to GitHub Discussions (DISCUSSIONS_OPEN is true)")
            else:
                expect(DISCUSSIONS_NOTE_CLOSED.rstrip(".") in text, f"{route}: must say GitHub Discussions for GSoC 2027 opens soon")
    for route in CHAT_ROUTES:
        if route in parsed and chat:
            expect(CHAT_LABEL in parsed[route].text and CHAT_NOTE in parsed[route].text, f"{route}: Discord link or its note missing")
    for route in idea_routes:
        if route in parsed:
            text = parsed[route].text
            expect(("GitHub Discussions" in text and f'href="{DISCUSSIONS_URL}"' in raw[route]) if open_discussions else DISCUSSIONS_NOTE_CLOSED in text,
                   f"{route}: channel wording does not match DISCUSSIONS_OPEN")
    for route in ("/mentors/", "/operations/"):
        if route in parsed:
            text = parsed[route].text
            expect("Capacity and cover" in text and "Who covers" in text and "Vivek Yadav" in text,
                   f"{route}: 'Capacity and cover' statement (src/data/site.ts CAPACITY_COVER_MARKDOWN) missing")
    if "/ai-policy/" in raw:
        expect('href="/about/#how-elixpo-uses-automation"' in raw["/ai-policy/"], "/ai-policy/: link to /about/#how-elixpo-uses-automation missing")

    # Codebases page (/projects/): all four codebases, each with repository, README, CONTRIBUTING, LICENSE and its ideas
    if "/projects/" in raw:
        source = raw["/projects/"]
        for repo in PROJECT_REPOS:
            base = f"https://github.com/elixpo/{repo}"
            for target in (base, f"{base}/blob/main/README.md", f"{base}/blob/main/CONTRIBUTING.md", f"{base}/blob/main/LICENSE"):
                expect(f'href="{target}"' in source, f"/projects/: link missing: {target}")
        for idea in ideas:
            expect(f'href="/ideas/{idea["slug"]}/"' in source, f"/projects/: idea {idea['slug']} not listed under its project")
        for project in projects:
            for label, key in (("Product site", "homepage"), ("Project page on elixpo.com", "elixpo_page")):
                expect(f'<dt>{label}</dt><dd><a href="{project[key]}">' in source, f"/projects/: {project['name']}: '{label}' link missing")
        main = re.search(r"<main.*?</main>", source, re.S)
        expect(bool(main) and not re.search(r"\bMIT\b", main.group(0) if main else ""), "/projects/: must not claim a licence; link the repository's LICENSE")

    # Mentors page: each role is a chip in a list
    if "/mentors/" in raw:
        source = raw["/mentors/"]
        roles_source = Path("src/data/people.ts").read_text(encoding="utf-8")
        for roles in re.findall(r"roles: \[([^\]]*)\]", roles_source):
            for role in re.findall(r'"([^"]+)"', roles):
                expect(re.search(r'<ul class="chips[^"]*"[^>]*>(?:(?!</ul>).)*<li class="chip">' + re.escape(html.escape(role, quote=False)) + "</li>", source, re.S) is not None,
                       f"/mentors/: role {role!r} is not shown as a chip")
        for role in ("Primary mentor", "Backup mentor"):
            expect(f'<li class="chip">{role}</li>' in source, f"/mentors/: {role!r} chip missing")

    # Timeline: the official 2027 dates, the phases in order, a link to Google's timeline
    if "/timeline/" in raw:
        text = parsed["/timeline/"].text
        for phase in TIMELINE_PHASES:
            expect(phase in text, f"/timeline/: phase {phase!r} missing")
        expect(f'href="{GSOC_TIMELINE_URL}"' in raw["/timeline/"], "/timeline/: link to Google's official timeline missing")
        for date in ("18 January", "2 February", "18 February", "15 March", "30 March", "29 April", "24 May"):
            expect(date in text, f"/timeline/: official 2027 date {date!r} missing")

    # Proposal page links to the pages that left the main navigation
    if "/proposal/" in raw:
        for target in ("/selection/", "/ai-policy/"):
            body = re.search(r"<main.*?</main>", raw["/proposal/"], re.S)
            expect(bool(body and f'href="{target}"' in body.group(0)), f"/proposal/: contextual link to {target} missing")

    # Idea pages: breadcrumb, plain summary, start box, previous / next links
    for index, idea in enumerate(ideas):
        route = idea_routes[index]
        source, page = raw.get(route), parsed.get(route)
        if not source or not page:
            continue
        crumb = re.search(r'<nav[^>]*aria-label="Breadcrumb".*?</nav>', source, re.S)
        expect(bool(crumb and 'href="/"' in crumb.group(0) and 'href="/ideas/"' in crumb.group(0) and 'aria-current="page"' in crumb.group(0)),
               f"{route}: breadcrumb (Home > Ideas > title) missing")
        expect(f"In short: {idea['in_short']}" in page.text, f"{route}: 'In short' summary missing")
        if open_discussions:
            thread = re.search(r'"' + re.escape(str(idea["slug"])) + r'": (\d+),', Path("src/data/site.ts").read_text(encoding="utf-8"))
            expect(bool(thread), f"{route}: no Discussions thread in IDEA_DISCUSSIONS (src/data/site.ts)")
            if thread:
                expect(f'href="{DISCUSSIONS_URL}/{thread.group(1)}"' in source, f"{route}: link to its Discussions thread missing")
        headings = [html.unescape(re.sub(r"<[^>]+>", "", h)).strip() for h in re.findall(r'<h2 id="[^"]+">(.*?)</h2>', source, re.S)]
        found = [h for h in headings if h in IDEA_SECTIONS]
        expect(found == IDEA_SECTIONS, f"{route}: idea sections are {found}, expected {IDEA_SECTIONS}")
        warm = re.search(r'<h2 id="warm-up-tasks">Warm-up tasks</h2>.*?</section>', source, re.S)
        expect(bool(warm and re.search(r"<ol>\s*<li>", warm.group(0))), f"{route}: 'Warm-up tasks' section missing or empty")
        material = re.search(r'<h2 id="material">Material</h2>.*?</section>', source, re.S)
        expect(bool(material and f'href="{idea["repository"]}"' in material.group(0) and f'href="{idea["setup"]}"' in material.group(0)),
               f"{route}: 'Material' section missing the repository or setup link")
        project = project_of.get(str(idea["repository"]))
        expect(bool(project), f"{route}: no project in content/projects/ for {idea['repository']}")
        if project:
            for label, key in (("Product site", "homepage"), ("Project page on elixpo.com", "elixpo_page")):
                expect(f'<dt>{label}</dt><dd><a href="{project[key]}">' in source, f"{route}: '{label}' link missing")
        pager = re.search(r'<nav[^>]*aria-label="More ideas".*?</nav>', source, re.S)
        expect(bool(pager), f"{route}: previous / next idea links missing")
        if pager:
            if index > 0:
                expect(f'href="{idea_routes[index - 1]}"' in pager.group(0), f"{route}: link to the previous idea missing")
            if index < len(ideas) - 1:
                expect(f'href="{idea_routes[index + 1]}"' in pager.group(0), f"{route}: link to the next idea missing")

    # Internal links and assets resolve
    for route, page in parsed.items():
        for ref in page.hrefs + page.srcs:
            if not ref.startswith("/") or ref.startswith("//") or ref.startswith("/_next/"):
                continue
            target = ref.split("#")[0].split("?")[0]
            expect(route_file(site, target).is_file(), f"{route}: broken internal link {ref}")
            if target.endswith("/") is False and "." not in target.rsplit("/", 1)[-1]:
                errors.append(f"{route}: internal link without trailing slash {ref}")

    # Warm-up: one HowTo per project, and linked from home, the guide, projects, every idea and the configuration text
    if "/warm-up/" in raw:
        source = raw["/warm-up/"]
        howtos = [json.loads(block) for block in parsed["/warm-up/"].json_ld if '"HowTo"' in block]
        expect(sorted(item.get("url", "") for item in howtos) == sorted(f"{SITE_URL}/warm-up/#{project['slug']}" for project in projects)
               and all(item.get("step") for item in howtos), f"/warm-up/: expected one HowTo with steps per project, found {len(howtos)}")
        expect("BreadcrumbList" in source, "/warm-up/: BreadcrumbList JSON-LD missing")
        expect('href="/contributor-guide/#configuration-and-access"' in source, "/warm-up/: link to configuration and access missing")
        for project in projects:
            expect(f'href="{project["repository"]}"' in source, f"/warm-up/: repository link for {project['slug']} missing")
    for route in ["/", "/contributor-guide/", "/projects/", "/operations/", "/faq/"]:
        if route in raw:
            expect('href="/warm-up/' in raw[route], f"{route}: no link to /warm-up/")
    if "/projects/" in raw:
        for project in projects:
            expect(f'href="/warm-up/#{project["slug"]}"' in raw["/projects/"], f"/projects/: warm-up link for {project['slug']} missing")
    for index, idea in enumerate(ideas):
        source = raw.get(idea_routes[index], "")
        warm = re.search(r'<h2 id="warm-up-tasks">Warm-up tasks</h2>.*?</section>', source, re.S)
        slug = project_of[str(idea["repository"])]["slug"] if str(idea["repository"]) in project_of else ""
        expect(bool(warm and f'href="/warm-up/#{slug}"' in warm.group(0)), f"{idea_routes[index]}: 'Warm-up tasks' does not link to /warm-up/#{slug}")

    # Configuration and access: one shared explanation on the guide, operations and FAQ
    for route in CONFIG_ACCESS_ROUTES:
        if route in parsed:
            for sentence in CONFIG_ACCESS_TEXT:
                expect(sentence in parsed[route].text, f"{route}: configuration-and-access text missing: {sentence[:60]!r}")
    if "/" in parsed:
        expect(NO_KEYS_PRINCIPLE in parsed["/"].text, f"/: published principle {NO_KEYS_PRINCIPLE!r} missing")

    # Consistency across pages
    for route in ("/ideas/", "/faq/"):
        if route in parsed:
            expect(CAPACITY in parsed[route].text, f"{route}: capacity statement missing")
    listing, home, faq, people_page = (parsed.get(r) for r in ("/ideas/", "/", "/faq/", "/mentors/"))
    for idea in ideas:
        primary, backup = team[str(idea["primary_mentor"])]["name"], team[str(idea["backup_mentor"])]["name"]
        facts = [str(idea["title"]), f"{idea['size_hours']} hours", str(idea["difficulty"]), str(primary), str(backup)]
        for where, page in (("/ideas/", listing), ("/", home), (f"/ideas/{idea['slug']}/", parsed.get(f"/ideas/{idea['slug']}/"))):
            if page:
                for fact in facts:
                    expect(fact in page.text, f"{where}: missing {fact!r} for idea {idea['slug']}")
        if people_page:
            expect(str(idea["title"]) in people_page.text, f"/mentors/: idea {idea['slug']} not listed under its mentors")
    if faq:
        for info in mentors.values():
            expect(str(info["name"]) in faq.text, f"/faq/: mentor {info['name']} missing from the FAQ")
        counts = {size: sum(1 for idea in ideas if int(str(idea["size_hours"])) == size) for size in SIZES}
        mix = [(size, counts[size]) for size in sorted(SIZES, reverse=True) if counts[size]]
        sentence = f"{NUMBER_WORDS[mix[0][1]].capitalize()} ideas are {mix[0][0]} hours" + "".join(
            f" and {NUMBER_WORDS[n]} {'is' if n == 1 else 'are'} {size} hours" for size, n in mix[1:]
        )
        expect(sentence in faq.text, f"/faq/: size counts out of date; expected {sentence!r}")
    if people_page:
        for info in team.values():
            expect(str(info["name"]) in people_page.text, f"/mentors/: {info['name']} missing")
    if home:
        expect(f"See the {len(ideas)} project ideas" in home.text, "/: idea count in the call to action is wrong")

    readme = Path("content/README.md").read_text(encoding="utf-8")
    for idea in ideas:
        primary, backup = team[str(idea["primary_mentor"])]["name"], team[str(idea["backup_mentor"])]["name"]
        row = f"| {idea['theme']} | {idea['size_hours']} h | {idea['difficulty']} | {primary} / {backup} |"
        expect(f"[{idea['title']}](ideas/{idea['slug']}.md) {row}" in readme, f"content/README.md: ideas table row for {idea['slug']} is out of date")

    for name in ("favicon.ico", "robots.txt", "sitemap.xml", "manifest.webmanifest", "_headers", "404.html", "logo.png", "favicon.png",
                 "apple-touch-icon.png", "icon-192.png", "icon-512.png", "humans.txt", ".well-known/security.txt"):
        expect((site / name).is_file(), f"Missing public file: {name}")

    # Sitemap entries carry lastmod
    for node in sitemap.findall(f"{SITEMAP_NS}url"):
        expect(node.find(f"{SITEMAP_NS}lastmod") is not None, f"sitemap.xml: {node.findtext(f'{SITEMAP_NS}loc')} has no lastmod")

    # Manifest uses the Elixpo mark only
    if (site / "manifest.webmanifest").is_file():
        manifest = json.loads((site / "manifest.webmanifest").read_text(encoding="utf-8"))
        icons = [icon.get("src", "") for icon in manifest.get("icons", [])]
        expect(bool(icons) and not any("/brand/gsoc/" in icon for icon in icons), "manifest.webmanifest: icons missing or use the GSoC logo")

    # security.txt (RFC 9116)
    security = site / ".well-known" / "security.txt"
    if security.is_file():
        fields = dict(line.split(": ", 1) for line in security.read_text(encoding="utf-8").splitlines() if ": " in line)
        expect(fields.get("Contact") == f"mailto:{CONTACT}", "security.txt: Contact must be mailto:gsoc@elixpo.com")
        expect(fields.get("Canonical") == f"{SITE_URL}/.well-known/security.txt", "security.txt: wrong Canonical")
        try:
            expires = datetime.fromisoformat(fields.get("Expires", "").replace("Z", "+00:00"))
            expect(expires > datetime.now(timezone.utc), "security.txt: Expires is in the past")
        except ValueError:
            errors.append("security.txt: Expires missing or not an ISO 8601 date")

    # Legal pages: effective dates
    for route in ("/privacy/", "/terms/"):
        if route in parsed:
            expect(PRIVACY_EFFECTIVE in parsed[route].text, f"{route}: effective date missing; expected {PRIVACY_EFFECTIVE!r}")
    if "/code-of-conduct/" in raw:
        source = raw["/code-of-conduct/"]
        for target in ("https://github.com/elixpo/elixpo/blob/main/CODE_OF_CONDUCT.md", "https://summerofcode.withgoogle.com/rules", f"mailto:{CONTACT}"):
            expect(f'href="{target}"' in source, f"/code-of-conduct/: link missing: {target}")
        expect("Conflict of interest" in parsed["/code-of-conduct/"].text, "/code-of-conduct/: conflict-of-interest route missing")

    # Privacy: what the build really contains must match what /privacy/ says
    tracking = []
    for path in list(site.rglob("*.html")) + list(site.rglob("*.js")):
        content = path.read_text(encoding="utf-8", errors="ignore")
        tracking += [f"{path.relative_to(site)}: {pattern.pattern}" for pattern in TRACKING_PATTERNS if pattern.search(content)]
    if "/privacy/" in parsed:
        privacy_text, privacy_raw = parsed["/privacy/"].text, raw["/privacy/"]
        if tracking:
            for claim, pattern in PRIVACY_DENIALS.items():
                expect(not pattern.search(privacy_text), f"/privacy/: claims no {claim}, but the build contains tracking or cookie code: {tracking[:3]}")
        for target in ("https://www.cloudflare.com/privacypolicy/", "https://policies.google.com/privacy", "https://summerofcode.withgoogle.com/rules",
                       "https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement", f"mailto:{CONTACT}"):
            expect(f'href="{target}"' in privacy_raw, f"/privacy/: link missing: {target}")
        # Every third-party host the browser loads resources from must be named on /privacy/
        hosts = set()
        for page in parsed.values():
            hosts |= {re.sub(r"^https?://([^/]+).*$", r"\1", src) for src in page.srcs if re.match(r"^https?://", src)}
        for source in raw.values():
            hosts |= set(re.findall(r'<link[^>]*rel="(?:stylesheet|preload|preconnect|dns-prefetch)"[^>]*href="https?://([^/"]+)', source))
        hosts.discard(SITE_URL.removeprefix("https://"))
        for host in sorted(hosts):
            expect(host in {"github.com", "avatars.githubusercontent.com"} and "profile pictures" in privacy_text and "GitHub" in privacy_text,
                   f"/privacy/: pages load resources from {host}, which the privacy notice does not describe")

    # Agreements: the page, src/data/agreements.ts and public/agreements/ agree
    agreements_source = Path("src/data/agreements.ts").read_text(encoding="utf-8")
    entries = re.findall(r'github: "([^"]+)",.*?document: "([^"]+)",\s*status: "([^"]+)",\s*signedOn: (null|"[^"]*")', agreements_source, re.S)
    expect(sorted(handle for handle, *_ in entries) == sorted(team), f"src/data/agreements.ts covers {sorted(h for h, *_ in entries)}, expected everyone in people.ts")
    public_pdfs = {path.name for path in Path("public/agreements").glob("*.pdf")}
    template = "elixpo-gsoc-2027-commitment-template.pdf"
    if "/agreements/" in raw:
        source, text = raw["/agreements/"], parsed["/agreements/"].text
        expect("Each copy is signed by hand and countersigned by an organisation administrator." in text,
               "/agreements/: note about hand-signed copies missing")
        expect((f'href="/agreements/{template}"' in source) == (template in public_pdfs), "/agreements/: template link does not match public/agreements/")
        for handle, document, status, signed_on in entries:
            card = re.search(rf'<li data-github="{re.escape(handle)}" data-status="([^"]+)">(.*?)</li>\s*(?=<li data-github|</ol>)', source, re.S)
            expect(bool(card), f"/agreements/: no entry for {handle}")
            if not card:
                continue
            card_text = html.unescape(re.sub(r"<[^>]+>", " ", card.group(2)))
            expect(card.group(1) == status and str(team[handle]["name"]) in card_text, f"/agreements/: entry for {handle} does not match src/data/agreements.ts")
            name = document.rsplit("/", 1)[-1]
            if status == "signed":
                expect(name in public_pdfs and (site / document.lstrip("/")).is_file(), f"/agreements/: {handle} is signed but {document} is missing")
                expect(f'href="{document}"' in card.group(2) and "View signed copy (PDF)" in card_text and signed_on != "null",
                       f"/agreements/: signed copy link or date missing for {handle}")
            else:
                expect(status == "awaiting-signature" and "Awaiting signature" in card_text and "href=" not in card.group(2) and signed_on == "null",
                       f"/agreements/: {handle} must show 'Awaiting signature' and no link")
                expect(name not in public_pdfs, f"public/agreements/{name} exists but {handle} is not marked signed")
    known = {document.rsplit("/", 1)[-1] for _, document, _, _ in entries} | {template}
    for name in sorted(public_pdfs - known):
        errors.append(f"public/agreements/{name} does not belong to anyone in src/data/agreements.ts")
    # Commitment wording follows src/data/agreements.ts: until every copy is signed, no page may say they are.
    all_signed = bool(entries) and all(status == "signed" for _, _, status, _ in entries)
    commitment_sentence = (COMMITMENT_SIGNED if all_signed else COMMITMENT_PENDING)
    for route in COMMITMENT_ROUTES:
        if route in parsed:
            expect(commitment_sentence in parsed[route].text, f"{route}: commitment status sentence missing: {commitment_sentence!r}")
    if not all_signed:
        for route, page in parsed.items():
            for pattern in COMMITMENT_OVERCLAIMS:
                expect(not pattern.search(page.text), f"{route}: says the commitments are signed or published, but {sum(st != 'signed' for _, _, st, _ in entries)} await signature ({pattern.pattern!r})")
    for route, page in parsed.items():
        expect("{{" not in page.text, f"{route}: an inline fact ({{{{name}}}}) was not filled in")

    # Old and short URLs for the mentors page redirect to /mentors/ (Cloudflare Pages _redirects)
    redirects_file = site / "_redirects"
    redirects = redirects_file.read_text(encoding="utf-8").split("\n") if redirects_file.is_file() else []
    for alias in ("/mentor", "/mentor/", "/people", "/people/"):
        expect(f"{alias} /mentors/ 301" in redirects, f"_redirects: {alias} must redirect to /mentors/ with 301")
    # No decorative ::before / ::after pseudo-elements in the built CSS
    for css in (site / "_next").rglob("*.css"):
        content = css.read_text(encoding="utf-8")
        expect(not re.search(r"::?(before|after)\b", content), f"{css.name}: uses ::before/::after pseudo-elements")
        # The TL;DR row and the hero fact cards are hairline-only: no shadows
        for selector in (".tldr", ".hero-panel", ".hero-facts", ".idea-facts"):
            for rule in re.findall(re.escape(selector) + r"(?![\w-])[^{}]*\{([^}]*)\}", content):
                expect("box-shadow" not in rule, f"{css.name}: {selector} must not have a box-shadow")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("site", type=Path, help="Exported Next.js site directory")
    gate = parser.add_mutually_exclusive_group()
    gate.add_argument("--launched", action="store_true", help="Expect a launched (indexable) build")
    gate.add_argument("--not-launched", action="store_true", help="Expect a pre-launch (noindex) build")
    args = parser.parse_args()
    launched = args.launched or (not args.not_launched and os.environ.get("NEXT_PUBLIC_SITE_LAUNCHED") == "true")
    try:
        errors = check_site(args.site, launched)
    except (AssertionError, OSError, ET.ParseError, KeyError) as error:
        errors = [str(error)]
    if errors:
        print(f"Site check failed ({'launched' if launched else 'pre-launch'} build):", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1
    print(f"Site check passed ({'launched' if launched else 'pre-launch'} build): crawl metadata, launch gate, links and content are consistent")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
