"""VO-018: the assessment and re-check change nothing but the risk section of spec.md."""
import unittest

from tests import support

BEFORE = "# Feature Specification: Fees\n\nIntro with `code` and a table.\n\n| a | b |\n|---|---|\n\n"
AFTER = "## Requirements\n\n- **FR-001**: Round fees.\n\n```text\n## Declared Change Risk\n```\n\n"
EVIDENCE = "# TDD Evidence\n\n| Seq | Obligations |\n|---|---|\n| 1 | VO-001 RVO-001 |\n"


class Preservation(unittest.TestCase):
    def test_only_the_risk_section_changes(self):
        project = support.Project(
            self,
            spec=BEFORE + "## Declared Change Risk\n\n" + AFTER,
            plan="# Plan\n\nRVO-001\n",
            tasks="# Tasks\n\n- [ ] T001 RVO-001 in `src/fees.py`\n",
            criteria=(support.ROOT / "templates" / "risk-criteria-default.md").read_text().replace(
                "{{date}}", "2026-11-20"),
        )
        support.write(project.feature / "tests" / "tdd-evidence.md", EVIDENCE)
        draft = project.block_file(support.block("Elevated", criteria_version="2026-11-20"))
        before = project.snapshot()

        steps = (
            ("write", "--spec", project.spec, "--block", draft),
            ("validate", "--spec", project.spec),
            ("align", "--feature-dir", project.feature),
            ("write", "--spec", project.spec, "--block", draft, "--mode", "recheck"),
        )
        for step in steps:
            code, _, raw = support.run(*step, cwd=project.root)
            self.assertEqual(0, code, raw)
            after = project.snapshot()
            changed = {name for name in set(before) | set(after) if before.get(name) != after.get(name)}
            self.assertEqual({"specs/001-demo/spec.md"}, changed, step[0])
            text = after["specs/001-demo/spec.md"].decode()
            self.assertEqual(BEFORE, text.split("## Declared Change Risk", 1)[0])
            self.assertTrue(text.endswith("```\n\n" + AFTER), text)


if __name__ == "__main__":
    unittest.main()
