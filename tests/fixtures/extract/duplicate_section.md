# Feature Specification: Demo

Text before.

## Declared Change Risk

**Status**: confirmed
**Confirmed classification**: Normal

```json
{
  "schema_version": 1,
  "assessment_status": "confirmed",
  "assessed_on": "2026-11-28",
  "criteria_version": "built-in defaults",
  "recommendation": {
    "source": "AI",
    "classification": "Normal",
    "rationale": "Changes the fee shown to customers; an error is visible and reversible.",
    "criteria_cited": [
      "class:Normal definition"
    ],
    "highest_factor_minimum": null,
    "new_risk_facts": []
  },
  "decision": {
    "classification": "Normal",
    "confirmed_by": "J. Developer",
    "confirmed_on": "2026-11-28",
    "rationale": "Accepted AI rationale.",
    "rationale_source": "ai_accepted",
    "below_recommendation": false,
    "critical_review": null
  },
  "superseded_decisions": [],
  "risk_factors": [
    "financial_calculation"
  ],
  "affected_components": [],
  "business_impact": {
    "text": "Incorrect fees shown to customers.",
    "provenance": "ai_accepted"
  },
  "failure_scenarios": [
    {
      "id": "RS-001",
      "scenario": "Rounding produces a materially wrong fee.",
      "consequence": "Customers are overcharged.",
      "provenance": "ai_accepted"
    }
  ],
  "verification_obligations": [
    {
      "id": "RVO-001",
      "requirement": "Verify the outcome of RVO-001.",
      "priority": "mandatory",
      "method": "automated",
      "rationale": "Addresses RS-001.",
      "provenance": "ai_accepted"
    }
  ],
  "removed_obligations": [],
  "required_review": {
    "roles": [
      "tech-lead"
    ],
    "rationale": "Customer-facing calculation."
  },
  "residual_risk": {
    "text": "Unknown",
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

## Declared Change Risk

**Status**: confirmed
**Confirmed classification**: Normal

```json
{
  "schema_version": 1,
  "assessment_status": "confirmed",
  "assessed_on": "2026-11-28",
  "criteria_version": "built-in defaults",
  "recommendation": {
    "source": "AI",
    "classification": "Normal",
    "rationale": "Changes the fee shown to customers; an error is visible and reversible.",
    "criteria_cited": [
      "class:Normal definition"
    ],
    "highest_factor_minimum": null,
    "new_risk_facts": []
  },
  "decision": {
    "classification": "Normal",
    "confirmed_by": "J. Developer",
    "confirmed_on": "2026-11-28",
    "rationale": "Accepted AI rationale.",
    "rationale_source": "ai_accepted",
    "below_recommendation": false,
    "critical_review": null
  },
  "superseded_decisions": [],
  "risk_factors": [
    "financial_calculation"
  ],
  "affected_components": [],
  "business_impact": {
    "text": "Incorrect fees shown to customers.",
    "provenance": "ai_accepted"
  },
  "failure_scenarios": [
    {
      "id": "RS-001",
      "scenario": "Rounding produces a materially wrong fee.",
      "consequence": "Customers are overcharged.",
      "provenance": "ai_accepted"
    }
  ],
  "verification_obligations": [
    {
      "id": "RVO-001",
      "requirement": "Verify the outcome of RVO-001.",
      "priority": "mandatory",
      "method": "automated",
      "rationale": "Addresses RS-001.",
      "provenance": "ai_accepted"
    }
  ],
  "removed_obligations": [],
  "required_review": {
    "roles": [
      "tech-lead"
    ],
    "rationale": "Customer-facing calculation."
  },
  "residual_risk": {
    "text": "Unknown",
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

## Requirements

- **FR-001**: Text after.
