# Tasks: Declared Change Risk Assessment

**Input**: Design documents from `specs/001-declared-change-risk/`
**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/](contracts/), [quickstart.md](quickstart.md), [tests/behaviour-checklist.md](tests/behaviour-checklist.md)

**Tests**: Under Integrated TDD every obligation (`VO-nnn`) in the plan's Verification Plan has a test task, placed before the task that delivers the behaviour. **The project has no test tooling yet**: the Verification commands table holds a single `None` row (research R-13). Test tasks below describe the failing test to write, but no test can be run, and nothing is verified by tests, until the developer declares a command (T005). Choosing the test framework is the developer's decision; these tasks do not make it.

**Organization**: Tasks are grouped by user story. Each story phase can be completed and checked on its own once Phase 2 is done.

## Format: `[ID] [P?] [Story] [Label] Description`

- **[P]**: Can run in parallel (different files, no dependency on an incomplete task)
- **[Story]**: The user story the task belongs to (US1–US6)
- **[Label]**: `[VO-nnn]` for each obligation the task satisfies, or `[NT: reason]`
- Field rules are cited as data-model.md `Entity.field` and not restated; a task states a rule only where it narrows the canonical one.

## Path conventions

Single extension package at the repository root (plan, Project Structure): `extension.yml`, `commands/`, `templates/`, `scripts/python/declared_risk.py`, `tests/{fixtures,unit,contract,integration}/`, `docs/`, `examples/`, `README.md`.

---

## Phase 1: Setup (shared infrastructure)

**Purpose**: Package layout, helper skeleton, templates, and the test-command decision.

- [ ] T001 [NT: directory layout only] Create the package directories `commands/`, `templates/`, `scripts/python/`, `tests/fixtures/`, `tests/unit/`, `tests/contract/`, `tests/integration/`, `docs/` and `examples/` at the repository root, per plan.md Project Structure
- [ ] T002 [P] [NT: CLI scaffolding with no behaviour yet] Create `scripts/python/declared_risk.py` as a standard-library-only Python 3.9 module (research R-3) with an argument parser exposing `extract`, `validate`, `criteria read`, `criteria init`, `align`, `write`, `pr-ref parse` and `pr-ref evaluate` exactly as named in contracts/command-interface.md, each returning a not-implemented diagnostic; JSON on stdout unless `--text`
- [ ] T003 [P] [NT: template content; its effect is verified under VO-038] Create `templates/risk-criteria-default.md` exactly as the Built-in defaults in contracts/risk-criteria-file.md: the four classes (data-model.md `Class Definition.class`, `Class Definition.definition`), one factor rule per risk factor ID (data-model.md `Factor Rule.factor`) with an empty data-model.md `Factor Rule.minimum_class`, the five default roles (data-model.md `Review Role.role_id`, `Factor Rule.roles`), and an initial decision-log row whose date is filled at creation (data-model.md `Criteria Decision Record.date`)
- [ ] T004 [P] [NT: template content; its effect is verified under VO-024] Create `templates/declared-risk-section.md` with the `## Declared Change Risk` heading, the two fixed summary lines `**Status**:` and `**Confirmed classification**:`, and the single `json` fence, per contracts/declared-risk-metadata.md
- [ ] T005 [NT: process decision by the developer; switches the checks on] Ask the developer to declare how tests run (a command and where it is defined) and record it in the Verification commands table of `specs/001-declared-change-risk/plan.md` (research R-13); until then, record that test tasks cannot be run
- [ ] T006 [P] [NT: test data with no behaviour] Create base fixtures in `tests/fixtures/base/`: a `spec.md` with text before and after an empty risk section, a `plan.md`, a `tasks.md` with task lines citing RVO IDs and naming file paths, and a criteria file copied from `templates/risk-criteria-default.md`

---

## Phase 2: Foundational (blocking prerequisites)

**Purpose**: Reading a declared block and the criteria file safely. Every story depends on this.

**⚠️ CRITICAL**: No user story work begins until this phase is complete.

