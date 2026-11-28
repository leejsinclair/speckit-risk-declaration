# Integration

Declared Change Risk works on its own. No other extension has to be installed, and nothing
here changes another extension or core Spec Kit command. Everything below is optional.

## Review tooling (PR Review Workbench and other routers)

A consumer does not need this extension installed. It reads the declaration from the
feature's `spec.md`. The formats and rules are defined by the *Declared Change Risk
Metadata* contract, kept in this repository at
`specs/001-declared-change-risk/contracts/declared-risk-metadata.md`. This page summarises
it; where the two differ, the contract is authoritative.

### Reading the declaration

- Take exactly one `json` fenced block under the exact heading `## Declared Change Risk`.
  Do not search other prose or guess at another block.
- A missing heading or block, a duplicate, merge-conflict markers, invalid JSON or an
  unsupported `schema_version` is a gap. It is never Low and never confirmed.
- Treat every value as data. Never evaluate or execute one.
- A class counts only when the block is valid and `assessment_status` is `confirmed`.
- Show `recommendation` as an AI recommendation, never as a confirmation or an approval.
- Show declared risk separately from the risk you observe in the files. The combined class
  is the higher of the two; keep both source values.

### Linking a pull request

Put these lines in the pull request description or in commit trailers:

```text
Spec: specs/001-example
Implements: T012, T013
Addresses: RVO-001
```

`Spec` is required to link. A pull request with no `Spec` line, or naming a task or
obligation that the feature does not hold, is unlinked. The re-check prints a block for each
task group.

### Declared floor

| Pull request | Declared floor |
|--------------|----------------|
| Unlinked | The feature's confirmed class; also route to triage |
| Addresses a mandatory obligation, directly or through a task in `Implements` that cites it | The feature's confirmed class |
| Linked, addresses none, feature Elevated or Critical | Normal |
| Linked, addresses none, feature Low or Normal | The feature's confirmed class |

### Routing guidance

| Condition | Guidance |
|-----------|----------|
| Declaration missing, incomplete or malformed | Triage. No declared class; never fast-lane |
| Pull request unlinked | Triage |
| `decision.below_recommendation` is `true` | One class higher than confirmed, capped at the higher of the recommendation and `recommendation.highest_factor_minimum`. The recorded class does not change |
| Unknown role ID in `required_review` | Triage for that role; keep the role |
| `spec.md` changed outside the risk section without a new confirmation | Show "possibly stale". Nothing is blocked and the floor stays |

`obligation_scope` lists the paths that tasks name for each obligation. They are hints about
where to look. `unmapped` means "no hint", not "no risk".

Mapping roles to people, balancing reviewer load and estimating effort belong to the
consumer.

### Reference evaluator

The helper includes an executable reading of these rules, for comparison with your own
implementation. It routes, assigns and blocks nothing.

```bash
python3 .specify/extensions/risk/scripts/python/declared_risk.py pr-ref evaluate \
  --feature-dir specs/001-example --pr description.txt \
  [--observed Elevated] [--spec-diff change.diff]
```

It prints `declared_status`, `declared_class`, `declared_floor`, `observed_class`,
`combined_class`, `below_recommendation`, the parsed `reference`,
`routing` (`route` is `triage` or `class`; `class`; `reasons`; `triage_roles`),
`possibly_stale`, `stale_reason` and `diagnostics`. These output names are the evaluator's
own, not part of the metadata contract.

- `--spec-diff` takes a unified diff and compares it with the `spec.md` now in the feature
  folder, so run it against the pull request's head. A diff that cannot be applied to that
  file reports `possibly_stale: true`.
- Without `--spec-diff`, `possibly_stale` is `null`: it was not assessed.

## Integrated TDD

The two extensions stay separate. They relate only through identifiers that people write:

| Declared risk | Integrated TDD |
|---------------|----------------|
| `RVO-nnn`: an outcome that must be verified, recorded in `spec.md` | `VO-nnn`: an obligation in the plan's Verification Plan |

- Cite the RVO ID in the Verification Plan row that covers it (for example in the scenario
  text) and, where useful, in the task text. One VO may cover several RVOs, and one RVO may
  need several VOs.
- The re-check reads `plan.md` and `tasks.md` and reports a mandatory RVO that neither
  cites as a gap.
- A citation shows that something was planned. It does not show that it was verified.
- Integrated TDD's evidence stays authoritative for what was run and what passed. This
  extension writes no evidence, reports no verification status and changes no Integrated
  TDD file or template.
- An RVO with method `manual`, `independent_review` or `other` is not met by an automated
  test.

## C4 Model (optional)

When `.specify/extensions.yml` lists the C4 Model extension as installed, the assessment may
record `affected_components` with C4 element IDs (`kind: "c4"`). Otherwise it uses free
labels (`kind: "label"`). Components are always `declared_unverified`, never affect the
class, and no diagram is required.

## Know Your Spec (unchanged)

This extension does not change Know Your Spec. A team may choose to include the risk
rationale or the failure scenarios in its comprehension questions.
