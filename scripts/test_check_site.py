"""Unit tests for the site's forbidden-claim patterns."""

import unittest

from scripts.check_site import FORBIDDEN_TEXT


# One rejected claim and one allowed counterpart per rule, in rule order.
CLAIM_CASES = (
    (
        "Elixpo is accepted as a GSoC 2027 mentoring organisation.",
        "Elixpo is applying to be a GSoC 2027 mentoring organisation.",
    ),
    (
        "Elixpo is an accepted mentoring organisation for GSoC 2027.",
        "Elixpo is an applicant mentoring organisation for GSoC 2027.",
    ),
    (
        "Elixpo is participating in GSoC 2027.",
        "Elixpo is applying to participate in GSoC 2027.",
    ),
    (
        "Elixpo lists 6+ projects for GSoC 2027.",
        "Elixpo lists 6 project ideas for GSoC 2027.",
    ),
    (
        "Elixpo × GSoC is confirmed for 2027.",
        "Elixpo is applying to GSoC for 2027.",
    ),
    (
        "Elixpo is a GSoC 2027 partner.",
        "Elixpo is a GSoC 2027 applicant.",
    ),
    (
        "Elixpo is a global community.",
        "Elixpo is an open-source community.",
    ),
)


class ForbiddenTextTests(unittest.TestCase):
    def test_each_rule_rejects_its_forbidden_claim(self):
        self.assertEqual(len(FORBIDDEN_TEXT), len(CLAIM_CASES))
        for pattern, (rejected, _) in zip(FORBIDDEN_TEXT, CLAIM_CASES):
            with self.subTest(pattern=pattern.pattern, sentence=rejected):
                self.assertIsNotNone(pattern.search(rejected))

    def test_honest_counterparts_pass_all_rules(self):
        for _, allowed in CLAIM_CASES:
            with self.subTest(sentence=allowed):
                matches = [pattern.pattern for pattern in FORBIDDEN_TEXT if pattern.search(allowed)]
                self.assertEqual(matches, [])

    def test_conditional_acceptance_is_currently_rejected(self):
        sentence = "Mentoring will go ahead only if Elixpo is accepted."
        self.assertTrue(any(pattern.search(sentence) for pattern in FORBIDDEN_TEXT))
