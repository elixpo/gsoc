import type { Metadata } from "next";
import Image from "next/image";
import Link from "next/link";
import { notFound } from "next/navigation";
import { HeroCard, HeroGeometry, MentorLink, nextLinks, PageStart, RoleChips, ScrollCue, sizeLabel, Tldr, WhatNext } from "@/components/blocks";
import { escapeHtml, getIdea, IDEAS, neighbours, projectAnchor, projectOf, type Idea, type IdeaSection } from "@/lib/content";
import { CONFIG_ACCESS_ANCHOR, CONTACT_EMAIL, discussionUrl, IDEA_DISCUSSIONS, DISCUSSIONS_NOTE_SHORT, DISCUSSIONS_OPEN, DISCUSSIONS_URL, RESPONSE_EXPECTATION, SETUP_NOTE } from "@/data/site";
import { absoluteUrl, jsonLd, pageMetadata } from "@/lib/seo";

type Props = { params: Promise<{ slug: string }> };

export const dynamicParams = false;

export function generateStaticParams() {
  return IDEAS.map((idea) => ({ slug: idea.slug }));
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const idea = getIdea((await params).slug);
  if (!idea) return {};
  return {
    ...pageMetadata({ title: idea.title, description: idea.summary, path: `/ideas/${idea.slug}/`, social: idea.slug }),
    keywords: ["Google Summer of Code", "GSoC 2027", "Elixpo", idea.theme, ...idea.skills],
  };
}

/** One-line explanations shown under each section heading. */
const HINTS: Partial<Record<IdeaSection, string>> = {
  Description: "The problem this idea addresses and why it matters.",
  "Expected outcomes": "What must exist at the end of the project.",
  "Stretch goals": "Optional work, attempted only once the expected outcomes are complete.",
  "Out of scope": "Work that is not part of this project, even if it appears related.",
  "How success is measured": "The checks that confirm the work is complete.",
  Milestones: "A suggested 12-week plan. Your proposal may reorder it; milestone 1 is always a design document your mentors approve before coding.",
  "Warm-up tasks": "Complete at least one before you submit a proposal, and share the result as a pull request or by email to the programme address.",
};

/** Section ids, in page order, for the "On this page" list. */
const TOC = [
  { id: "description", text: "Description" },
  { id: "outcomes", text: "Expected outcomes" },
  { id: "stretch", text: "Stretch goals" },
  { id: "out-of-scope", text: "Out of scope" },
  { id: "success", text: "How success is measured" },
  { id: "milestones", text: "Milestones" },
  { id: "material", text: "Material" },
  { id: "warm-up-tasks", text: "Warm-up tasks" },
  { id: "details", text: "Skills, size and mentors" },
  { id: "terms", text: "Terms used on this page" },
];

const COUNT_WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"];
const countWord = (count: number) => COUNT_WORDS[count] ?? String(count);

/** The idea's TL;DR, built from its frontmatter so it always matches the page; the last point links back to all ideas. */
function ideaTldr(idea: Idea): string[] {
  return [
    `<strong>In short:</strong> ${escapeHtml(idea.inShort)}`,
    `${sizeLabel(idea.sizeHours)} · ${idea.difficulty} · ${escapeHtml(idea.theme)}`,
    `Mentors: ${escapeHtml(idea.primaryMentor.name)} (primary) and ${escapeHtml(idea.backupMentor.name)} (backup).`,
    `First step: set up <a href="${idea.setup}">${escapeHtml(idea.repositoryName)}</a> from its README, then pick a <a href="#warm-up-tasks">warm-up task</a>.`,
    IDEA_DISCUSSIONS[idea.slug] && DISCUSSIONS_OPEN
      ? `Questions: ask in <a href="${discussionUrl(IDEA_DISCUSSIONS[idea.slug])}">this idea's discussion thread</a>, or write to <a href="mailto:${CONTACT_EMAIL}">${CONTACT_EMAIL}</a>.`
      : `Questions: <a href="mailto:${CONTACT_EMAIL}">${CONTACT_EMAIL}</a>.`,
    `<a href="/ideas/">See all ${countWord(IDEAS.length)} ideas</a>, with size, difficulty and mentors.`,
  ];
}

function Section({ id, title, html, children }: { id: string; title: IdeaSection; html: string; children?: React.ReactNode }) {
  return (
    <section className="idea-section" aria-labelledby={id}>
      <h2 id={id}>{title}</h2>
      {HINTS[title] && <p className="section-hint">{HINTS[title]}</p>}
      {children}
      <div className="prose" dangerouslySetInnerHTML={{ __html: html }} />
    </section>
  );
}