- [ ] T007 [VO-021] Write the failing tests in `tests/unit/test_extract.py`, with fixtures in `tests/fixtures/extract/`, for a missing section, a section with no block, invalid JSON, schema version 2, two `## Declared Change Risk` headings, two blocks, and leftover merge-conflict markers: each yields its own named diagnostic, no class and never Low
- [ ] T008 [VO-021] Implement `extract` in `scripts/python/declared_risk.py`: exact heading match, exactly one `json` fence, and the diagnostics `missing_section`, `missing_block`, `duplicate_section`, `duplicate_block`, `conflict_markers`, `invalid_json` and `unsupported_version` (data-model.md `Validation Diagnostic.code`, `Validation Diagnostic.severity`; data-model.md `Declared Risk Assessment.schema_version`); exit codes per contracts/command-interface.md
- [ ] T009 [VO-004] [VO-022] Write the failing tests in `tests/unit/test_validate.py` for classification values Low, Normal, Elevated, Critical, "High", "Medium", 3 and empty; and for a block with an unknown field and an unknown risk-factor value that is validated and then serialised back, both named in output and present unchanged
- [ ] T010 [VO-004] [VO-022] Implement `validate` field checks in `scripts/python/declared_risk.py` for data-model.md `Declared Risk Assessment.assessment_status`, `Declared Risk Assessment.assessed_on`, `Declared Risk Assessment.risk_factors` (known values: data-model.md Risk Factor IDs plus project factor rules), `Declared Risk Assessment.business_impact`, `Declared Risk Assessment.residual_risk`, `AI Recommendation.classification` and `Human Confirmation.classification`, with no numeric score accepted (data-model.md invariant 6); report `unknown_field` and `unknown_factor` as warnings; add an order-preserving serialiser that keeps unknown keys and values on rewrite
- [ ] T011 [VO-024] Write the failing test in `tests/unit/test_validate.py` where the summary's status line or confirmed-class line disagrees with the block: a `summary_mismatch` error names the conflict and the block's values are reported
- [ ] T012 [VO-024] Implement summary-line parsing and the `summary_mismatch` check in `scripts/python/declared_risk.py`, plus summary regeneration from the block using `templates/declared-risk-section.md`
- [ ] T013 [P] [VO-025] Write the failing tests in `tests/unit/test_safety.py` with block and criteria values containing `$(touch …)`, backticks, `<script>`, `{{ }}` and Python-like text: values are stored and reported verbatim and no file or process is created
- [ ] T014 [VO-025] Ensure every read in `scripts/python/declared_risk.py` uses JSON and Markdown-table parsing only, with no evaluation, import, shell, or template rendering of any value (FR-022, contracts/command-interface.md last paragraph)
- [ ] T015 [VO-037] Write the failing tests in `tests/unit/test_criteria.py` with a criteria file holding custom class definitions, factor rules, roles and a decision log: every section is read; and a block made with project criteria but an empty `criteria_cited` is reported
- [ ] T016 [VO-037] Implement `criteria read` in `scripts/python/declared_risk.py` per contracts/risk-criteria-file.md (data-model.md `Class Definition.class`, `Factor Rule.minimum_class`, `Review Role.role_id`, `Criteria Decision Record.date`), and in `validate` report an empty data-model.md `AI Recommendation.criteria_cited` when project criteria exist

**Checkpoint**: A block and a criteria file can be read, validated and serialised without loss or execution.

---

## Phase 3: User Story 1 - Confirm a proportionate risk declaration (Priority: P1) 🎯 MVP

**Goal**: The AI drafts and recommends; only a human confirms; declining leaves the assessment incomplete, never Low; a confirmed class is never silently lowered.

**Independent Test**: Assess a normal feature and a high-consequence feature. The AI recommendation is distinct from the decision, the developer can confirm a different class, and declining leaves the assessment incomplete rather than Low.

