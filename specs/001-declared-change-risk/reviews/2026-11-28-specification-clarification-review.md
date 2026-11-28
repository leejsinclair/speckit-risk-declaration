# Review: Specification Clarification Session

**Feature**: [001 Declared Change Risk Assessment](../spec.md)
**Date**: 2026-11-28
**Participants**: Project owner (decisions), Claude (analysis and recommendations)
**Method**: `/speckit-clarify`, plus one owner-initiated design change
**Outcome**: Six design decisions recorded in the spec's Clarifications section (Session 2026-11-28, first six entries)

This record keeps the reasoning, including recommendations the owner did not take, so later readers can see why the spec looks the way it does.

## Decisions

### 1. Where the assessment sits in the workflow

- **Owner's starting position**: after `/speckit-tasks`, to see the most complete spec.
- **Counter-argument given**: risk comes from the spec (what the change does), not the plan (how). Assessing after tasks anchors on implementation size, lets the plan be written without knowing the risk, and forces Integrated TDD plan/task rework. `setup.md` §9 asks for obligations to be considered before tasks are generated.
- **Concession**: the plan does reveal new risk facts (a migration, a new dependency).
- **Decision**: assess after Clarify, before Plan; re-check after tasks reports gaps and new risk facts and may recommend raising, never lowering, the class.

### 2. How obligations reach the TDD Verification Plan

- **Recommended**: an extension-supplied plan-template coverage table.
- **Decision**: convention only — the planner may cite RVO IDs; the re-check reports uncited mandatory RVOs.
- **Consequence noted later**: the PR-routing review found that file-level hints depend on this convention; mitigated by explicit `unmapped` entries (FR-030).

### 3. Who confirms Elevated and Critical classifications

- **Recommended**: any human confirms; a downgrade below the AI recommendation needs a rationale and a visible flag.
- **Decision**: the developer confirms alone, with no sign-off and no blocking; for Critical, the confirmation records that each failure scenario and mandatory obligation was reviewed. The below-recommendation flag was kept.

### 4. Staleness after spec edits

- **Recommended**: a content fingerprint recorded at confirmation.
- **Decision**: no detection inside the extension; the developer re-runs.
- **Later amendment**: the PR-routing review added a consumer-side "possibly stale" signal based on the PR diff (FR-032), without changing this decision.

### 5. How much the developer must write

- **Recommended**: Low needs only factors, rationale, and confirmation.
- **Decision**: the AI drafts every section for every class; editing is optional; confirmation is the only mandatory input. A developer-written rationale is required only for a below-recommendation confirmation.

### 6. Per-project classification criteria (owner-initiated)

- **Proposal**: store decision records about the Low–Critical criteria in the host project so they can be adjusted per project.
- **Design given**: one project-owned file, `.specify/memory/risk-criteria.md`, holding criteria and an in-file decision log; created once from defaults, never overwritten; each assessment records the criteria version.
- **Pushback given and accepted**: criteria may change how the AI judges risk but cannot disable the safety rules (missing ≠ Low, human confirmation, no silent downgrade, declared and observed risk kept separate).

## Follow-up

- The routing review on the same date: [2026-11-28-pr-routing-review.md](2026-11-28-pr-routing-review.md).
- Planning artifacts must be regenerated with `/speckit-plan`.
