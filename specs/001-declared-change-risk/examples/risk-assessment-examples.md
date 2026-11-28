# Declared Risk Examples

Illustrative `## Declared Change Risk` sections, written to [schema version 1](../contracts/declared-risk-metadata.md). People, dates, task IDs, and paths are invented. Each confirmed example assumes the named developer explicitly confirmed the class in the command. The AI did not assign it, and no factor forced it.

The examples assume this project criteria file (format: [risk-criteria-file.md](../contracts/risk-criteria-file.md)). It started as the built-in defaults, which set no minimum classes; the team then added the Elevated minimums below. Only the changed factor rows and the Roles and Decision log sections are shown; the Classes section and the other default factor rows are unchanged. Its latest decision-log entry gives `criteria_version: "2026-11-20"`.

````markdown
## Factor rules

| Factor | Minimum class | Default obligations | Roles |
|--------|---------------|---------------------|-------|
| financial_calculation | Elevated | Known-value regression tests; boundary and rounding tests; independent methodology review | tech-lead, domain-finance |
| authentication_authorization | Elevated | Permission matrix tests; negative access tests | security |
| data_lifecycle | Elevated | Deletion scope tests; backup and recovery verification | data-owner, tech-lead |
| external_integration | Elevated | Contract tests; timeout and retry tests | tech-lead, operations |

## Roles

| Role ID | Description |
|---------|-------------|
| tech-lead | Technical lead for the affected area |
| security | Security reviewer |
| domain-finance | Finance domain expert |
| data-owner | Owner of the affected customer data |
| operations | On-call / operations representative |

## Decision log

| Date | Change | Rationale | Decided by |
|------|--------|-----------|------------|
| 2026-11-14 | Created from extension defaults | Initial criteria | speckit.risk.assess (defaults) |
| 2026-11-20 | Fee, authorisation, data lifecycle and external integration changes are at least Elevated | Two incidents in 2026 traced to under-reviewed changes | Team lead |
````

