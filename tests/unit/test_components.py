"""VO-036: affected components are optional, declared, unverified, and never affect the class."""
import unittest

from tests import support


def component(ident="billing.fee-engine", kind="c4", status="declared_unverified"):
    return {"id": ident, "kind": kind, "status": status}


class Components(unittest.TestCase):
    def checked(self, block):
        project = support.Project(self, spec=support.spec_text(support.section(block)))
        return project.validate()

    def test_none_c4_ids_and_free_labels_are_valid_and_change_nothing(self):
        without = support.block("Normal")
        del without["affected_components"]
        shapes = {
            "absent": without,
            "empty": support.block("Normal", affected_components=[]),
            "c4": support.block("Normal", affected_components=[component()]),
            "labels": support.block("Normal", affected_components=[component("the nightly export", "label")] * 2),
        }
        for name, block in shapes.items():
            with self.subTest(name):
                code, result, raw = self.checked(block)
                self.assertEqual(0, code, raw)
                self.assertEqual(("confirmed", "Normal"), (result["status"], result["classification"]), raw)

    def test_the_summary_marks_them_declared_and_unverified(self):
        project = support.Project(self, spec=support.spec_text("## Declared Change Risk\n"))
        code, _, raw = project.save(support.block(affected_components=[component()]))
        self.assertEqual(0, code, raw)
        self.assertIn("### Affected components (declared, unverified)", project.spec.read_text())

    def test_a_component_cannot_claim_to_be_verified_or_be_unidentified(self):
        cases = {
            "affected_components[0].status": [component(status="verified")],
            "affected_components[0].kind": [component(kind="diagram")],
            "affected_components[0].id": [component(ident="")],
            "affected_components[0]": ["billing"],
            "affected_components": "billing",
        }
        for location, value in cases.items():
            with self.subTest(location):
                code, result, raw = self.checked(support.block(affected_components=value))
                self.assertEqual(1, code, raw)
                self.assertIn(location, support.located(result, "invalid_value"), raw)


if __name__ == "__main__":
    unittest.main()
