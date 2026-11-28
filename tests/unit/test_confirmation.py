"""VO-006, VO-007 and VO-009: who confirmed, what they confirmed, and whose rationale it is."""
import sys
import unittest

from tests import support

sys.path.insert(0, str(support.HELPER.parent))


class Base(unittest.TestCase):
    def checked(self, block):
        section = support.section(block, block.get("assessment_status"), self.summary_class(block))
        project = support.Project(self, spec=support.spec_text(section))
        code, result, raw = project.validate()
        return code, result, raw

    @staticmethod
    def summary_class(block):
        decided = block.get("decision") or {}
        if block.get("assessment_status") != "confirmed":
            return "none"
        return decided.get("classification") or "none"


class SeparateEntries(Base):
    def test_a_confirmed_block_keeps_recommendation_and_decision_apart(self):
        block = support.block("Normal")
        code, result, raw = self.checked(block)
        self.assertEqual(0, code, raw)
        self.assertEqual(("confirmed", "Normal"), (result["status"], result["classification"]), raw)
        self.assertEqual("AI", result["block"]["recommendation"]["source"])
        self.assertEqual("J. Developer", result["block"]["decision"]["confirmed_by"])
        self.assertEqual("2026-11-28", result["block"]["decision"]["confirmed_on"])

    def test_a_recommendation_alone_has_no_confirmed_class(self):
        block = support.block("Normal", status="incomplete")
        code, result, raw = self.checked(block)
        self.assertEqual(0, code, raw)
        self.assertEqual(("incomplete", None), (result["status"], result["classification"]), raw)

    def test_a_confirmation_needs_class_confirmer_date_and_rationale(self):
        for name, value in (
            ("classification", None), ("confirmed_on", None), ("confirmed_on", "yesterday"),
            ("rationale", None), ("rationale", "  "), ("rationale_source", None), ("below_recommendation", None),
        ):
            with self.subTest(name=name, value=value):
                block = support.block()
                block["decision"][name] = value
                code, result, raw = self.checked(block)
                self.assertEqual(1, code, raw)
                self.assertIn(f"decision.{name}", support.located(result, "invalid_value"), raw)
                self.assertIsNone(result["classification"], raw)

    def test_an_incomplete_block_holds_no_decision_field(self):
        for name, value in support.decision("Low").items():
            if value is None:
                continue
            with self.subTest(name):
                block = support.block("Low", status="incomplete")
                block["decision"][name] = value
                code, result, raw = self.checked(block)
                self.assertEqual(1, code, raw)
                self.assertIn(f"decision.{name}", support.located(result, "invalid_value"), raw)
                self.assertIsNone(result["classification"], raw)

    def test_the_recommendation_is_required_comes_from_ai_and_has_a_rationale(self):
        for changes in ({"source": "human"}, {"source": None}, {"rationale": ""}):
            with self.subTest(changes):
                block = support.block()
                block["recommendation"].update(changes)
                code, result, raw = self.checked(block)
                self.assertIn(f"recommendation.{next(iter(changes))}", support.located(result, "invalid_value"), raw)
                self.assertIsNone(result["classification"], raw)
        for name in ("recommendation", "decision"):
            with self.subTest(missing=name):
                block = support.block(status="incomplete")
                del block[name]
                code, result, raw = self.checked(block)
                self.assertIn(name, support.located(result, "missing_field"), raw)


class AgentConfirmers(Base):
    """VO-007: an empty confirmer or an agent's name confirms nothing."""

    LABELS = ("", "   ", "\u200b", "Claude", "claude", "AI assistant", "agent", "Claude Sonnet 5", "gpt-4",
              "review_bot", "Cl\u200baude", "\uff23\uff4c\uff41\uff55\uff44\uff45")

    def test_each_is_unconfirmed_and_has_no_class(self):
        for label in self.LABELS:
            with self.subTest(label=label):
                block = support.block("Elevated", decision=support.decision("Elevated", confirmed_by=label))
                code, result, raw = self.checked(block)
                self.assertEqual(1, code, raw)
                self.assertIn("agent_confirmer", support.codes(result, "error"), raw)
                self.assertEqual(("incomplete", None), (result["status"], result["classification"]), raw)

    def test_write_refuses_it_as_confirmed(self):
        for label in self.LABELS:
            with self.subTest(label=label):
                project = support.Project(self, spec=support.spec_text("## Declared Change Risk\n"))
                before = project.spec.read_bytes()
                block = support.block(decision=support.decision(confirmed_by=label))
                code, result, raw = project.save(block)
                self.assertEqual(1, code, raw)
                self.assertIn("agent_confirmer", support.codes(result, "error"), raw)
                self.assertEqual(before, project.spec.read_bytes())

    def test_a_person_is_accepted(self):
        for label in ("J. Developer", "Aisha Botha", "Maia O'Agentis", "Zoë Aï-Lindqvist"):
            with self.subTest(label=label):
                block = support.block(decision=support.decision(confirmed_by=label))
                code, result, raw = self.checked(block)
                self.assertEqual(0, code, raw)


class Rationales(Base):
    """VO-009: the AI's rationale and the developer's stay distinguishable."""

    def test_a_different_class_keeps_both_classes_and_the_human_rationale(self):
        decided = support.decision("Critical", rationale="Settlement runs on this.", rationale_source="human_written")
        block = support.block(
            "Critical", recommendation=support.recommendation("Elevated"), decision=decided,
        )
        code, result, raw = self.checked(block)
        self.assertEqual(0, code, raw)
        stored = result["block"]
        self.assertEqual(("Elevated", "Critical"),
                         (stored["recommendation"]["classification"], stored["decision"]["classification"]))
        self.assertEqual("Settlement runs on this.", stored["decision"]["rationale"])
        self.assertNotEqual(stored["recommendation"]["rationale"], stored["decision"]["rationale"])

    def test_confirming_the_recommendation_without_a_rationale_accepts_the_ai_one(self):
        import declared_risk

        for given in ({"rationale": None, "rationale_source": None}, {"rationale": "  ", "rationale_source": None}):
            with self.subTest(given):
                block = support.block(decision=support.decision(**given))
                declared_risk.accept_rationale(block)
                code, result, raw = self.checked(block)
                self.assertEqual(0, code, raw)
                self.assertEqual("ai_accepted", result["block"]["decision"]["rationale_source"])
                self.assertEqual(block["recommendation"]["rationale"], result["block"]["decision"]["rationale"])

    def test_no_rationale_is_invented_for_a_different_class(self):
        import declared_risk

        block = support.block(
            "Critical", recommendation=support.recommendation("Elevated"),
            decision=support.decision("Critical", rationale=None, rationale_source=None),
        )
        declared_risk.accept_rationale(block)
        self.assertIsNone(block["decision"]["rationale"])

    def test_the_ai_rationale_cannot_be_labelled_as_human_written(self):
        for text in (support.recommendation()["rationale"], "Accepted AI rationale."):
            with self.subTest(text):
                block = support.block(decision=support.decision(rationale=text, rationale_source="human_written"))
                code, result, raw = self.checked(block)
                self.assertEqual(1, code, raw)
                self.assertIn("decision.rationale_source", support.located(result, "invalid_value"), raw)
                self.assertIsNone(result["classification"], raw)


if __name__ == "__main__":
    unittest.main()
