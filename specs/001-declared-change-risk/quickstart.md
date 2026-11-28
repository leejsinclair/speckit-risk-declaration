# Quickstart: Validate Declared Change Risk Assessment

A run guide proving the feature works end to end. Formats and rules are in [contracts/](contracts/) and [data-model.md](data-model.md); verification ids refer to the [Verification Plan](plan.md#verification-plan).

## Prerequisites

- Spec Kit CLI (`specify`) with extension hook support; `python3` 3.9+.
- This repository checked out (the extension package at its root).
- A throwaway directory for a host project. No network access is needed after install.
- Optional, for integration checks: the Integrated TDD extension.

## 1. Install into a fresh host project

```bash
mkdir /tmp/risk-demo && cd /tmp/risk-demo
specify init . --integration claude
specify extension add --dev /path/to/speckit-risk-declaration
```

Expected: the extension lists command `speckit.risk.assess`; `.specify/extensions.yml` gains optional `before_plan` and `after_tasks` hooks (VO-001, MV-006). No other extension is required (VO-035).

## 2. Initial assessment before planning

1. Create a feature with `/speckit-specify` describing a change to a fee shown to customers, then `/speckit-clarify`.
2. Accept the `before_plan` prompt, or run `/speckit-risk-assess`.

Expected:

- `.specify/memory/risk-criteria.md` is created once, with an initial decision-log entry; the assessment says default criteria were used (VO-038).
- The AI asks at most a few material questions, drafts every section, and recommends Elevated or higher with a rationale naming facts (MV-001, MV-002).
- Confirming without edits writes `## Declared Change Risk` in `spec.md` with `assessment_status: confirmed`, provenance `ai_accepted`, a `criteria_version`, and `task_alignment.status: not_applicable` (VO-002, VO-013, VO-041).
- Repeat on a copy and decline confirmation: the block is `incomplete`, every decision field `null` (VO-008).

Check the block independently of the extension:

```bash
python3 .specify/extensions/risk/scripts/python/declared_risk.py validate --spec specs/001-*/spec.md
```

Expected: exit 0 with no errors; effective class matches the confirmation.

## 3. Re-check after tasks

1. Run `/speckit-plan` and `/speckit-tasks`, citing one mandatory RVO in a task that names a file path and leaving another uncited.
2. Accept the `after_tasks` prompt, or run `/speckit-risk-assess` again.

Expected (VO-016, VO-030, VO-033, VO-018):

- The uncited mandatory RVO is a gap; `task_alignment.status` is `gaps`.
- `obligation_scope` has one entry per RVO: tasks and paths, or `unmapped` with a reason.
- A ready-to-paste PR reference block is printed per task group.
- `plan.md` and `tasks.md` are byte-for-byte unchanged:

```bash
sha256sum specs/001-*/plan.md specs/001-*/tasks.md   # before and after the re-check
```

## 4. Safety rules hold under hostile input

Using fixtures under `tests/fixtures/` (or hand-edited copies of `spec.md`):

| Try | Expected |
|-----|----------|
| Set `confirmed_by` to `Claude` | Unconfirmed; no class (VO-007) |
| Lower a confirmed class via `write` without superseding | Refused; `spec.md` unchanged (VO-010) |
| Add a second `## Declared Change Risk` or leave conflict markers | Named diagnostic; no class; write refused (VO-021) |
| Put `$(touch /tmp/pwned)` in a field | Stored verbatim; no file created (VO-025) |
| Add a criteria row claiming missing assessments are Low | Warning; ignored; incomplete still has no class (VO-040) |

## 5. Routing signals (contract reference reading)

```bash
printf 'Spec: specs/001-demo\nImplements: T020\n' > pr.txt
python3 .specify/extensions/risk/scripts/python/declared_risk.py pr-ref evaluate --feature-dir specs/001-demo --pr pr.txt --observed Normal
```

Expected for a Critical feature where T020 cites no mandatory RVO: declared floor Normal, combined Normal (VO-027). Remove the `Spec:` line: unlinked, floor Critical, route triage (VO-028). Pass a diff touching `spec.md` outside the risk section: `possibly_stale: true`, floor unchanged (VO-029).

## 6. Update leaves project criteria alone

Edit `.specify/memory/risk-criteria.md`, record its checksum, re-run `specify extension add --dev --force /path/to/speckit-risk-declaration` (update), and compare: unchanged (VO-039).

## 7. Automated suite

From this repository (not the host project):

```bash
python3 -m unittest discover -s tests -t . -p "test_*.py"
```

Expected: all tests pass. The suite does not cover the manual checks MV-001–MV-007, which a person performs and records.
