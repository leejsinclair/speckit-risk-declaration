"""VO-004 and VO-022: classifications are the four classes; unknown data is named and kept."""
import json
import sys
import unittest

from tests import support

sys.path.insert(0, str(support.HELPER.parent))


def checked(test, block):
    project = support.Project(test, spec=support.spec_text(support.section(block)))
    code, result, raw = project.validate()
    return code, result, raw


class Classifications(unittest.TestCase):
    def test_the_four_classes_are_accepted(self):
        for name in ("Low", "Normal", "Elevated", "Critical"):
            with self.subTest(name):
                code, result, raw = checked(self, support.block(name))
                self.assertEqual(0, code, raw)
                self.assertEqual(("confirmed", name), (result["status"], result["classification"]), raw)

    def test_every_other_value_is_invalid_and_yields_no_class(self):
        for value in ("High", "Medium", 3, "", "low", ["Low"]):
            for place in ("recommendation", "decision"):
                with self.subTest(value=value, place=place):
                    block = support.block()
                    block[place]["classification"] = value
                    code, result, raw = checked(self, block)
                    self.assertEqual(1, code, raw)
                    self.assertIn(f"{place}.classification", support.located(result, "invalid_value"), raw)
                    self.assertIsNone(result["classification"], raw)

    def test_a_numeric_score_is_not_accepted(self):
        for block in (support.block(score=7), support.block(risk_score=0.5)):
            code, result, raw = checked(self, block)
            self.assertEqual(1, code, raw)
            self.assertIn("invalid_value", support.codes(result, "error"), raw)
            self.assertIsNone(result["classification"], raw)

    def test_core_fields_are_required_and_typed(self):
        wrong = {
            "assessment_status": "done",
            "assessed_on": "28/11/2026",
            "risk_factors": "financial_calculation",
            "business_impact": "text",
            "residual_risk": None,
        }
        for name, value in wrong.items():
            with self.subTest(name):
                code, result, raw = checked(self, support.block(**{name: value}))
                self.assertEqual(1, code, raw)
                self.assertIn(name, support.located(result, "invalid_value"), raw)
                block = support.block()
                del block[name]
                project = support.Project(self, spec=support.spec_text(support.section(block, "confirmed", "Normal")))
                code, result, raw = project.validate()
                self.assertIn(name, support.located(result, "missing_field"), raw)
                self.assertIsNone(result["classification"], raw)


class UnknownData(unittest.TestCase):
    def block(self):
        block = support.block(risk_factors=["financial_calculation", "quantum_exposure"])
        block["team_note"] = {"z": 1, "a": ["kept", 1.5, None]}
        block["recommendation"]["model_hint"] = "extra"
        return block

    def test_unknown_field_and_factor_are_named_as_warnings(self):
        code, result, raw = checked(self, self.block())
        self.assertEqual(0, code, raw)
        self.assertIn("team_note", support.located(result, "unknown_field"), raw)
        self.assertIn("recommendation.model_hint", support.located(result, "unknown_field"), raw)
        self.assertIn("quantum_exposure", support.located(result, "unknown_factor"), raw)
        self.assertEqual("Normal", result["classification"], raw)

    def test_serialising_keeps_unknown_data_and_order(self):
        code, result, raw = checked(self, self.block())
        self.assertIn("block", result, raw)
        import declared_risk

        text = declared_risk.serialise(result["block"])
        again = json.loads(text)
        self.assertEqual(self.block(), again)
        self.assertEqual(list(self.block()), list(again))
        self.assertEqual(["z", "a"], list(again["team_note"]))


