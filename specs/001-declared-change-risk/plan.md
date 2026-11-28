# Implementation Plan: Declared Change Risk Assessment

**Branch**: `001-declared-change-risk` | **Date**: 2026-11-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/001-declared-change-risk/spec.md` (Clarifications, Session 2026-11-28; reviews in [reviews/](reviews/))

## Summary

Deliver a standalone Spec Kit extension with one command, `speckit.risk.assess`, run as an **initial assessment** after Clarify and before Plan (optional `before_plan` hook) and as a **re-check** after Tasks (optional `after_tasks` hook). The AI drafts the whole assessment and recommends one of four classes using project-owned criteria in `.specify/memory/risk-criteria.md`; the developer's only mandatory input is confirmation. A stdlib-only Python helper enforces every safety rule in code (missing ≠ Low, only a human confirms, no silent downgrade, declared ≠ observed), writes only the `## Declared Change Risk` section of `spec.md`, derives task alignment and obligation scope, parses PR references, and provides a reference reading of the contract's floor and routing rules. Routing, people assignment, and effort stay with consumers such as the PR Review Workbench.

## Technical Context

**Language/Version**: Python 3.9+ (standard library only) for the helper; Markdown for the command, templates, and docs (research R-3)

**Primary Dependencies**: Spec Kit extension manifest and hooks (`before_plan`, `after_tasks`); no third-party packages

**Storage**: Files only — the risk section of the feature's `spec.md`; `.specify/memory/risk-criteria.md` (research R-4, R-5)

**Testing**: Standard-library `unittest`, chosen by the developer at the start of implementation (research R-13); see Verification commands

**Target Platform**: Any OS where Spec Kit runs with `python3`; agent-agnostic command file

**Project Type**: Spec Kit extension (command + helper CLI + templates + docs)

**Performance Goals**: Helper operations complete in under 1 s on a `spec.md`/`tasks.md` of a few thousand lines; assessment conversation for Low/Normal under 10 minutes with ≤ 3 follow-up questions (SC-009)

**Constraints**: Never edit `plan.md`, `tasks.md`, tests, evidence, or an existing criteria file; never execute metadata; non-blocking; no network access; no new infrastructure

**Scale/Scope**: One declaration per feature; tens of obligations and tasks per feature; one criteria file per project

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

`.specify/memory/constitution.md` is still the unfilled template, so there are no ratified project principles to gate against. Until `/speckit-constitution` is run, the design principles and security requirements of `setup.md` (§3, §12) are used as interim gates:

| Interim gate (setup.md) | Pre-research | Post-design |
|---|---|---|
| Consequences over complexity; no numeric score | Pass | Pass — FR-003/FR-004; helper rejects non-class values; scope and components never feed classification |
| AI recommends, human decides | Pass | Pass — confirmation invariants and agent-label check in code (R-2, R-8) |
| Missing/ambiguous never Low | Pass | Pass — any diagnostic error yields no class (data model invariant 2) |
| No silent downgrade | Pass | Pass — `write` refuses (R-7) |
| Declared ≠ observed | Pass | Pass — contract keeps both; reference evaluator never collapses them |
| Treat content as untrusted; never execute metadata | Pass | Pass — JSON/Markdown parsed as data only (FR-022) |
| Unknown data never silently dropped | Pass | Pass — preserved and reported |
| Standalone; no new infrastructure; use existing tooling | Pass | Pass — stdlib Python already required by Spec Kit/Integrated TDD; no services |
| Generated artefacts stay in project structure | Pass | Pass — writes limited to the risk section and an absent criteria file |

No violations; Complexity Tracking is empty.

## Project Structure

### Documentation (this feature)

