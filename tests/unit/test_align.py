"""Alignment of a declaration with the plan and tasks: gaps, orphans, references and scope."""
import unittest

from tests import support

PLAN = "# Plan\n\nThe boundary tests cover RVO-001.\n"
TASKS = "# Tasks\n\n- [ ] T001 Add boundary tests for RVO-001 in `tests/test_fees.py`\n"


def feature_block(**changes):
    values = {
        "verification_obligations": [
            support.obligation("RVO-001"),
            support.obligation("RVO-002", method="independent_review"),
            support.obligation("RVO-003", priority="recommended"),
        ],
    }
    values.update(changes)
    return support.block("Elevated", **values)


class Base(unittest.TestCase):
    def aligned(self, plan=PLAN, tasks=TASKS, block=None):
        block = block or feature_block()
        project = support.Project(self, spec=support.spec_text(support.section(block)), plan=plan, tasks=tasks)
        before = project.snapshot()
        code, result, raw = support.run("align", "--feature-dir", project.feature)
        self.assertEqual(before, project.snapshot(), "align must not change any file")
        return project, code, result, raw


class Gaps(Base):
    """VO-016."""

    def test_an_uncited_mandatory_obligation_is_a_gap(self):
        _, code, result, raw = self.aligned()
        self.assertEqual(0, code, raw)
        alignment = result["task_alignment"]
        self.assertEqual("gaps", alignment["status"], raw)
        self.assertEqual(["RVO-002 is not cited in plan.md or tasks.md."], alignment["gaps"])
        self.assertNotIn("satisfied", raw.lower())

    def test_citation_in_either_file_closes_the_gap_only_for_that_id(self):
        for plan, tasks in ((PLAN + "Review: RVO-002.\n", TASKS), (PLAN, TASKS + "- [ ] T002 Review (RVO-002)\n")):
            with self.subTest(plan=plan, tasks=tasks):
                _, code, result, raw = self.aligned(plan, tasks)
                self.assertEqual("clear", result["task_alignment"]["status"], raw)
                self.assertEqual([], result["task_alignment"]["gaps"])

    def test_a_similar_identifier_is_not_a_citation(self):
        _, _, result, raw = self.aligned(PLAN, TASKS + "- [ ] T002 See RVO-0020 and XRVO-002 and RVO-002b\n")
        self.assertEqual("gaps", result["task_alignment"]["status"], raw)

    def test_recorded_alignment_cannot_claim_clear_with_a_missing_input(self):
        block = feature_block()
        block["task_alignment"] = dict(block["task_alignment"], status="clear", missing_inputs=["tasks.md"])
        project = support.Project(self, spec=support.spec_text(support.section(block)))
        code, result, raw = project.validate()
        self.assertIn("task_alignment.status", support.located(result, "invalid_value"), raw)


class Orphans(Base):
    """VO-017."""

    def test_an_unknown_citation_is_orphaned_not_a_gap(self):
        block = feature_block(removed_obligations=[support.obligation("RVO-009", provenance="human_removed")])
        tasks = TASKS + "- [ ] T002 Check RVO-002, RVO-007 and RVO-009\n"
        _, code, result, raw = self.aligned(PLAN, tasks, block)
        self.assertEqual(0, code, raw)
        alignment = result["task_alignment"]
        self.assertEqual([], alignment["gaps"], raw)
        self.assertEqual(
            ["RVO-007 is cited in tasks.md but the assessment does not hold it.",
             "RVO-009 is cited in tasks.md but the assessment does not hold it."],
            alignment["orphaned_references"],
        )


class Unavailable(Base):
    """VO-003."""

    def unavailable(self, result, raw, name):
        alignment = result["task_alignment"]
        self.assertEqual("unavailable", alignment["status"], raw)
        self.assertEqual([name], alignment["missing_inputs"], raw)

    def test_a_missing_plan_is_named_and_never_clear(self):
        _, code, result, raw = self.aligned(plan=None, tasks=TASKS + "- [ ] T002 RVO-002\n")
        self.assertEqual(0, code, raw)
        self.unavailable(result, raw, "plan.md")

    def test_an_unreadable_task_list_is_named_and_never_clear(self):
        for make in (lambda path: path.mkdir(), lambda path: path.write_bytes(b"\xff\xfe\x00RVO-002")):
            project = support.Project(
                self, spec=support.spec_text(support.section(feature_block())), plan=PLAN + "RVO-002\n")
            make(project.tasks)
            code, result, raw = support.run("align", "--feature-dir", project.feature)
            self.assertEqual(0, code, raw)
            self.unavailable(result, raw, "tasks.md")
            self.assertNotIn("obligation_scope", result)


class NoDeclaration(Base):
    """VO-043."""

    def test_a_feature_without_a_declaration_is_missing_and_offered_the_assessment(self):
        for spec in (support.spec_text(""), support.spec_text("## Declared Change Risk\n")):
            with self.subTest(spec):
                project = support.Project(self, spec=spec, plan=PLAN, tasks=TASKS)
                before = project.snapshot()
                code, result, raw = support.run("align", "--feature-dir", project.feature)
                self.assertEqual(1, code, raw)
                self.assertIsNone(result["classification"], raw)
                self.assertIn(result["status"], ("missing", "malformed"), raw)
                self.assertIn("declared risk is missing", raw)
                self.assertIn("initial assessment", raw)
                self.assertIsNone(result["task_alignment"], raw)
                self.assertEqual(before, project.snapshot())
                self.assertNotIn('"Low"', raw)