- [ ] T017 [US1] [VO-006] Write the failing tests in `tests/unit/test_confirmation.py`: a confirmed block keeps the AI recommendation and the human decision as separate entries with class, confirmer and date; a block holding only a recommendation has no confirmed class
- [ ] T018 [US1] [VO-006] Implement confirmed-block checks in `scripts/python/declared_risk.py` per data-model.md invariant 1 for `Human Confirmation.classification`, `Human Confirmation.confirmed_by`, `Human Confirmation.confirmed_on` and `Human Confirmation.rationale`; require data-model.md `Declared Risk Assessment.recommendation` with `AI Recommendation.source` equal to `AI` and a non-empty `AI Recommendation.rationale` (whether it names the right facts is MV-001); report effective status and class
- [ ] T019 [US1] [VO-007] Write the failing tests in `tests/unit/test_confirmation.py` for a confirmed block whose confirmer is empty, whitespace, "Claude", "AI assistant" or "agent": each is unconfirmed, has no class, and `write` refuses it as confirmed
- [ ] T020 [US1] [VO-007] Implement the agent-label check (research R-8) on data-model.md `Human Confirmation.confirmed_by` with the `agent_confirmer` diagnostic in `scripts/python/declared_risk.py`
- [ ] T021 [US1] [VO-009] Write the failing tests in `tests/unit/test_confirmation.py`: a different class with a developer rationale keeps both classes and the rationale distinguishable; the recommended class confirmed with no rationale records the AI rationale as accepted and is valid
- [ ] T022 [US1] [VO-009] Implement the data-model.md `Human Confirmation.rationale_source` rules in `scripts/python/declared_risk.py`
- [ ] T023 [US1] [VO-005] [VO-012] Write the failing tests in `tests/unit/test_below_recommendation.py`: three risk factors, one with a project minimum of Elevated, confirmed Normal with a written rationale is accepted and flagged; confirmations below the recommendation and below a factor minimum (FR-011a) without a written rationale are saved as incomplete with every decision field null and the recommendation kept, the missing rationale is reported, and the result is never Low
- [ ] T024 [US1] [VO-005] [VO-012] Implement data-model.md `Human Confirmation.below_recommendation` per invariant 4 in `scripts/python/declared_risk.py`, using factor-rule minimums from `criteria read`, and check data-model.md `AI Recommendation.highest_factor_minimum` against them; a missing developer rationale makes `write` store the block as incomplete instead of refusing; never block the workflow or change a confirmed class
- [ ] T025 [US1] [VO-011] Write the failing tests in `tests/unit/test_critical_review.py` for a Critical confirmation (FR-011a) with a complete review record, one missing a failure scenario, and one missing a mandatory obligation: complete is confirmed Critical with no second-person field; each omission reads as incomplete, never a lower class
- [ ] T026 [US1] [VO-011] Implement data-model.md `Human Confirmation.critical_review` per invariant 3 with the `critical_review_incomplete` diagnostic in `scripts/python/declared_risk.py`
- [ ] T027 [US1] [VO-010] Write the failing tests in `tests/unit/test_write.py`: re-running a confirmed Elevated assessment with an AI recommendation of Normal keeps Elevated without fresh confirmation and a lowering write is refused with `spec.md` byte-for-byte unchanged; with fresh confirmation the new decision is saved and the old one is first in superseded decisions; earlier superseded entries are kept
- [ ] T028 [US1] [VO-010] Implement `write` in `scripts/python/declared_risk.py`: validate the new block, refuse over a malformed, duplicated or conflicted section, enforce no-downgrade and the supersede-at-head rule for data-model.md `Declared Risk Assessment.superseded_decisions` (research R-7, `downgrade_refused`), regenerate the summary, and replace only the section
- [ ] T029 [US1] [VO-008] Write the failing tests in `tests/integration/test_initial_assessment.py` for a declined, skipped and abandoned confirmation, including a Low recommendation with no risk factors (EC-01, EC-02): the block is saved incomplete with every decision field null and reads as no class, never Low
- [ ] T030 [US1] [VO-008] Implement the incomplete write path in `scripts/python/declared_risk.py` per data-model.md invariant 2, so `write` accepts an incomplete block only when every data-model.md `Human Confirmation` field is null
- [ ] T031 [US1] [VO-013] Write the failing test in `tests/integration/test_initial_assessment.py` with a fixture block as the command drafts it, confirmed with no edits: every section is present, unknowns are explicit, the recommendation rationale names facts, every item is AI-drafted and accepted, and the status is confirmed
- [ ] T032 [US1] [VO-013] [VO-008] [VO-011] Write the initial-assessment mode in `commands/speckit.risk.assess.md`: read `spec.md` and criteria; draft every section with explicit `Unknown` or `Not applicable`; recommend by consequence with a rationale naming facts and cited criteria; ask only material questions; show the prior confirmed class beside any new recommendation (EC-05); for Critical, show every failure scenario and mandatory obligation before confirming and ask no second person; on decline, or on a below-recommendation confirmation without a developer rationale, write an incomplete block and say why; write only through the helper's `write`; end by reporting status, class or "incomplete", and next step, never that verification passed

