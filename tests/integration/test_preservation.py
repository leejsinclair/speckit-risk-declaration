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
        spec = {"specs/001-demo/spec.md"}

        # Each step with the files it must change and the files it may change.
        steps = (
            (("write", "--spec", project.spec, "--block", draft), spec, spec),
            (("validate", "--spec", project.spec), set(), set()),
            (("align", "--feature-dir", project.feature), set(), set()),
            (("write", "--spec", project.spec, "--block", draft, "--mode", "recheck"), set(), spec),
        )
        for step, required, allowed in steps:
            code, _, raw = support.run(*step, cwd=project.root)
            self.assertEqual(0, code, raw)
            after = project.snapshot()
            changed = {name for name in set(before) | set(after) if before.get(name) != after.get(name)}
            self.assertLessEqual(required, changed, step[0])
            self.assertLessEqual(changed, allowed, step[0])
            before = after
            text = after["specs/001-demo/spec.md"].decode()
            self.assertEqual(BEFORE, text.split("## Declared Change Risk", 1)[0])
            self.assertTrue(text.endswith("```\n\n" + AFTER), text)


if __name__ == "__main__":
    unittest.main()
