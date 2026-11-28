# Data Model: Declared Change Risk

Phase 1 output for [plan.md](plan.md). All data is version-controlled Markdown: the declaration in the feature's `spec.md` and the project criteria in `.specify/memory/risk-criteria.md`. There is no database, risk register, or evidence store. Field-level JSON rules are in [contracts/declared-risk-metadata.md](contracts/declared-risk-metadata.md); the criteria file format is in [contracts/risk-criteria-file.md](contracts/risk-criteria-file.md). This file describes the entities, relationships, invariants, and state transitions.

## Entity map

```text
Project Risk Criteria (1 per project)
 ├─ Class Definition (4)
 ├─ Factor Rule (0..n) ── minimum class, default obligations, roles
 ├─ Review Role (0..n)
 └─ Criteria Decision Record (1..n) ── latest date = criteria version

Declared Risk Assessment (0..1 per feature spec.md)
 ├─ AI Recommendation (1)  ── cites criteria
 ├─ Human Confirmation (0..1 current) + superseded confirmations (0..n)
 ├─ Risk Factor (0..n)
 ├─ Affected Component (0..n, optional)
 ├─ Failure Scenario RS-nnn (0..n)
 ├─ Verification Obligation RVO-nnn (0..n) ── addresses RS; may be cited by tasks / TDD VOs
 │    └─ Removed Obligation (0..n)
 ├─ Required Review ── Review Role IDs
 ├─ Task Alignment (re-check)  ── Alignment Gaps, orphaned references
 └─ Obligation Scope (re-check) ── per RVO: tasks + paths | unmapped

PR Reference (consumer side) ── Spec, Implements Tnnn, Addresses RVO-nnn → Declared Floor
Validation Diagnostic ── produced by every read
```

## Declared Risk Assessment

