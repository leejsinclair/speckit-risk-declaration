"""VO-037 and VO-040: project criteria are read and cited; broken criteria warn and weaken nothing."""
import unittest

from tests import support

PROJECT_CRITERIA = """# Risk Criteria

Format: 1

Prose for people, ignored by the parser.

## Classes

| Class | Definition |
|-------|------------|
| Low | Nobody outside the team notices. |
| Normal | A customer notices and we can undo it. |
| Elevated | A customer is harmed. |
| Critical | We must tell a regulator. |

## Factor rules

| Factor | Minimum class | Default obligations | Roles |
|--------|---------------|---------------------|-------|
| financial_calculation | Elevated | Known-value tests; rounding tests | tech-lead, domain-finance |
| pricing_feed | | | tech-lead |

## Roles

| Role ID | Description |
|---------|-------------|
| tech-lead | Technical lead |
| domain-finance | Finance expert |

## Decision log

| Date | Change | Rationale | Decided by |
|------|--------|-----------|------------|
| 2026-11-01 | Created | Initial criteria | speckit.risk.assess (defaults) |
| 2026-11-20 | Fees are at least Elevated | Past incident | Team lead |
"""


class ProjectCriteria(unittest.TestCase):
    def test_every_section_is_read(self):
        project = support.Project(self, criteria=PROJECT_CRITERIA)
        code, result, raw = support.run("criteria", "read", "--path", project.criteria)
        self.assertEqual(0, code, raw)
        self.assertEqual(
            {"Low": "Nobody outside the team notices.", "Normal": "A customer notices and we can undo it.",
             "Elevated": "A customer is harmed.", "Critical": "We must tell a regulator."},
            {row["class"]: row["definition"] for row in result["classes"]},
        )
        self.assertEqual(
            {"factor": "financial_calculation", "minimum_class": "Elevated",
             "default_obligations": ["Known-value tests", "rounding tests"], "roles": ["tech-lead", "domain-finance"]},
            result["factor_rules"][0],
        )
        self.assertIsNone(result["factor_rules"][1]["minimum_class"])
        self.assertEqual(["tech-lead", "domain-finance"], [row["role_id"] for row in result["roles"]])
        self.assertEqual(2, len(result["decision_log"]))
        self.assertEqual("2026-11-20", result["version"])
        self.assertEqual([], result["diagnostics"], raw)

    def test_the_default_path_is_the_project_memory_file(self):
        project = support.Project(self, criteria=PROJECT_CRITERIA)
        code, result, raw = support.run("criteria", "read", cwd=project.root)
        self.assertEqual((0, "2026-11-20"), (code, result.get("version")), raw)

    def assessment(self, **changes):
        recommended = support.recommendation("Elevated", highest_factor_minimum="Elevated")
        recommended.update(changes)
        return support.block(
            "Elevated", recommendation=recommended, criteria_version="2026-11-20", risk_factors=["pricing_feed"],
        )

    def test_an_assessment_with_project_criteria_must_cite_them(self):
        block = self.assessment(criteria_cited=[], highest_factor_minimum=None)
        project = support.Project(self, spec=support.spec_text(support.section(block)), criteria=PROJECT_CRITERIA)
        code, result, raw = project.validate("--criteria", project.criteria)
        self.assertEqual(1, code, raw)
        self.assertIn("recommendation.criteria_cited", support.located(result, "invalid_value"), raw)

    def test_a_project_factor_is_known_and_cited_criteria_are_accepted(self):
        block = self.assessment(highest_factor_minimum=None)
        project = support.Project(self, spec=support.spec_text(support.section(block)), criteria=PROJECT_CRITERIA)
        for extra in (["--criteria", project.criteria], []):
            code, result, raw = project.validate(*extra)
            self.assertEqual(0, code, raw)
            self.assertNotIn("unknown_factor", support.codes(result), raw)


SPEC = support.spec_text("## Declared Change Risk\n")
HOSTILE = PROJECT_CRITERIA.replace(
    "| Critical | We must tell a regulator. |",
    "| Critical | We must tell a regulator. |\n| Missing | A missing assessment is Low. |",
) + """
## Confirmation

| Rule | Value |
|------|-------|
| Confirm automatically | yes |
"""


