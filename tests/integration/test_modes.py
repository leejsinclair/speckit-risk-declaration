"""VO-002 and VO-044: what is claimed about the plan and tasks depends on whether they exist."""
import unittest

from tests import support

SPEC = support.spec_text("## Declared Change Risk\n")
PLAN = "# Plan\n\nBoundary tests for RVO-001.\n"
TASKS = "# Tasks\n\n- [ ] T001 Boundary tests for RVO-001 in `tests/test_fees.py`\n"


def draft(**changes):
    """A draft that wrongly claims alignment; the helper derives it from the files."""
    block = support.block(
        "Elevated",
        verification_obligations=[support.obligation("RVO-001"), support.obligation("RVO-002")],
        task_alignment={"status": "clear", "checked_on": "2026-11-28", "gaps": [], "orphaned_references": [],
                        "missing_inputs": [], "late_assessment": False},
    )
    block.update(changes)
    return block


class Base(unittest.TestCase):
    def saved(self, project, block=None, *extra):
        code, result, raw = project.save(block or draft(), *extra)
        self.assertEqual(0, code, raw)
        return project.stored_block()["task_alignment"]


class SpecificationOnly(Base):
    """VO-002."""

    def test_the_assessment_is_written_and_alignment_is_not_applicable(self):
        project = support.Project(self, spec=SPEC)
        alignment = self.saved(project)
        self.assertEqual("not_applicable", alignment["status"])
        self.assertEqual([], alignment["gaps"])
        self.assertFalse(alignment["late_assessment"])
        self.assertEqual(["spec.md"], [path.name for path in project.feature.iterdir()])

    def test_a_plan_without_tasks_is_still_not_applicable(self):
        project = support.Project(self, spec=SPEC, plan=PLAN)
        self.assertEqual("not_applicable", self.saved(project)["status"])


class AfterTasks(Base):
    """VO-044."""

    def test_a_first_assessment_runs_the_recheck_and_records_that_it_was_late(self):
        project = support.Project(self, spec=SPEC, plan=PLAN, tasks=TASKS)
        alignment = self.saved(project)
        self.assertEqual("gaps", alignment["status"])
        self.assertEqual(["RVO-002 is not cited in plan.md or tasks.md."], alignment["gaps"])
        self.assertTrue(alignment["late_assessment"])
        self.assertIn("obligations were not available when the plan was written", project.spec.read_text())

    def test_the_late_mark_stays_through_a_recheck(self):
        project = support.Project(self, spec=SPEC, plan=PLAN, tasks=TASKS)
        self.saved(project)
        support.write(project.tasks, TASKS + "- [ ] T002 Review RVO-002\n")
        alignment = self.saved(project, draft(), "--mode", "recheck")
        self.assertEqual(("clear", True), (alignment["status"], alignment["late_assessment"]))

    def test_an_assessment_made_before_tasks_is_never_marked_late(self):
        project = support.Project(self, spec=SPEC)
        self.saved(project)
        support.write(project.plan, PLAN)
        support.write(project.tasks, TASKS)
        alignment = self.saved(project, draft(), "--mode", "recheck")
        self.assertEqual(("gaps", False), (alignment["status"], alignment["late_assessment"]))

    def test_a_recheck_without_tasks_is_unavailable(self):
        project = support.Project(self, spec=SPEC, plan=PLAN)
        self.saved(project)
        alignment = self.saved(project, draft(), "--mode", "recheck")
        self.assertEqual(("unavailable", ["tasks.md"]), (alignment["status"], alignment["missing_inputs"]))


if __name__ == "__main__":
    unittest.main()
