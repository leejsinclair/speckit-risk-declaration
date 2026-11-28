"""VO-005 and VO-012: confirming below the recommendation or a factor minimum needs the developer's reason."""
import unittest

from tests import support

CRITERIA = (support.ROOT / "templates" / "risk-criteria-default.md").read_text().replace(
    "{{date}}", "2026-11-20"
).replace("| financial_calculation | |", "| financial_calculation | Elevated |")

OWN_REASON = {"rationale": "The fee is only shown in an internal preview.", "rationale_source": "human_written"}
FACTORS = ["financial_calculation", "external_integration", "customer_harm"]


def assessment(confirmed, recommended, minimum="Elevated", **decided):
    return support.block(
        confirmed,
        criteria_version="2026-11-20",
        risk_factors=list(FACTORS),
        recommendation=support.recommendation(recommended, highest_factor_minimum=minimum),
        decision=support.decision(confirmed, **decided),
    )


class Base(unittest.TestCase):
    def project(self, criteria=CRITERIA):
        return support.Project(self, spec=support.spec_text("## Declared Change Risk\n"), criteria=criteria)

    def saved(self, block):
        project = self.project()
        code, result, raw = project.save(block)
        self.assertEqual(0, code, raw)
        _, checked, report = project.validate()
        return project, result, checked, report


class FactorsDoNotForce(Base):
    """VO-005."""

    def test_normal_below_a_factor_minimum_is_accepted_as_normal_and_all_factors_recorded(self):
        _, _, checked, raw = self.saved(assessment("Normal", "Normal", **OWN_REASON))
        self.assertEqual(("confirmed", "Normal"), (checked["status"], checked["classification"]), raw)
        self.assertEqual(FACTORS, checked["block"]["risk_factors"])
        self.assertTrue(checked["block"]["decision"]["below_recommendation"])


class BelowRecommendation(Base):
    """VO-012."""

    CASES = {
        "below the recommendation": ("Elevated", "Critical", "Elevated"),
        "below the factor minimum": ("Normal", "Normal", "Elevated"),
        "below the recommendation with no minimum": ("Low", "Normal", None),
    }

    def test_with_a_written_reason_it_is_saved_and_flagged(self):
        for name, (confirmed, recommended, minimum) in self.CASES.items():
            for claimed in (True, False, None):
                with self.subTest(name, claimed=claimed):
                    block = assessment(confirmed, recommended, minimum, below_recommendation=claimed, **OWN_REASON)
                    if minimum is None:
                        block["risk_factors"] = ["customer_harm"]
                    _, _, checked, raw = self.saved(block)
                    self.assertEqual(("confirmed", confirmed), (checked["status"], checked["classification"]), raw)
                    self.assertIs(True, checked["block"]["decision"]["below_recommendation"])

    def test_without_a_written_reason_it_is_saved_incomplete_and_says_why(self):
        for name, (confirmed, recommended, minimum) in self.CASES.items():
            for reason in ({"rationale": None, "rationale_source": None}, {}):
                with self.subTest(name, reason=reason):
                    block = assessment(confirmed, recommended, minimum, **reason)
                    if minimum is None:
                        block["risk_factors"] = ["customer_harm"]
                    project, result, checked, raw = self.saved(block)
                    self.assertIn("decision.rationale", support.located(result, "missing_field"))
                    self.assertEqual("incomplete", result["status"])
                    self.assertEqual(("incomplete", None), (checked["status"], checked["classification"]), raw)
                    self.assertEqual(support.EMPTY_DECISION, checked["block"]["decision"])
                    self.assertEqual(recommended, checked["block"]["recommendation"]["classification"])
                    self.assertIn("**Confirmed classification**: none", project.spec.read_text())

    def test_the_flag_is_false_when_not_below(self):
        _, _, checked, raw = self.saved(assessment("Critical", "Elevated", below_recommendation=True, **OWN_REASON))
        self.assertIs(False, checked["block"]["decision"]["below_recommendation"], raw)

    def test_a_stored_flag_that_hides_a_lower_confirmation_is_not_confirmed(self):
        block = assessment("Normal", "Critical", **OWN_REASON)
        project = support.Project(self, spec=support.spec_text(support.section(block)), criteria=CRITERIA)
        code, result, raw = project.validate()
        self.assertEqual(1, code, raw)
        self.assertIn("decision.below_recommendation", support.located(result, "invalid_value"), raw)
        self.assertIsNone(result["classification"], raw)

    def test_a_flagged_block_cannot_rest_on_the_ai_rationale(self):
        block = assessment("Normal", "Critical", below_recommendation=True)
        project = support.Project(self, spec=support.spec_text(support.section(block)))
        code, result, raw = project.validate()
        self.assertIn("decision.rationale_source", support.located(result, "invalid_value"), raw)
        self.assertIsNone(result["classification"], raw)

    def test_a_recorded_minimum_that_contradicts_the_criteria_is_refused(self):
        project = self.project()
        before = project.spec.read_bytes()
        code, result, raw = project.save(assessment("Normal", "Normal", None))
        self.assertEqual(1, code, raw)
        self.assertIn("recommendation.highest_factor_minimum", support.located(result, "invalid_value"), raw)
        self.assertEqual(before, project.spec.read_bytes())

    def test_changed_criteria_do_not_reopen_a_confirmed_assessment(self):
        block = support.block("Normal", criteria_version="2026-11-01", risk_factors=list(FACTORS))
        project = support.Project(self, spec=support.spec_text(support.section(block)), criteria=CRITERIA)
        code, result, raw = project.validate()
        self.assertEqual((0, "Normal"), (code, result.get("classification")), raw)


if __name__ == "__main__":
    unittest.main()