class SummaryAgreement(unittest.TestCase):
    """VO-024: the two fixed summary lines must agree with the block, which stays authoritative."""

    def checked(self, section):
        project = support.Project(self, spec=support.spec_text(section))
        return project.validate()

    def test_a_disagreeing_line_is_named_and_the_block_values_are_reported(self):
        block = support.block("Elevated")
        cases = {
            "Status": support.section(block, status="incomplete"),
            "Confirmed classification": support.section(block, classification="Low"),
        }
        for line, section in cases.items():
            with self.subTest(line):
                code, result, raw = self.checked(section)
                self.assertEqual(1, code, raw)
                self.assertIn(line, support.located(result, "summary_mismatch"), raw)
                self.assertEqual(("confirmed", "Elevated"), (result["status"], result["classification"]), raw)

    def test_a_missing_line_is_a_disagreement(self):
        section = support.section(support.block()).replace("**Status**: confirmed\n", "")
        code, result, raw = self.checked(section)
        self.assertIn("Status", support.located(result, "summary_mismatch"), raw)

    def test_other_summary_prose_is_not_compared(self):
        section = support.section(support.block()).replace("```json", "The class might be Low.\n\n```json")
        code, result, raw = self.checked(section)
        self.assertEqual(0, code, raw)

    def test_a_regenerated_section_agrees_with_its_block(self):
        import declared_risk

        hostile = "x\n## Declared Change Risk\n```json\n{}\n```\n<<<<<<< a\n**Status**: incomplete\n<!--"
        for block in (support.block("Critical"), support.block(status="incomplete")):
            block["business_impact"]["text"] = hostile
            block["residual_risk"]["text"] = "{{block}} {{status}}"
            code, result, raw = self.checked(declared_risk.render_section(block))
            self.assertEqual(0, code, raw)
            self.assertEqual(block, result["block"])


def criteria_file(*dates):
    text = (support.ROOT / "templates" / "risk-criteria-default.md").read_text().replace("{{date}}", dates[0])
    return text + "".join(f"| {date} | Tightened | Review | Team lead |\n" for date in dates[1:])


class CriteriaVersion(unittest.TestCase):
    """VO-041."""

    def project(self, block, criteria=None):
        return support.Project(self, spec=support.spec_text(support.section(block)), criteria=criteria)

    def test_a_missing_or_unusable_version_is_an_error(self):
        block = support.block()
        del block["criteria_version"]
        code, result, raw = self.project(block).validate()
        self.assertIn("criteria_version", support.located(result, "missing_field"), raw)
        self.assertEqual((1, None), (code, result["classification"]), raw)
        for value in ("latest", "", None, "2026-13-01"):
            with self.subTest(value):
                code, result, raw = self.project(support.block(criteria_version=value)).validate()
                self.assertIn("criteria_version", support.located(result, "invalid_value"), raw)
                self.assertIsNone(result["classification"], raw)

    def test_the_latest_date_and_built_in_defaults_are_valid(self):
        criteria = criteria_file("2026-11-01", "2026-11-20")
        for version, text in (("2026-11-20", criteria), ("built-in defaults", None)):
            with self.subTest(version):
                project = self.project(support.block(criteria_version=version), text)
                code, result, raw = project.validate()
                self.assertEqual(0, code, raw)
                self.assertEqual([], [item for item in result["diagnostics"]
                                      if item["location"] == "criteria_version"], raw)

    def test_a_version_the_log_does_not_hold_is_pointed_out(self):
        project = self.project(support.block(criteria_version="2025-01-01"), criteria_file("2026-11-01"))
        _, result, raw = project.validate()
        self.assertIn("criteria_version", support.located(result, "invalid_value"), raw)
        self.assertEqual("Normal", result["classification"], raw)

    def test_a_new_assessment_records_the_current_version(self):
        project = support.Project(
            self, spec=support.spec_text("## Declared Change Risk\n"),
            criteria=criteria_file("2026-11-01", "2026-11-20"))
        for stale in ("2026-11-01", "built-in defaults"):
            with self.subTest(stale):
                code, result, raw = project.save(support.block(criteria_version=stale))
                self.assertEqual(1, code, raw)
                self.assertIn("criteria_version", support.located(result, "invalid_value"), raw)
        code, _, raw = project.save(support.block(criteria_version="2026-11-20"))
        self.assertEqual(0, code, raw)

    def test_a_newer_decision_leaves_an_earlier_assessment_unchanged_and_valid(self):
        block = support.block(criteria_version="2026-11-01")
        project = self.project(block, criteria_file("2026-11-01"))
        before = project.spec.read_bytes()
        support.write(project.criteria, criteria_file("2026-11-01", "2026-11-25"))
        code, result, raw = project.validate()
        self.assertEqual((0, "confirmed", "Normal"), (code, result["status"], result["classification"]), raw)
        self.assertEqual(before, project.spec.read_bytes())
        recheck = dict(block, recommendation=support.recommendation("Normal", new_risk_facts=["A new export."]))
        code, _, raw = project.save(recheck, "--mode", "recheck")
        self.assertEqual(0, code, raw)
        self.assertEqual("2026-11-01", project.stored_block()["criteria_version"])


if __name__ == "__main__":
    unittest.main()
