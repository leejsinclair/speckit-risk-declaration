"""Hostile or very large input must not stall the helper, and trimming must behave as before.

Specification, criteria and pull request text are untrusted. Each timing case is sized so that
work growing with the square of the input takes far longer than the limit, while work growing
in step with the input takes well under a second.
"""
import json
import subprocess
import sys
import time
import unittest

from tests import support

LIMIT = 10
SPACES = " " * 100_000
CRITERIA = (support.ROOT / "templates" / "risk-criteria-default.md").read_text().replace("{{date}}", "2026-11-20")
SPEC = support.spec_text(support.section(support.block("Elevated")))


class Helper(unittest.TestCase):
    def within_limit(self, *arguments, cwd=None):
        """Run the helper and return its JSON, failing if it takes longer than the limit."""
        started = time.perf_counter()
        try:
            process = subprocess.run(
                [sys.executable, str(support.HELPER), *map(str, arguments)],
                cwd=cwd, capture_output=True, text=True, timeout=LIMIT,
            )
        except subprocess.TimeoutExpired:
            self.fail(f"took longer than {LIMIT} s")
        self.assertLess(time.perf_counter() - started, LIMIT)
        return process.returncode, json.loads(process.stdout)

    def parse(self, text, tasks="# Tasks\n\n- [ ] T001 RVO-001\n"):
        project = support.Project(self, spec=SPEC, tasks=tasks)
        support.write(project.root / "pr.txt", text)
        return self.within_limit(
            "pr-ref", "parse", "--feature-dir", project.feature, "--text", project.root / "pr.txt")


class LargeInput(Helper):
    def test_a_long_run_of_spaces_in_a_reference_line(self):
        code, result = self.parse(f"Spec: x{SPACES}y\n")
        self.assertEqual((0, False), (code, result["linked"]))

    def test_very_many_task_ids_in_a_reference(self):
        code, result = self.parse("Implements: " + " ".join(f"T{number}" for number in range(100_000)) + "\n")
        self.assertEqual((0, 100_000), (code, len(result["implements"])))

    def test_a_long_run_of_spaces_in_the_criteria_format_line(self):
        project = support.Project(self, spec=SPEC, criteria=f"Format: x{SPACES}y\n")
        code, result = self.within_limit("criteria", "read", cwd=project.root)
        self.assertEqual((0, "built-in defaults"), (code, result["version"]))

    def test_very_many_unclosed_comments_in_the_risk_section(self):
        text = "## Declared Change Risk\n\n" + "<!--" * 60_000 + "\n"
        project = support.Project(self, spec=support.spec_text(text))
        support.write(project.root / "block.json", json.dumps(support.block()))
        before = project.spec.read_bytes()
        code, result = self.within_limit("write", "--spec", project.spec, "--block", project.root / "block.json")
        self.assertEqual((1, False), (code, result["written"]))
        self.assertEqual(before, project.spec.read_bytes())

    def test_very_many_tasks_naming_different_paths(self):
        tasks = "# Tasks\n\n" + "".join(f"- [ ] T{n} RVO-001 `src/file{n}.py`\n" for n in range(60_000))
        project = support.Project(self, spec=SPEC, tasks=tasks, plan="# Plan\n")
        code, result = self.within_limit("align", "--feature-dir", project.feature)
        self.assertEqual((0, 60_000), (code, len(result["obligation_scope"]["RVO-001"]["paths"])))


class SameBehaviour(Helper):
    def test_reference_values_are_trimmed_deduplicated_and_kept_in_order(self):
        tasks = "- [ ] T002 a\n- [ ] T001 b\n"
        _, result = self.parse(
            "Spec:\t specs/001-demo/ \t\r\nImplements:  T002, T001 ,T002  \r\nImplements: T001\r\n", tasks)
        self.assertEqual(("specs/001-demo", ["T002", "T001"], True),
                         (result["spec"], result["implements"], result["linked"]))
        _, result = self.parse(" Spec: specs/001-demo\n", tasks)
        self.assertFalse(result["linked"])

    def test_the_criteria_format_is_read_with_surrounding_space(self):
        for line, supported in (("Format:\t 1 \t", True), ("Format:1", True), ("Format: 2 ", False),
                                ("Format: 1 0", False), ("Format:", False)):
            with self.subTest(line):
                text = CRITERIA.replace("Format: 1", line).replace("\n", "\r\n")
                project = support.Project(self, spec=SPEC, criteria=text)
                _, result = self.within_limit("criteria", "read", cwd=project.root)
                self.assertEqual(supported, result["version"] == "2026-11-20", result["diagnostics"])

    def test_only_closed_comments_leave_a_section_empty(self):
        cases = {
            "<!-- one --> <!--\ntwo\n-->\n<!---->": True,
            "<!-- one --> kept <!-- two -->": False,
            "<!-- never closed": False,
            "<!-->": False,
        }
        for body, empty in cases.items():
            with self.subTest(body):
                text = support.spec_text(f"## Declared Change Risk\n\n{body}\n\n")
                project = support.Project(self, spec=text)
                code, _, raw = project.save(support.block())
                self.assertEqual(0 if empty else 1, code, raw)


if __name__ == "__main__":
    unittest.main()
