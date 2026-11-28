"""VO-011: a Critical confirmation records that every scenario and mandatory obligation was reviewed."""
import unittest

from tests import support


def critical(review):
    return support.block(
        "Critical",
        failure_scenarios=[support.scenario("RS-001"), support.scenario("RS-002")],
        verification_obligations=[
            support.obligation("RVO-001"),
            support.obligation("RVO-002", method="independent_review"),
            support.obligation("RVO-003", priority="recommended"),
        ],
        decision=support.decision("Critical", critical_review=review),
    )


def review(scenarios=("RS-001", "RS-002"), obligations=("RVO-001", "RVO-002")):
    return {"reviewed_scenarios": list(scenarios), "reviewed_mandatory_obligations": list(obligations)}


class CriticalReview(unittest.TestCase):
    def checked(self, block):
        project = support.Project(self, spec=support.spec_text(support.section(block)))
        return project.validate()

    def test_a_complete_review_confirms_critical_without_a_second_person(self):
        code, result, raw = self.checked(critical(review()))
        self.assertEqual(0, code, raw)
        self.assertEqual(("confirmed", "Critical"), (result["status"], result["classification"]), raw)
        self.assertEqual([], result["diagnostics"], raw)

    def test_any_omission_reads_as_incomplete_never_a_lower_class(self):
        cases = {
            "no review record": None,
            "a scenario missing": review(scenarios=["RS-001"]),
            "a mandatory obligation missing": review(obligations=["RVO-001"]),
            "empty record": {},
            "wrong shape": {"reviewed_scenarios": "RS-001 RS-002", "reviewed_mandatory_obligations": None},
        }
        for name, record in cases.items():
            with self.subTest(name):
                code, result, raw = self.checked(critical(record))
                self.assertEqual(1, code, raw)
                self.assertIn("critical_review_incomplete", support.codes(result, "error"), raw)
                self.assertEqual(("incomplete", None), (result["status"], result["classification"]), raw)

    def test_write_refuses_an_incomplete_review(self):
        project = support.Project(self, spec=support.spec_text("## Declared Change Risk\n"))
        before = project.spec.read_bytes()
        code, result, raw = project.save(critical(review(scenarios=[])))
        self.assertEqual(1, code, raw)
        self.assertIn("critical_review_incomplete", support.codes(result, "error"), raw)
        self.assertEqual(before, project.spec.read_bytes())

    def test_other_classes_need_no_review_record(self):
        code, result, raw = self.checked(support.block("Elevated"))
        self.assertEqual(0, code, raw)


if __name__ == "__main__":
    unittest.main()