export default async function IdeaPage({ params }: Props) {
  const idea = getIdea((await params).slug);
  if (!idea) notFound();

  const url = absoluteUrl(`/ideas/${idea.slug}/`);
  const { previous, next } = neighbours(idea.slug);
  const project = projectOf(idea);
  const breadcrumb = {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    itemListElement: [
      { "@type": "ListItem", position: 1, name: "Home", item: absoluteUrl("/") },
      { "@type": "ListItem", position: 2, name: "Ideas", item: absoluteUrl("/ideas/") },
      { "@type": "ListItem", position: 3, name: idea.title, item: url },
    ],
  };
  const mentors = [
    { person: idea.primaryMentor, role: "Primary mentor" },
    { person: idea.backupMentor, role: "Backup mentor" },
  ];

  return (
    <article className="idea-page">
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLd(breadcrumb) }} />

      <header className="idea-hero hero-card">
        <HeroGeometry />
        <nav aria-label="Breadcrumb" className="breadcrumb">
          <ol>
            <li>
              <Link href="/">Home</Link>
            </li>
            <li>
              <span className="crumb-sep" aria-hidden="true">
                /
              </span>
              <Link href="/ideas/">Ideas</Link>
            </li>
            <li aria-current="page">
              <span className="crumb-sep" aria-hidden="true">
                /
              </span>
              {idea.title}
            </li>
          </ol>
        </nav>
        <div className="idea-hero-copy">
          <p className="eyebrow">
            Idea {idea.order} of {IDEAS.length} · {idea.theme}
          </p>
          <h1>{idea.title}</h1>
          <p className="lead">{idea.summary}</p>
          <ScrollCue label="Read the idea" />
        </div>
        <HeroCard
          label="Key facts about this idea"
          title="Key facts"
          facts={[
            { label: "Size", value: sizeLabel(idea.sizeHours) },
            { label: "Difficulty", value: idea.difficulty },
            { label: "Primary mentor", value: <MentorLink person={idea.primaryMentor} /> },
            { label: "Backup mentor", value: <MentorLink person={idea.backupMentor} /> },
            { label: "Codebase", value: <Link href={`/projects/#${project.slug}`}>{project.name}</Link> },
            { label: "Repository", value: <a href={idea.repository}>{idea.repositoryName}</a> },
            { label: "Product site", value: <a href={project.homepage}>{project.homepage.replace("https://", "")}</a> },
            { label: "Project page on elixpo.com", value: <a href={project.elixpoPage}>{project.elixpoPage.replace("https://", "")}</a> },
          ]}
          cta={{ href: `/warm-up/#${project.slug}`, label: "Warm-up for this project" }}
          note={
            <>
              <a href="#warm-up-tasks">Warm-up tasks</a>
              {DISCUSSIONS_OPEN && IDEA_DISCUSSIONS[idea.slug] ? (
                <>
                  {" "}
                  · <a href={discussionUrl(IDEA_DISCUSSIONS[idea.slug])}>Discuss this idea</a>
                </>
              ) : null}{" "}
              · <Link href="/glossary/">Glossary</Link>
            </>
          }
        />
      </header>
      <PageStart />
      <Tldr items={ideaTldr(idea)} />

      <div className="idea-body">
        <nav className="toc" aria-labelledby="toc-heading">
          <h2 id="toc-heading">On this page</h2>
          <ol>
            {TOC.map((item) => (
              <li key={item.id}>
                <a href={`#${item.id}`}>{item.text}</a>
              </li>
            ))}
          </ol>
        </nav>
        <div className="idea-main">
          <Section id="description" title="Description" html={idea.sections["Description"]} />
          <Section id="outcomes" title="Expected outcomes" html={idea.sections["Expected outcomes"]} />
          <Section id="stretch" title="Stretch goals" html={idea.sections["Stretch goals"]} />
          <Section id="out-of-scope" title="Out of scope" html={idea.sections["Out of scope"]} />
          <Section id="success" title="How success is measured" html={idea.sections["How success is measured"]} />
          <Section id="milestones" title="Milestones" html={idea.sections["Milestones"]} />

          <section className="idea-section" aria-labelledby="material">
            <h2 id="material">Material</h2>
            <p className="section-hint">The code, documentation and issues this idea builds on.</p>
            <div className="material">
              <div>
                <h3>Code and documentation</h3>
                <ul className="link-list">
                  <li>
                    Repository: <a href={idea.repository}>{idea.repositoryName}</a>
                  </li>
                  <li>
                    <a href={idea.setup}>Setup instructions (README)</a>
                  </li>
                  <li>
                    <a href={`${idea.repository}/blob/main/CONTRIBUTING.md`}>Contribution guidelines (CONTRIBUTING)</a>
                  </li>
                  <li>
                    <Link href={`/projects/#${projectAnchor(idea.repository)}`}>Codebase overview</Link>
                  </li>
                  {DISCUSSIONS_OPEN && IDEA_DISCUSSIONS[idea.slug] ? (
                    <li>
                      <a href={discussionUrl(IDEA_DISCUSSIONS[idea.slug])}>Discussion thread for this idea</a>
                    </li>
                  ) : null}
                </ul>
                <p className="note">
                  {SETUP_NOTE} If a step asks for a secret, report it as a setup issue. See{" "}
                  <Link href={CONFIG_ACCESS_ANCHOR}>configuration and access</Link>.
                </p>
              </div>
              <div>
                <h3>Related issues</h3>
                {idea.relatedIssues.length ? (
                  <ul className="link-list">
                    {idea.relatedIssues.map((issue) => (
                      <li key={issue.number}>
                        <a href={issue.url}>
                          #{issue.number} {issue.title}
                        </a>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="note">
                    No issues are linked to this idea yet. Ask about it at <a href={`mailto:${CONTACT_EMAIL}`}>{CONTACT_EMAIL}</a>.
                  </p>
                )}
              </div>
            </div>
          </section>

          <Section id="warm-up-tasks" title="Warm-up tasks" html={idea.sections["Warm-up tasks"]}>
            <p className="note warm-up-link">
              Set up this project: see <Link href={`/warm-up/#${projectAnchor(idea.repository)}`}>Warm-up</Link> for the exact commands, how to tell they
              worked and known limitations. No private keys needed.
            </p>
          </Section>

          <section className="idea-section" aria-labelledby="details">
            <h2 id="details">Skills, size and mentors</h2>
            <dl className="idea-details">
              <div>
                <dt>Skills</dt>
                <dd>
                  <ul className="tags">
                    {idea.skills.map((skill) => (
                      <li key={skill}>{skill}</li>
                    ))}
                  </ul>
                </dd>
              </div>
              <div>
                <dt>Size</dt>
                <dd>{sizeLabel(idea.sizeHours)}</dd>
              </div>
              <div>
                <dt>Difficulty</dt>
                <dd>{idea.difficulty}</dd>
              </div>
              <div>
                <dt>Mentors</dt>
                <dd>
                  <ul className="mentor-list">
                    {mentors.map(({ person, role }) => (
                      <li key={person.github}>
                        <Image src={`https://github.com/${person.github}.png?size=96`} width={48} height={48} alt="" unoptimized />
                        <span>
                          <b>{person.name}</b>
                          <RoleChips roles={[role]} label={`Role of ${person.name} on this idea`} className="chips-small" />
                          <a href={`https://github.com/${person.github}`}>@{person.github}</a>
                        </span>
                      </li>
                    ))}
                  </ul>
                </dd>
              </div>
            </dl>
            <p className="note">
              The primary mentor is the contributor&apos;s main contact; the backup mentor can step in.{" "}
              {DISCUSSIONS_OPEN ? (
                <>
                  Ask questions about this idea and share warm-up results in <a href={DISCUSSIONS_URL}>GitHub Discussions</a>, write to{" "}
                  <a href={`mailto:${CONTACT_EMAIL}`}>{CONTACT_EMAIL}</a> about private matters, and report defects as an issue in the{" "}
                  <a href={idea.repository}>repository</a>. {RESPONSE_EXPECTATION}
                </>
              ) : (
                <>
                  Send questions about this idea or the programme to <a href={`mailto:${CONTACT_EMAIL}`}>{CONTACT_EMAIL}</a>, and report defects
                  as an issue in the <a href={idea.repository}>repository</a>. {RESPONSE_EXPECTATION} {DISCUSSIONS_NOTE_SHORT}
                </>
              )}
            </p>
          </section>

          <section className="idea-section terms" aria-labelledby="terms">
            <h2 id="terms">Terms used on this page</h2>
            <div className="prose" dangerouslySetInnerHTML={{ __html: idea.sections["Terms used on this page"] }} />
            <p className="note">
              General terms such as mentor, proposal and pull request are defined in the <Link href="/glossary/">glossary</Link>.
            </p>
          </section>
        </div>
      </div>

      <nav className="idea-pager" aria-label="More ideas">
        <ul>
          {previous && (
            <li className="pager-previous">
              <Link href={`/ideas/${previous.slug}/`} rel="prev">
                <small>
                  <span aria-hidden="true">← </span>Previous idea
                </small>
                <span>{previous.title}</span>
              </Link>
            </li>
          )}
          <li className="pager-all">
            <Link href="/ideas/">All {IDEAS.length} ideas</Link>
          </li>
          {next && (
            <li className="pager-next">
              <Link href={`/ideas/${next.slug}/`} rel="next">
                <small>
                  Next idea<span aria-hidden="true"> →</span>
                </small>
                <span>{next.title}</span>
              </Link>
            </li>
          )}
        </ul>
      </nav>

      <WhatNext links={nextLinks(["/contributor-guide/", "/proposal/", "/selection/"])} />
    </article>
  );
}