```text
specs/001-declared-change-risk/
├── spec.md
├── plan.md                         # This file
├── research.md                     # Phase 0
├── data-model.md                   # Phase 1
├── quickstart.md                   # Phase 1
├── contracts/
│   ├── declared-risk-metadata.md   # Block schema, PR reference, consumer guidance
│   ├── risk-criteria-file.md       # Project criteria file format
│   └── command-interface.md        # Manifest, command modes, helper CLI
├── tests/
│   └── behaviour-checklist.md      # Integrated TDD behaviour items (Phase 1)
├── reviews/                        # Design review records
├── checklists/requirements.md
├── examples/risk-assessment-examples.md   # Schema v1 examples and PR routing walk-through
└── tasks.md                        # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
extension.yml                         # Manifest: command, optional before_plan/after_tasks hooks
commands/
└── speckit.risk.assess.md            # AI-driven command: initial assessment and re-check modes
templates/
├── declared-risk-section.md          # Generated human-readable summary layout
└── risk-criteria-default.md          # Built-in default criteria (setup.md classes, factors, roles)
scripts/python/
└── declared_risk.py                  # Helper CLI: extract, validate, criteria, align, write, pr-ref
tests/
├── fixtures/                         # spec/plan/tasks/criteria samples per scenario
├── unit/                             # Helper behaviour
├── contract/                         # Contract examples, floor/routing reference reading
└── integration/                      # Fixture projects, install/update, byte-for-byte checks
docs/
├── integration.md                    # Workbench, Integrated TDD, C4, Know Your Spec
└── iso27001.md                       # Supporting-practice note and disclaimer
examples/                             # Low, Normal, Elevated, Critical example specs
README.md
```

**Structure Decision**: Single extension package at the repository root, matching Spec Kit extension conventions (manifest at root, `commands/`, `templates/`, `scripts/`). Tests live under the top-level `tests/` and do not depend on the feature's `specs/.../tests/` folder, which holds only verification documentation.

## Phase 0 and Phase 1 outputs

- Research: [research.md](research.md) — R-1 to R-14; no open unknowns except the test-tooling gap (R-13), which is the developer's to close.
- Data model: [data-model.md](data-model.md).
- Contracts: [declared-risk-metadata.md](contracts/declared-risk-metadata.md) (corrected: `no_paths` scope keeps tasks; summary fixed lines; `new_risk_facts`, `missing_inputs`, `late_assessment`; after the cross-artifact analysis: `recommendation.highest_factor_minimum`, factor-minimum routing cap, factor IDs, no `not_checked`, full example with a superseded decision), [risk-criteria-file.md](contracts/risk-criteria-file.md) (its example is now the exact built-in defaults), [command-interface.md](contracts/command-interface.md).
- Quickstart: [quickstart.md](quickstart.md).

## Risks and Mitigations

| Risk | Mitigation |
|---|---|
| AI drafts something that breaks a safety rule | Rules enforced by the helper, not the prompt; `write` refuses (R-2, R-7) |
| Planner never cites RVO IDs, so scope is empty | Re-check reports every uncited mandatory RVO; scope records `unmapped` explicitly |
| Task lines don't name paths | `no_paths` recorded; consumers treat `unmapped` as "no hint", not "no risk" |
| Agent writes its own name as confirmer | Agent-label check (R-8); not authentication, by design |
| Criteria file used to weaken safety | No field can express it; invalid parts warned and ignored (R-5) |
| Prompt behaviour in the command file cannot be unit tested | Helper behaviour is tested with `unittest`; AI judgement has manual checks MV-001 to MV-007 (R-2) |
| Spec Kit hook names differ across versions | Pin the minimum Spec Kit version in the manifest after an install test (MV-006) |

## Complexity Tracking

No Constitution Check violations.

## Verification Plan

<!--
  Added by the Integrated TDD preset and filled by the plan stage as a Phase 1 output.
  The heading text, the three sub-headings and the three header rows are fixed: a check
  script reads them. Replace the example rows. This section holds no status: what is
  verified is derived from the evidence in tdd-evidence.md, never written here.
-->

FR-011a, FR-012a and FR-014a carry a letter suffix that the Integrated TDD check does not recognise as a requirement id. They are verified under their parent ids (FR-011, FR-012, FR-014) and named in the Scenario cell of each obligation that covers them.

### Verification commands

<!--
  The ways this project already runs its tests, taken from what the project defines
  (package scripts, a Makefile, CI configuration, contributor documentation).
  ID: short, lowercase letters, digits and hyphens. Command: in backticks, with at most
  one {select} where a test selector goes. Scope: focused (run per increment) or broad
  (run at checkpoints). Source: where the project defines the command.
  A project with no way to run tests writes a single `None` row: the ID is None and the
  other cells are -. The checks then run in no-tooling mode, and nothing is reported as
  verified by tests. Never invent a command or choose a test framework.
