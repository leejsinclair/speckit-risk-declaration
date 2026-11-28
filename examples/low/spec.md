# Feature Specification: Low risk example

Illustrative only: the people, dates, task IDs and paths are invented.

**Change**: Correct the wording of an internal admin help message.

**Why this class**: No data, money, access, or customer output is affected; the change is reversed by reverting the text. The AI drafted a brief assessment and the developer confirmed it without edits.

## Declared Change Risk

**Status**: confirmed
**Confirmed classification**: Low

AI recommended Low; confirmed by A. Developer on 2026-11-28 (AI rationale accepted). One recommended manual check. No additional review.

```json
{
  "schema_version": 1,
  "assessment_status": "confirmed",
  "assessed_on": "2026-11-28",
  "criteria_version": "2026-11-20",
  "recommendation": {
    "source": "AI",
    "classification": "Low",
    "rationale": "Corrects wording in an internal admin help message; no data, money, access, or customer output is affected, and the change is reversed by reverting the text.",
    "criteria_cited": [
      "class:Low definition"
    ],
    "highest_factor_minimum": null,
    "new_risk_facts": []
  },
  "decision": {
    "classification": "Low",
    "confirmed_by": "A. Developer",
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
    "text": "Minor confusion for an internal administrator if the wording is still unclear.",
    "provenance": "ai_accepted"
  },
  "failure_scenarios": [
    {
      "id": "RS-001",
      "scenario": "The corrected text introduces a different error.",
      "consequence": "The help message stays unclear until the next fix.",
      "provenance": "ai_accepted"
    }
  ],
  "verification_obligations": [
    {
      "id": "RVO-001",
      "requirement": "Read the corrected message in context.",
      "priority": "recommended",
      "method": "manual",
      "rationale": "Catches an obvious wording regression (RS-001).",
      "provenance": "ai_accepted"
    }
  ],
  "removed_obligations": [],
  "required_review": {
    "roles": [],
    "rationale": "No additional review: the change is internal, limited, and reversible."
  },
  "residual_risk": {
    "text": "Not applicable.",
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
