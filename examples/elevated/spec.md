# Feature Specification: Elevated risk example

Illustrative only: the people, dates, task IDs and paths are invented.

**Change**: Integrate an external market-data provider.

**Why this class**: The project criteria set `external_integration` to at least Elevated, and provider failures could show stale or wrong values to customers.

## Declared Change Risk

**Status**: confirmed
**Confirmed classification**: Elevated

AI recommended Elevated (citing the project factor rule); confirmed by C. Developer on 2026-11-28. Re-check 2026-11-29: RVO-002 not cited.

```json
{
  "schema_version": 1,
  "assessment_status": "confirmed",
  "assessed_on": "2026-11-28",
  "criteria_version": "2026-11-20",
  "recommendation": {
    "source": "AI",
    "classification": "Elevated",
    "rationale": "Adds an external market-data provider. Provider timeouts or malformed responses could show stale or incomplete values to customers.",
    "criteria_cited": [
      "factor:external_integration minimum Elevated",
      "class:Elevated definition"
    ],
    "highest_factor_minimum": "Elevated",
    "new_risk_facts": []
  },
  "decision": {
    "classification": "Elevated",
    "confirmed_by": "C. Developer",
    "confirmed_on": "2026-11-28",
    "rationale": "Accepted AI rationale.",
    "rationale_source": "ai_accepted",
    "below_recommendation": false,
    "critical_review": null
  },
  "superseded_decisions": [],
  "risk_factors": [
    "external_integration",
    "availability_resilience"
  ],
  "affected_components": [
    {
      "id": "Container:MarketDataGateway",
      "kind": "c4",
      "status": "declared_unverified"
    }
  ],
  "business_impact": {
    "text": "Stale or missing provider data could delay or distort customer analysis.",
    "provenance": "ai_accepted"
  },
  "failure_scenarios": [
    {
      "id": "RS-001",
      "scenario": "The provider times out or returns malformed data.",
      "consequence": "Reports are delayed or show incomplete values.",
      "provenance": "ai_accepted"
    },
    {
      "id": "RS-002",
      "scenario": "The provider changes its response format without notice.",
      "consequence": "Values are parsed incorrectly and shown as valid.",
      "provenance": "ai_accepted"
    }
  ],
  "verification_obligations": [
    {
      "id": "RVO-001",
      "requirement": "Contract tests for the provider response, including malformed and missing fields.",
      "priority": "mandatory",
      "method": "automated",
      "rationale": "Addresses RS-002.",
      "provenance": "ai_accepted"
    },
    {
      "id": "RVO-002",
      "requirement": "Verify timeout, retry, and stale-data indication.",
      "priority": "mandatory",
      "method": "automated",
      "rationale": "Addresses RS-001.",
      "provenance": "ai_accepted"
    },
    {
      "id": "RVO-003",
      "requirement": "Review monitoring and escalation for provider outages.",
      "priority": "recommended",
      "method": "manual",
      "rationale": "Operational readiness is not shown by tests (RS-001).",
      "provenance": "ai_accepted"
    }
  ],
  "removed_obligations": [],
  "required_review": {
    "roles": [
      "tech-lead",
      "operations"
    ],
    "rationale": "Provider failure handling and operational readiness."
  },
  "residual_risk": {
    "text": "A long provider outage still delays data refresh.",
    "provenance": "ai_accepted"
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
        "T010",
        "T011"
      ],
      "paths": [
        "src/providers/market_data.py",
        "tests/contract/test_market_data.py"
      ]
    },
    "RVO-002": {
      "status": "unmapped",
      "reason": "no_citing_task"
    },
    "RVO-003": {
      "tasks": [
        "T019"
      ],
      "status": "unmapped",
      "reason": "no_paths"
    }
  }
}
```