| Field | Type | Notes |
|---|---|---|
| `schema_version` | integer | `1`. Any other value → unsupported-version diagnostic. |
| `assessment_status` | enum | `confirmed` \| `incomplete`. |
| `assessed_on` | date | ISO 8601. |
| `criteria_version` | string | Latest decision-log date, or `built-in defaults`. Required (FR-026). |
| `recommendation` | AI Recommendation | Always present once the AI has run. |
| `decision` | Human Confirmation | Fields `null` while incomplete. |
| `superseded_decisions` | list of Human Confirmation | Newest first; append-only (FR-010). |
| `risk_factors` | list of Risk Factor ID | Values from [Risk Factor IDs](#risk-factor-ids) or a project factor rule; any other value is preserved and warned (`unknown_factor`). |
| `affected_components` | list of Affected Component | Optional (FR-034). |
| `business_impact`, `residual_risk` | Drafted Text | See [Drafted Text](#drafted-text). |
| `failure_scenarios` | list of Failure Scenario | |
| `verification_obligations` | list of Verification Obligation | |
| `removed_obligations` | list of Verification Obligation | `provenance: human_removed`. |
| `required_review` | Required Review | |
| `task_alignment` | Task Alignment | |
| `obligation_scope` | map RVO → Scope Entry | Written by re-check only. |

### Invariants

1. `confirmed` ⇒ `decision.classification` ∈ {Low, Normal, Elevated, Critical}, `confirmed_by` non-empty and not an agent label (research R-8), `confirmed_on` valid date, rationale non-empty.
2. `incomplete` ⇒ every `decision` field is `null`. An incomplete or invalid assessment never yields a class to any reader (FR-009, SC-001, SC-005).
3. Confirmed class Critical ⇒ `critical_review` lists every `RS` ID and every mandatory `RVO` ID; otherwise the assessment is read as `incomplete` (EC-04).
4. `below_recommendation` is `true` exactly when the confirmed class is lower than the recommendation or than any applicable factor-rule minimum; then `rationale_source` must be `human_written` (FR-011, FR-011a). A below-recommendation confirmation with no developer-written rationale is not confirmed: it is saved as `incomplete` under invariant 2. Both rules apply at the time of confirmation: a re-check recommendation raised afterwards (`new_risk_facts` non-empty) changes neither the confirmation nor the flag until the developer confirms again.
5. `RS-nnn` and `RVO-nnn` IDs are unique across current and removed entries and never reused.
6. No field holds a numeric score (FR-004). Classification never reads `obligation_scope` or `affected_components` (FR-030, FR-034).

## AI Recommendation

| Field | Type | Notes |
|---|---|---|
| `source` | const `AI` | Never satisfies a decision field. |
| `classification` | enum (4 classes) | |
| `rationale` | string | Names the facts relied on (US1-AS1). |
| `criteria_cited` | list of string | Non-empty when project criteria exist (FR-025). |
| `highest_factor_minimum` | enum (4 classes) or null | Highest `Factor Rule.minimum_class` matching `risk_factors`; read by consumers for the routing cap (FR-033). Never forces a class. |
| `new_risk_facts` | list of string | Re-check only; facts from plan/tasks not in the confirmed assessment (FR-014a). |

## Human Confirmation

| Field | Type | Notes |
|---|---|---|
| `classification` | enum or null | |
| `confirmed_by` | string or null | Developer-provided label; not authenticated. |
| `confirmed_on` | date or null | |
| `rationale` | string or null | |
| `rationale_source` | `ai_accepted` \| `human_written` \| null | |
| `below_recommendation` | boolean or null | |
| `critical_review` | `{reviewed_scenarios, reviewed_mandatory_obligations}` or null | Required for Critical. |

## Verification Obligation

| Field | Type | Notes |
|---|---|---|
| `id` | `RVO-nnn` | Stable. |
| `requirement` | string | Outcome to verify, not an implementation step. |
| `priority` | `mandatory` \| `recommended` | |
| `method` | `automated` \| `manual` \| `independent_review` \| `other` | Manual and independent review are never implied to be automated (US2-AS2). |
| `rationale` | string | Names the RS it addresses. |
| `provenance` | `ai_accepted` \| `human_edited` \| `human_added` \| `human_removed` | |

## Failure Scenario

| Field | Type | Notes |
|---|---|---|
| `id` | `RS-nnn` | Stable; unique and never reused (invariant 5). |
| `scenario` | string | Non-empty. How the change could go wrong. |
| `consequence` | string | Non-empty. Who or what is harmed. |
| `provenance` | `ai_accepted` \| `human_edited` \| `human_added` | |

## Drafted Text

| Field | Type | Notes |
|---|---|---|
| `text` | string | Non-empty; may be exactly `Unknown` or `Not applicable` (FR-012). |
| `provenance` | `ai_accepted` \| `human_edited` | |

## Affected Component

| Field | Type | Notes |
|---|---|---|
| `id` | string | C4 element ID or free label. |
| `kind` | `c4` \| `label` | |
| `status` | const `declared_unverified` | |

## Required Review

`roles`: list of Review Role IDs; `rationale`: string. Empty `roles` needs a rationale. Unknown IDs are kept and reported (FR-029, EC-15).

## Task Alignment and Obligation Scope

| Entity | Fields | Notes |
|---|---|---|
| Task Alignment | `status` (`not_applicable` \| `unavailable` \| `clear` \| `gaps`), `checked_on`, `gaps[]`, `orphaned_references[]`, `missing_inputs[]`, `late_assessment` (boolean) | `clear` only when both plan and tasks were read and every mandatory RVO is cited. `late_assessment` is `true` when the first assessment ran after tasks existed (EC-16). |
| Scope Entry | `tasks` (list of task IDs), `paths` (list of file paths), `status` (const `unmapped`), `reason` (`no_paths` \| `no_citing_task`) | Exactly one of three forms: `{tasks, paths}` with both non-empty; `{tasks, status: "unmapped", reason: "no_paths"}`; `{status: "unmapped", reason: "no_citing_task"}`. One entry per current RVO (SC-014). |

## Project Risk Criteria

Field names map to the criteria file's table columns as shown ([risk-criteria-file.md](contracts/risk-criteria-file.md)).

| Entity.field | Column | Type and constraint |
|---|---|---|
| `Class Definition.class` | Class | `Low` \| `Normal` \| `Elevated` \| `Critical`; a missing class falls back to the built-in definition |
| `Class Definition.definition` | Definition | Non-empty text |
| `Factor Rule.factor` | Factor | Risk Factor ID, or a project-specific value (preserved, reported as unknown to the defaults) |
| `Factor Rule.minimum_class` | Minimum class | Empty or one of the four classes; guidance and the `below_recommendation` threshold, never a forced class |
| `Factor Rule.default_obligations` | Default obligations | `;`-separated text; optional |
| `Factor Rule.roles` | Roles | `,`-separated `Review Role.role_id` values; unknown IDs warned |
| `Review Role.role_id` | Role ID | `[a-z][a-z0-9-]*`, unique |
| `Review Role.description` | Description | Non-empty text |
| `Criteria Decision Record.date` | Date | ISO 8601 date |
| `Criteria Decision Record.change` | Change | Non-empty text |
| `Criteria Decision Record.rationale` | Rationale | Non-empty text |
| `Criteria Decision Record.decided_by` | Decided by | Person or group label |

The criteria version is the latest decision-record date. Created once from built-in defaults with an initial record; never written again by the extension (FR-024).

## Risk Factor IDs

The documented risk dimensions (spec, Risk Dimensions) have these stable IDs. They are the known values for `risk_factors` and `Factor Rule.factor`.

| ID | Dimension |
|---|---|
| `financial_calculation` | Financial calculations, methodology, or reporting |
| `sensitive_information` | Sensitive, confidential, or personal information |
| `authentication_authorization` | Authentication and authorization |
| `data_lifecycle` | Data modification, deletion, retention, or migration |
| `external_integration` | External integrations and third-party dependencies |
| `infrastructure_operations` | Infrastructure, deployment, and operational configuration |
| `security_trust_boundary` | Security controls and trust boundaries |
| `regulatory_obligation` | Regulatory, contractual, or audit obligations |
| `architecture_change` | Significant architecture changes |
| `availability_resilience` | Availability, resilience, and business continuity |
| `customer_harm` | Customer-facing outcomes that could cause material harm |

## PR Reference and Declared Floor (consumer side)

| Field | Notes |
|---|---|
| `spec` | `specs/<feature-dir>`; required to link. |
| `implements` | Task IDs; optional. |
| `addresses` | RVO IDs; optional. |
| `linked` | `false` when `spec` is missing or any ID does not exist in the feature (EC-13). |

Floor rules, routing guidance, and the "possibly stale" signal are defined in the contract (FR-031–FR-033).

## Validation Diagnostic

`{code, severity (error|warning), location, message}`. Codes include `missing_section`, `missing_block`, `duplicate_section`, `duplicate_block`, `conflict_markers`, `invalid_json`, `unsupported_version`, `missing_field`, `invalid_value`, `unknown_field`, `unknown_factor`, `unknown_role`, `summary_mismatch`, `agent_confirmer`, `critical_review_incomplete`, `criteria_unreadable`, `criteria_invalid_part`, `downgrade_refused`. Any error leaves the declaration unreadable as a class.

## State transitions

```text
                 run (AI drafts)              developer confirms
  not assessed ─────────────────► incomplete ─────────────────────► confirmed
        ▲                           ▲   │ declines / abandons /        │
        │                           │   │ agent confirmer /            │ re-run or re-check
        │                           │   │ Critical review missing      │ (recommendation never lower)
        │                           └───┘                              ▼
        │                                                    confirmed (unchanged)
        │                                                        │ developer confirms a change
        │                                                        ▼
        │                                         confirmed (new decision; old → superseded)
        │
  malformed / duplicate / conflicted / unsupported  ── never a class; write refused until repaired
```

Task alignment moves independently: `not_applicable` (initial, no plan/tasks) → `unavailable` | `clear` | `gaps` on each re-check. A first assessment run after tasks exist goes straight to a re-check result with `late_assessment: true`. Changing the criteria file never alters an existing confirmed assessment (FR-026).
