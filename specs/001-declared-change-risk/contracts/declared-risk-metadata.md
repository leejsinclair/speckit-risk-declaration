# Contract: Declared Change Risk Metadata

Status: Draft, schema version 1 (unreleased; may change until the first release).
Traces to: spec FR-007–FR-019, FR-023–FR-035; review `reviews/2026-11-28-pr-routing-review.md`; plan research R-4, R-6, R-9.

## Location and extraction

The block is stored in the feature's `spec.md` beneath one exact heading:

````markdown
## Declared Change Risk

**Status**: confirmed
**Confirmed classification**: Critical

<generated human-readable summary>

```json
{
  "schema_version": 1
}
```
````

The extractor recognizes exactly one `json` fenced block under that heading. A missing heading/block, duplicate heading/block, leftover merge-conflict markers, invalid JSON, or an unsupported schema version is an explicit diagnostic. It must not search arbitrary prose or guess another block. The summary is generated from the block and carries two fixed lines, `**Status**:` and `**Confirmed classification**:` (`none` when incomplete). When either line disagrees with the block, the block is authoritative and a `summary_mismatch` diagnostic is reported. Other summary prose is not compared.

## Schema version 1

```json
{
  "schema_version": 1,
  "assessment_status": "confirmed",
  "assessed_on": "2026-11-28",
  "criteria_version": "2026-11-20",
  "recommendation": {
    "source": "AI",
    "classification": "Critical",
    "rationale": "Changes the fee calculation shown to customers.",
    "criteria_cited": ["factor:financial_calculation minimum Elevated", "class:Critical definition"],
    "highest_factor_minimum": "Elevated",
    "new_risk_facts": []
  },
  "decision": {
    "classification": "Critical",
    "confirmed_by": "J. Developer",
    "confirmed_on": "2026-11-28",
    "rationale": "Accepted AI rationale.",
    "rationale_source": "ai_accepted",
    "below_recommendation": false,
    "critical_review": {
      "reviewed_scenarios": ["RS-001"],
      "reviewed_mandatory_obligations": ["RVO-001", "RVO-002"]
    }
  },
  "superseded_decisions": [
    {
      "classification": "Elevated",
      "confirmed_by": "J. Developer",
      "confirmed_on": "2026-11-27",
      "rationale": "Accepted AI rationale.",
      "rationale_source": "ai_accepted",
      "below_recommendation": false,
      "critical_review": null
    }
  ],
  "risk_factors": ["financial_calculation"],
  "affected_components": [
    { "id": "billing.fee-engine", "kind": "c4", "status": "declared_unverified" }
  ],
  "business_impact": { "text": "Incorrect fees shown to customers.", "provenance": "ai_accepted" },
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
      "requirement": "Known-value regression tests for fee calculation.",
      "priority": "mandatory",
      "method": "automated",
      "rationale": "Addresses RS-001.",
      "provenance": "ai_accepted"
    },
    {
      "id": "RVO-002",
      "requirement": "Independent review of the calculation methodology.",
      "priority": "mandatory",
      "method": "independent_review",
      "rationale": "Addresses RS-001.",
      "provenance": "human_added"
    }
  ],
  "removed_obligations": [],
  "required_review": {
    "roles": ["tech-lead", "domain-finance"],
    "rationale": "Financial methodology change."
  },
  "residual_risk": { "text": "Edge-case currencies not covered by known values.", "provenance": "human_edited" },
  "task_alignment": {
    "status": "gaps",
    "checked_on": "2026-11-29",
    "gaps": ["RVO-002 is not cited in plan.md or tasks.md."],
    "orphaned_references": [],
    "missing_inputs": [],
    "late_assessment": false
  },
  "obligation_scope": {
    "RVO-001": { "tasks": ["T012", "T013"], "paths": ["src/billing/fees.py", "tests/billing/test_fees.py"] },
    "RVO-002": { "status": "unmapped", "reason": "no_citing_task" }
  }
}
```

### Field rules