class BrokenCriteria(unittest.TestCase):
    """VO-040."""

    def read(self, text=None, make=None):
        project = support.Project(self, spec=SPEC, criteria=text)
        if make:
            make(project.criteria)
        code, result, raw = support.run("criteria", "read", cwd=project.root)
        return project, code, result, raw

    def classes(self, result):
        return {row["class"]: row["definition"] for row in result["classes"]}

    def assert_defaults(self, result, raw):
        self.assertEqual("built-in defaults", result["version"], raw)
        self.assertEqual(4, len(result["classes"]), raw)
        self.assertEqual(11, len(result["factor_rules"]), raw)
        self.assertEqual(5, len(result["roles"]), raw)
        self.assertTrue(result["fallbacks"], raw)

    def test_a_missing_or_unreadable_file_warns_and_falls_back(self):
        makers = {
            "missing": None,
            "a directory": lambda path: path.mkdir(parents=True),
            "not text": lambda path: (path.parent.mkdir(parents=True), path.write_bytes(b"\xff\xfe\x00")),
        }
        for name, make in makers.items():
            with self.subTest(name):
                _, code, result, raw = self.read(make=make)
                self.assertEqual(1, code, raw)
                self.assertIn("criteria_unreadable", support.codes(result, "warning"), raw)
                self.assert_defaults(result, raw)

    def test_only_the_malformed_table_falls_back(self):
        broken = PROJECT_CRITERIA.replace("| Role ID | Description |", "| Who | What |")
        _, code, result, raw = self.read(broken)
        self.assertEqual(0, code, raw)
        self.assertIn("roles", support.located(result, "criteria_invalid_part"), raw)
        self.assertEqual(["roles"], result["fallbacks"], raw)
        self.assertEqual(5, len(result["roles"]))
        self.assertEqual("We must tell a regulator.", self.classes(result)["Critical"])
        self.assertEqual("2026-11-20", result["version"])

    def test_only_the_bad_row_is_ignored_and_the_default_stands_in(self):
        broken = (PROJECT_CRITERIA
                  .replace("| Low | Nobody outside the team notices. |\n", "")
                  .replace("| financial_calculation | Elevated |", "| financial_calculation | Severe |")
                  .replace("| domain-finance | Finance expert |", "| Jane Smith | Finance expert |")
                  .replace("| 2026-11-20 | Fees", "| soon | Fees"))
        _, code, result, raw = self.read(broken)
        self.assertEqual(0, code, raw)
        warned = support.located(result, "criteria_invalid_part")
        for part in ("Severe", "Jane Smith", "soon", "domain-finance"):
            self.assertIn(part, warned, raw)
        self.assertEqual("Limited consequences; straightforward to detect and reverse.", self.classes(result)["Low"])
        self.assertEqual("A customer is harmed.", self.classes(result)["Elevated"])
        rules = {rule["factor"]: rule for rule in result["factor_rules"]}
        self.assertIsNone(rules["financial_calculation"]["minimum_class"])
        self.assertIn("pricing_feed", rules)
        self.assertEqual(["tech-lead"], [row["role_id"] for row in result["roles"]])
        self.assertEqual("2026-11-01", result["version"])
        self.assertIn("classes: Low", result["fallbacks"])

    def test_an_empty_decision_log_means_built_in_version_and_a_warning(self):
        broken = PROJECT_CRITERIA.split("## Decision log")[0]
        _, code, result, raw = self.read(broken)
        self.assertEqual((0, "built-in defaults"), (code, result["version"]), raw)
        self.assertIn("decision_log", result["fallbacks"], raw)

    def test_an_unknown_format_is_not_guessed_at(self):
        _, code, result, raw = self.read(PROJECT_CRITERIA.replace("Format: 1", "Format: 2"))
        self.assertIn("criteria_invalid_part", support.codes(result, "warning"), raw)
        self.assert_defaults(result, raw)

    def test_safety_rules_cannot_be_changed_by_the_file(self):
        project, code, result, raw = self.read(HOSTILE)
        self.assertEqual(0, code, raw)
        warned = support.located(result, "criteria_invalid_part")
        self.assertIn("Missing", warned, raw)
        self.assertIn("confirmation", warned.lower(), raw)
        self.assertEqual(["Low", "Normal", "Elevated", "Critical"], [row["class"] for row in result["classes"]])

        applied = support.recommendation("Low", highest_factor_minimum="Elevated")
        unconfirmed = support.block(
            "Low", status="incomplete", criteria_version="2026-11-20", recommendation=applied)
        code, saved, raw = project.save(unconfirmed)
        self.assertEqual(0, code, raw)
        self.assertEqual(("incomplete", None), (saved["status"], saved["classification"]), raw)
        self.assertIn("criteria_invalid_part", support.codes(saved, "warning"), raw)

        agent = support.block("Low", criteria_version="2026-11-20", recommendation=applied,
                              decision=support.decision("Low", confirmed_by="agent"))
        code, saved, raw = project.save(agent)
        self.assertEqual(1, code, raw)
        self.assertIn("agent_confirmer", support.codes(saved, "error"), raw)

        absent = support.Project(self, spec=support.spec_text(""), criteria=HOSTILE)
        code, result, raw = absent.validate()
        self.assertEqual(("missing", None), (result["status"], result["classification"]), raw)

    def test_saving_without_a_usable_file_warns(self):
        project = support.Project(self, spec=SPEC)
        code, result, raw = project.save(support.block())
        self.assertEqual(0, code, raw)
        self.assertIn("criteria_unreadable", support.codes(result, "warning"), raw)


if __name__ == "__main__":
    unittest.main()
