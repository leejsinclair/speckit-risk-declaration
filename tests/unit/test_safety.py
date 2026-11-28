"""VO-025: text that looks like code is data. It is kept verbatim and nothing is executed."""
import sys
import unittest

from tests import support

sys.path.insert(0, str(support.HELPER.parent))


def hostile(marker):
    return [
        f"$(touch {marker})",
        f"`touch {marker}`",
        f"; touch {marker} #",
        "<script>alert(1)</script>",
        "{{ 7*7 }} {% include 'x' %} ${HOME}",
        f"__import__('os').system('touch {marker}')",
        f"eval(open('{marker}', 'w'))",
    ]


class HostileValues(unittest.TestCase):
    def test_block_values_are_kept_verbatim_and_nothing_runs(self):
        import declared_risk

        project = support.Project(self)
        marker = project.root / "pwned"
        for value in hostile(marker):
            with self.subTest(value):
                block = support.block(risk_factors=[value])
                block["business_impact"]["text"] = value
                block["recommendation"]["rationale"] = value
                block[value] = value
                support.write(project.spec, support.spec_text(declared_risk.render_section(block)))
                before = project.snapshot()
                code, result, raw = project.validate()
                self.assertEqual(0, code, raw)
                self.assertEqual(block, result["block"])
                self.assertEqual(block, project.stored_block())
                self.assertEqual(before, project.snapshot())
                self.assertFalse(marker.exists())

    def test_criteria_values_are_kept_verbatim_and_nothing_runs(self):
        project = support.Project(self)
        marker = project.root / "pwned"
        for value in hostile(marker):
            with self.subTest(value):
                cell = value.replace("|", "\\\\|")
                support.write(project.criteria, (
                    "# Risk Criteria\n\nFormat: 1\n\n## Classes\n\n| Class | Definition |\n|---|---|\n"
                    f"| Low | {cell} |\n\n## Factor rules\n\n"
                    "| Factor | Minimum class | Default obligations | Roles |\n|---|---|---|---|\n"
                    f"| customer_harm | | {cell} | ops |\n\n## Roles\n\n| Role ID | Description |\n|---|---|\n"
                    f"| ops | {cell} |\n\n## Decision log\n\n| Date | Change | Rationale | Decided by |\n"
                    f"|---|---|---|---|\n| 2026-11-01 | {cell} | {cell} | {cell} |\n"
                ))
                before = project.snapshot()
                code, result, raw = support.run("criteria", "read", "--path", project.criteria, cwd=project.root)
                self.assertEqual(0, code, raw)
                classes = {row["class"]: row["definition"] for row in result["classes"]}
                self.assertEqual(value, classes["Low"], raw)
                self.assertEqual(value, result["roles"][0]["description"], raw)
                self.assertEqual(value, result["decision_log"][0]["decided_by"], raw)
                self.assertEqual(before, project.snapshot())
                self.assertFalse(marker.exists())


if __name__ == "__main__":
    unittest.main()
