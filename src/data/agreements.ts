/**
 * Mentor and administrator agreements for Google Summer of Code 2027.
 *
 * Everyone who mentors or administers for Elixpo signs the same commitment by hand.
 * A signed copy is published at public/agreements/<github>-gsoc-2027-commitment.pdf.
 *
 * To publish a signed copy: add the PDF to public/agreements/, then set
 * `status: "signed"` and `signedOn` (an ISO date, YYYY-MM-DD) here in the same
 * commit. The build fails if a person is marked signed without the PDF, or if
 * a PDF exists for someone who is not marked signed (src/lib/agreements.ts).
 */
export type AgreementStatus = "awaiting-signature" | "signed";

export type Agreement = {
  /** GitHub handle; must match a person in src/data/people.ts. */
  github: string;
  /** The programme roles the commitment covers; each must be one of the person's roles. */
  roles: string[];
  /** Title of the signed document. */
  title: string;
  /** Public path of the signed copy. */
  document: `/agreements/${string}-gsoc-2027-commitment.pdf`;
  status: AgreementStatus;
  /** ISO date (YYYY-MM-DD) of the signature, or null while awaiting signature. */
  signedOn: string | null;
};

/** The blank template the coordinator publishes. The link is shown only once the file exists. */
export const AGREEMENT_TEMPLATE = "/agreements/elixpo-gsoc-2027-commitment-template.pdf";

export const AGREEMENTS: Agreement[] = [
  {
    github: "anwe-ch",
    roles: ["Programme coordinator"],
    title: "Programme coordinator commitment, GSoC 2027",
    document: "/agreements/anwe-ch-gsoc-2027-commitment.pdf",
    status: "signed",
    signedOn: "2026-12-21",
  },
  {
    github: "Circuit-Overtime",
    roles: ["Lead organisation administrator", "Mentor"],
    title: "Organisation administrator and mentor commitment, GSoC 2027",
    document: "/agreements/Circuit-Overtime-gsoc-2027-commitment.pdf",
    status: "signed",
    signedOn: "2026-12-15",
  },
  {
    github: "ez-vivek",
    roles: ["Organisation administrator", "Mentor"],
    title: "Organisation administrator and mentor commitment, GSoC 2027",
    document: "/agreements/ez-vivek-gsoc-2027-commitment.pdf",
    status: "signed",
    signedOn: "2026-12-19",
  },
  {
    github: "divyanshuj91",
    roles: ["Mentor"],
    title: "Mentor commitment, GSoC 2027",
    document: "/agreements/divyanshuj91-gsoc-2027-commitment.pdf",
    status: "signed",
    signedOn: "2026-12-16",
  },
  {
    github: "dasouvik122005",
    roles: ["Mentor"],
    title: "Mentor commitment, GSoC 2027",
    document: "/agreements/dasouvik122005-gsoc-2027-commitment.pdf",
    status: "signed",
    signedOn: "2026-12-15",
  },
];

/** True once every organiser and mentor has signed; pages word the commitment from this, never by hand. */
export const ALL_COMMITMENTS_SIGNED = AGREEMENTS.every((agreement) => agreement.status === "signed");
/** Deadline stated while copies are still awaiting signature. */
export const COMMITMENT_DEADLINE = "January 2027";
/** The commitment's status as plain text, for components. */
export const COMMITMENT_STATUS_TEXT = ALL_COMMITMENTS_SIGNED
  ? "Every organiser and mentor has signed the commitment; the signed copies are on the agreements page."
  : `Each organiser and mentor will sign the commitment by ${COMMITMENT_DEADLINE}; signed copies appear on the agreements page as they are completed.`;
/** The same sentence as Markdown, included in content/ with `{{commitment-status}}`. The link never sits right before
 * punctuation, because check_site.py joins text nodes with spaces ("page ." would not match the sentence). */
export const COMMITMENT_STATUS_MARKDOWN = ALL_COMMITMENTS_SIGNED
  ? COMMITMENT_STATUS_TEXT.replace("the signed copies", "the [signed copies](/agreements/)")
  : COMMITMENT_STATUS_TEXT.replace("the agreements page", "the [agreements page](/agreements/)");
