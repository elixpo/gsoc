import { CtaBlock } from "@/components/blocks";
import { MarkdownPage, markdownMetadata } from "@/components/MarkdownPage";

export const metadata = markdownMetadata("timeline");

/**
 * The timeline only: the official GSoC 2027 dates (copied from Google's
 * timeline, which it links), the stages in order, and a call to action. No TL;DR and no hero card (see TLDR_EXEMPT in src/lib/content.ts).
 */
export default function TimelinePage() {
  return (
    <MarkdownPage slug="timeline" eyebrow="Timeline · GSoC 2027">
      <CtaBlock
        id="prepare-now"
        title="Prepare now"
        text="You do not have to wait for the dates. Choose an idea and set up its codebase without keys."
        links={[
          { href: "/ideas/", label: "Browse the ideas" },
          { href: "/warm-up/", label: "Start the warm-up" },
        ]}
      />
    </MarkdownPage>
  );
}
