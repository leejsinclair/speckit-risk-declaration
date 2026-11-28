# Research: Declared Change Risk Assessment

Phase 0 output for [plan.md](plan.md). Supersedes the earlier research, which assumed a single assessment after `/speckit-tasks`. Decisions follow the spec's Clarifications (Session 2026-11-28) and the reviews in [reviews/](reviews/).

## R-1 Workflow placement and hooks

- **Decision**: One namespaced command, `speckit.risk.assess`, with two modes chosen from the feature's state: **initial assessment** (no declared block yet, or the developer asks to re-assess) and **re-check** (a block exists and `tasks.md` exists). It registers two optional hooks: `before_plan` (prompt the initial assessment) and `after_tasks` (prompt the re-check). No core command is wrapped and no preset is shipped.
- **Rationale**: Risk comes from what the change does, so obligations must exist before the plan (FR-019, SC-011). The plan can still add risk facts, which the re-check reports (FR-014a). Optional hooks keep the workflow non-blocking.
- **Alternatives rejected**: Assess only after tasks (plan written blind to risk; recorded in [the clarification review](reviews/2026-11-28-specification-clarification-review.md)). A preset that wraps `/speckit-plan` (couples to core and to Integrated TDD; FR-019 forbids a plan-template layer).

## R-2 Split between AI judgement and deterministic code

- **Decision**: The command file (a Markdown prompt) holds the judgement: reading the spec, choosing factors, asking focused questions, drafting every section, recommending a class, spotting new risk facts in the plan, and talking to the developer. A stdlib-only Python helper holds everything that must hold regardless of what the AI does: extracting and validating the block, enforcing the confirmation invariants, refusing silent downgrades, deriving alignment and obligation scope, parsing PR references, reading and creating the criteria file, and writing only the risk section.
- **Rationale**: The safety rules (missing ≠ Low, only a human confirms, no silent downgrade, declared ≠ observed) must not depend on prompt compliance. Putting them in code makes them testable (SC-001, SC-005, SC-010, SC-013) and leaves the AI free to draft.
- **Consequence for verification**: Behaviour that is AI judgement (quality of the recommendation, which questions are asked, whether a new risk fact is noticed, time to complete) cannot be verified by an automated test. These get manual checks; everything enforced by the helper gets automated obligations. See the plan's Verification Plan.

## R-3 Language and dependencies

- **Decision**: Python 3.9+ standard library only (`json`, `re`, `argparse`, `pathlib`, `datetime`, `hashlib` for test fixtures only). No third-party package.
- **Rationale**: Spec Kit and the installed Integrated TDD extension already run `python3`; setup.md asks for no new infrastructure and for the repository's existing tooling. JSON has a stdlib parser; YAML would need a dependency.
- **Alternatives rejected**: Bash/`jq` (not guaranteed installed, weak validation); YAML metadata (dependency); a Node helper (no Node in the toolchain).

## R-4 Metadata location and format

- **Decision**: Unchanged from the contract: exactly one `json` fenced block beneath the exact `## Declared Change Risk` heading in `spec.md`, `schema_version: 1`, preceded by a generated human-readable summary. The full schema is in [contracts/declared-risk-metadata.md](contracts/declared-risk-metadata.md).
- **Rationale**: Reuses the Workbench's existing `spec.md` discovery (FR-017) and keeps the declaration with the spec.
- **Summary/block agreement (EC-07)**: The summary is generated from the block and carries two fixed lines, `**Status**:` and `**Confirmed classification**:`. The validator compares only those two lines with the block; any other prose is free.
- **Alternative rejected**: A separate risk file (second discovery path, can drift from `spec.md`).

## R-5 Project criteria file format

- **Decision**: `.specify/memory/risk-criteria.md`, Markdown with four fixed `##` sections parsed as tables: **Classes** (class, definition), **Factor rules** (factor, minimum class, default obligations, roles), **Roles** (role ID, description), **Decision log** (date, change, rationale, decided by). Free prose is allowed around the tables and is ignored by the parser. Format detail in [contracts/risk-criteria-file.md](contracts/risk-criteria-file.md).
- **Rationale**: Team leads edit this by hand; Markdown tables are reviewable in a PR and parse with the standard library. One file with an in-file log is enough for a small team (spec Assumptions).
- **Safety**: The parser recognises only the four sections and the documented columns. Rows that try to change safety behaviour (for example a class definition that says missing assessments are Low, or a "confirm automatically" rule) have no field to land in; the helper warns about unrecognised sections, columns and values and ignores them (FR-025, FR-027, SC-013).
- **Alternatives rejected**: A JSON block inside the criteria file (error-prone for hand editing); separate ADR files per decision (more files than a small team needs).

## R-6 Detecting RVO citations and obligation scope

