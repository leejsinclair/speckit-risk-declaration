"""VO-038: the criteria file is created once from the defaults and never touched again."""
import datetime
import unittest

from tests import support

TEMPLATE = (support.ROOT / "templates" / "risk-criteria-default.md").read_text()
SPEC = support.spec_text("## Declared Change Risk\n")
SAYS_DEFAULTS = "default criteria (extension defaults)"


class FirstAssessment(unittest.TestCase):
    def init(self, project, *extra):
        code, result, raw = support.run("criteria", "init", *extra, cwd=project.root)
        self.assertEqual(0, code, raw)
        return result

    def test_the_file_is_created_from_the_defaults_with_one_decision(self):
        project = support.Project(self, spec=SPEC)
        before = datetime.date.today().isoformat()
        result = self.init(project)
        self.assertEqual("created", result.get("result"))
        text = project.criteria.read_text()
        dates = {before, datetime.date.today().isoformat()}
        self.assertIn(text, {TEMPLATE.replace("{{date}}", date) for date in dates})
        code, criteria, raw = support.run("criteria", "read", cwd=project.root)
        self.assertEqual(0, code, raw)
        self.assertEqual(1, len(criteria["decision_log"]))
        self.assertIn(criteria["version"], dates)
        self.assertTrue(criteria["uses_defaults"], raw)
        self.assertEqual([], criteria["diagnostics"], raw)

    def test_the_assessment_says_default_criteria_were_used(self):
        project = support.Project(self, spec=SPEC)
        self.init(project)
        version = support.run("criteria", "read", cwd=project.root)[1]["version"]
        code, _, raw = project.save(support.block(criteria_version=version))
        self.assertEqual(0, code, raw)
        self.assertIn(SAYS_DEFAULTS, project.spec.read_text().split("```json")[0])

    def test_an_edited_file_is_left_byte_for_byte(self):
        project = support.Project(self, spec=SPEC)
        self.init(project)
        edited = project.criteria.read_bytes().replace(b"| financial_calculation | |",
                                                       b"| financial_calculation | Elevated |") + b"\r\nOur note.\n"
        project.criteria.write_bytes(edited)
        self.assertEqual("exists", self.init(project)["result"])
        self.assertEqual("exists", self.init(project, "--path", project.criteria)["result"])
        criteria = support.run("criteria", "read", cwd=project.root)[1]
        self.assertFalse(criteria["uses_defaults"])
        block = support.block(
            "Elevated", criteria_version=criteria["version"],
            recommendation=support.recommendation("Elevated", highest_factor_minimum="Elevated"),
        )
        code, _, raw = project.save(block)
        self.assertEqual(0, code, raw)
        self.assertNotIn(SAYS_DEFAULTS, project.spec.read_text())
        self.assertEqual(edited, project.criteria.read_bytes())

    def test_something_unreadable_at_the_path_is_not_replaced(self):
        project = support.Project(self, spec=SPEC)
        project.criteria.mkdir(parents=True)
        self.assertEqual("exists", self.init(project)["result"])
        self.assertTrue(project.criteria.is_dir())
        project = support.Project(self, spec=SPEC)
        project.criteria.parent.mkdir(parents=True)
        target = project.root / "elsewhere.md"
        project.criteria.symlink_to(target)
        self.assertEqual("exists", self.init(project)["result"])
        self.assertFalse(target.exists())


if __name__ == "__main__":
    unittest.main()