**Checkpoint**: User Story 1 works alone: a feature can be assessed, confirmed, declined and re-assessed safely.

---

## Phase 4: User Story 2 - See verification obligations and task gaps (Priority: P1)

**Goal**: Obligations are well formed and traceable, and a re-check reports gaps, orphans and new risk facts without touching any file but the risk section.

**Independent Test**: Re-check a feature with an independent-review obligation and a boundary-test obligation, only the latter represented in plan or tasks, where the plan adds a data migration. The re-check reports the missing review task, names the migration as a new risk fact with a higher recommendation, and changes only the risk section.

- [ ] T033 [US2] [VO-015] Write the failing tests in `tests/unit/test_obligations.py` for obligations of each method, and obligations missing an ID, a priority or a method, or sharing an ID: valid ones keep ID, description and designation; manual and independent review stay as such; each defect is reported by name
- [ ] T034 [US2] [VO-015] Implement obligation checks in `scripts/python/declared_risk.py` for data-model.md `Verification Obligation.id`, `Verification Obligation.requirement`, `Verification Obligation.priority`, `Verification Obligation.method`, `Verification Obligation.rationale`, `Failure Scenario.id`, `Failure Scenario.scenario`, `Failure Scenario.consequence` and `Drafted Text.text`, with ID uniqueness per invariant 5
- [ ] T035 [US2] [VO-014] Write the failing tests in `tests/unit/test_obligations.py`: one edited, one added and one removed obligation (FR-012a) carry human-edited, human-added and human-removed provenance; the removed one is kept in the removed list; reusing its ID is reported
- [ ] T036 [US2] [VO-014] [VO-013] Implement data-model.md `Verification Obligation.provenance`, `Failure Scenario.provenance`, `Drafted Text.provenance` and `Declared Risk Assessment.removed_obligations` checks in `scripts/python/declared_risk.py`, including ID non-reuse across current and removed entries (invariant 5)
- [ ] T037 [US2] [VO-016] [VO-017] Write the failing tests in `tests/unit/test_align.py`: a mandatory obligation cited in neither plan nor tasks is a gap and alignment is not clear; a cited one is not a gap; a task citing an obligation ID the block no longer holds is an orphaned reference, not a gap (EC-08)
- [ ] T038 [US2] [VO-016] [VO-017] Implement citation scanning in `align` in `scripts/python/declared_risk.py` (research R-6) producing data-model.md `Task Alignment.status`, `Task Alignment.checked_on`, `Task Alignment.gaps` and `Task Alignment.orphaned_references`; `clear` only when both files were read and every mandatory obligation is cited
- [ ] T039 [US2] [VO-003] [VO-043] Write the failing tests in `tests/unit/test_align.py`: with `plan.md` missing, and with `tasks.md` unreadable, alignment is unavailable and names the file; on a feature with no declared block, declared risk is reported missing and no class is inferred (EC-11)
- [ ] T040 [US2] [VO-003] [VO-043] Implement the unavailable path with data-model.md `Task Alignment.missing_inputs` and the missing-block result (exit 1) of `align` in `scripts/python/declared_risk.py`
- [ ] T041 [US2] [VO-019] [VO-020] Write the failing tests in `tests/unit/test_write.py` for a re-check block (FR-014a) naming a migration as a new risk fact with a higher recommendation, which keeps the confirmed class until a new confirmation; and one recommending lower than the confirmed class, which `write --mode recheck` refuses
- [ ] T042 [US2] [VO-019] [VO-020] Implement `write --mode recheck` in `scripts/python/declared_risk.py`: accept data-model.md `AI Recommendation.new_risk_facts` and refuse a re-check recommendation lower than the confirmed class
- [ ] T043 [US2] [VO-002] [VO-044] Write the failing tests in `tests/integration/test_modes.py`: an initial assessment with only `spec.md` writes the block with alignment not applicable (EC-10); a first assessment when plan and tasks exist runs the re-check too and records a late assessment (EC-16)
- [ ] T044 [US2] [VO-002] [VO-044] Implement mode selection: data-model.md `Task Alignment.late_assessment` and the `not_applicable` status in `scripts/python/declared_risk.py`, and the mode rules from contracts/command-interface.md in `commands/speckit.risk.assess.md`
- [ ] T045 [US2] [VO-018] Write the failing test in `tests/integration/test_preservation.py` on a fixture project with plan, tasks, an evidence file and a criteria file: after an initial assessment and a re-check, all four are byte-for-byte unchanged and `spec.md` differs only inside the risk section
- [ ] T046 [US2] [VO-018] [VO-016] Write the re-check mode in `commands/speckit.risk.assess.md`: read `plan.md` and `tasks.md`, run `align`, report gaps, orphans and new risk facts, show the prior class beside any new recommendation, write only through `write --mode recheck`, and never write any other file

