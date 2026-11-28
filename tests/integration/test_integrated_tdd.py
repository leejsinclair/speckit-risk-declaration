"""VO-034: Integrated TDD artefacts are read for citations and never written."""
import unittest

from tests import support

PLAN = """# Plan

## Verification Plan

### Verification obligations

| ID | Requirements | Scenario | Expected outcome | Level | Origin |
|----|--------------|----------|------------------|-------|--------|
| VO-001 | FR-001 | Boundary values (RVO-001) | Fees are rounded | unit | planned |
"""
TASKS = """# Tasks

- [ ] T001 [US1] [VO-001] Write the failing review checklist for RVO-002 in `tests/test_fees.py`
"""
TDD_FILES = {
    "specs/001-demo/tests/tdd-evidence.md": "# TDD Evidence\n\nRVO-003\n",
    "specs/001-demo/tests/behaviour-checklist.md": "# Behaviour Checklist\n\nRVO-003\n",
    ".specify/extensions.yml": "installed:\n- integrated-tdd\n",
    ".specify/extensions/integrated-tdd/templates/tdd-process-rules.md": "# Rules\n",
    ".specify/extensions/integrated-tdd/extension.yml": "schema_version: '1.0'\n",
}


class IntegratedTdd(unittest.TestCase):
    def test_citations_are_recognised_and_nothing_of_integrated_tdd_changes(self):
        project = support.Project(self, spec=support.spec_text("## Declared Change Risk\n"), plan=PLAN, tasks=TASKS)
        for name, text in TDD_FILES.items():
            support.write(project.root / name, text)
        block = support.block(
            "Elevated",
            verification_obligations=[support.obligation(f"RVO-00{number}") for number in (1, 2, 3)],
        )
        before = project.snapshot()
        code, _, raw = project.save(block)
        self.assertEqual(0, code, raw)
        code, result, raw = support.run("align", "--feature-dir", project.feature)
        self.assertEqual(0, code, raw)
        code, _, raw = project.save(block, "--mode", "recheck")
        self.assertEqual(0, code, raw)

        # RVO-003 appears only in Integrated TDD's own files, which are not the plan or tasks.
        self.assertEqual(["RVO-003 is not cited in plan.md or tasks.md."], result["task_alignment"]["gaps"], raw)
        after = project.snapshot()
        changed = {name for name in set(before) | set(after) if before.get(name) != after.get(name)}
        self.assertEqual({"specs/001-demo/spec.md", "block.json"}, changed)
        stored = project.stored_block()
        for obligation in stored["verification_obligations"]:
            self.assertFalse({"verified", "evidence", "result"} & set(obligation))


if __name__ == "__main__":
    unittest.main()