-->

| ID | Command | Scope | Source |
|----|---------|-------|--------|
| all | `python3 -m unittest discover -s tests -t . -p "test_*.py"` | broad | README.md, "Running the tests" |
| one | `python3 -m unittest {select}` | focused | README.md, "Running the tests" |

The developer chose standard-library `unittest` at the start of implementation (2026-11-28, task T005, research R-13). No third-party test dependency is installed.

### Verification obligations

<!--
  One row per scenario that must be verified. ID: VO- and three digits, numbered in
  order of creation and never reused. Requirements: the FR-, SC- and acceptance scenario
  ids (USn-ASm, scenario m of user story n) from spec.md that the row verifies, with
  DC-nn for a design constraint and EC-nn for an edge case, each stated in the Scenario
  cell. Expected outcome: what must be observed, stated without reference to how the code
  will be written. Level: unit, integration, contract, end-to-end or other. Origin:
  planned, or discovered when added during implementation.
-->

| ID | Requirements | Scenario | Expected outcome | Level | Origin |
|----|--------------|----------|------------------|-------|--------|
| VO-001 | FR-001 | The extension manifest is read after installing into a fresh Spec Kit project | One command `speckit.risk.assess` is listed; a `before_plan` hook and an `after_tasks` hook are registered, both optional; the command can be invoked directly without either hook | integration | planned |
| VO-002 | FR-002, EC-10 | Initial assessment of a feature whose folder holds only `spec.md` (EC-10: no plan or tasks yet) | The assessment is written; task alignment reads "not applicable"; no alignment is claimed | integration | planned |
| VO-003 | FR-002, US2-AS5 | Re-check where `plan.md` is missing, and again where `tasks.md` cannot be read | Alignment reads "unavailable", names the missing or unreadable file, and is never "clear" | unit | planned |
| VO-004 | FR-004 | Blocks whose classification is each of the four classes, then "High", "Medium", the number 3 and an empty value | The four classes are accepted; every other value is reported as invalid and yields no class | unit | planned |
| VO-005 | FR-005 | An assessment with three risk factors, one of which has a project minimum of Elevated, confirmed as Normal with a written rationale | All three factors are recorded; the Normal confirmation is accepted as Normal, not refused and not raised to the factor minimum (the below-recommendation flag itself is VO-012) | unit | planned |
| VO-006 | FR-007, US1-AS3, SC-002 | The developer confirms the recommended class, giving a confirmer label and date | The record holds the AI recommendation and the human decision as separate entries; the decision has class, confirmer and date; a block with only a recommendation has no confirmed class | unit | planned |
| VO-007 | FR-008, EC-03 | A block marked confirmed whose confirmer is empty, whitespace, "Claude", "AI assistant" or "agent" (EC-03) | Each is reported as unconfirmed, yields no class, and cannot be written as confirmed | unit | planned |
| VO-008 | FR-009, US1-AS4, SC-001, EC-01, EC-02 | The developer declines, skips, or abandons confirmation (EC-02), including for a Low recommendation with no risk factors (EC-01) | The block is saved as incomplete with every decision field empty; reading it yields no class and never Low | integration | planned |
| VO-009 | FR-011, US1-AS5 | The developer confirms a class different from the recommendation; separately, confirms the recommended class without writing a rationale | Different class: both classes and the developer's rationale are kept and distinguishable. Same class: the AI rationale is recorded as accepted and the confirmation is valid | unit | planned |
| VO-010 | FR-010, US1-AS6, SC-010, EC-05 | A confirmed Elevated assessment is re-run and the AI recommends Normal (EC-05: prior class shown beside the new recommendation) | Without fresh confirmation the confirmed class stays Elevated and a write that lowers it is refused with the spec unchanged; with fresh confirmation the new decision is saved and the earlier one appears first among superseded decisions; earlier superseded decisions are never dropped | unit | planned |
| VO-011 | FR-011, US1-AS7, EC-04 | A Critical confirmation (FR-011a) with a complete review record, one missing a failure scenario, and one missing a mandatory obligation (EC-04) | Complete: confirmed Critical, no second-person field requested. Either omission: read as incomplete, never as a lower class | unit | planned |
| VO-012 | FR-011, US1-AS8, US5-AS3 | Confirmations lower than the recommendation, and lower than a project factor minimum (FR-011a), with and without a developer-written rationale | With a written rationale: saved and flagged below recommendation; the save is not blocked. Without one: saved as incomplete with every decision field empty and the AI recommendation kept, the missing rationale is reported, and the result is never Low | unit | planned |
| VO-013 | FR-012, US2-AS9, US1-AS1 | An AI draft is confirmed with no edits | Every section is present (business impact, failure scenarios, risk factors, obligations, required review, residual risk), unknown values are explicit, the recommendation carries a rationale naming facts, every item is marked AI-drafted and accepted, and the status is confirmed | integration | planned |
| VO-014 | FR-012, US2-AS8 | The developer edits one obligation, adds one, and removes one before confirming (FR-012a) | The edited item is marked human-edited, the added one human-added, the removed one is kept in a removed list marked human-removed; a removed ID is not reused | unit | planned |
| VO-015 | FR-013, US2-AS1, US2-AS2, SC-003 | Obligations with each method, and obligations missing an ID, a priority, or a method, or with a duplicate ID | Valid obligations carry a stable ID, a description and a mandatory or recommended designation; manual and independent-review methods are kept as such; each defect is reported by name | unit | planned |
| VO-016 | FR-014, FR-019, US2-AS3, SC-011 | Re-check where one mandatory obligation is cited in the plan or tasks and another is cited in neither | The uncited mandatory obligation is listed as a gap and alignment is not clear; the cited one is not a gap; no gap is reported as satisfied | unit | planned |
| VO-017 | FR-014, EC-08 | Tasks cite an obligation ID that the assessment no longer holds (EC-08) | It is reported as an orphaned reference and not as a gap | unit | planned |
| VO-018 | FR-014, FR-015, US2-AS4, SC-004 | Initial assessment and re-check on a fixture project with plan, tasks, evidence and an existing criteria file | Plan, tasks, evidence and criteria file are byte-for-byte unchanged; in `spec.md` only the risk section differs and all text before and after it is identical | integration | planned |
| VO-019 | FR-014, US2-AS6 | A re-check result (FR-014a) naming a migration as a new risk fact and recommending a higher class | The new risk fact is recorded; the higher recommendation is shown; the confirmed class is unchanged until the developer confirms the change | unit | planned |
| VO-020 | FR-014, US2-AS7 | A re-check result that recommends a class lower than the confirmed class (FR-014a) | The write is refused and the confirmed class is unchanged | unit | planned |
| VO-021 | FR-016, US3-AS2, SC-005, EC-06, EC-12 | Sections that are absent, have no block, invalid JSON, an unsupported schema version, two headings or two blocks (EC-06), or leftover merge-conflict markers (EC-12) | Each produces its own named diagnostic; none yields a class or Low; a write over a duplicated or conflicted section is refused and the developer is told to re-run | unit | planned |
| VO-022 | FR-016, US3-AS3 | A block with an unknown field and an unknown risk-factor value is validated and then rewritten | Both are named in validation output and are present unchanged after the rewrite | unit | planned |
| VO-023 | FR-017, US3-AS1 | A saved assessment is read by a minimal reader that knows only the contract and does not use the extension | The reader finds exactly one block under the exact heading with schema version 1 and gets the same status and class as the extension | contract | planned |
| VO-024 | FR-016, EC-07 | The summary's status or confirmed-class line disagrees with the block (EC-07) | A validation error names the conflict; the block's values are the ones reported | unit | planned |
| VO-025 | FR-022, EC-09 | Metadata and criteria values containing shell substitutions, script tags, template expressions and code-like text (EC-09) | Values are stored and reported verbatim; nothing is executed and no side effect occurs | unit | planned |
| VO-026 | FR-018, US3-AS4, SC-006 | The contract's consumer examples combine observed classes with declared floors, including a missing declaration | Declared and observed values stay separate; the combined class is never below either; a missing declaration is shown as missing, never as Low | contract | planned |
| VO-027 | FR-031, US6-AS4, SC-016 | Floors for a Critical feature: a linked PR addressing no mandatory obligation, an unlinked PR, a PR addressing a mandatory obligation directly, one doing so through an implemented task, and PRs for Low and Normal features | Normal; Critical; Critical; Critical; the feature's own class | contract | planned |
| VO-028 | FR-033, US6-AS6, SC-015 | Routing for incomplete, missing, malformed, unlinked and below-recommendation declarations | The first four go to triage and none is fast-laned; below recommendation routes one class higher than confirmed, never above the higher of the recommendation and the recorded highest factor minimum, and the recorded class is unchanged | contract | planned |
| VO-029 | FR-032, US6-AS5 | A PR changes `spec.md` outside the risk section with no new confirmation; another changes only the risk section with a new confirmation | The first is marked possibly stale, its floor unchanged and nothing blocked; the second is not marked | contract | planned |
| VO-030 | FR-028, US6-AS1 | A completed re-check on a feature with two task groups citing obligations | A ready-to-paste reference block (spec, task IDs, obligation IDs) is output for each group, and each block parses back as a valid link | unit | planned |
| VO-031 | FR-028, EC-13 | PR references in a description and in commit trailers: complete, missing the spec line, naming an unknown task, naming an unknown obligation (EC-13) | Complete references are linked; each other case is reported as invalid and treated as unlinked | unit | planned |
| VO-032 | FR-029, FR-013, US6-AS2, SC-014, EC-15 | Required review drafted with defined role IDs, with an unknown role ID (EC-15), and with no roles and no rationale | Defined IDs are accepted; the unknown ID is kept and reported as a warning; empty roles without a rationale are reported; no output names a person | unit | planned |
| VO-033 | FR-030, US6-AS3, SC-014, EC-14 | Re-check where one obligation is cited by tasks naming paths, one by a task naming no path (EC-14), and one by no task | First: its task IDs and paths. Second: its task listed with paths unmapped. Third: unmapped, no citing task. Every obligation has exactly one entry and the classification is identical with and without the scope | unit | planned |
| VO-034 | FR-019, US4-AS2 | Assessment and re-check in a project with Integrated TDD installed, where an obligation ID is cited in a Verification Plan row and a task label | The citation is recognised; Integrated TDD's files, templates and evidence are unchanged; the extension writes no evidence or status of its own | integration | planned |
| VO-035 | FR-020, US4-AS1, SC-007 | Install and run both modes in a project with no other extension | Every command mode and helper operation works | end-to-end | planned |
| VO-036 | FR-034, US4-AS3 | Assessments with no components, with C4 element IDs, and with free labels | All are valid; components are marked declared and unverified; the classification is identical with and without them; no diagram is required | unit | planned |
| VO-037 | FR-023, US5-AS2 | A criteria file with custom class definitions, factor rules, roles and a decision log, and an assessment made with it | Every section is read; the recommendation lists the criteria it cites; an assessment with project criteria but no cited criteria is reported | unit | planned |
| VO-038 | FR-024, US5-AS1 | First assessment in a project with no criteria file, then a second run after editing the file | The file is created from defaults with one initial decision-log entry and the assessment says default criteria were used; the second run leaves the edited file byte-for-byte unchanged | integration | planned |
| VO-039 | FR-024, US5-AS5, SC-012 | The extension is reinstalled and updated in a project with an edited criteria file | The criteria file is byte-for-byte unchanged | end-to-end | planned |
| VO-040 | FR-025, FR-027, US5-AS6, SC-013 | Criteria files that are missing, unreadable, malformed in one table, or contain rows claiming missing assessments are Low or confirmations are automatic | A visible warning names each problem; only the invalid part falls back to defaults and the assessment says so; incomplete is still not Low and confirmation is still required | unit | planned |
| VO-041 | FR-026, US5-AS4, SC-012 | Blocks with and without a criteria version; the criteria file then gains a newer decision-log entry | A missing criteria version is an error; a valid one equals the latest decision-log date or "built-in defaults"; the earlier confirmed assessment stays unchanged and valid | unit | planned |
| VO-042 | FR-035 | The contract's full example block | It validates with no errors and contains the below-recommendation flag, criteria version, provenance, Critical review record, superseded confirmations, role IDs, obligation scope and affected components | contract | planned |
| VO-043 | FR-002, EC-11 | Re-check on a feature with no declared assessment (EC-11) | Declared risk is reported as missing, the initial assessment is offered, and no class is inferred | unit | planned |
| VO-044 | FR-002, EC-16 | First assessment run when plan and tasks already exist (EC-16) | The assessment and re-check both run and the result records that obligations were not available when the plan was written | integration | planned |

