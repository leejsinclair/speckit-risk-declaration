"""VO-026: declared and observed risk stay separate, and the combined class is never below either."""
import itertools
import unittest

from tests import support

CLASSES = ("Low", "Normal", "Elevated", "Critical")
PRS = {
    "unlinked": "Fixes the fee display.\n",
    "addresses a mandatory obligation": "Spec: specs/001-demo\nAddresses: RVO-001\n",
}


class Combination(unittest.TestCase):
    def evaluate(self, spec, pr, observed=None):
        project = support.Project(self, spec=spec, tasks="# Tasks\n\n- [ ] T001 RVO-001\n")
        description = project.root / "pr.txt"
        support.write(description, pr)
        arguments = ["pr-ref", "evaluate", "--feature-dir", project.feature, "--pr", description]
        if observed:
            arguments += ["--observed", observed]
        code, result, raw = support.run(*arguments)
        self.assertEqual(0, code, raw)
        return result, raw

    def test_both_values_are_kept_and_the_combined_class_is_the_higher(self):
        for (name, pr), declared, observed in itertools.product(PRS.items(), CLASSES, CLASSES):
            with self.subTest(name, declared=declared, observed=observed):
                result, raw = self.evaluate(
                    support.spec_text(support.section(support.block(declared))), pr, observed)
                self.assertEqual(
                    ("confirmed", declared, declared, observed),
                    (result["declared_status"], result["declared_class"], result["declared_floor"],
                     result["observed_class"]), raw)
                self.assertEqual(max(declared, observed, key=CLASSES.index), result["combined_class"], raw)

    def test_without_an_observed_class_the_combined_class_is_the_floor(self):
        result, raw = self.evaluate(support.spec_text(support.section(support.block("Elevated"))), PRS["unlinked"])
        self.assertEqual((None, "Elevated"), (result["observed_class"], result["combined_class"]), raw)

    def test_a_missing_or_unconfirmed_declaration_is_shown_as_such_never_low(self):
        cases = {
            "missing": support.spec_text(""),
            "incomplete": support.spec_text(support.section(support.block("Low", status="incomplete"))),
            "malformed": support.spec_text(support.section(support.block(), raw="{")),
        }
        for (status, spec), observed in itertools.product(cases.items(), (None, "Elevated")):
            with self.subTest(status, observed=observed):
                result, raw = self.evaluate(spec, PRS["addresses a mandatory obligation"], observed)
                self.assertEqual(status, result["declared_status"], raw)
                self.assertIsNone(result["declared_class"], raw)
                self.assertIsNone(result["declared_floor"], raw)
                self.assertEqual(observed, result["observed_class"], raw)
                self.assertEqual(observed, result["combined_class"], raw)


if __name__ == "__main__":
    unittest.main()
