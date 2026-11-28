# Review: Fitness as Input to PR Review Routing and Load Balancing

**Feature**: [001 Declared Change Risk Assessment](../spec.md)
**Date**: 2026-11-28
**Reviewed version**: spec.md before the PR-routing clarifications (FR-001–FR-027, User Stories 1–5)
**Reviewer**: AI-assisted review (Claude), from three perspectives: Team Lead, Senior Developer, Developer
**Requested by**: Project owner
**Outcome**: All seven fixes accepted and applied — see [Disposition](#disposition)

## Question

Will this Spec Kit extension serve as a reliable input to a PR review system that must (1) balance review load fairly and (2) identify which PRs, and which files within them, a specific person must review?

## Verdict: Partially

Strong as a **PR-level risk floor** and a list of **named verification obligations**. Weak as an **ownership** and **file-level routing** source, and gives **no load-balancing signal** beyond the class. Much of this is by design (FR-003 and Out of Scope exclude file analysis), but the router could not reliably join the declared and observed signals because of three gaps:

1. **No spec↔PR link.** Nothing said which spec, tasks, or obligations a PR implements. Spec Kit keeps spec folders and git branches independent, so branch-name matching is unreliable.
2. **Feature-level class, PR-level slices.** Every PR of a Critical feature inherited Critical, routing every slice to the most senior reviewers — a bottleneck created by the spec.
3. **Stale confirmations were invisible** (no fingerprint, by decision). A router could fast-lane a PR on a Low confirmed before requirements changed.

All three are fixable with small contract additions; none requires the extension to analyse files.

## Team Lead — delivery, risk, load balancing

### Strengths

- Assessment happens before implementation, so scanning `specs/*/spec.md` forecasts upcoming Elevated/Critical review demand — the best capacity-planning signal in the system.
- Missing ≠ Low (FR-009, SC-005) and "combined ≥ higher of the two" (FR-018) prevent under-routing by default.
- `independent_review` / `manual` obligations give concrete review work to assign.
- The below-recommendation flag exposes self-downgrades without blocking.

### Gaps / risks

- `required_review.roles` was free text; a router cannot map it to people.
- No domain or subsystem signal: risk factors are categories, not ownership areas.
- No routing policy for incomplete or missing assessments.
- Self-confirmation plus no staleness detection made the fast lane possible to game.
- No effort signal — **deliberately kept**: spec-time effort estimates are unreliable and contradict "consequences over complexity". Effort should come from the diff.

**Changes requested**: role vocabulary in `risk-criteria.md` with role IDs in `required_review`; documented routing guidance for incomplete/missing/below-recommendation.

## Senior Developer — architecture, boundaries, must-review files

### Strengths

- Stable, validated `RS-nnn` → `RVO-nnn` traceability.
- The re-check's new-risk-fact detection (FR-014a) surfaces plan-introduced risk such as migrations.
- Keeping declared and observed risk separate avoids duplicating the Workbench's sensitive-path rules.

### Gaps / risks

- The obligation→file chain was convention only: RVO → task → path exists only if the planner cites the ID; otherwise file-level must-review silently degrades to the whole PR.
- No declared scope (which components or boundaries); C4 linking was optional and unstructured.
- No way to tie a partial PR to a subset of tasks or RVOs.
- The contract was behind the spec (no below-recommendation flag, criteria version, provenance, or Critical review record).

**Changes requested**: derived `obligation_scope` (RVO → tasks → paths, explicit `unmapped`); optional `affected_components`; a documented PR reference format.

## Developer — ergonomics, clarity, friction

### Strengths

- AI drafts everything; confirmation is the only mandatory input (FR-012, SC-009).
- Flags explain themselves via rationale, RS/RVO IDs, and cited criteria.
- Non-blocking, so it does not fight branching or PR habits.

### Gaps / risks

- Feature-level class causes false positives on low-risk slices — the fastest way to teach people to ignore the signal.
- No guidance on when to re-run, or on what to put in a PR to link it.
- Concurrent PRs editing the risk section risk merge conflicts.

**Changes requested**: PR-level floor rules; ready-to-paste PR reference; concurrent-edit edge case.

## Fit summary

| Need | Fit before fixes | Fit after fixes |
|------|------------------|-----------------|
| Which PRs a reviewer must review | Good floor, but free-text roles and no PR link | Role IDs plus PR reference give a joinable, mappable signal |
| Which files within a PR must be reviewed | Weak; left to observed analysis | `obligation_scope` adds declared file hints; observed analysis stays authoritative |
| Reviewer load over time | Indirect; Critical features overload seniors | PR-level floors stop over-routing; spec-time classes forecast demand; effort from the diff |

## Disposition

| # | Fix | Decision | Applied in |
|---|-----|----------|------------|
| 1 | PR↔spec reference format with unlinked fallback | Accepted | Spec FR-028, US6; contract "PR reference format" |
| 2 | Machine-usable review role IDs in `risk-criteria.md` | Accepted | Spec FR-029, FR-013; contract "Project criteria file" |
| 3 | Derived `obligation_scope` with explicit `unmapped` | Accepted | Spec FR-030, SC-014; contract field rules |
| 4 | PR-level scoping of the feature class | Accepted | Spec FR-031, FR-018, SC-016; contract "Declared floor" |
| 5 | Consumer-side "possibly stale" signal | Accepted (extension still does no detection) | Spec FR-032; contract "Routing guidance" |
| 6 | Routing for incomplete/missing/unlinked/below-recommendation | Accepted | Spec FR-033, SC-015; contract "Routing guidance" |
| 7 | Contract brought in line with spec | Accepted | Spec FR-035; `contracts/declared-risk-metadata.md` rewritten |
| — | Optional `affected_components` | Accepted | Spec FR-034 |
| — | Concurrent-edit edge case | Accepted | Spec Edge Cases; contract extraction rules |
| — | Spec-time effort estimate | **Rejected** | Spec Assumptions and Out of Scope |

## Still open

- `plan.md`, `research.md`, `data-model.md`, and `tasks.md` predate these decisions and must be regenerated with `/speckit-plan` and `/speckit-tasks`.
- The PR Review Workbench must adopt the consumer guidance; this extension does not enforce it.
- Floor rule for PRs that address only *recommended* RVOs of a Critical feature is Normal; revisit after first use if it under-routes.
