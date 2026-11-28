# Feature Specification: Normal risk example

Illustrative only: the people, dates, task IDs and paths are invented.

**Change**: Add a date filter to an existing internal report.

**Why this class**: Ordinary product change; errors are visible and recoverable, and no stored data changes. Shown after the post-tasks re-check.

## Declared Change Risk

**Status**: confirmed
**Confirmed classification**: Normal

AI recommended Normal; confirmed by B. Developer on 2026-11-28. Re-check 2026-11-29: all mandatory obligations cited.

```json
{
  "schema_version": 1,
  "assessment_status": "confirmed",
  "assessed_on": "2026-11-28",
  "criteria_version": "2026-11-20",
  "recommendation": {
    "source": "AI",
    "classification": "Normal",
    "rationale": "Adds a non-sensitive date filter to an existing internal report. Errors are visible to the report user and recoverable; no stored data changes.",
    "criteria_cited": [
      "class:Normal definition"
    ],
    "highest_factor_minimum": null,
    "new_risk_facts": []
  },
  "decision": {
    "classification": "Normal",
    "confirmed_by": "B. Developer",
    "confirmed_on": "2026-11-28",
    "rationale": "Accepted AI rationale.",
    "rationale_source": "ai_accepted",
    "below_recommendation": false,
    "critical_review": null
  },
  "superseded_decisions": [],
  "risk_factors": [],
  "affected_components": [],
  "business_impact": {
    "text": "An incorrect filter could include or omit report rows.",
    "provenance": "ai_accepted"
  },
  "failure_scenarios": [
    {
      "id": "RS-001",
      "scenario": "The date boundary is applied inclusively when it should be exclusive.",
      "consequence": "Users see one day too many or too few in the report.",
      "provenance": "ai_accepted"
    }
  ],
  "verification_obligations": [
    {
      "id": "RVO-001",
      "requirement": "Verify matching, non-matching, and boundary date values.",
      "priority": "mandatory",
      "method": "automated",
      "rationale": "Covers the boundary error in RS-001.",
      "provenance": "ai_accepted"
    }
  ],
  "removed_obligations": [],
  "required_review": {
    "roles": [
      "tech-lead"
    ],
    "rationale": "Ordinary product change; normal team review."
  },
  "residual_risk": {
    "text": "Users may misread the filter label.",
    "provenance": "human_edited"
  },
  "task_alignment": {
    "status": "clear",
    "checked_on": "2026-11-29",
    "gaps": [],
    "orphaned_references": [],
    "missing_inputs": [],
    "late_assessment": false
  },
  "obligation_scope": {
    "RVO-001": {
      "tasks": [
        "T007"
      ],
      "paths": [
        "src/reports/filters.py",
        "tests/reports/test_filters.py"
      ]
    }
  }
}
```