| Field | Rule |
|-------|------|
| `assessment_status` | `confirmed` or `incomplete`. |
| `criteria_version` | Date of the latest decision-log entry in `.specify/memory/risk-criteria.md`, or `"built-in defaults"`. Required. |
| `recommendation` | Always `source: "AI"`. Never satisfies any `decision` field. `criteria_cited` is non-empty when a project criteria file was used. `new_risk_facts` lists facts the re-check found in the plan or tasks that the confirmed assessment does not cover; a re-check recommendation is never lower than the confirmed class. |
| `recommendation.highest_factor_minimum` | The highest `Minimum class` among project factor rules matching `risk_factors`, or `null` when none applies. Recorded so consumers can apply the routing cap without reading the criteria file. Never forces a class. |
| `decision` | All fields `null` when `incomplete`. When `confirmed`: human classification, non-empty `confirmed_by` that is not an AI/agent name, valid date, and rationale. |
| `decision.rationale_source` | `ai_accepted` or `human_written`. Must be `human_written` when `below_recommendation` is `true`. |
| `decision.below_recommendation` | `true` when the confirmed class is lower than the recommendation or lower than the minimum class of any applicable project factor rule. A below-recommendation confirmation without a `human_written` rationale is not confirmed: the block is saved `incomplete` with every `decision` field `null`. The rule applies at the time of confirmation: a higher recommendation recorded later by a re-check (`new_risk_facts` non-empty) leaves the confirmation and the flag unchanged until the developer confirms again, and readers warn that it awaits confirmation. A factor minimum above the confirmed class is not excused this way. |
| `decision.critical_review` | Required when the confirmed class is Critical; must list every `RS` and every mandatory `RVO`. Missing → treated as `incomplete`. |
| `superseded_decisions` | Earlier decisions, newest first, retained when a re-run changes the confirmation. Never deleted. |
| `provenance` | Obligations and failure scenarios: `ai_accepted`, `human_edited`, or `human_added`; removed obligations move to `removed_obligations` with `provenance: "human_removed"`. `business_impact` and `residual_risk`: `ai_accepted` or `human_edited`. |
| `risk_factors` | Risk factor IDs listed in [data-model.md](../data-model.md#risk-factor-ids), or a factor named by a project factor rule. Any other value is preserved and reported as `unknown_factor`. |
| `required_review.roles` | Role IDs from the criteria file's role vocabulary. Unknown IDs are preserved and reported. May be empty only if the rationale explains why. |
| `affected_components` | Optional. `kind` is `c4` or `label`; `status` is always `declared_unverified`. Never used for classification. |
| `task_alignment.status` | `not_applicable` (initial assessment, no plan/tasks yet), `unavailable`, `clear`, or `gaps`. A missing plan/task file cannot produce `clear`; `missing_inputs` names it. `late_assessment` is `true` when the first assessment ran after tasks existed, so obligations were not available when the plan was written. |
| `obligation_scope` | Written by the re-check only. Every RVO has exactly one entry: `{tasks, paths}`; `{tasks, status: "unmapped", reason: "no_paths"}` when citing tasks name no path; or `{status: "unmapped", reason: "no_citing_task"}`. Never used for classification. |

## Validation rules

1. Parse JSON as data only. Never evaluate, import, or execute a field.
2. Require every field marked required above; accept only the four classifications and the documented enum values.
3. Unknown fields or values produce warnings and are retained in the original source.
4. Enforce the `confirmed` / `incomplete` invariants above. An AI recommendation cannot satisfy any decision field.
5. Require unique `RS-nnn` and `RVO-nnn` identifiers; never reuse a removed ID.
6. A missing, malformed, duplicate, conflicted, or unsupported block never maps to Low and never appears confirmed.

## Project criteria file

`.specify/memory/risk-criteria.md` is project-owned; the extension creates it once and never edits it. Its exact format is in [risk-criteria-file.md](risk-criteria-file.md). It holds:

- Class definitions (Low, Normal, Elevated, Critical) for this project.
- Optional per-factor guidance, including minimum classes.
- Optional default obligations per factor.
- **Role vocabulary**: role IDs with a one-line description, and optional factor-to-role rules.
- **Decision log**: dated entries — what changed, why, who decided. The latest entry date is the `criteria_version`.

Criteria guide the AI. They cannot disable the safety rules (missing ≠ Low, human confirmation only, no silent downgrade, declared and observed risk kept separate).

## PR reference format

A PR links to the declaration with these lines in its description or in commit trailers:

```text
Spec: specs/001-declared-change-risk
Implements: T012, T013
Addresses: RVO-001
```

- `Spec` is required to link; `Implements` and `Addresses` are optional but determine the declared floor.
- IDs that do not exist in the feature make the reference invalid.
- No valid reference → the PR is **unlinked**.
- The re-check prints a ready-to-paste block per task group.

## Consumer guidance (PR Review Workbench and other routers)

Consumers must not require this extension to be installed. They discover the block in the already-discovered `spec.md`.

### Display

- Show `assessment_status`, the confirmed class (if any), the recommendation, rationale, `below_recommendation`, and alignment gaps separately from observed file-level risk.
- A recommendation is never presented as human confirmation or approval.

### Declared floor for a PR

| PR situation | Declared floor |
|--------------|----------------|
| Unlinked | Feature's confirmed class (and route to triage — see below) |
| Addresses (directly or via `Implements` tasks that cite it) at least one mandatory RVO | Feature's confirmed class |
| Linked, addresses no mandatory RVO, feature Elevated or Critical | Normal |
| Linked, addresses no mandatory RVO, feature Low or Normal | Feature's confirmed class |

The combined PR class is the higher of observed risk and the declared floor. Never overwrite or collapse the two source values.

### Routing guidance

| Condition | Guidance |
|-----------|----------|
| Declaration missing, incomplete, or malformed | Triage route. Never fast-lane on declared risk. Show as a gap, never Low. |
| PR unlinked | Triage route. |
| `below_recommendation: true` | Route one class higher than confirmed, capped at the higher of `recommendation.classification` and `recommendation.highest_factor_minimum`. The recorded class is unchanged. |
| Unknown role ID in `required_review` | Triage route for that role; do not drop it. |
| PR changes `spec.md` outside `## Declared Change Risk` without a new confirmation | Show "possibly stale". Non-blocking; the declared floor still applies. |

### File-level hints

`obligation_scope` paths are declared expectations: use them to highlight files linked to mandatory RVOs and to suggest the reviewers whose roles those obligations require. `unmapped` means "no hint", not "no risk". File-level classification remains the consumer's observed-risk analysis.

### Out of contract

Mapping role IDs to people, reviewer load balancing, and effort estimation belong to the consumer. Effort should be derived from the PR diff; the declaration carries no effort estimate.
