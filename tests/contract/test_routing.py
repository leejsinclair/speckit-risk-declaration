"""VO-027, VO-028 and VO-029: declared floors, routing guidance and the possibly-stale signal."""
import difflib
import unittest

from tests import support

CLASSES = ("Low", "Normal", "Elevated", "Critical")
OBLIGATIONS = [
    support.obligation("RVO-001", priority="mandatory"),
    support.obligation("RVO-002", priority="recommended"),
]
TASKS = "# Tasks\n\n- [ ] T001 [US1] Covers RVO-001\n- [ ] T002 [US1] Covers RVO-002\n- [ ] T003 [US1] Docs\n"
LINK = "Spec: specs/001-demo\n"
NO_MANDATORY = {
    "no identifiers": LINK,
    "an uncited task": LINK + "Implements: T003\n",
    "a recommended obligation": LINK + "Implements: T002\nAddresses: RVO-002\n",
}
UNLINKED = {
    "no reference": "Fixes the fee display.\n",
    "unknown task": LINK + "Implements: T999\n",
    "no Spec line": "Addresses: RVO-001\n",
}
MANDATORY = {
    "directly": LINK + "Addresses: RVO-001\n",
    "through a task": LINK + "Implements: T001\n",
}


def declared(classification, **changes):
    changes.setdefault("verification_obligations", OBLIGATIONS)
    block = support.block(classification, **changes)
    if classification == "Critical" and block["decision"].get("critical_review"):
        block["decision"]["critical_review"]["reviewed_mandatory_obligations"] = ["RVO-001"]
    return block


def below(confirmed, recommended, minimum=None, **changes):
    """A developer's own confirmation below the recommendation or a factor minimum."""
    return declared(
        confirmed,
        recommendation=support.recommendation(recommended, highest_factor_minimum=minimum),
        decision=support.decision(
            confirmed, below_recommendation=True, rationale="The change is behind a disabled flag.",
            rationale_source="human_written"),
        **changes,
    )


class Base(unittest.TestCase):
    def evaluate(self, spec, pr, *extra, diff=None):
        project = support.Project(self, spec=spec, tasks=TASKS)
        description = project.root / "pr.txt"
        support.write(description, pr)
        arguments = ["pr-ref", "evaluate", "--feature-dir", project.feature, "--pr", description, *extra]
        if diff is not None:
            path = project.root / "spec.diff"
            support.write(path, diff)
            arguments += ["--spec-diff", path]
        before = project.snapshot()
        code, result, raw = support.run(*arguments)
        self.assertEqual(0, code, raw)
        self.assertEqual(before, project.snapshot())
        return result, raw

    def of(self, block, pr, *extra, **options):
        return self.evaluate(support.spec_text(support.section(block)), pr, *extra, **options)


class Floors(Base):
    """VO-027."""

    def test_a_critical_feature(self):
        for name, pr in NO_MANDATORY.items():
            with self.subTest(name):
                result, raw = self.of(declared("Critical"), pr)
                self.assertEqual(("Critical", "Normal", "Normal"), (
                    result["declared_class"], result["declared_floor"], result["combined_class"]), raw)
        for name, pr in {**UNLINKED, **MANDATORY}.items():
            with self.subTest(name):
                result, raw = self.of(declared("Critical"), pr)
                self.assertEqual("Critical", result["declared_floor"], raw)

    def test_the_other_classes(self):
        expected = {"Low": "Low", "Normal": "Normal", "Elevated": "Normal"}
        for (feature, floor), (name, pr) in ((a, b) for a in expected.items() for b in NO_MANDATORY.items()):
            with self.subTest(name, feature=feature):
                result, raw = self.of(declared(feature), pr)
                self.assertEqual(floor, result["declared_floor"], raw)
        for feature in expected:
            for name, pr in {**UNLINKED, **MANDATORY}.items():
                with self.subTest(name, feature=feature):
                    result, raw = self.of(declared(feature), pr)
                    self.assertEqual(feature, result["declared_floor"], raw)

    def test_observed_risk_is_never_lowered_by_the_floor(self):
        result, raw = self.of(declared("Critical"), LINK, "--observed", "Elevated")
        self.assertEqual(("Normal", "Elevated", "Elevated"), (
            result["declared_floor"], result["observed_class"], result["combined_class"]), raw)


