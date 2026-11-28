"""VO-042: the contract's full example block is valid and holds every field consumers rely on."""
import json
import re
import unittest

from tests import support

CONTRACT = support.ROOT / "specs" / "001-declared-change-risk" / "contracts" / "declared-risk-metadata.md"


def example():
    text = CONTRACT.read_text(encoding="utf-8").split("## Schema version 1", 1)[1]
    return re.search(r"```json\n(.*?)\n```", text, re.S).group(1)


class ContractExample(unittest.TestCase):
    def setUp(self):
        self.block = json.loads(example())
        self.project = support.Project(
            self, spec=support.spec_text(support.section(self.block, raw=example())))

    def test_the_example_validates_with_no_errors(self):
        code, result, raw = self.project.validate()
        self.assertEqual(0, code, raw)
        self.assertEqual([], support.codes(result, "error"), raw)
        self.assertEqual(("confirmed", "Critical"), (result["status"], result["classification"]), raw)
        self.assertEqual([], result["diagnostics"], raw)
        self.assertEqual(self.block, result["block"])

    def test_the_example_holds_every_field_the_specification_requires(self):
        block = self.block
        self.assertIsInstance(block["decision"]["below_recommendation"], bool)
        self.assertTrue(block["criteria_version"])
        self.assertTrue(block["failure_scenarios"][0]["provenance"])
        self.assertTrue(block["verification_obligations"][0]["provenance"])
        self.assertTrue(block["business_impact"]["provenance"])
        self.assertTrue(block["residual_risk"]["provenance"])
        self.assertTrue(block["decision"]["critical_review"]["reviewed_scenarios"])
        self.assertTrue(block["decision"]["critical_review"]["reviewed_mandatory_obligations"])
        self.assertTrue(block["superseded_decisions"])
        self.assertTrue(block["required_review"]["roles"])
        self.assertEqual(
            {item["id"] for item in block["verification_obligations"]}, set(block["obligation_scope"]))
        self.assertTrue(block["affected_components"])

    def test_a_consumer_can_evaluate_the_example(self):
        support.write(self.project.tasks, "# Tasks\n\n- [ ] T012 [US1] RVO-001\n- [ ] T013 [US1] Fix\n")
        description = self.project.root / "pr.txt"
        support.write(description, "Spec: specs/001-demo\nImplements: T012, T013\nAddresses: RVO-001\n")
        code, result, raw = support.run(
            "pr-ref", "evaluate", "--feature-dir", self.project.feature, "--pr", description)
        self.assertEqual(0, code, raw)
        self.assertEqual(("Critical", "class", []), (
            result["declared_floor"], result["routing"]["route"], result["routing"]["triage_roles"]), raw)


if __name__ == "__main__":
    unittest.main()
