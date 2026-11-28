"""VO-035: with no other extension installed, every helper operation and both modes work."""
import json
import unittest

from tests import hostproject, support

HELPER = hostproject.INSTALLED / "scripts" / "python" / "declared_risk.py"


class Standalone(hostproject.HostProjectTest):
    def ok(self, *arguments):
        code, output = self.helper(*arguments)
        self.assertEqual(0, code, f"{arguments}: {output}")
        return json.loads(output)

    def test_every_operation_works_in_a_project_with_no_other_extension(self):
        self.install()
        listed = (self.root / ".specify" / "extensions.yml").read_text()
        self.assertIn("installed:\n- risk\nsettings:", listed)
        feature = self.root / "specs" / "001-demo"
        spec = feature / "spec.md"
        support.write(spec, support.spec_text("## Declared Change Risk\n"))
        support.write(self.root / ".specify" / "feature.json", '{"feature_directory": "specs/001-demo"}')

        # Initial assessment, as the command runs it.
        created = self.ok("criteria", "init")
        self.assertEqual("created", created["result"])
        criteria = self.ok("criteria", "read")
        block = support.block("Elevated", criteria_version=criteria["version"])
        draft = self.root / "draft.json"
        support.write(draft, json.dumps(block))
        self.ok("write", "--spec", spec, "--block", draft)
        self.assertEqual("confirmed", self.ok("validate", "--spec", spec)["status"])
        self.assertEqual("not_applicable", self.ok("extract", "--spec", spec)["block"]["task_alignment"]["status"])

        # Re-check, as the command runs it.
        support.write(feature / "plan.md", "# Plan\n\nRVO-001\n")
        support.write(feature / "tasks.md", "# Tasks\n\n- [ ] T001 [US1] RVO-001 in `src/fees.py`\n")
        self.assertEqual("clear", self.ok("align", "--feature-dir", feature)["task_alignment"]["status"])
        self.ok("write", "--spec", spec, "--block", draft, "--mode", "recheck")

        # Routing signals.
        description = self.root / "pr.txt"
        support.write(description, "Spec: specs/001-demo\nImplements: T001\n")
        self.assertTrue(self.ok("pr-ref", "parse", "--feature-dir", feature, "--text", description)["linked"])
        result = self.ok("pr-ref", "evaluate", "--feature-dir", feature, "--pr", description)
        self.assertEqual("Elevated", result["declared_floor"])


if __name__ == "__main__":
    unittest.main()
