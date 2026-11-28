"""VO-031: a pull request is linked only by a complete reference to things that exist."""
import unittest

from tests import support

TASKS = "# Tasks\n\n- [ ] T012 [US1] Add tests for RVO-001\n- [X] T013 [US1] Round fees\n\nSee T099 later.\n"


class Parse(unittest.TestCase):
    def setUp(self):
        block = support.block(
            verification_obligations=[support.obligation("RVO-001"), support.obligation("RVO-002")],
            removed_obligations=[support.obligation("RVO-003", provenance="human_removed")],
        )
        self.project = support.Project(self, spec=support.spec_text(support.section(block)), tasks=TASKS)

    def parse(self, text):
        path = self.project.root / "pr.txt"
        support.write(path, text)
        code, result, raw = support.run("pr-ref", "parse", "--feature-dir", self.project.feature, "--text", path)
        self.assertEqual(0, code, raw)
        code, piped, raw_piped = support.run(
            "pr-ref", "parse", "--feature-dir", self.project.feature, "--stdin", stdin=text)
        self.assertEqual(result, piped, raw_piped)
        return result, raw

    def test_a_complete_reference_is_linked_in_a_description_and_in_trailers(self):
        description = (
            "## What\n\nRounds fees.\n\n```text\nSpec: specs/001-demo\nImplements: T012, T013\n"
            "Addresses: RVO-001\n```\n"
        )
        trailers = (
            "Round fees\r\n\r\nSpec: specs/001-demo/\r\nImplements: T012\r\nAddresses: RVO-001, RVO-002\r\n"
            "Co-Authored-By: someone\r\n\r\nFix\r\n\r\nSpec: specs/001-demo\r\nImplements: T013\r\n"
        )
        for text, implements, addresses in (
            (description, ["T012", "T013"], ["RVO-001"]),
            (trailers, ["T012", "T013"], ["RVO-001", "RVO-002"]),
            ("Spec: specs/001-demo\n", [], []),
        ):
            with self.subTest(text=text):
                result, raw = self.parse(text)
                self.assertEqual(
                    {"spec": "specs/001-demo", "implements": implements, "addresses": addresses, "linked": True,
                     "problems": []}, result, raw)

    def test_each_other_case_is_reported_and_unlinked(self):
        head = "Spec: specs/001-demo\n"
        cases = {
            "no Spec line": "Implements: T012\nAddresses: RVO-001\n",
            "nothing at all": "Rounds fees.\n",
            "T099": head + "Implements: T012, T099\n",
            "RVO-009": head + "Addresses: RVO-009\n",
            "RVO-003": head + "Addresses: RVO-003\n",
            "T01x": head + "Implements: T01x\n",
            "specs/002-other": "Spec: specs/002-other\n",
            "../001-demo": "Spec: ../001-demo\n",
            "more than one": head + "Spec: specs/002-other\n",
        }
        for name, text in cases.items():
            with self.subTest(name):
                result, raw = self.parse(text)
                self.assertFalse(result["linked"], raw)
                self.assertTrue(result["problems"], raw)
                if name not in ("no Spec line", "nothing at all"):
                    self.assertIn(name, " ".join(result["problems"]), raw)


if __name__ == "__main__":
    unittest.main()
