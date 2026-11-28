# Feature Specification: Incomplete risk example

Illustrative only: the people, dates, task IDs and paths are invented.

**Change**: Migration that deletes retained customer records; deletion scope and recovery approach are unknown.

**Why this class**: The AI recommends Critical, but the developer cannot confirm until the data owner answers. The assessment is saved as incomplete.

## Declared Change Risk

**Status**: incomplete
**Confirmed classification**: none

AI recommended Critical. Not confirmed: deletion scope and recovery approach are unknown.

```json
{
  "schema_version": 1,
  "assessment_status": "incomplete",
  "assessed_on": "2026-11-28",
  "criteria_version": "2026-11-20",
  "recommendation": {
    "source": "AI",
    "classification": "Critical",
    "rationale": "Migration deletes retained customer records; deletion scope and recovery approach are unknown, and the loss could be irreversible.",
    "criteria_cited": [
      "factor:data_lifecycle minimum Elevated",
      "class:Critical definition"
    ],
    "highest_factor_minimum": "Elevated",
    "new_risk_facts": []
  },
  "decision": {
    "classification": null,
    "confirmed_by": null,
    "confirmed_on": null,
    "rationale": null,
    "rationale_source": null,
    "below_recommendation": null,
    "critical_review": null
  },
  "superseded_decisions": [],
  "risk_factors": [
    "data_lifecycle"
  ],
  "affected_components": [],
  "business_impact": {
    "text": "Unknown: affected records and recovery options are not yet established.",
    "provenance": "ai_accepted"
  },
  "failure_scenarios": [
    {
      "id": "RS-001",
      "scenario": "The migration deletes records outside the intended scope.",
      "consequence": "Customer data is irreversibly lost.",
      "provenance": "ai_accepted"
    }
  ],
  "verification_obligations": [
    {
      "id": "RVO-001",
      "requirement": "Deletion-scope tests against representative data.",
      "priority": "mandatory",
      "method": "automated",
      "rationale": "Addresses RS-001.",
      "provenance": "ai_accepted"
    },
    {
      "id": "RVO-002",
      "requirement": "Verify backup restore before running the migration.",
      "priority": "mandatory",
      "method": "manual",
      "rationale": "Recovery must be shown before irreversible change (RS-001).",
      "provenance": "ai_accepted"
    }
  ],
  "removed_obligations": [],
  "required_review": {
    "roles": [
      "data-owner",
      "tech-lead"
    ],
    "rationale": "Data owner must confirm deletion scope and retention."
  },
  "residual_risk": {
    "text": "Unknown.",
    "provenance": "ai_accepted"
  },
  "task_alignment": {
    "status": "not_applicable",
    "checked_on": null,
    "gaps": [],
    "orphaned_references": [],
    "missing_inputs": [],
    "late_assessment": false
  }
}
```
