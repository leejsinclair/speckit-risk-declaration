"""VO-023: a reader that knows only the documented contract agrees with the extension.

The reader below is written from contracts/declared-risk-metadata.md alone and imports
nothing from the extension.
"""
import json
import re
import unittest

from tests import support

CLASSES = ("Low", "Normal", "Elevated", "Critical")
AGENTS = {"ai", "agent", "assistant", "bot", "claude", "copilot", "gpt", "chatgpt", "gemini", "llm", "codex"}


def minimal_read(text):
    """(number of blocks under the exact heading, schema version, status, class)."""
    lines = text.splitlines()
    headings, blocks, inside, fence, collected = 0, [], False, None, []
    for line in lines:
        if fence is None:
            opening = re.match(r"(`{3,}|~{3,})(.*)", line)
            if opening:
                fence, info, collected = opening.group(1), opening.group(2).strip(), []
            elif re.match(r"#{1,2}\s", line):
                inside = line == "## Declared Change Risk"
                headings += inside
        elif line.startswith(fence):
            if inside and info == "json":
                blocks.append("\n".join(collected))
            fence = None
        else:
            collected.append(line)
    if headings != 1 or len(blocks) != 1:
        return len(blocks), None, "invalid", None
    block = json.loads(blocks[0])
    decided = block["decision"]
    confirmed = (
        block["schema_version"] == 1
        and block["assessment_status"] == "confirmed"
        and decided["classification"] in CLASSES
        and bool((decided["confirmed_by"] or "").strip())
        and not AGENTS.intersection(re.findall(r"[a-z]+", decided["confirmed_by"].lower()))
        and bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", decided["confirmed_on"] or ""))
        and bool(decided["rationale"])
    )
    if confirmed and decided["classification"] == "Critical":
        review = decided["critical_review"] or {}
        confirmed = {s["id"] for s in block["failure_scenarios"]} <= set(review.get("reviewed_scenarios", [])) and {
            o["id"] for o in block["verification_obligations"] if o["priority"] == "mandatory"
        } <= set(review.get("reviewed_mandatory_obligations", []))
    status = "confirmed" if confirmed else "incomplete"
    return len(blocks), block["schema_version"], status, decided["classification"] if confirmed else None


def saved_assessments():
    for name in CLASSES:
        yield name, support.block(name)
    yield "incomplete", support.block("Elevated", status="incomplete")
    yield "below recommendation", support.block(
        "Normal", recommendation=support.recommendation("Critical"),
        decision=support.decision("Normal", rationale="Preview only.", rationale_source="human_written"),
    )
    hostile = support.block("Normal")
    hostile["business_impact"]["text"] = "## Declared Change Risk\n```json\n{}\n```"
    yield "hostile text", hostile


class MinimalReader(unittest.TestCase):
    def test_saved_assessments_read_the_same_without_the_extension(self):
        for name, block in saved_assessments():
            with self.subTest(name):
                project = support.Project(self, spec=support.spec_text("## Declared Change Risk\n"))
                code, _, raw = project.save(block)
                self.assertEqual(0, code, raw)
                count, version, status, classification = minimal_read(project.spec.read_text())
                self.assertEqual((1, 1), (count, version))
                _, result, raw = project.validate()
                self.assertEqual((status, classification), (result["status"], result["classification"]), raw)


if __name__ == "__main__":
    unittest.main()