- **Decision**: An RVO is cited when its ID occurs as a whole word in `plan.md` or `tasks.md`. A task is a Spec Kit task line (`- [ ] T012 ...`). Paths are taken from the task line only: backticked tokens, and tokens that contain `/` or end in a known source extension. Scope per RVO: citing task IDs and their paths; `unmapped` with reason `no_citing_task` or `no_paths`.
- **Rationale**: Spec Kit task lines normally name the files they touch (spec Assumptions), so no code analysis is needed (FR-003, FR-030). Whole-word matching avoids `RVO-01` matching `RVO-010`.
- **Contract correction found here**: For `no_paths` the scope still lists the citing tasks (EC-14 says "the RVO's scope lists the task with paths `unmapped`"). The contract previously dropped the tasks; it now carries `{ "tasks": [...], "status": "unmapped", "reason": "no_paths" }`.

## R-7 No-downgrade and supersede rules in code

- **Decision**: The helper's write step reads the existing block before replacing it. It refuses to write when: (a) the new decision's class is lower than the existing confirmed class and the earlier decision is not the first entry of `superseded_decisions`; (b) a re-check write carries a recommendation lower than the existing confirmed class; (c) any earlier superseded decision has been dropped. A changed confirmation is valid only with a new `confirmed_on` and a non-agent `confirmed_by`.
- **Rationale**: FR-010, FR-014a, SC-010 hold even if the AI drafts the wrong thing.

## R-8 Confirmer label check

- **Decision**: `confirmed_by` must be non-empty after trimming and must not match a small built-in list of agent labels (case-insensitive whole words: `ai`, `agent`, `assistant`, `bot`, `claude`, `copilot`, `gpt`, `chatgpt`, `gemini`, `llm`, `codex`). A match is treated as unconfirmed (EC-03).
- **Rationale**: Catches the realistic failure (an agent writing its own name) without pretending to authenticate (spec Assumptions; authentication is out of scope).

## R-9 PR reference parsing and the reference evaluator

- **Decision**: The helper parses `Spec:`, `Implements:`, and `Addresses:` lines from a PR description or commit trailers, validates the IDs against the feature, and evaluates the contract's declared floor and routing guidance. The evaluator is a reference reading of the contract used by the contract examples and tests; it does not route, assign, or balance anything.
- **Rationale**: FR-028 and FR-031–FR-033 are contract rules. An executable reading lets the contract examples be checked (SC-015, SC-016) and gives the Workbench a reference to compare against, without moving routing into this extension (Out of Scope).
- **Re-check output**: The re-check prints one ready-to-paste block per user-story task group, listing that group's tasks and the RVOs they cite.

## R-10 Concurrent edits (EC-12)

- **Decision**: Extraction reports leftover merge-conflict markers (`<<<<<<<`, `=======`, `>>>>>>>` at line start) inside the section and duplicate headings or blocks as distinct diagnostics. The helper refuses to write over a conflicted or duplicated section and tells the developer to resolve the merge and re-run.
- **Rationale**: Neither version can be trusted, and rewriting would hide the conflict.

## R-11 Integrated TDD

- **Decision**: No change to Integrated TDD. RVO IDs may appear in Verification Plan rows and task text; the re-check reads them by R-6. The extension writes no evidence and reports no verification status.
- **Rationale**: FR-019; Integrated TDD's evidence stays authoritative (spec Assumptions).

## R-12 C4 Model and Know Your Spec

- **Decision**: When the C4 Model extension is listed as installed in `.specify/extensions.yml`, the AI may draft `affected_components` with `kind: "c4"` element IDs; otherwise `kind: "label"`. Know Your Spec is not touched; the docs say a team may include the risk rationale in comprehension questions.
- **Rationale**: FR-020, FR-034; no mandatory diagrams.

## R-13 Test tooling

- **Finding**: The repository has no package scripts, Makefile, CI configuration, or contributor documentation that defines a test command. setup.md asks to "use the existing repository's language, tooling, conventions and test practices", and none exist yet.
- **Decision**: Planning does not choose a test framework. The Verification Plan records no test tooling (a single `None` row). Obligations are written now so that declaring a command later switches the checks on without other changes.
- **Gap for the developer**: Declare how tests run (for example a Makefile target or a documented command) before `/speckit-implement`, then re-run `/speckit-plan` or edit the Verification commands table. Until then nothing is verified by tests.
- **Resolved 2026-11-28**: The developer chose standard-library `unittest`. The commands are documented in `README.md` and recorded in the plan's Verification commands table.

## R-14 ISO 27001:2022

- **Decision**: Documentation describes the extension as supporting traceability, risk treatment rationale, and independent review practices, with an explicit statement that it does not establish ISO 27001 compliance (FR-021, SC-008).
