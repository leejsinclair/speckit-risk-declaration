"""VO-010, VO-019 and VO-020: a confirmed class is never lowered or replaced silently."""
import unittest

from tests import support

FIRST = support.decision("Elevated", confirmed_on="2026-11-20")


def elevated(recommended="Elevated"):
    return support.block(
        "Elevated", recommendation=support.recommendation(recommended), decision=dict(FIRST),
    )


def lowered(history, confirmed_on="2026-11-28", **changes):
    return support.block(
        "Normal", decision=support.decision("Normal", confirmed_on=confirmed_on), superseded_decisions=history,
        **changes,
    )


class Base(unittest.TestCase):
    def project(self, block=None, section=None):
        project = support.Project(self, spec=support.spec_text("## Declared Change Risk\n"))
        if section is not None:
            support.write(project.spec, support.spec_text(section))
        elif block is not None:
            code, _, raw = project.save(block)
            self.assertEqual(0, code, raw)
        return project

    def refused(self, project, block, code_name="downgrade_refused", *extra):
        before = project.spec.read_bytes()
        code, result, raw = project.save(block, *extra)
        self.assertEqual(1, code, raw)
        self.assertIn(code_name, support.codes(result, "error"), raw)
        self.assertEqual(before, project.spec.read_bytes())

    def accepted(self, project, block, *extra):
        code, result, raw = project.save(block, *extra)
        self.assertEqual(0, code, raw)
        return project.stored_block()


class NoSilentDowngrade(Base):
    def test_a_lower_recommendation_leaves_the_confirmed_class(self):
        project = self.project(elevated())
        stored = self.accepted(project, elevated(recommended="Normal"))
        self.assertEqual("Normal", stored["recommendation"]["classification"])
        self.assertEqual(FIRST, stored["decision"])

    def test_lowering_or_replacing_without_superseding_is_refused(self):
        project = self.project(elevated())
        cases = {
            "lower with no history": lowered([]),
            "incomplete over confirmed": support.block(status="incomplete"),
            "same class, other confirmer": support.block(
                "Elevated", decision=support.decision("Elevated", confirmed_by="Someone Else")),
            "history rewritten": lowered([dict(FIRST, classification="Normal")]),
            "dated before the earlier one": lowered([dict(FIRST)], confirmed_on="2026-11-01"),
        }
        for name, block in cases.items():
            with self.subTest(name):
                self.refused(project, block)

    def test_a_fresh_confirmation_supersedes_at_the_head(self):
        project = self.project(elevated())
        stored = self.accepted(project, lowered([dict(FIRST)]))
        self.assertEqual("Normal", stored["decision"]["classification"])
        self.assertEqual([FIRST], stored["superseded_decisions"])
        second = stored["decision"]
        critical = support.block(
            "Critical", decision=support.decision("Critical", confirmed_on="2026-11-29"),
            superseded_decisions=[second, dict(FIRST)],
        )
        for name, history in {"older dropped": [second], "reordered": [dict(FIRST), second]}.items():
            with self.subTest(name):
                self.refused(project, dict(critical, superseded_decisions=history))
        stored = self.accepted(project, critical)
        self.assertEqual([second, FIRST], stored["superseded_decisions"])

    def test_history_is_not_invented(self):
        project = self.project()
        self.refused(project, lowered([dict(FIRST)]))
        project = self.project(elevated())
        self.refused(project, dict(elevated(), superseded_decisions=[dict(FIRST, classification="Critical")]))

    def test_superseded_entries_must_be_human_confirmations(self):
        broken = support.block(superseded_decisions=[support.decision("Low", confirmed_by="Claude")])
        project = self.project(section=support.section(broken))
        code, result, raw = project.validate()
        self.assertIn("superseded_decisions[0].confirmed_by", support.located(result, "invalid_value"), raw)