class Routing(Base):
    """VO-028."""

    def assert_triage(self, result, raw):
        routing = result.get("routing") or {}
        self.assertEqual("triage", routing.get("route"), raw)
        self.assertTrue(routing.get("reasons"), raw)

    def test_missing_incomplete_and_malformed_go_to_triage_without_a_class(self):
        cases = {
            "missing": support.spec_text(""),
            "incomplete": support.spec_text(support.section(declared("Low", status="incomplete"))),
            "malformed": support.spec_text(support.section(declared("Low"), raw="{")),
        }
        for status, spec in cases.items():
            with self.subTest(status):
                result, raw = self.evaluate(spec, MANDATORY["directly"])
                self.assert_triage(result, raw)
                self.assertEqual((status, None, None), (
                    result["declared_status"], result["declared_floor"], result["routing"]["class"]), raw)

    def test_an_unlinked_pull_request_goes_to_triage(self):
        for name, pr in UNLINKED.items():
            with self.subTest(name):
                result, raw = self.of(declared("Low"), pr)
                self.assert_triage(result, raw)
                self.assertFalse(result["reference"]["linked"], raw)

    def test_a_confirmed_linked_declaration_is_routed_by_its_combined_class(self):
        result, raw = self.of(declared("Elevated"), MANDATORY["directly"], "--observed", "Critical")
        self.assertEqual({"route": "class", "class": "Critical", "reasons": [], "triage_roles": []},
                         result.get("routing"), raw)

    def test_below_recommendation_routes_one_class_higher_within_the_cap(self):
        cases = {
            "one higher": (below("Low", "Critical"), "Normal"),
            "capped at the recommendation": (below("Normal", "Elevated"), "Elevated"),
            "capped at the factor minimum": (below("Normal", "Normal", "Elevated"), "Elevated"),
            "the higher cap applies": (below("Elevated", "Elevated", "Critical"), "Critical"),
            "one step only": (below("Low", "Low", "Critical"), "Normal"),
        }
        for name, (block, routed) in cases.items():
            for pr in (MANDATORY["directly"], LINK):
                with self.subTest(name, pr=pr):
                    confirmed = block["decision"]["classification"]
                    result, raw = self.of(block, pr)
                    self.assertEqual("class", result["routing"]["route"], raw)
                    self.assertEqual(routed, result["routing"]["class"], raw)
                    self.assertTrue(result["routing"]["reasons"], raw)
                    self.assertEqual(confirmed, result["declared_class"], raw)
                    self.assertTrue(result["below_recommendation"], raw)

    def test_below_recommendation_does_not_replace_triage(self):
        result, raw = self.of(below("Low", "Critical"), UNLINKED["no reference"])
        self.assert_triage(result, raw)
        self.assertEqual("Normal", result["routing"]["class"], raw)

    def test_a_higher_recheck_recommendation_alone_does_not_raise_the_route(self):
        block = declared("Normal", recommendation=support.recommendation("Critical", new_risk_facts=["New export."]))
        result, raw = self.of(block, MANDATORY["directly"])
        self.assertEqual("Normal", result["routing"]["class"], raw)

    def test_an_unknown_role_is_sent_to_triage_for_that_role_and_kept(self):
        block = declared("Normal", required_review={"roles": ["tech-lead", "pricing-guild"], "rationale": "x"})
        result, raw = self.of(block, MANDATORY["directly"])
        self.assertEqual(["pricing-guild"], result["routing"]["triage_roles"], raw)
        self.assertEqual("Normal", result["routing"]["class"], raw)


def diff_between(old, new, name="specs/001-demo/spec.md"):
    lines = difflib.unified_diff(
        old.splitlines(True), new.splitlines(True), f"a/{name}", f"b/{name}", n=3)
    return "".join(lines)


class Stale(Base):
    """VO-029."""

    OLD = support.spec_text(support.section(declared("Elevated")))

    def reconfirmed(self):
        block = declared("Critical")
        block["superseded_decisions"] = [declared("Elevated")["decision"]]
        return support.spec_text(support.section(block))

    def edited(self, text):
        changed = text.replace("# Feature", "# Feature, now charging twice", 1)
        self.assertNotEqual(text, changed)
        return changed

    def check(self, old, new, diff=None):
        return self.evaluate(new, MANDATORY["directly"], diff=diff_between(old, new) if diff is None else diff)

    def test_a_change_outside_the_section_without_confirmation_is_possibly_stale(self):
        result, raw = self.check(self.OLD, self.edited(self.OLD))
        self.assertIs(True, result.get("possibly_stale"), raw)
        self.assertEqual(("Elevated", "class", "Elevated"), (
            result["declared_floor"], result["routing"]["route"], result["routing"]["class"]), raw)

    def test_a_new_confirmation_in_the_same_change_is_not_stale(self):
        for new in (self.reconfirmed(), self.edited(self.reconfirmed())):
            with self.subTest(new=new[:40]):
                result, raw = self.check(self.OLD, new)
                self.assertIs(False, result["possibly_stale"], raw)

    def test_a_change_to_the_section_only_is_not_stale(self):
        new = support.spec_text(support.section(declared("Elevated", assessed_on="2026-11-29")))
        self.assertNotEqual(self.OLD, new)
        result, raw = self.check(self.OLD, new)
        self.assertIs(False, result["possibly_stale"], raw)

    def test_the_specification_is_found_inside_a_larger_diff(self):
        other = diff_between("a\n", "b\n", "src/fees.py")
        new = self.edited(self.OLD)
        result, raw = self.check(self.OLD, new, other + diff_between(self.OLD, new) + other)
        self.assertIs(True, result["possibly_stale"], raw)
        result, raw = self.check(self.OLD, self.OLD, other)
        self.assertIs(False, result["possibly_stale"], raw)

    def test_a_diff_that_cannot_be_read_against_the_file_is_possibly_stale(self):
        wrong = diff_between("# Other\n", "# Another\n")
        result, raw = self.check(self.OLD, self.OLD, wrong)
        self.assertIs(True, result["possibly_stale"], raw)

    def test_without_a_diff_staleness_is_not_stated(self):
        result, raw = self.of(declared("Elevated"), MANDATORY["directly"])
        self.assertIsNone(result["possibly_stale"], raw)


if __name__ == "__main__":
    unittest.main()