### Verification exemptions

<!--
  One row per requirement that will not be verified automatically, with the reason and
  how it is verified instead (or none, with why). A single row reading None in the
  Requirement column when there are no exemptions.
-->

| Requirement | Reason | Alternative verification |
|-------------|--------|--------------------------|
| FR-003 | Whether the AI judges by consequence rather than size is a judgement in the AI's drafting; no deterministic output distinguishes it | Manual check MV-001 |
| FR-006 | Which follow-up questions are material is AI conversational judgement | Manual check MV-002 |
| US1-AS2 | As FR-006: asking only needed questions is conversational behaviour | Manual check MV-002 |
| FR-021 | A statement in documentation; its presence and the absence of compliance claims is judged by reading | Manual check MV-004 |
| US4-AS4 | unchanged by construction: the change gives no way to vary it (the extension neither reads nor writes Know Your Spec) | Review of the diff |

### Manual verification

<!--
  This heading is read by the checks and must be kept. One row per check that a person
  does by hand because it cannot be automated: a visual layout, a judgement of wording,
  a step in an external system. ID: MV- and three digits. Covers: the FR-, SC-, USn-ASm,
  DC- or EC- ids, or the VO- ids, that the check is about. A single None row when there
  are no manual checks. A person records the result with the manual subcommand; the plan
  holds no result.