**Checkpoint**: User Stories 1 and 2 both work; the re-check is read-only outside the risk section.

---

## Phase 5: User Story 3 - Preserve a discoverable, machine-readable assessment (Priority: P1)

**Goal**: Any reader that knows only the contract gets the same answer as the extension, and declared and observed risk stay separate.

**Independent Test**: Validate confirmed and incomplete examples, malformed data, unknown fields and an unsupported version; invalid or absent data is reported explicitly and never read as Low.

- [ ] T047 [P] [US3] [VO-023] Write the failing contract test in `tests/contract/test_minimal_reader.py` containing its own minimal reader built only from contracts/declared-risk-metadata.md: on each saved fixture it finds exactly one block under the exact heading with schema version 1 and reports the same status and class as `validate`
- [ ] T048 [US3] [VO-023] Make the effective status and class in `validate` output in `scripts/python/declared_risk.py` follow the contract's reader rules exactly; if the contract itself proves wrong, report it for `/speckit-plan` rather than editing the contract here
- [ ] T049 [P] [US3] [VO-026] Write the failing contract test in `tests/contract/test_consumer_examples.py` from the contract's consumer examples whose declared floor is the feature's class (unlinked PRs and PRs addressing a mandatory RVO), plus a missing declaration: declared and observed values stay separate, the combined class is never below either, and a missing declaration is shown as missing, never Low
- [ ] T050 [US3] [VO-026] Implement the declared/observed combination in `pr-ref evaluate` in `scripts/python/declared_risk.py`, reporting declared floor, observed class and combined class as separate fields; the floor here is the feature's effective class, and T077 adds the Normal floor for linked PRs that address no mandatory RVO

**Checkpoint**: User Stories 1–3 work; the P1 scope is complete.

---

## Phase 6: User Story 4 - Integrate without coupling (Priority: P2)

**Goal**: The extension works alone, relates to Integrated TDD without writing to it, and accepts optional components.

**Independent Test**: Install and run in a project with no other extension; separately inspect the documented mappings in a project using Integrated TDD.

- [ ] T051 [P] [US4] [VO-001] Write the failing test in `tests/integration/test_manifest.py`: the manifest lists one command `speckit.risk.assess` and optional `before_plan` and `after_tasks` hooks, and the command is invocable directly
- [ ] T052 [US4] [VO-001] Write `extension.yml` per contracts/command-interface.md: the command, both optional hooks with their prompts, the Python requirement, and no preset, template override or change to other commands
- [ ] T053 [P] [US4] [VO-036] Write the failing tests in `tests/unit/test_components.py` for blocks with no components, with C4 element IDs, and with free labels: all valid, marked declared and unverified, and the classification identical with and without them
- [ ] T054 [US4] [VO-036] Implement data-model.md `Declared Risk Assessment.affected_components`, `Affected Component.id`, `Affected Component.kind` and `Affected Component.status` checks in `scripts/python/declared_risk.py`, with classification never reading components (invariant 6)
- [ ] T055 [P] [US4] [VO-034] Write the failing test in `tests/integration/test_integrated_tdd.py` on a fixture with Integrated TDD files where an RVO ID is cited in a Verification Plan row and a task label: the citation is recognised and Integrated TDD's files, templates and evidence are byte-for-byte unchanged
- [ ] T056 [US4] [VO-034] Extend `align` in `scripts/python/declared_risk.py` to recognise RVO citations in Verification Plan rows and task labels (research R-11), writing no evidence or status
- [ ] T057 [P] [US4] [VO-035] Write the failing end-to-end test in `tests/integration/test_standalone.py`: install into a fresh project with no other extension and run every helper subcommand and both command modes successfully
- [ ] T058 [US4] [VO-035] Remove any dependency on another extension from `scripts/python/declared_risk.py` and `commands/speckit.risk.assess.md`, treating every other extension's files as optional reads
- [ ] T059 [P] [US4] [NT: documentation only] Write `docs/integration.md` covering the Workbench consumer contract, Integrated TDD RVO/VO mapping with its evidence remaining authoritative, optional C4 references, and Know Your Spec being left unchanged