| Example | Status | Recommended | Confirmed | Shows |
|---------|--------|-------------|-----------|-------|
| [Low](#low) | confirmed | Low | Low | Minimal AI-drafted assessment; empty roles with rationale |
| [Normal](#normal) | confirmed | Normal | Normal | Clear re-check; mapped scope |
| [Elevated](#elevated) | confirmed | Elevated | Elevated | Criteria cited; gap; all scope forms; C4 component |
| [Critical](#critical) | confirmed | Critical | Critical | Critical review record; independent review obligation |
| [Incomplete](#incomplete-never-low) | incomplete | Critical | — | Never Low; triage |
| [Below recommendation](#below-recommendation) | confirmed | Elevated | Normal | Flag and human rationale |
| [Re-check raises the class](#re-check-raises-the-class) | confirmed | Elevated | Elevated (was Normal) | New risk fact; superseded decision; removed obligation; orphaned reference |

## Low

**Change**: Correct the wording of an internal admin help message.

**Why this class**: No data, money, access, or customer output is affected; the change is reversed by reverting the text. The AI drafted a brief assessment and the developer confirmed it without edits.

````markdown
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
````

**What to notice**

- Low still needs an explicit human confirmation (EC-01); everything else was AI-drafted (`ai_accepted`).
- `required_review.roles` is empty, so the rationale says why.
- `task_alignment` is `not_applicable`: the initial assessment ran before the plan existed.

## Normal

**Change**: Add a date filter to an existing internal report.

**Why this class**: Ordinary product change; errors are visible and recoverable, and no stored data changes. Shown after the post-tasks re-check.

````markdown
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
````

**What to notice**

- The developer edited only the residual-risk text (`human_edited`).
- Re-check result `clear` and a fully mapped `obligation_scope`.

## Elevated

**Change**: Integrate an external market-data provider.

**Why this class**: The project criteria set `external_integration` to at least Elevated, and provider failures could show stale or wrong values to customers.

````markdown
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
````

**What to notice**

- `criteria_cited` names the project rule the AI relied on.
- All three `obligation_scope` forms: mapped (RVO-001), no citing task (RVO-002, also reported as a gap), and a citing task with no paths (RVO-003).
- `affected_components` uses a C4 element ID because the C4 Model extension is installed; it never affects the class.

## Critical

**Change**: Change the fee calculation shown to and charged to customers.

**Why this class**: A rounding or input error could overcharge customers and is hard to notice. The developer added an independent methodology review.

````markdown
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
````

**What to notice**

- `critical_review` lists every failure scenario and every mandatory obligation. Without it the assessment would be read as incomplete (EC-04).
- No second-person sign-off: independent scrutiny is expressed as obligation RVO-002 (`independent_review`) and role `domain-finance`.
- RVO-002 was added by the developer (`human_added`).

## Incomplete (never Low)

**Change**: Migration that deletes retained customer records; deletion scope and recovery approach are unknown.

**Why this class**: The AI recommends Critical, but the developer cannot confirm until the data owner answers. The assessment is saved as incomplete.

````markdown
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
````

**What to notice**

- Every `decision` field is `null`. Consumers show this as a gap and route to triage; it is never read as Low.
- The obligations are still drafted, so planning can account for them.

## Below recommendation

**Change**: Add a role-based permission check to an internal export screen.

**Why this class**: The AI recommends Elevated (factor rule for authorisation). The developer knows both roles can already see all export data and confirms Normal with their own rationale.

````markdown
## Declared Change Risk

**Status**: confirmed
**Confirmed classification**: Normal

AI recommended Elevated; confirmed Normal by E. Developer on 2026-11-28, below recommendation, with a developer-written rationale.

```json
{
  "schema_version": 1,
  "assessment_status": "confirmed",
  "assessed_on": "2026-11-28",
  "criteria_version": "2026-11-20",
  "recommendation": {
    "source": "AI",
    "classification": "Elevated",
    "rationale": "Adds a role-based permission check to an internal export screen. An error could expose export data to the wrong internal role.",
    "criteria_cited": [
      "factor:authentication_authorization minimum Elevated"
    ],
    "highest_factor_minimum": "Elevated",
    "new_risk_facts": []
  },
  "decision": {
    "classification": "Normal",
    "confirmed_by": "E. Developer",
    "confirmed_on": "2026-11-28",
    "rationale": "Only two internal roles exist, both already permitted to see all export data; a wrong check cannot widen access beyond today's.",
    "rationale_source": "human_written",
    "below_recommendation": true,
    "critical_review": null
  },
  "superseded_decisions": [],
  "risk_factors": [
    "authentication_authorization"
  ],
  "affected_components": [],
  "business_impact": {
    "text": "A wrong check could block a legitimate user from exporting.",
    "provenance": "human_edited"
  },
  "failure_scenarios": [
    {
      "id": "RS-001",
      "scenario": "The permission check denies a permitted role.",
      "consequence": "An internal user cannot export until fixed.",
      "provenance": "ai_accepted"
    }
  ],
  "verification_obligations": [
    {
      "id": "RVO-001",
      "requirement": "Permission matrix tests for both roles, allowed and denied.",
      "priority": "mandatory",
      "method": "automated",
      "rationale": "Addresses RS-001.",
      "provenance": "ai_accepted"
    }
  ],
  "removed_obligations": [],
  "required_review": {
    "roles": [
      "security"
    ],
    "rationale": "Factor rule for authorisation changes."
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
````

**What to notice**

- `below_recommendation: true` and `rationale_source: human_written` are required together; the save is not blocked.
- Routers treat this as Elevated for routing only (one class higher, capped at the higher of the Elevated recommendation and the Elevated factor minimum); the recorded class stays Normal.

## Re-check raises the class

**Change**: Order-history display change, first confirmed Normal; the plan then added a schema migration.

**Why this class**: The re-check found a new risk fact in the plan, recommended Elevated, and the developer confirmed the change. The earlier Normal confirmation is kept.

````markdown
## Declared Change Risk

**Status**: confirmed
**Confirmed classification**: Elevated

Re-check 2026-11-29: plan adds a schema migration. AI recommended Elevated; confirmed by F. Developer on 2026-11-29, superseding Normal (2026-11-20).

```json
{
  "schema_version": 1,
  "assessment_status": "confirmed",
  "assessed_on": "2026-11-28",
  "criteria_version": "2026-11-20",
  "recommendation": {
    "source": "AI",
    "classification": "Elevated",
    "rationale": "Re-check: the plan adds a schema migration that rewrites the orders table, which the confirmed assessment does not cover.",
    "criteria_cited": [
      "factor:data_lifecycle minimum Elevated"
    ],
    "highest_factor_minimum": "Elevated",
    "new_risk_facts": [
      "plan.md adds a schema migration rewriting the orders table (T004)."
    ]
  },
  "decision": {
    "classification": "Elevated",
    "confirmed_by": "F. Developer",
    "confirmed_on": "2026-11-29",
    "rationale": "Accepted AI rationale for the migration found at re-check.",
    "rationale_source": "ai_accepted",
    "below_recommendation": false,
    "critical_review": null
  },
  "superseded_decisions": [
    {
      "classification": "Normal",
      "confirmed_by": "F. Developer",
      "confirmed_on": "2026-11-20",
      "rationale": "Accepted AI rationale.",
      "rationale_source": "ai_accepted",
      "below_recommendation": false,
      "critical_review": null
    }
  ],
  "risk_factors": [
    "data_lifecycle",
    "customer_harm"
  ],
  "affected_components": [],
  "business_impact": {
    "text": "Order history could be corrupted or lost during the migration.",
    "provenance": "ai_accepted"
  },
  "failure_scenarios": [
    {
      "id": "RS-001",
      "scenario": "Order totals are shown incorrectly after the change.",
      "consequence": "Customers see wrong order history.",
      "provenance": "ai_accepted"
    },
    {
      "id": "RS-002",
      "scenario": "The migration fails part-way.",
      "consequence": "Orders become unreadable until restored.",
      "provenance": "ai_accepted"
    }
  ],
  "verification_obligations": [
    {
      "id": "RVO-001",
      "requirement": "Verify order totals for known orders.",
      "priority": "mandatory",
      "method": "automated",
      "rationale": "Addresses RS-001.",
      "provenance": "ai_accepted"
    },
    {
      "id": "RVO-002",
      "requirement": "Run the migration against a copy of production-like data with before/after row and checksum comparison, and a tested rollback.",
      "priority": "mandatory",
      "method": "automated",
      "rationale": "Addresses RS-002.",
      "provenance": "human_edited"
    }
  ],
  "removed_obligations": [
    {
      "id": "RVO-003",
      "requirement": "Manual check of order screen copy.",
      "priority": "recommended",
      "method": "manual",
      "rationale": "Low value; covered by product review.",
      "provenance": "human_removed"
    }
  ],
  "required_review": {
    "roles": [
      "tech-lead",
      "data-owner"
    ],
    "rationale": "Data migration on customer orders."
  },
  "residual_risk": {
    "text": "A long migration window may delay order processing.",
    "provenance": "ai_accepted"
  },
  "task_alignment": {
    "status": "clear",
    "checked_on": "2026-11-29",
    "gaps": [],
    "orphaned_references": [
      "RVO-004 is cited by T015 but does not exist."
    ],
    "missing_inputs": [],
    "late_assessment": false
  },
  "obligation_scope": {
    "RVO-001": {
      "tasks": [
        "T009"
      ],
      "paths": [
        "tests/orders/test_totals.py"
      ]
    },
    "RVO-002": {
      "tasks": [
        "T004",
        "T005"
      ],
      "paths": [
        "migrations/0042_orders.py",
        "tests/migrations/test_0042.py"
      ]
    }
  }
}
```
````

**What to notice**

- `new_risk_facts` names what the plan introduced (FR-014a). A re-check never recommends a lower class.
- The earlier decision is first in `superseded_decisions`, not overwritten (FR-010).
- RVO-003 was removed by the developer and kept in `removed_obligations`; its ID will not be reused.
- `orphaned_references` reports a task citing RVO-004, which does not exist. That is not a gap (EC-08).

## PR routing with the Critical example

How a consumer applies the contract's [declared floor and routing guidance](../contracts/declared-risk-metadata.md#consumer-guidance-pr-review-workbench-and-other-routers) to PRs for the Critical fee-calculation feature. Observed risk comes from the consumer's own file analysis.

| PR | Reference | Declared floor | Observed | Combined | Routing |
|----|-----------|----------------|----------|----------|---------|
| A | `Spec: specs/014-fee-calc` / `Implements: T012, T013` (T012 cites RVO-001, mandatory) | Critical | Elevated | Critical | `tech-lead`, `domain-finance`; highlight `src/billing/fees.py`, `tests/billing/test_fees.py` |
| B | `Spec: specs/014-fee-calc` / `Implements: T021` (cites only recommended RVO-003) | Normal | Low | Normal | Normal review |
| C | `Spec: specs/014-fee-calc` / `Implements: T030` (docs task, cites nothing) | Normal | Normal | Normal | Normal review |
| D | none | Critical | Low | Critical | Triage: unlinked |
| E | `Spec: specs/014-fee-calc` / `Addresses: RVO-009` (does not exist) | Critical | Low | Critical | Triage: invalid reference, treated as unlinked (EC-13) |
| F | As B, but also edits `spec.md` requirements outside the risk section, no new confirmation | Normal | Normal | Normal | Normal review, shown "possibly stale" (non-blocking) |

Other features:

- **Below-recommendation example**, linked PR addressing RVO-001: recorded class Normal, so the floor is Normal, routed as Elevated (one class higher, capped at the Elevated recommendation).
- **Incomplete example**, any PR: triage, never fast-laned; declared risk shown as a gap, not Low.

Ready-to-paste reference printed by the re-check for PR A:

```text
Spec: specs/014-fee-calc
Implements: T012, T013
Addresses: RVO-001
```

Do not treat an absent or incomplete human decision as Low. Resolve material unknowns and confirm explicitly. Confirmation never blocks the workflow, and obligations stay visible until Integrated TDD evidence or the named reviewers close them.
