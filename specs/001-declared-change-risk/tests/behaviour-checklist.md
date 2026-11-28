# Behaviour Checklist: 001-declared-change-risk

<!--
  Written by the plan stage from spec.md and the Verification Plan in plan.md, before
  tasks and implementation. Read by tdd_check.py; the rules are in the "Behaviour
  checklist" section of tdd-process-rules.md.
  No checkboxes and no status: what is verified is derived from tdd-evidence.md.
-->

**Specification**: [spec.md](../spec.md) | **Verification Plan**: [plan.md](../plan.md#verification-plan) | **Tasks**: [tasks.md](../tasks.md)

## US1-AS1

> **Given** a specification with material risk information, **When** the command runs, **Then** it recommends a classification with rationale and identifies the facts supporting it.

- **BI-001** Expresses: FR-007, US1-AS1. Verified by: VO-013, MV-001.
  - **Given** a specification that describes a change to a fee shown to customers
  - **When** the command runs
  - **Then** it recommends one of Low, Normal, Elevated or Critical with a rationale
  - **And** the rationale names the facts from the specification that support the recommendation

## US1-AS2

> **Given** material information is missing, **When** the command runs, **Then** it asks only questions needed to resolve that information.

- **BI-002** Expresses: FR-006, US1-AS2. Verified by: exemption US1-AS2, MV-002.
  - **Given** a specification that does not say who uses the changed output
  - **When** the command runs
  - **Then** it asks only about who uses the output
  - **And** it asks nothing about facts the specification already states

## US1-AS3

> **Given** a recommendation is presented, **When** the developer explicitly confirms a classification, **Then** the artifact records that class, confirmer, and date separately from the AI recommendation.

- **BI-003** Expresses: FR-007, FR-008, US1-AS3, SC-002. Verified by: VO-006.
  - **Given** a recommendation of Normal is presented
  - **When** the developer explicitly confirms Normal and gives a confirmer label
  - **Then** the saved assessment records the confirmed class, the confirmer and the date
  - **And** the AI recommendation is recorded as a separate entry from the human decision

## US1-AS4

> **Given** a recommendation is presented, **When** the developer declines, skips, or cannot complete confirmation, **Then** the artifact is marked incomplete and contains no confirmed classification.

- **BI-004** Expresses: FR-009, US1-AS4, SC-001, EC-01, EC-02. Verified by: VO-008.
  - **Given** a recommendation is presented, including a Low recommendation for a change with no risk factors
  - **When** the developer declines, skips, or abandons the session before confirming
  - **Then** the assessment is saved as incomplete with no confirmed class, confirmer or date
  - **And** anything reading it gets no class and never Low

## US1-AS5

> **Given** a recommendation is presented, **When** the developer confirms a class different from the AI recommendation, **Then** both values and the human rationale remain distinguishable.

- **BI-005** Expresses: FR-011, US1-AS5. Verified by: VO-009.
  - **Given** a recommendation of Elevated is presented
  - **When** the developer confirms Critical with their own rationale
  - **Then** both Elevated as the recommendation and Critical as the decision are recorded
  - **And** the human rationale is recorded and distinguishable from the AI rationale

## US1-AS6

> **Given** a previously confirmed assessment, **When** the command runs again and the AI recommends a lower class, **Then** the confirmed class is retained unless the developer explicitly confirms a change, and the earlier confirmation is visibly superseded rather than silently overwritten.

- **BI-006** Expresses: FR-010, US1-AS6, SC-010, EC-05. Verified by: VO-010, MV-007.
  - **Given** an assessment previously confirmed as Elevated
  - **When** the command runs again and the AI recommends Normal
  - **Then** the prior confirmed class is shown beside the new recommendation
  - **And** the confirmed class stays Elevated unless the developer explicitly confirms a change
  - **And** when the developer confirms a change, the earlier confirmation remains visible as superseded

## US1-AS7

> **Given** a Critical recommendation or classification, **When** the developer confirms, **Then** they are shown each failure scenario and mandatory obligation, the confirmation records that they reviewed them, and no second-person sign-off is requested.

- **BI-007** Expresses: FR-011, US1-AS7, EC-04. Verified by: VO-011, MV-005.
  - **Given** a Critical recommendation with failure scenarios and mandatory obligations
  - **When** the developer confirms Critical
  - **Then** each failure scenario and mandatory obligation is shown to the developer
  - **And** the confirmation records that each was reviewed
  - **And** no second-person sign-off is requested
  - **And** a Critical confirmation without that review record is treated as incomplete, not as a lower class

## US1-AS8

> **Given** the developer confirms a class lower than the AI recommendation, **When** the assessment is saved, **Then** a rationale is required and the record is flagged as below recommendation; the workflow is not blocked.

- **BI-008** Expresses: FR-011, US1-AS8. Verified by: VO-012.
  - **Given** an AI recommendation of Critical
  - **When** the developer confirms Elevated
  - **Then** a developer-written rationale is required
  - **And** the record is flagged as below recommendation
  - **And** the assessment is saved and the workflow is not blocked
  - **And** without a developer-written rationale the assessment is saved as incomplete, never as Low

## US2-AS1

> **Given** risk factors are identified, **When** obligations are produced, **Then** each has a stable ID, verification description, and mandatory/recommended designation.

- **BI-009** Expresses: FR-013, US2-AS1, SC-003. Verified by: VO-015.
  - **Given** risk factors are identified
  - **When** obligations are produced
  - **Then** each obligation has a stable ID, a verification description and a mandatory or recommended designation

## US2-AS2

> **Given** an obligation requires human judgment, **When** it is recorded, **Then** it is explicitly identified as manual or independent review rather than implied to be automated.

- **BI-010** Expresses: FR-013, US2-AS2, SC-003. Verified by: VO-015.
  - **Given** an obligation that needs an independent methodology review
  - **When** it is recorded
  - **Then** it is identified as independent review, not as automated
  - **And** an obligation needing a person to check by hand is identified as manual

## US2-AS3

> **Given** an obligation is not visibly represented in the existing plan or tasks, **When** the re-check reports alignment, **Then** it is listed as a gap and never reported as satisfied.

- **BI-011** Expresses: FR-014, FR-019, US2-AS3, SC-011. Verified by: VO-016.
  - **Given** a mandatory obligation that is not cited in the plan or tasks
  - **When** the re-check reports alignment
  - **Then** it is listed as a gap
  - **And** alignment is not reported as clear and the gap is never reported as satisfied

## US2-AS4

> **Given** any project state, **When** the assessment or re-check runs, **Then** it does not modify `plan.md`, `tasks.md`, test evidence, the project criteria file, or other project files (it may only create the criteria file when absent).

- **BI-012** Expresses: FR-014, FR-015, US2-AS4, SC-004. Verified by: VO-018.
  - **Given** a project with a plan, tasks, test evidence and an existing project criteria file
  - **When** the assessment and then the re-check run
  - **Then** the plan, tasks, test evidence and criteria file are byte-for-byte unchanged
  - **And** in the specification only the declared-risk section has changed

## US2-AS5

> **Given** the plan or task list cannot be read during a re-check, **When** alignment is reported, **Then** it is reported as unavailable, not clear.

- **BI-013** Expresses: FR-002, US2-AS5. Verified by: VO-003.
  - **Given** the plan is missing or the task list cannot be read during a re-check
  - **When** alignment is reported
  - **Then** it is reported as unavailable, naming the missing input
  - **And** it is never reported as clear

## US2-AS6

> **Given** the plan or tasks introduce a risk fact absent from the confirmed assessment (for example a migration, new external dependency, or trust-boundary change), **When** the re-check runs, **Then** it names the fact and may recommend a higher classification, which takes effect only on explicit human confirmation.

- **BI-014** Expresses: FR-014, US2-AS6. Verified by: VO-019, MV-003.
  - **Given** a confirmed assessment and a plan that adds a data migration the assessment does not mention
  - **When** the re-check runs
  - **Then** it names the migration as a new risk fact and may recommend a higher classification
  - **And** the confirmed classification is unchanged until the developer explicitly confirms the change

## US2-AS7

> **Given** a confirmed assessment, **When** the re-check runs, **Then** it never recommends or applies a lower classification.

- **BI-015** Expresses: FR-014, US2-AS7. Verified by: VO-020.
  - **Given** a confirmed assessment
  - **When** the re-check runs
  - **Then** it never recommends or applies a lower classification

## US2-AS8

> **Given** recommended obligations, **When** the developer adds, removes, or edits obligations, **Then** the recorded set reflects the developer's decision and identifies which obligations were human-added or human-removed.

- **BI-016** Expresses: FR-012, US2-AS8. Verified by: VO-014.
  - **Given** recommended obligations
  - **When** the developer edits one, adds one and removes one
  - **Then** the recorded set reflects those decisions
  - **And** the added obligation is identified as human-added and the removed one as human-removed

## US2-AS9

> **Given** an AI-drafted assessment, **When** the developer confirms the classification without editing anything, **Then** the assessment is complete and records the content as AI-drafted and accepted by the developer.

- **BI-017** Expresses: FR-012, US2-AS9. Verified by: VO-013.
  - **Given** an AI-drafted assessment
  - **When** the developer confirms the classification without editing anything
  - **Then** the assessment is complete, with every section drafted
  - **And** the content is recorded as AI-drafted and accepted by the developer

## US3-AS1

> **Given** a valid assessment, **When** it is saved, **Then** it is stored under the exact `## Declared Change Risk` heading in `spec.md`, in the documented versioned format.

- **BI-018** Expresses: FR-017, US3-AS1. Verified by: VO-023.
  - **Given** a valid assessment
  - **When** it is saved
  - **Then** it is stored under the exact heading in the documented versioned format
  - **And** a reader that knows only the documented format, without the extension, finds it and reads the same status and class

## US3-AS2

> **Given** the section is absent, malformed, duplicated, or uses an unsupported schema version, **When** it is validated, **Then** the validator reports the precise problem and does not infer a class.

- **BI-019** Expresses: FR-016, US3-AS2, SC-005, EC-06, EC-12. Verified by: VO-021.
  - **Given** the section is absent, malformed, duplicated, left with merge-conflict markers, or uses an unsupported schema version
  - **When** it is validated
  - **Then** the validator reports the precise problem
  - **And** it does not infer a class

## US3-AS3

> **Given** unknown fields or risk-factor values exist, **When** the assessment is validated or rewritten, **Then** they are preserved in the source artifact and named in validation output.

- **BI-020** Expresses: FR-016, US3-AS3. Verified by: VO-022.
  - **Given** an unknown field and an unknown risk-factor value
  - **When** the assessment is validated and then rewritten
  - **Then** both are named in validation output
  - **And** both are still present, unchanged, in the specification after the rewrite

## US3-AS4

> **Given** a downstream consumer reads the assessment, **When** it presents risk, **Then** declared risk remains distinct from observed file-level risk.

- **BI-021** Expresses: FR-018, US3-AS4, SC-006. Verified by: VO-026.
  - **Given** a consumer reads a declared class and has its own observed file-level risk
  - **When** it presents risk
  - **Then** declared risk and observed risk are shown as distinct values
  - **And** any combined class is at least the higher of the observed risk and the declared floor
  - **And** a missing declaration is shown as missing

## US4-AS1

> **Given** no downstream extension is installed, **When** risk assessment runs, **Then** all core behavior remains available.

- **BI-022** Expresses: FR-020, US4-AS1, SC-007. Verified by: VO-035.
  - **Given** no downstream extension is installed
  - **When** the assessment and the re-check run
  - **Then** all core behaviour is available

## US4-AS2

> **Given** Integrated TDD is installed, **When** obligations are produced, **Then** they can be related to its existing Verification Plan and VO tasks, while its evidence remains the source of execution status.

- **BI-023** Expresses: FR-019, US4-AS2. Verified by: VO-034.
  - **Given** Integrated TDD is installed and a Verification Plan row and a task cite an obligation ID
  - **When** the re-check runs
  - **Then** the obligation is recognised as cited
  - **And** Integrated TDD and its evidence are unchanged, and the extension records no verification status of its own

## US4-AS3

> **Given** a material architecture impact is identified, **When** the assessment is recorded, **Then** it may reference existing C4 artifacts but does not require diagrams for every change.

- **BI-024** Expresses: FR-034, US4-AS3. Verified by: VO-036.
  - **Given** a material architecture impact
  - **When** the assessment is recorded
  - **Then** it may name C4 element IDs or free labels as affected components, marked declared and unverified
  - **And** no diagram is required and the classification is the same with or without them

## US4-AS4

> **Given** Know Your Spec is installed, **When** the assessment runs, **Then** its comprehension workflow remains unchanged unless a user chooses to include the risk rationale.

- **BI-025** Expresses: US4-AS4. Verified by: exemption US4-AS4.
  - **Given** Know Your Spec is installed
  - **When** the assessment runs
  - **Then** the comprehension workflow is unchanged

## US5-AS1

> **Given** no project criteria file exists, **When** the assessment first runs, **Then** the file is created from the extension's defaults with an initial decision-log entry, and the assessment says it used default criteria.

- **BI-026** Expresses: FR-024, US5-AS1. Verified by: VO-038.
  - **Given** no project criteria file exists
  - **When** the assessment first runs
  - **Then** the file is created from the defaults with an initial decision-log entry
  - **And** the assessment says it used default criteria
  - **And** a later run leaves the file unchanged

## US5-AS2

> **Given** project criteria exist, **When** the AI recommends a classification, **Then** the rationale cites the project criteria it relied on.

- **BI-027** Expresses: FR-023, US5-AS2. Verified by: VO-037.
  - **Given** project criteria with class definitions, factor rules, roles and a decision log
  - **When** the AI recommends a classification
  - **Then** the rationale cites the project criteria it relied on

## US5-AS3

> **Given** a project criterion sets a minimum class for a factor, **When** the developer confirms a lower class, **Then** a rationale is required and the record is flagged as below recommendation (FR-011a).

- **BI-028** Expresses: FR-005, US5-AS3. Verified by: VO-012.
  - **Given** a project criterion sets Elevated as the minimum for fee calculation
  - **When** the developer confirms Normal for a fee calculation change
  - **Then** a rationale is required
  - **And** the record is flagged as below recommendation and is saved

## US5-AS4

> **Given** every assessment, **When** it is saved, **Then** it records the criteria version (or "built-in defaults") it was assessed against.

- **BI-029** Expresses: FR-026, US5-AS4, SC-012. Verified by: VO-041.
  - **Given** any assessment
  - **When** it is saved
  - **Then** it records the criteria version: the latest decision-log date, or built-in defaults
  - **And** a later change to the criteria leaves the saved assessment unchanged

## US5-AS5

> **Given** the extension is updated, **When** the update completes, **Then** the project criteria file is unchanged.

- **BI-030** Expresses: FR-024, US5-AS5, SC-012. Verified by: VO-039.
  - **Given** a project with an edited criteria file
  - **When** the extension is updated
  - **Then** the criteria file is byte-for-byte unchanged

## US5-AS6

> **Given** the criteria file is malformed or attempts to disable a safety rule, **When** the assessment runs, **Then** it warns visibly, ignores only the invalid part, and the safety rules still apply.

- **BI-031** Expresses: FR-025, FR-027, US5-AS6, SC-013. Verified by: VO-040.
  - **Given** a criteria file with a malformed table and a row claiming that missing assessments are Low
  - **When** the assessment runs
  - **Then** a visible warning names each problem
  - **And** only the invalid parts are ignored and the assessment says defaults were used for them
  - **And** an incomplete assessment is still not Low and confirmation is still required

## US6-AS1

> **Given** a completed re-check, **When** the developer opens a PR, **Then** a ready-to-paste PR reference block (spec, task IDs, RVO IDs) is available from the re-check output.

- **BI-032** Expresses: FR-028, US6-AS1. Verified by: VO-030.
  - **Given** a completed re-check
  - **When** the developer opens a PR
  - **Then** a ready-to-paste reference block naming the spec, task IDs and obligation IDs is available from the re-check output

## US6-AS2

> **Given** project criteria define roles, **When** the assessment drafts required review, **Then** it uses only defined role IDs and reports any unknown ID as a warning.

- **BI-033** Expresses: FR-029, FR-013, US6-AS2, SC-014, EC-15. Verified by: VO-032.
  - **Given** project criteria define the roles tech-lead and security
  - **When** the assessment drafts required review
  - **Then** it uses only defined role IDs
  - **And** an unknown role ID is kept and reported as a warning
  - **And** no reviewer is named as a person

## US6-AS3

> **Given** tasks cite an RVO and name file paths, **When** the re-check runs, **Then** the RVO's obligation scope lists those task IDs and paths; an RVO with no citing task or no paths is recorded as `unmapped`.

- **BI-034** Expresses: FR-030, US6-AS3, SC-014, EC-14. Verified by: VO-033.
  - **Given** tasks cite obligations, some naming file paths and some not, and one obligation cited by no task
  - **When** the re-check runs
  - **Then** an obligation cited by tasks with paths lists those task IDs and paths
  - **And** an obligation whose citing task names no path lists the task with paths unmapped
  - **And** an obligation cited by no task is recorded as unmapped
  - **And** the classification is unchanged by the obligation scope

## US6-AS4

> **Given** a Critical feature, **When** a linked PR addresses no mandatory RVO, **Then** the contract gives its declared floor as Normal; **When** a PR is unlinked or addresses a mandatory RVO, **Then** the floor is Critical.

- **BI-035** Expresses: FR-031, US6-AS4, SC-016. Verified by: VO-027.
  - **Given** a Critical feature
  - **When** a linked PR addresses no mandatory obligation
  - **Then** its declared floor is Normal
  - **And** an unlinked PR, or one addressing a mandatory obligation directly or through a task, has a floor of Critical
  - **And** a PR of a Low or Normal feature has the feature class as its floor

## US6-AS5

> **Given** a PR changes `spec.md` outside the risk section without a new confirmation, **When** a consumer reads the declaration, **Then** the contract directs it to show "possibly stale" without lowering the floor.

- **BI-036** Expresses: FR-032, US6-AS5. Verified by: VO-029.
  - **Given** a PR changes the specification outside the risk section without a new confirmation
  - **When** a consumer reads the declaration
  - **Then** it shows possibly stale
  - **And** the declared floor is not lowered and the PR is not blocked
  - **And** a PR that changes only the risk section with a new confirmation is not marked possibly stale

## US6-AS6

> **Given** a declaration is incomplete, missing, malformed, unlinked, or below recommendation, **When** a consumer routes the PR, **Then** the contract's routing guidance applies and none of these is fast-laned on declared risk alone.

- **BI-037** Expresses: FR-033, US6-AS6, SC-015. Verified by: VO-028.
  - **Given** a declaration that is incomplete, missing, malformed, unlinked, or below recommendation
  - **When** a consumer routes the PR
  - **Then** incomplete, missing, malformed and unlinked go to triage and none is fast-laned
  - **And** a below-recommendation confirmation is routed one class higher, never above the higher of the AI recommendation and the recorded highest factor minimum, with the recorded class unchanged

## Other behaviours

- **BI-038** Expresses: FR-001. Verified by: VO-001, MV-006.
  - **Given** the extension is installed in a Spec Kit project
  - **When** its command and hooks are listed
  - **Then** one command for the assessment is available and can be run directly
  - **And** a hook before planning and a hook after tasks prompt it, and both are optional

- **BI-039** Expresses: FR-002, EC-10. Verified by: VO-002.
  - **Given** a feature with a specification and no plan or tasks yet
  - **When** the initial assessment runs
  - **Then** the assessment is saved
  - **And** alignment is reported as not yet applicable and no alignment is claimed

- **BI-040** Expresses: FR-002, EC-11. Verified by: VO-043.
  - **Given** a feature with no declared assessment
  - **When** the re-check runs
  - **Then** declared risk is reported as missing and the initial assessment is offered
  - **And** no class is inferred

- **BI-041** Expresses: FR-002, EC-16. Verified by: VO-044.
  - **Given** a feature with a plan and tasks but no declared assessment
  - **When** the first assessment runs
  - **Then** the full assessment and the re-check are both performed
  - **And** the result reports that obligations were not available when the plan was written

- **BI-042** Expresses: FR-003. Verified by: exemption FR-003, MV-001.
  - **Given** a large refactor with no external consequence and a one-line change to a customer fee
  - **When** each is assessed
  - **Then** the recommendation follows potential consequences, not code size

- **BI-043** Expresses: FR-004. Verified by: VO-004.
  - **Given** assessments classified Low, Normal, Elevated, Critical, High, and the number 3
  - **When** they are validated
  - **Then** only the four classes are accepted and the others are reported as invalid with no class

- **BI-044** Expresses: FR-005. Verified by: VO-005.
  - **Given** an assessment with three applicable risk factors
  - **When** it is saved
  - **Then** all three factors are recorded
  - **And** no factor forces the confirmed classification

- **BI-045** Expresses: FR-006. Verified by: exemption FR-006, MV-002.
  - **Given** a specification that already states its consequences
  - **When** the command runs
  - **Then** the developer is not required to answer every risk question

- **BI-046** Expresses: FR-008, EC-03. Verified by: VO-007.
  - **Given** an assessment marked confirmed whose confirmer is empty or an AI or agent name
  - **When** it is validated or saved
  - **Then** it is treated as unconfirmed and has no confirmed class

- **BI-047** Expresses: FR-014, EC-08. Verified by: VO-017.
  - **Given** tasks cite an obligation ID the assessment no longer holds
  - **When** the re-check runs
  - **Then** it is reported as an orphaned reference, not as a gap

- **BI-048** Expresses: FR-016, EC-07. Verified by: VO-024.
  - **Given** the human-readable summary and the machine-readable block disagree on status or class
  - **When** the assessment is validated
  - **Then** a validation error names the conflict
  - **And** the machine-readable values are the ones reported

- **BI-049** Expresses: FR-021. Verified by: exemption FR-021, MV-004.
  - **Given** the extension documentation
  - **When** it is read
  - **Then** it says the extension supports security risk-management practices and does not establish ISO 27001 compliance

- **BI-050** Expresses: FR-022, EC-09. Verified by: VO-025.
  - **Given** metadata and criteria text that resembles shell commands or expressions
  - **When** it is read, validated and rewritten
  - **Then** it is kept verbatim as data
  - **And** nothing in it is executed

- **BI-051** Expresses: FR-028, EC-13. Verified by: VO-031.
  - **Given** PR references in a description and in commit trailers, some missing the spec line or naming a task or obligation that does not exist
  - **When** they are read
  - **Then** complete references link the PR to the feature
  - **And** each other reference is reported as invalid and the PR is treated as unlinked

- **BI-052** Expresses: FR-035. Verified by: VO-042.
  - **Given** the metadata contract example
  - **When** it is validated
  - **Then** it passes and carries the below-recommendation flag, criteria version, provenance, Critical review record, superseded confirmations, role IDs, obligation scope and affected components