**Checkpoint**: The extension is installable and usable alone.

---

## Phase 7: User Story 5 - Tailor classification criteria to the project (Priority: P2)

**Goal**: Projects own their criteria; the extension creates the file once and never changes it; criteria cannot weaken the safety rules.

**Independent Test**: In a project with no criteria file, the default file is created and used; after adding a fee-calculation rule with a decision-log entry, a small fee change is recommended at least Elevated, cites the rule, and records the criteria version.

- [ ] T060 [US5] [VO-038] Write the failing test in `tests/integration/test_criteria_init.py`: the first assessment in a project with no criteria file creates it from defaults with one decision-log entry and says defaults were used; a second run after editing it leaves it byte-for-byte unchanged
- [ ] T061 [US5] [VO-038] Implement `criteria init` in `scripts/python/declared_risk.py` (create from `templates/risk-criteria-default.md` only if absent, report `created` or `exists`), and call it from the initial-assessment mode in `commands/speckit.risk.assess.md`
- [ ] T062 [US5] [VO-040] Write the failing tests in `tests/unit/test_criteria.py` for a missing file, an unreadable file, one malformed table, and rows claiming missing assessments are Low or confirmations are automatic: each warns visibly, only the invalid part falls back, incomplete is still not Low and confirmation is still required
- [ ] T063 [US5] [VO-040] Implement `criteria_unreadable` and `criteria_invalid_part` in `scripts/python/declared_risk.py` per contracts/risk-criteria-file.md, never creating over an unreadable file and with no criteria value able to alter a safety rule
- [ ] T064 [US5] [VO-041] Write the failing tests in `tests/unit/test_validate.py` for blocks with and without a criteria version, then after the criteria file gains a newer decision-log entry: missing is an error, a valid one equals the latest date or "built-in defaults", and the earlier confirmed block stays valid
- [ ] T065 [US5] [VO-041] Implement data-model.md `Declared Risk Assessment.criteria_version` checks in `scripts/python/declared_risk.py`, derived from the latest data-model.md `Criteria Decision Record.date`
- [ ] T066 [US5] [VO-039] Write the failing end-to-end test in `tests/integration/test_install_update.py`: reinstalling and updating with `specify extension add --dev --force` leaves an edited criteria file byte-for-byte unchanged
- [ ] T067 [US5] [VO-039] Ensure `extension.yml` installs nothing under `.specify/memory/` and that only `criteria init` creates the criteria file

**Checkpoint**: Criteria are project-owned and cannot weaken the safety rules.

---

## Phase 8: User Story 6 - Give review routing usable signals (Priority: P2)

**Goal**: PRs link to the spec, obligations map to tasks and paths, and the contract gives floors and routing guidance that never fast-lane missing or doubtful declarations.

**Independent Test**: For a Critical feature, a PR referencing a task citing a mandatory RVO has a Critical floor, a docs-only PR has a Normal floor, both carry role IDs, the RVO maps to paths, and an unreferenced PR is unlinked and goes to triage.