class SectionOnly(Base):
    BEFORE = "# Feature\r\n\r\nBefore text with trailing spaces.   \r\n\r\n"
    AFTER = "## Requirements\r\n\r\n- text\r\n\r\n```markdown\r\n## Declared Change Risk\r\n```\r\n"

    def test_text_before_and_after_is_identical(self):
        for existing in ("## Declared Change Risk\r\n\r\n", "## Declared Change Risk\r\n<!-- to fill -->\r\n\r\n"):
            with self.subTest(existing):
                project = support.Project(self, spec=self.BEFORE + existing + self.AFTER)
                for block in (elevated(), elevated(recommended="Normal")):
                    self.accepted(project, block)
                    data = project.spec.read_bytes().decode()
                    self.assertTrue(data.startswith(self.BEFORE + "## Declared Change Risk\r\n"), data)
                    self.assertTrue(data.endswith("```\r\n\r\n" + self.AFTER), data)
                    self.assertNotIn("\n", data.replace("\r\n", ""))

    def test_a_missing_section_is_appended(self):
        for original in ("# Feature\n\nText\n", "# Feature\n\nNo final newline"):
            with self.subTest(original):
                project = support.Project(self, spec=original)
                self.accepted(project, elevated())
                self.assertTrue(project.spec.read_text().startswith(original))

    def test_text_after_the_block_is_kept(self):
        project = self.project(elevated())
        text = project.spec.read_text().replace("```\n\n## Requirements", "```\n\nA note by hand.\n\n## Requirements")
        support.write(project.spec, text)
        self.accepted(project, elevated(recommended="Normal"))
        self.assertIn("```\n\nA note by hand.\n\n## Requirements", project.spec.read_text())

    def test_an_untrusted_section_is_not_overwritten(self):
        good = support.section(elevated())
        cases = {
            "duplicate_section": good + "\n" + good,
            "duplicate_block": good + "\n```json\n{}\n```\n",
            "invalid_json": support.section(elevated(), raw="{"),
            "conflict_markers": good + "\n>>>>>>> other\n",
            "unsupported_version": support.section(support.block(schema_version=9)),
            "missing_block": "## Declared Change Risk\n\nHand-written: this is Critical.\n",
        }
        for code_name, section in cases.items():
            with self.subTest(code_name):
                project = self.project(section=section)
                self.refused(project, elevated(), code_name)

    def test_unknown_data_survives_a_rewrite_that_omits_it(self):
        block = elevated()
        block["team_note"] = {"keep": True}
        block["verification_obligations"][0]["ticket"] = "RISK-1"
        block["risk_factors"] = ["financial_calculation", "quantum_exposure"]
        project = self.project(section=support.section(block))
        code, result, raw = project.save(elevated(recommended="Normal"))
        self.assertEqual(0, code, raw)
        stored = project.stored_block()
        self.assertEqual({"keep": True}, stored["team_note"])
        self.assertEqual("RISK-1", stored["verification_obligations"][0]["ticket"])
        self.assertIn("quantum_exposure", stored["risk_factors"])
        self.assertIn("team_note", support.located(result, "unknown_field"))

    def test_changed_criteria_do_not_block_a_rewrite_of_an_unchanged_decision(self):
        project = self.project(elevated())
        support.write(project.criteria, (support.ROOT / "templates" / "risk-criteria-default.md").read_text()
                      .replace("{{date}}", "2026-11-29")
                      .replace("| financial_calculation | |", "| financial_calculation | Critical |"))
        stored = self.accepted(project, elevated(recommended="Normal"))
        self.assertEqual(FIRST, stored["decision"])


MIGRATION = "The plan adds a migration of stored fee records that the assessment does not cover."


def rechecked(recommended, facts=(MIGRATION,), **changes):
    block = elevated()
    block["recommendation"] = support.recommendation(recommended, new_risk_facts=list(facts))
    block.update(changes)
    return block


class Recheck(Base):
    def test_a_new_risk_fact_raises_the_recommendation_and_not_the_confirmed_class(self):
        project = self.project(elevated())
        stored = self.accepted(project, rechecked("Critical"), "--mode", "recheck")
        self.assertEqual([MIGRATION], stored["recommendation"]["new_risk_facts"])
        self.assertEqual("Critical", stored["recommendation"]["classification"])
        self.assertEqual(FIRST, stored["decision"])
        code, result, raw = project.validate()
        self.assertEqual(0, code, raw)
        self.assertEqual(("confirmed", "Elevated"), (result["status"], result["classification"]), raw)
        self.assertIn("awaits confirmation", support.located(result, "invalid_value"), raw)
        self.assertIn(MIGRATION, project.spec.read_text().split("```json")[0])

    def test_the_change_takes_effect_only_through_a_new_confirmation(self):
        project = self.project(elevated())
        self.accepted(project, rechecked("Critical"), "--mode", "recheck")
        raised = rechecked(
            "Critical", decision=support.decision("Critical", confirmed_on="2026-11-29"),
            superseded_decisions=[dict(FIRST)],
        )
        stored = self.accepted(project, raised, "--mode", "recheck")
        self.assertEqual("Critical", stored["decision"]["classification"])
        self.assertEqual([FIRST], stored["superseded_decisions"])

    def test_keeping_the_class_against_the_higher_recommendation_needs_a_reason(self):
        project = self.project(elevated())
        self.accepted(project, rechecked("Critical"), "--mode", "recheck")
        again = rechecked(
            "Critical", decision=support.decision("Elevated", confirmed_on="2026-11-29"),
            superseded_decisions=[dict(FIRST)],
        )
        self.refused(project, again, "downgrade_refused", "--mode", "recheck")

    def test_a_raised_recommendation_without_a_new_fact_is_not_excused(self):
        project = self.project(elevated())
        self.refused(project, rechecked("Critical", facts=()), "invalid_value", "--mode", "recheck")

    def test_a_lower_recommendation_is_refused(self):
        project = self.project(elevated())
        for recommended in ("Normal", "Low"):
            with self.subTest(recommended):
                self.refused(project, rechecked(recommended), "downgrade_refused", "--mode", "recheck")
        self.assertEqual("Elevated", project.stored_block()["decision"]["classification"])

    def test_a_recheck_never_applies_a_lower_class(self):
        project = self.project(elevated())
        block = lowered([dict(FIRST)], recommendation=support.recommendation("Elevated"))
        block["decision"].update(rationale="Smaller now.", rationale_source="human_written")
        self.refused(project, block, "downgrade_refused", "--mode", "recheck")

    def test_a_flagged_confirmation_keeps_its_recommendation(self):
        flagged = support.block(
            "Normal", recommendation=support.recommendation("Critical"),
            decision=support.decision("Normal", rationale="Preview only.", rationale_source="human_written",
                                      below_recommendation=True),
        )
        project = self.project(flagged)
        lower = dict(flagged, recommendation=support.recommendation("Elevated"))
        self.refused(project, lower, "downgrade_refused", "--mode", "recheck")

    def test_a_recheck_needs_a_declaration_to_check(self):
        project = self.project()
        self.refused(project, elevated(), "missing_section", "--mode", "recheck")


if __name__ == "__main__":
    unittest.main()