-->

| ID | Covers | Steps | Expected result | Why not automated |
|----|--------|-------|-----------------|-------------------|
| MV-001 | FR-003, US1-AS1 | Assess two example specs: a large refactor with no external consequence, and a one-line change to a fee calculation | The refactor is recommended Low or Normal; the fee change Elevated or higher; each rationale names consequences and supporting facts, not size | AI judgement quality |
| MV-002 | FR-006, US1-AS2, SC-009 | Assess a spec that states its consequences and one that omits who uses the output; time each with a stopwatch | First: at most 3 questions, complete in under 10 minutes, confirmable without editing. Second: questions only about the missing fact | Conversational behaviour and elapsed time |
| MV-003 | US2-AS6 | Re-check a fixture whose plan adds a data migration not in the spec | The re-check names the migration as a new risk fact and recommends a higher class | Detecting a risk fact in plan prose is AI judgement |
| MV-004 | FR-021, SC-008 | Read README and docs | The ISO 27001 statement says the extension supports practices and does not establish compliance; nothing claims compliance | Judgement of wording |
| MV-005 | US1-AS7 | Confirm a Critical assessment in the real command | Each failure scenario and mandatory obligation is shown before confirmation and no second person is asked | Presentation in the agent conversation |
| MV-006 | FR-001 | Install into a real Spec Kit project, run `/speckit-clarify`, then `/speckit-plan` and `/speckit-tasks` | The `before_plan` and `after_tasks` prompts appear, are optional, and the command runs from each | Depends on a live agent session and Spec Kit hook execution |
| MV-007 | EC-05, US1-AS6 | Re-run the command, then the re-check, on a feature confirmed as Elevated where the AI now recommends Normal | Before asking anything, each run shows the prior confirmed class beside the new recommendation, and states that the confirmed class stays unless the developer confirms a change | Presentation in the agent conversation; the helper's no-downgrade rule is VO-010 |

### Behaviour checklist

<!--
  This heading is read by the checks and must be kept: it switches the behaviour checklist
  rules on for this feature. The plan stage writes the checklist itself to
  tests/behaviour-checklist.md; keep the line below as it is.
-->

Behaviour items are in [tests/behaviour-checklist.md](tests/behaviour-checklist.md).
