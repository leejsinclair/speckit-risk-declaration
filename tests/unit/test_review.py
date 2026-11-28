"""VO-032: required review names role IDs from the project's vocabulary, never people."""
import unittest

from tests import support

CRITERIA = (support.ROOT / "templates" / "risk-criteria-default.md").read_text().replace("{{date}}", "2026-11-20")
CRITERIA = CRITERIA.replace("| tech-lead | Technical lead for the affected area |",
                            "| tech-lead | Technical lead for the affected area |\n| actuary | Pricing |")


class RequiredReview(unittest.TestCase):
    def checked(self, review, criteria=CRITERIA):
        block = support.block(required_review=review, criteria_version="2026-11-20" if criteria else
                              "built-in defaults")
        project = support.Project(self, spec=support.spec_text(support.section(block)), criteria=criteria)
        return project, *project.validate()

    def test_defined_role_ids_are_accepted(self):
        for criteria, roles in ((CRITERIA, ["tech-lead", "actuary"]), (None, ["security", "domain-finance"])):
            with self.subTest(roles):
                _, code, result, raw = self.checked({"roles": roles, "rationale": "Pricing change."}, criteria)
                self.assertEqual(0, code, raw)
                self.assertNotIn("unknown_role", support.codes(result), raw)

    def test_an_unknown_role_is_kept_and_warned(self):
        for criteria, role in ((CRITERIA, "pricing-guild"), (None, "actuary")):
            with self.subTest(role):
                project, code, result, raw = self.checked({"roles": [role], "rationale": "x"}, criteria)
                self.assertEqual(0, code, raw)
                self.assertIn(role, support.located(result, "unknown_role"), raw)
                self.assertEqual("warning", next(
                    item["severity"] for item in result["diagnostics"] if item["code"] == "unknown_role"))
                self.assertEqual([role], project.stored_block()["required_review"]["roles"])

    def test_no_roles_needs_a_reason(self):
        for review in ({"roles": [], "rationale": ""}, {"roles": []}):
            with self.subTest(review):
                _, code, result, raw = self.checked(review)
                self.assertEqual(1, code, raw)
                self.assertIn("required_review.rationale", raw)
                self.assertIsNone(result["classification"], raw)
        _, code, _, raw = self.checked({"roles": [], "rationale": "Internal text change; the author checks it."})
        self.assertEqual(0, code, raw)

    def test_the_shape_is_checked(self):
        cases = {
            "required_review.roles": {"roles": "tech-lead", "rationale": "x"},
            "required_review.rationale": {"roles": ["tech-lead"], "rationale": 4},
        }
        for location, review in cases.items():
            with self.subTest(location):
                _, code, result, raw = self.checked(review)
                self.assertIn(location, support.located(result, "invalid_value"), raw)

    def test_the_summary_lists_role_ids_and_no_people(self):
        project = support.Project(
            self, spec=support.spec_text("## Declared Change Risk\n"), criteria=CRITERIA)
        block = support.block(
            criteria_version="2026-11-20", required_review={"roles": ["actuary"], "rationale": "Pricing."})
        code, result, raw = project.save(block)
        self.assertEqual(0, code, raw)
        summary = project.spec.read_text().split("```json")[0]
        review = summary.split("### Required review", 1)[1].split("\n### ", 1)[0]
        self.assertEqual("- Roles: actuary\n- Reason: Pricing.", review.strip())


if __name__ == "__main__":
    unittest.main()