GROUPED = """# Tasks

## Phase 3: User Story 1 - Round fees

- [ ] T012 [US1] Add boundary tests for RVO-001 in `tests/test_fees.py`
- [ ] T013 [US1] Round the fee in src/billing/fees.py
- [ ] T014 [US1] Also covers RVO-007

## Phase 4: User Story 2 - Review

- [X] T015 [P] [US2] Review the methodology (RVO-002, RVO-001)
"""


class ReferenceBlocks(Base):
    """VO-030."""

    def test_each_task_group_gets_a_block_that_links(self):
        project, code, result, raw = self.aligned(tasks=GROUPED)
        self.assertEqual(0, code, raw)
        blocks = [item["block"] for item in result["pr_references"]]
        self.assertEqual(
            ["Spec: specs/001-demo\nImplements: T012, T013, T014\nAddresses: RVO-001\n",
             "Spec: specs/001-demo\nImplements: T015\nAddresses: RVO-001, RVO-002\n"], blocks, raw)
        for block in blocks:
            text = project.root / "pr.txt"
            support.write(text, block)
            code, parsed, raw = support.run("pr-ref", "parse", "--feature-dir", project.feature, "--text", text)
            self.assertTrue(parsed["linked"], raw)

    def test_a_group_citing_nothing_has_no_addresses_line(self):
        tasks = "# Tasks\n\n## Phase 1: Setup\n\n- [ ] T001 Create folders\n"
        _, _, result, raw = self.aligned(tasks=tasks)
        self.assertEqual(["Spec: specs/001-demo\nImplements: T001\n"],
                         [item["block"] for item in result["pr_references"]], raw)


SCOPED = """# Tasks

- [ ] T012 [US1] Add tests for RVO-001 in `tests/billing/test_fees.py`.
- [ ] T013 [US1] Fix rounding (RVO-001) in src/billing/fees.py and config.yaml, see https://example.test/a
- [ ] T014 [US1] Walk through the methodology with finance (RVO-002)
- [ ] T020 [US1] Tidy src/other.py
"""


class ObligationScope(Base):
    """VO-033."""

    EXPECTED = {
        "RVO-001": {"tasks": ["T012", "T013"],
                    "paths": ["tests/billing/test_fees.py", "src/billing/fees.py", "config.yaml"]},
        "RVO-002": {"tasks": ["T014"], "status": "unmapped", "reason": "no_paths"},
        "RVO-003": {"status": "unmapped", "reason": "no_citing_task"},
    }

    def test_each_obligation_has_exactly_one_entry_in_one_of_three_forms(self):
        _, code, result, raw = self.aligned(plan="# Plan\n\nRVO-003 in src/plan.py\n", tasks=SCOPED)
        self.assertEqual(0, code, raw)
        self.assertEqual(self.EXPECTED, result.get("obligation_scope"), raw)

    def test_the_recheck_stores_the_scope_and_the_class_is_unchanged(self):
        project = support.Project(self, spec=support.spec_text("## Declared Change Risk\n"))
        self.assertEqual(0, project.save(feature_block())[0])
        _, without, raw = project.validate()
        self.assertNotIn("obligation_scope", without["block"], raw)
        support.write(project.plan, PLAN)
        support.write(project.tasks, SCOPED)
        code, _, raw = project.save(feature_block(), "--mode", "recheck")
        self.assertEqual(0, code, raw)
        _, with_scope, raw = project.validate()
        self.assertEqual(self.EXPECTED, with_scope["block"]["obligation_scope"], raw)
        self.assertEqual((without["status"], without["classification"]),
                         (with_scope["status"], with_scope["classification"]), raw)

    def test_a_drafted_scope_is_not_kept_when_there_are_no_tasks(self):
        project = support.Project(self, spec=support.spec_text("## Declared Change Risk\n"))
        draft = feature_block(obligation_scope=self.EXPECTED)
        self.assertEqual(0, project.save(draft)[0])
        self.assertNotIn("obligation_scope", project.stored_block())

    def test_other_forms_are_invalid_and_missing_entries_pointed_out(self):
        bad = {
            "empty paths": {"tasks": ["T012"], "paths": []},
            "unmapped without reason": {"status": "unmapped"},
            "paths and unmapped": {"tasks": ["T012"], "paths": ["a/b"], "status": "unmapped", "reason": "no_paths"},
            "no paths but no tasks": {"status": "unmapped", "reason": "no_paths"},
        }
        for name, entry in bad.items():
            with self.subTest(name):
                block = feature_block(obligation_scope=dict(self.EXPECTED, **{"RVO-001": entry}))
                project = support.Project(self, spec=support.spec_text(support.section(block)))
                code, result, raw = project.validate()
                self.assertIn("obligation_scope.RVO-001", support.located(result, "invalid_value"), raw)
        block = feature_block(obligation_scope={"RVO-001": self.EXPECTED["RVO-001"]})
        project = support.Project(self, spec=support.spec_text(support.section(block)))
        code, result, raw = project.validate()
        self.assertEqual((0, "Elevated"), (code, result["classification"]), raw)
        self.assertIn("RVO-002", support.located(result, "invalid_value"), raw)


if __name__ == "__main__":
    unittest.main()
