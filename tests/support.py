"""Shared helpers: run the helper as a caller would, and build host-project fixtures."""
import json
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
HELPER = ROOT / "scripts" / "python" / "declared_risk.py"
FIXTURES = ROOT / "tests" / "fixtures"
HEADING = "## Declared Change Risk"


def run(*arguments, cwd=None, stdin=None):
    """Run the helper and return (exit code, parsed JSON output, raw output)."""
    process = subprocess.run(
        [sys.executable, str(HELPER), *map(str, arguments)],
        cwd=cwd,
        input=stdin,
        capture_output=True,
        text=True,
        timeout=60,
    )
    raw = process.stdout + process.stderr
    try:
        result = json.loads(process.stdout)
    except ValueError:
        result = {}
    return process.returncode, result, raw


def codes(result, severity=None):
    """The diagnostic codes of a result."""
    return [item["code"] for item in result.get("diagnostics", []) if severity in (None, item["severity"])]


def located(result, code):
    """Location and message of every diagnostic with the code, as one searchable string."""
    return " | ".join(
        f"{item['location']} {item['message']}" for item in result.get("diagnostics", []) if item["code"] == code
    )


class Project:
    """A temporary host project with one feature directory."""

    def __init__(self, test, spec=None, plan=None, tasks=None, criteria=None):
        holder = tempfile.TemporaryDirectory()
        test.addCleanup(holder.cleanup)
        self.root = pathlib.Path(holder.name).resolve()
        self.feature = self.root / "specs" / "001-demo"
        self.feature.mkdir(parents=True)
        self.spec = self.feature / "spec.md"
        self.plan = self.feature / "plan.md"
        self.tasks = self.feature / "tasks.md"
        self.criteria = self.root / ".specify" / "memory" / "risk-criteria.md"
        for path, text in ((self.spec, spec), (self.plan, plan), (self.tasks, tasks), (self.criteria, criteria)):
            if text is not None:
                write(path, text)

    def block_file(self, block, name="block.json"):
        path = self.root / name
        write(path, json.dumps(block, indent=2))
        return path

    def save(self, block, *extra):
        """Write a block into spec.md through the helper."""
        return run("write", "--spec", self.spec, "--block", self.block_file(block), *extra)

    def validate(self, *extra):
        return run("validate", "--spec", self.spec, *extra)

    def stored_block(self):
        code, result, raw = run("extract", "--spec", self.spec)
        if code:
            raise AssertionError(f"no stored block: {raw}")
        return result["block"]

    def snapshot(self):
        """Every file of the project with its bytes."""
        return {
            str(path.relative_to(self.root)): path.read_bytes()
            for path in sorted(self.root.rglob("*"))
            if path.is_file()
        }


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def section(block, status=None, classification=None, raw=None):
    """A risk section as it is stored: heading, the two summary lines and one json fence."""
    if status is None:
        status = block["assessment_status"]
    if classification is None:
        classification = (block["decision"]["classification"] if block["assessment_status"] == "confirmed" else None)
        classification = classification or "none"
    body = raw if raw is not None else json.dumps(block, indent=2)
    return (
        f"{HEADING}\n\n**Status**: {status}\n**Confirmed classification**: {classification}\n\n"
        f"```json\n{body}\n```\n"
    )


def spec_text(risk_section="", before="# Feature Specification: Demo\n\nText before.\n\n",
              after="## Requirements\n\n- **FR-001**: Text after.\n"):
    if risk_section and not risk_section.endswith("\n\n"):
        risk_section += "\n"
    return before + risk_section + after


EMPTY_DECISION = {
    "classification": None,
    "confirmed_by": None,
    "confirmed_on": None,
    "rationale": None,
    "rationale_source": None,
    "below_recommendation": None,
    "critical_review": None,
}


def recommendation(classification="Normal", **changes):
    value = {
        "source": "AI",
        "classification": classification,
        "rationale": "Changes the fee shown to customers; an error is visible and reversible.",
        "criteria_cited": ["class:Normal definition"],
        "highest_factor_minimum": None,
        "new_risk_facts": [],
    }
    value.update(changes)
    return value


def decision(classification="Normal", **changes):
    value = {
        "classification": classification,
        "confirmed_by": "J. Developer",
        "confirmed_on": "2026-11-28",
        "rationale": "Accepted AI rationale.",
        "rationale_source": "ai_accepted",
        "below_recommendation": False,
        "critical_review": None,
    }
    if classification == "Critical":
        value["critical_review"] = {
            "reviewed_scenarios": ["RS-001"],
            "reviewed_mandatory_obligations": ["RVO-001"],
        }
    value.update(changes)
    return value


def obligation(ident="RVO-001", priority="mandatory", method="automated", **changes):
    value = {
        "id": ident,
        "requirement": f"Verify the outcome of {ident}.",
        "priority": priority,
        "method": method,
        "rationale": "Addresses RS-001.",
        "provenance": "ai_accepted",
    }
    value.update(changes)
    return value


def scenario(ident="RS-001", **changes):
    value = {
        "id": ident,
        "scenario": "Rounding produces a materially wrong fee.",
        "consequence": "Customers are overcharged.",
        "provenance": "ai_accepted",
    }
    value.update(changes)
    return value


def block(classification="Normal", status="confirmed", **changes):
    """A complete valid block. classification sets both the recommendation and the decision."""
    value = {
        "schema_version": 1,
        "assessment_status": status,
        "assessed_on": "2026-11-28",
        "criteria_version": "built-in defaults",
        "recommendation": recommendation(classification),
        "decision": decision(classification) if status == "confirmed" else dict(EMPTY_DECISION),
        "superseded_decisions": [],
        "risk_factors": ["financial_calculation"],
        "affected_components": [],
        "business_impact": {"text": "Incorrect fees shown to customers.", "provenance": "ai_accepted"},
        "failure_scenarios": [scenario()],
        "verification_obligations": [obligation()],
        "removed_obligations": [],
        "required_review": {"roles": ["tech-lead"], "rationale": "Customer-facing calculation."},
        "residual_risk": {"text": "Unknown", "provenance": "ai_accepted"},
        "task_alignment": {
            "status": "not_applicable",
            "checked_on": None,
            "gaps": [],
            "orphaned_references": [],
            "missing_inputs": [],
            "late_assessment": False,
        },
    }
    value.update(changes)
    return value
