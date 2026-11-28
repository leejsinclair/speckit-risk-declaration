"""VO-008 and VO-013: unconfirmed is incomplete, and a draft confirmed unedited is complete."""
import unittest

from tests import support

SPEC = support.spec_text("## Declared Change Risk\n")


def drafted(classification="Low"):
    """A draft with a recommendation and no confirmation."""
    factors = [] if classification == "Low" else ["financial_calculation"]
    return support.block(classification, status="incomplete", risk_factors=factors)


class Unconfirmed(unittest.TestCase):
    def assert_incomplete(self, project, recommended):
        code, result, raw = project.validate()
        self.assertEqual(0, code, raw)
        self.assertEqual(("incomplete", None), (result["status"], result["classification"]), raw)
        self.assertEqual(support.EMPTY_DECISION, result["block"]["decision"], raw)
        self.assertEqual(recommended, result["block"]["recommendation"]["classification"], raw)
        text = project.spec.read_text()
        self.assertIn("**Status**: incomplete\n", text)
        self.assertIn("**Confirmed classification**: none\n", text)

    def test_declined_skipped_and_abandoned_save_incomplete(self):
        shapes = {
            "declined: every field null": dict(support.EMPTY_DECISION),
            "skipped: empty decision": {},
            "skipped: decision part filled with nulls": {"classification": None, "confirmed_by": None},
            "abandoned: no decision at all": None,
        }
        for recommended in ("Low", "Critical"):
            for name, decision in shapes.items():
                with self.subTest(name, recommended=recommended):
                    block = drafted(recommended)
                    if decision is None:
                        del block["decision"]
                    else:
                        block["decision"] = decision
                    project = support.Project(self, spec=SPEC)
                    code, result, raw = project.save(block)
                    self.assertEqual(0, code, raw)
                    self.assertEqual(("incomplete", None), (result["status"], result["classification"]), raw)
                    self.assert_incomplete(project, recommended)

    def test_a_low_draft_with_no_factors_is_not_low_until_confirmed(self):
        project = support.Project(self, spec=SPEC)
        block = support.block("Low", status="incomplete", risk_factors=[])
        code, _, raw = project.save(block)
        self.assertEqual(0, code, raw)
        self.assert_incomplete(project, "Low")

    def test_an_incomplete_block_with_any_decision_field_is_refused(self):
        for name, value in support.decision("Low").items():
            if value is None:
                continue
            with self.subTest(name):
                block = support.block("Low", status="incomplete")
                block["decision"][name] = value
                project = support.Project(self, spec=SPEC)
                code, result, raw = project.save(block)
                self.assertEqual(1, code, raw)
                self.assertIn(f"decision.{name}", support.located(result, "invalid_value"), raw)
                self.assertEqual(SPEC, project.spec.read_text())


def drafted_by_the_command():
    """A full draft with explicit unknowns, confirmed without any edit."""
    block = support.block(
        "Critical",
        recommendation=support.recommendation(
            "Critical", rationale="Customers are charged by this calculation, and a wrong fee is hard to reverse.",
        ),
        residual_risk={"text": "Unknown", "provenance": "ai_accepted"},
    )
    block["affected_components"] = [{"id": "billing.fee-engine", "kind": "label", "status": "declared_unverified"}]
    return block


SECTIONS = {
    "### AI recommendation (not a decision)": "Customers are charged by this calculation",
    "### Human decision": "Confirmed by J. Developer on 2026-11-28: Critical",
    "### Risk factors": "financial_calculation",
    "### Business impact": "Incorrect fees shown to customers.",
    "### Potential failure scenarios": "RS-001",
    "### Required verification": "RVO-001 (mandatory, automated)",
    "### Required review": "tech-lead",
    "### Residual risk": "Unknown",
}


class ConfirmedWithoutEdits(unittest.TestCase):
    """VO-013."""

    def saved(self, block):
        project = support.Project(self, spec=SPEC)
        code, result, raw = project.save(block)
        self.assertEqual(0, code, raw)
        return project

    def test_every_section_is_stored_and_readable_and_the_status_is_confirmed(self):
        project = self.saved(drafted_by_the_command())
        code, result, raw = project.validate()
        self.assertEqual(("confirmed", "Critical"), (result["status"], result["classification"]), raw)
        block = result["block"]
        alignment = drafted_by_the_command()["task_alignment"]
        self.assertEqual(drafted_by_the_command(), {**block, "task_alignment": alignment})
        items = block["failure_scenarios"] + block["verification_obligations"]
        items += [block["business_impact"], block["residual_risk"]]
        self.assertEqual({"ai_accepted"}, {item["provenance"] for item in items})
        text = project.spec.read_text()
        summary = text.split("```json")[0]
        for heading, content in SECTIONS.items():
            with self.subTest(heading):
                self.assertIn(heading, summary)
                body = summary.split(heading, 1)[1].split("\n### ", 1)[0]
                self.assertIn(content, body)
        self.assertIn("AI-drafted, accepted at confirmation", summary)

    def test_an_unconfirmed_draft_is_never_presented_as_accepted(self):
        block = drafted_by_the_command()
        block["assessment_status"] = "incomplete"
        block["decision"] = dict(support.EMPTY_DECISION)
        summary = self.saved(block).spec.read_text().split("```json")[0]
        self.assertIn("Not confirmed", summary)
        self.assertIn("AI draft, not confirmed", summary)
        self.assertNotIn("accepted at confirmation", summary)

    def test_a_block_with_a_section_left_out_is_not_complete(self):
        for name in ("business_impact", "risk_factors", "failure_scenarios", "verification_obligations",
                     "required_review", "residual_risk"):
            with self.subTest(name):
                block = drafted_by_the_command()
                del block[name]
                project = support.Project(self, spec=SPEC)
                code, result, raw = project.save(block)
                self.assertEqual(1, code, raw)
                self.assertIn(name, support.located(result, "missing_field"), raw)
                self.assertEqual(SPEC, project.spec.read_text())


if __name__ == "__main__":
    unittest.main()
