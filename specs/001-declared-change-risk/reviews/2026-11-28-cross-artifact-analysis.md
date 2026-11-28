# Review: Cross-artifact analysis (`/speckit-analyze`)

**Date**: 2026-11-28
**Scope**: spec.md, plan.md, tasks.md, data-model.md, contracts/, examples/, tests/behaviour-checklist.md
**Result**: 0 critical, 6 high, 7 medium, 4 low findings. 16 resolved; 1 left with the developer (C1). The Integrated TDD `plan` and `tasks` checks pass before and after.

## Decisions and where they landed

| ID | Finding | Resolution | Landed in |
|----|---------|------------|-----------|
| I1 | FR-011a set the below-recommendation flag only below the AI recommendation; US5-AS3, the data model and the contract also set it below a project factor minimum. The routing cap could not apply when only the minimum was missed. | The flag covers both cases. The routing cap is the higher of the recommendation and the highest applicable factor minimum. The block records that minimum as `recommendation.highest_factor_minimum`, so consumers do not need the criteria file. | spec Clarifications, FR-011a, FR-033; data-model AI Recommendation; metadata contract; examples; plan VO-028; checklist BI-037; T024, T076, T077 |
| A1 | "Rationale required" and "workflow not blocked" were both stated, with no rule for what is saved. | Without a developer rationale, the block is saved as incomplete with the recommendation kept. The developer is told why. Never Low, never blocked. | spec Clarifications, FR-011a; data-model invariant 4; contract; plan VO-012; checklist BI-008; T023, T024, T032 |
| I2 | An earlier clarification said tools are not told of staleness; Fix 5 added a consumer-side signal. | The earlier answer is annotated as narrowed by Fix 5. | spec Clarifications |
| U1 | Risk factors had no stable IDs. | 11 Risk Factor IDs defined from the spec's Risk Dimensions; they match the IDs the examples already used. | data-model Risk Factor IDs; metadata contract; T010 |
| U2 | No default role vocabulary; the "defaults from setup.md" assumption did not cover roles or minimums. | The built-in defaults are given in full: setup.md classes and obligations, one rule per factor with **no minimum class** (setup.md §4: a factor does not determine the class), and five roles. | criteria-file contract; spec Assumptions; examples note; T003 |
| E1–E4 | Constrained fields without an exact `Entity.field` citation: Scope Entry, Failure Scenario, Drafted Text, AI Recommendation rationale, criteria entities. | Field tables added to the data model, and tasks cite them. T036 also delivers VO-013 provenance. | data-model; T003, T018, T034, T036, T075 |
| E5 | Showing the prior confirmed class beside a new recommendation (EC-05) had no check. | New manual check MV-007. | plan Manual verification; checklist BI-006; T083; quickstart §7 |
| I3 | US3's combined class needed the PR floor rules from US6. | T050 uses the feature's class as the floor; T077 adds the Normal floor. | T049, T050; tasks Dependencies |
| I4 | The MVP check expected criteria-file creation, which arrives with US5. | The MVP check excludes those bullets and reports `built-in defaults` until US5. | tasks Implementation strategy |
| A2 | `task_alignment.status: not_checked` was never used. | Removed. | data-model; metadata contract |
| U3 | The plan's under-1-second goal had no task. | Timed in T084 and noted; it stays a goal, not a requirement. | T084 |
| D1 | VO-005 and VO-012 both asserted the flag. | VO-005 now asserts only that no factor forces or raises the class. | plan VO-005 |
| F1 | Implementation tasks edited the contracts. | The contract example is fixed now: it has a real superseded decision and `critical_review` matches its scenarios. T048 and T079 report contract defects back to `/speckit-plan` instead of editing. | metadata contract; T048, T079 |

## Left open

- **C1**: `.specify/memory/constitution.md` is still the template. Ratifying principles is the project owner's decision (`/speckit-constitution`). The plan keeps using setup.md §3 and §12 as interim gates.
- **No test tooling**: the developer still has to declare a test command (T005). Until then nothing is verified by tests.
