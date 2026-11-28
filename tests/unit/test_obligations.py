"""VO-015: every obligation is identified, described, designated and given an honest method."""
import unittest

from tests import support

METHODS = ("automated", "manual", "independent_review", "other")


class Base(unittest.TestCase):
    def checked(self, block):
        project = support.Project(self, spec=support.spec_text(support.section(block)))
        return project.validate()

    def broken(self, block, code_name, location):
        code, result, raw = self.checked(block)
        self.assertEqual(1, code, raw)
        self.assertIn(location, support.located(result, code_name), raw)
        self.assertIsNone(result["classification"], raw)


class WellFormed(Base):
    def test_each_method_and_designation_is_kept_as_recorded(self):
        obligations = [
            support.obligation(f"RVO-00{number}", priority, method)
            for number, (priority, method) in enumerate(
                zip(("mandatory", "recommended", "mandatory", "recommended"), METHODS), start=1)
        ]
        code, result, raw = self.checked(support.block(verification_obligations=obligations))
        self.assertEqual(0, code, raw)
        self.assertEqual(obligations, result["block"]["verification_obligations"])

    def test_each_defect_is_reported_by_name(self):
        for name in ("id", "requirement", "priority", "method", "rationale"):
            with self.subTest(missing=name):
                item = support.obligation()
                del item[name]
                self.broken(support.block(verification_obligations=[item]), "missing_field",
                            f"verification_obligations[0].{name}")
        wrong = {"id": "OB-1", "requirement": " ", "priority": "optional", "method": "ai_review", "rationale": 3}
        for name, value in wrong.items():
            with self.subTest(wrong=name):
                item = support.obligation(**{"ident" if name == "id" else name: value})
                self.broken(support.block(verification_obligations=[item]), "invalid_value",
                            f"verification_obligations[0].{name}")
        self.broken(support.block(verification_obligations=["RVO-001"]), "invalid_value",
                    "verification_obligations[0]")

    def test_a_duplicate_identifier_is_reported(self):
        block = support.block(verification_obligations=[support.obligation(), support.obligation()])
        self.broken(block, "invalid_value", "RVO-001")
        block = support.block(failure_scenarios=[support.scenario(), support.scenario()])
        self.broken(block, "invalid_value", "RS-001")

    def test_failure_scenarios_and_statements_cannot_be_empty(self):
        for name, value in (("id", "R-1"), ("scenario", ""), ("consequence", None)):
            with self.subTest(name):
                item = support.scenario(**{"ident" if name == "id" else name: value})
                self.broken(support.block(failure_scenarios=[item]), "invalid_value", f"failure_scenarios[0].{name}")
        for name in ("business_impact", "residual_risk"):
            with self.subTest(name):
                block = support.block(**{name: {"text": "  ", "provenance": "ai_accepted"}})
                self.broken(block, "invalid_value", f"{name}.text")


def removed(ident="RVO-003"):
    return support.obligation(ident, provenance="human_removed")


def decided_by_developer(**changes):
    values = {
        "verification_obligations": [
            support.obligation("RVO-001", provenance="human_edited"),
            support.obligation("RVO-002", provenance="human_added"),
        ],
        "removed_obligations": [removed()],
    }
    values.update(changes)
    return support.block(**values)


class Provenance(Base):
    """VO-014."""

    def test_edited_added_and_removed_are_identified(self):
        project = support.Project(self, spec=support.spec_text("## Declared Change Risk\n"))
        code, _, raw = project.save(decided_by_developer())
        self.assertEqual(0, code, raw)
        stored = project.stored_block()
        self.assertEqual(["human_edited", "human_added"],
                         [item["provenance"] for item in stored["verification_obligations"]])
        self.assertEqual([removed()], stored["removed_obligations"])
        summary = project.spec.read_text().split("```json")[0]
        for words in ("edited by the developer", "added by the developer", "removed by the developer"):
            self.assertIn(words, summary)

    def test_provenance_values_are_restricted(self):
        cases = {
            "verification_obligations[0].provenance": decided_by_developer(
                verification_obligations=[support.obligation(provenance="human_removed")]),
            "removed_obligations[0].provenance": decided_by_developer(
                removed_obligations=[support.obligation("RVO-003")]),
            "failure_scenarios[0].provenance": decided_by_developer(
                failure_scenarios=[support.scenario(provenance="human_removed")]),
            "business_impact.provenance": decided_by_developer(
                business_impact={"text": "x", "provenance": "human_added"}),
            "residual_risk.provenance": decided_by_developer(residual_risk={"text": "x"}),
        }
        for location, block in cases.items():
            with self.subTest(location):
                code, result, raw = self.checked(block)
                self.assertEqual(1, code, raw)
                self.assertIn(location, support.codes(result) and " ".join(
                    item["location"] for item in result["diagnostics"] if item["severity"] == "error"), raw)

    def test_the_removed_list_is_required(self):
        block = decided_by_developer()
        del block["removed_obligations"]
        self.broken(block, "missing_field", "removed_obligations")

    def test_reusing_a_removed_id_is_reported(self):
        block = decided_by_developer(removed_obligations=[removed("RVO-002")])
        self.broken(block, "invalid_value", "RVO-002")

    def test_a_rewrite_cannot_drop_or_reuse_an_identifier(self):
        project = support.Project(self, spec=support.spec_text("## Declared Change Risk\n"))
        self.assertEqual(0, project.save(decided_by_developer())[0])
        before = project.spec.read_bytes()
        kept = decided_by_developer()["verification_obligations"]
        cases = {
            "RVO-002 dropped without a record": decided_by_developer(verification_obligations=kept[:1]),
            "RVO-003 record dropped": decided_by_developer(removed_obligations=[]),
            "RVO-003 reused": decided_by_developer(
                verification_obligations=[*kept, support.obligation("RVO-003")], removed_obligations=[]),
        }
        for name, block in cases.items():
            with self.subTest(name):
                code, result, raw = project.save(block)
                self.assertEqual(1, code, raw)
                self.assertIn(name.split()[0], support.located(result, "invalid_value"), raw)
                self.assertEqual(before, project.spec.read_bytes())


if __name__ == "__main__":
    unittest.main()
