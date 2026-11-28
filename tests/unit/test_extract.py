"""VO-021: absent or ambiguous declarations are diagnosed and never yield a class."""
import json
import unittest

from tests import support

CASES = support.FIXTURES / "extract"

EXPECTED = {
    "missing_section.md": "missing_section",
    "missing_block.md": "missing_block",
    "invalid_json.md": "invalid_json",
    "unsupported_version.md": "unsupported_version",
    "duplicate_section.md": "duplicate_section",
    "duplicate_block.md": "duplicate_block",
    "conflict_markers.md": "conflict_markers",
}


class ExtractDiagnostics(unittest.TestCase):
    def test_each_broken_declaration_has_its_own_diagnostic_and_no_class(self):
        for name, expected in EXPECTED.items():
            for command in ("extract", "validate"):
                with self.subTest(fixture=name, command=command):
                    code, result, raw = support.run(command, "--spec", CASES / name)
                    self.assertIn(expected, support.codes(result, "error"), raw)
                    self.assertEqual(2 if command == "extract" else 1, code, raw)
                    self.assertIsNone(result.get("block"), raw)
                    self.assertIsNone(result.get("classification"), raw)
                    if command == "validate":
                        self.assertIn(result.get("status"), ("missing", "malformed"), raw)
                    self.assertNotIn('"Low"', raw)

    def test_only_an_absent_section_reads_as_missing(self):
        _, absent, raw = support.run("validate", "--spec", CASES / "missing_section.md")
        self.assertEqual("missing", absent.get("status"), raw)
        _, broken, raw = support.run("validate", "--spec", CASES / "invalid_json.md")
        self.assertEqual("malformed", broken.get("status"), raw)

    def test_a_spec_that_cannot_be_read_is_diagnosed(self):
        code, result, raw = support.run("extract", "--spec", CASES / "no-such-file.md")
        self.assertEqual(2, code, raw)
        self.assertIn("missing_section", support.codes(result, "error"), raw)

    def test_a_single_well_formed_block_is_extracted(self):
        project = support.Project(self, spec=support.spec_text(support.section(support.block())))
        code, result, raw = support.run("extract", "--spec", project.spec)
        self.assertEqual(0, code, raw)
        self.assertEqual(support.block(), result["block"])

    def test_a_heading_inside_a_code_fence_is_not_a_section(self):
        text = "# Spec\n\n````markdown\n## Declared Change Risk\n````\n\n" + support.section(support.block())
        project = support.Project(self, spec=text)
        code, result, raw = support.run("extract", "--spec", project.spec)
        self.assertEqual(0, code, raw)

    def test_a_repeated_key_in_the_block_is_not_trusted(self):
        raw_block = json.dumps(support.block())[:-1] + ', "assessment_status": "incomplete"}'
        project = support.Project(self, spec=support.spec_text(support.section(support.block(), raw=raw_block)))
        code, result, raw = support.run("extract", "--spec", project.spec)
        self.assertEqual(2, code, raw)
        self.assertIn("invalid_json", support.codes(result, "error"), raw)


if __name__ == "__main__":
    unittest.main()