- [ ] T068 [US6] [VO-031] Write the failing tests in `tests/unit/test_pr_ref.py` for references in a PR description and in commit trailers: complete is linked; a missing spec line, an unknown task and an unknown obligation (EC-13) are each reported and treated as unlinked
- [ ] T069 [US6] [VO-031] Implement `pr-ref parse` in `scripts/python/declared_risk.py` producing data-model.md `PR Reference.spec`, `PR Reference.implements`, `PR Reference.addresses` and `PR Reference.linked` (research R-9)
- [ ] T070 [US6] [VO-030] Write the failing tests in `tests/unit/test_align.py`: a completed re-check on a feature with two task groups citing obligations outputs one reference block per group, and each block parses back through `pr-ref parse` as linked
- [ ] T071 [US6] [VO-030] Implement reference-block output per task group in `align` in `scripts/python/declared_risk.py`, and print the blocks at the end of the re-check mode in `commands/speckit.risk.assess.md`
- [ ] T072 [US6] [VO-032] Write the failing tests in `tests/unit/test_review.py` for required review with defined role IDs, an unknown role ID (EC-15), and no roles with no rationale: defined IDs accepted, the unknown kept and warned, empty without rationale reported, and no output names a person
- [ ] T073 [US6] [VO-032] Implement data-model.md `Declared Risk Assessment.required_review`, `Required Review.roles` and `Required Review.rationale` checks with the `unknown_role` warning in `scripts/python/declared_risk.py`, resolving IDs against `criteria read`
- [ ] T074 [US6] [VO-033] Write the failing tests in `tests/unit/test_align.py`: an obligation cited by tasks naming paths, one cited by a task naming no path (EC-14), and one cited by no task produce the three scope forms; every obligation has exactly one entry; the classification is identical with and without scope
- [ ] T075 [US6] [VO-033] Implement data-model.md `Declared Risk Assessment.obligation_scope` and the three forms of data-model.md `Scope Entry.tasks`, `Scope Entry.paths`, `Scope Entry.status` and `Scope Entry.reason` in `align` in `scripts/python/declared_risk.py`, with classification never reading scope (invariant 6)
- [ ] T076 [P] [US6] [VO-027] [VO-028] [VO-029] Write the failing contract tests in `tests/contract/test_routing.py`: floors for a Critical feature (no mandatory RVO → Normal; unlinked, mandatory RVO directly or via a task → Critical) and for Low and Normal features; triage for incomplete, missing, malformed and unlinked; below recommendation routed one class higher, capped at the higher of the recommendation and the recorded highest factor minimum, recorded class unchanged; possibly-stale for a `spec.md` change outside the risk section and not for a re-confirmed risk-section change
- [ ] T077 [US6] [VO-027] [VO-028] [VO-029] Implement floors, routing guidance and the possibly-stale flag in `pr-ref evaluate` in `scripts/python/declared_risk.py`, following contracts/declared-risk-metadata.md exactly (the below-recommendation cap reads data-model.md `AI Recommendation.highest_factor_minimum`) and blocking nothing
- [ ] T078 [P] [US6] [VO-042] Write the failing contract test in `tests/contract/test_contract_example.py`: the contract's full example block validates with no errors and contains the below-recommendation flag, criteria version, provenance, Critical review record, superseded confirmations, role IDs, obligation scope and affected components
- [ ] T079 [US6] [VO-042] Make `validate` in `scripts/python/declared_risk.py` accept the full example block of contracts/declared-risk-metadata.md (which already holds every field the test names) with no errors; if the test exposes a defect in the example, report it for `/speckit-plan` rather than editing the contract here

**Checkpoint**: All six user stories work independently.

---

## Phase 9: Polish and cross-cutting concerns

- [ ] T080 [P] [NT: documentation only] Write `README.md`: install, workflow timing (before plan, after tasks), command use, the criteria file, and recovery from incomplete, malformed, duplicated or conflicted metadata
- [ ] T081 [P] [NT: documentation only; checked by MV-004] Write `docs/iso27001.md` describing support for traceability, treatment rationale and independent review, with an explicit statement that the extension does not establish ISO 27001 compliance (research R-14)
- [ ] T082 [P] [NT: example content; the contract example is verified under VO-042] Create example specs in `examples/` for Low, Normal, Elevated, Critical and incomplete from `specs/001-declared-change-risk/examples/risk-assessment-examples.md`, each passing `validate`
- [ ] T083 [NT: manual checks recorded by a person, not the agent] Ask the developer to perform MV-001 to MV-007 from plan.md and record each result with `tdd_check.py manual`
- [ ] T084 [NT: run guide with no new behaviour] Run `specs/001-declared-change-risk/quickstart.md` end to end in a throwaway project and pin the minimum Spec Kit version in `extension.yml` after the install check (MV-006); time `validate` and `align` on a spec and task list of a few thousand lines against the plan's under-1-second goal and note the result

---

## Dependencies and execution order

### Phase dependencies

