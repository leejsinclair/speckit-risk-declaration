# Feature Specification: Critical risk example

Illustrative only: the people, dates, task IDs and paths are invented.

**Change**: Change the fee calculation shown to and charged to customers.

**Why this class**: A rounding or input error could overcharge customers and is hard to notice. The developer added an independent methodology review.

## Declared Change Risk

**Status**: confirmed
**Confirmed classification**: Critical

AI recommended Critical; confirmed by D. Developer on 2026-11-28 after reviewing RS-001, RS-002, RVO-001, RVO-002. Re-check 2026-11-29: RVO-002 not cited.

```json
{
  "schema_version": 1,
  "assessment_status": "confirmed",
  "assessed_on": "2026-11-28",
  "criteria_version": "2026-11-20",
  "recommendation": {
    "source": "AI",
    "classification": "Critical",
    "rationale": "Changes the fee calculation shown to customers. A rounding or boundary error could overcharge customers and is hard to spot visually.",
    "criteria_cited": [
      "factor:financial_calculation minimum Elevated",
      "factor:customer_harm",
      "class:Critical definition"
    ],
    "highest_factor_minimum": "Elevated",
    "new_risk_facts": []
  },
  "decision": {
    "classification": "Critical",
    "confirmed_by": "D. Developer",
    "confirmed_on": "2026-11-28",
    "rationale": "Accepted AI rationale.",
    "rationale_source": "ai_accepted",
    "below_recommendation": false,
    "critical_review": {
      "reviewed_scenarios": [
        "RS-001",
        "RS-002"
      ],
      "reviewed_mandatory_obligations": [
        "RVO-001",
        "RVO-002"
      ]
    }
  },
  "superseded_decisions": [],
  "risk_factors": [
    "financial_calculation",
    "customer_harm"
  ],
  "affected_components": [
    {
      "id": "Component:FeeEngine",
      "kind": "c4",
      "status": "declared_unverified"
    }
  ],
  "business_impact": {
    "text": "Incorrect fees shown to and charged to customers.",
    "provenance": "ai_accepted"
  },
  "failure_scenarios": [
    {
      "id": "RS-001",
      "scenario": "Rounding produces a materially wrong fee.",
      "consequence": "Customers are overcharged or undercharged.",
      "provenance": "ai_accepted"
    },
    {
      "id": "RS-002",
      "scenario": "An invalid input produces a plausible but wrong fee.",
      "consequence": "The error is not noticed until a complaint or audit.",
      "provenance": "ai_accepted"
    }
  ],
  "verification_obligations": [
    {
      "id": "RVO-001",
      "requirement": "Known-value regression, boundary, rounding, and invalid-input tests for the fee calculation.",
      "priority": "mandatory",
      "method": "automated",
      "rationale": "Addresses RS-001 and RS-002.",
      "provenance": "ai_accepted"
    },
    {
      "id": "RVO-002",
      "requirement": "Independent review of the calculation methodology.",
      "priority": "mandatory",
      "method": "independent_review",
      "rationale": "Domain assumptions need a reviewer independent of implementation (RS-001).",
      "provenance": "human_added"
    },
    {
      "id": "RVO-003",
      "requirement": "Compare fees for a sample of real accounts before and after the change.",
      "priority": "recommended",
      "method": "manual",
      "rationale": "Detects unexpected differences (RS-002).",
      "provenance": "ai_accepted"
    }
  ],
  "removed_obligations": [],
  "required_review": {
    "roles": [
      "tech-lead",
      "domain-finance"
    ],
    "rationale": "Financial methodology change affecting customers."
  },
  "residual_risk": {
    "text": "Edge-case currencies not covered by known values.",
    "provenance": "human_edited"
  },
  "task_alignment": {
    "status": "gaps",
    "checked_on": "2026-11-29",
    "gaps": [
      "RVO-002 is not cited in plan.md or tasks.md."
    ],
    "orphaned_references": [],
    "missing_inputs": [],
    "late_assessment": false
  },
  "obligation_scope": {
    "RVO-001": {
      "tasks": [
        "T012",
        "T013"
      ],
      "paths": [
        "src/billing/fees.py",
        "tests/billing/test_fees.py"
      ]
    },
    "RVO-002": {
      "status": "unmapped",
      "reason": "no_citing_task"
    },
    "RVO-003": {
      "tasks": [
        "T021"
      ],
      "paths": [
        "docs/billing/fee-comparison.md"
      ]
    }
  }
}
```