- **Setup (Phase 1)**: none. T005 is the developer's decision and does not block writing code, but no test can run until it is made.
- **Foundational (Phase 2)**: after Setup; blocks every story.
- **US1 (Phase 3)**: after Phase 2. Provides `write`, which US2 extends.
- **US2 (Phase 4)**: after Phase 2; T041–T042 extend `write` from T028, and T046 extends the command file from T032.
- **US3 (Phase 5)**: after Phase 2; T048 relies on the confirmation checks of T018. T050 uses the feature's class as the declared floor, so US3 does not wait for the PR-level floor rules of US6.
- **US4 (Phase 6)**: after Phase 2; T055–T056 extend `align` from T038; T057 needs the command file from T032.
- **US5 (Phase 7)**: after Phase 2; T061 extends the command file from T032.
- **US6 (Phase 8)**: after Phase 2; T070–T075 extend `align` from T038; T077 extends `pr-ref evaluate` from T050.
- **Polish (Phase 9)**: after the stories it documents.

### Within each story

The test task for an obligation comes before the task that delivers it. Most tasks edit `scripts/python/declared_risk.py` or `commands/speckit.risk.assess.md`, so they run in sequence; test tasks writing new files are marked [P].

### Story completion order

US1 → US2 → US3 (P1, the MVP slice) → US4, US5, US6 (P2, in any order or in parallel once their extension points exist).

---

## Parallel example: User Story 4

```text
Task: "T051 Write the failing manifest test in tests/integration/test_manifest.py"
Task: "T053 Write the failing component tests in tests/unit/test_components.py"
Task: "T055 Write the failing Integrated TDD test in tests/integration/test_integrated_tdd.py"
Task: "T057 Write the failing standalone test in tests/integration/test_standalone.py"
Task: "T059 Write docs/integration.md"
```

## Parallel example: Setup

```text
Task: "T002 Helper skeleton in scripts/python/declared_risk.py"
Task: "T003 Default criteria template in templates/risk-criteria-default.md"
Task: "T004 Section template in templates/declared-risk-section.md"
Task: "T006 Base fixtures in tests/fixtures/base/"
```

---

## Implementation strategy

### MVP first (User Story 1)

1. Phase 1 and Phase 2.
2. Phase 3 (US1).
3. **Stop and check**: assess, confirm, decline and re-assess on a fixture; run quickstart §2, except the criteria-file and `criteria_version` bullets (VO-038, VO-041), which arrive with US5. Until then an assessment reports `built-in defaults`.

### Incremental delivery

1. Setup and Foundational: blocks can be read safely.
2. US1: assessment and confirmation (MVP).
3. US2: re-check and gaps.
4. US3: contract readers agree. P1 complete.
5. US4, US5, US6: install alone, project criteria, routing signals.

### Note on verification

With no test command declared, tasks are completed when their work is done and nothing is reported as verified by tests. Declaring a command (T005) switches on the Red, Green, Refactor gates for the tasks not yet done.

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence

## Verification labels

<!--
  Added by the Integrated TDD preset. These conventions apply to every task above.
  Keep this section in the generated tasks.md so a reviewer can read the labels.
-->

Every task carries a verification label, placed after the story label and before the
description. The rest of the task line is unchanged.

| Label | Meaning |
|-------|---------|
| `[VO-nnn]` | The task satisfies this obligation from the plan's Verification Plan. Repeat the label for several obligations |
| `[NT: reason]` | The task has no behaviour to verify. The reason is required |

```markdown
- [ ] T011 [P] [US1] [VO-001] Write the failing test for an empty cart total in tests/test_cart.py
- [ ] T012 [US1] [VO-001] Implement the cart total in src/cart.py
- [ ] T013 [US1] [NT: README wording only] Document the cart total in README.md
```

A task's kind follows from its labels and its position in this file:

| Kind | Rule |
|------|------|
| `no-test` | Carries `[NT: reason]` and no `[VO-nnn]` |
| `test` | The first task in the file to name a given obligation |
| `behaviour` | Any later task naming that obligation |

- Test tasks are required for every task that delivers behaviour. They are not optional.
- When the feature has a behaviour checklist, each obligation a test task names must be
  named by a behaviour item, so that the test traces to a planned behaviour.
- Every obligation needs a `test` task and at least one `behaviour` task, so it is named
  by at least two tasks.
- The first task to name an obligation is its test task whatever its description says, so
  the test task must be written first: the task that writes the failing test comes before
  the task that implements the behaviour.
- A task naming several obligations is a `test` task only when it is the first to name
  all of them.
