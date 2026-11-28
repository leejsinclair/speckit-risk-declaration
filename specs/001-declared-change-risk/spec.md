# Feature Specification: Declared Change Risk Assessment

**Feature Branch**: `001-declared-change-risk`

**Created**: 2026-11-28

**Status**: Draft

**Input**: User description: "001" — Declared Change Risk Assessment extension, as described in `setup.md`

## Summary

A standalone Spec Kit extension helps a developer declare the potential consequences of a change before implementation. It records an AI recommendation separately from a human-confirmed classification, derives proportionate verification obligations, and reports whether the existing plan and tasks visibly account for those obligations. The assessment complements, but does not reproduce, post-implementation file-level ("observed") risk analysis.

## Clarifications

- **Trigger**: The initial assessment runs after `/speckit-clarify` and before `/speckit-plan` (optional `before_plan` hook or direct invocation). A re-check runs after `/speckit-tasks` (optional `after_tasks` hook or direct invocation).
- **Artifact writes**: The assessment may update only the declared-risk section in `spec.md`, plus create `.specify/memory/risk-criteria.md` once if it is absent. It must not edit `plan.md` or `tasks.md`; it reports gaps for the developer to resolve.
- **Human confirmation**: An AI recommendation is never a confirmed decision. If the developer does not explicitly confirm, the assessment remains incomplete and has no confirmed classification.
- **Integration**: PR Review Workbench, Integrated TDD, C4 Model, and Know Your Spec are optional consumers/integrations. None is a dependency.

### Session 2026-11-28

- Q: When should a developer run the declared risk assessment in the Spec Kit workflow? → A: Assess after Clarify and before Plan, so obligations shape the plan and the TDD Verification Plan. A re-check after tasks reports obligation gaps and new risk facts introduced by the plan or tasks; it may recommend raising, never lowering, the classification, and a human must confirm any change. (Rejected: after tasks only, which builds the plan without knowing the risk and forces plan/tasks rework.)
- Q: How should `/speckit-plan` make sure each mandatory risk obligation (`RVO-nnn`) is reflected in the TDD Verification Plan? → A: By convention only. The planner may cite RVO IDs in Verification Plan rows and tasks; the post-tasks re-check reports any mandatory RVO that is not cited. The extension adds no plan-template layer and does not change Integrated TDD. (Rejected: a plan-template coverage table, which is more machinery than a small team needs; native TDD changes, which would couple the two extensions.)
- Q: For Elevated or Critical changes, can the developer who wrote the spec confirm the classification on their own, or does someone else have to confirm it? → A: The developer confirms on their own; no second-person sign-off is required and confirmation never blocks the workflow. For Critical, the developer must review each failure scenario and mandatory obligation, and the confirmation records that review. A confirmed class lower than the AI recommendation needs a rationale and is visibly flagged, not blocked. (Refined by the cross-artifact analysis below: the flag also applies below a project factor minimum, and a missing rationale leaves the assessment incomplete.)
- Q: If someone edits the spec after the risk classification was confirmed, and nobody re-runs the assessment, should tools be told the confirmation may be out of date? → A: No. There is no automatic staleness detection; the developer re-runs the assessment (normally the post-tasks re-check) when the spec changes. (Rejected: a content fingerprint, which adds noise and machinery for little gain at this team size.) (Narrowed by Fix 5 below: the extension still detects nothing, but consumers derive a non-blocking "possibly stale" signal from the PR diff.)
- Q: For a change confirmed as Low, how much of the assessment must the developer fill in? → A: None, for any class. The AI drafts every section, at a level of detail proportionate to the class. The developer may adjust any of it at their discretion but is not required to; their only mandatory input is confirming the classification. The developer writes their own rationale only when they confirm a class lower than the AI recommendation.
- Q: Should the criteria for classifying Low through Critical be fixed by the extension or adjustable per project? → A: Adjustable per project. The host project keeps its own classification criteria and a decision log of changes to them in a single version-controlled file, `.specify/memory/risk-criteria.md`, created from the extension's defaults on first use and never overwritten by the extension. Criteria guide the AI recommendation; they cannot change the safety rules (missing ≠ Low, human confirmation, no silent downgrade, declared and observed risk kept separate).
- Q: How does review tooling know which spec, tasks, and obligations a pull request implements? → A: Through a documented PR reference in the PR description or commit trailers: `Spec: specs/<feature-dir>`, `Implements: T012, T013`, `Addresses: RVO-002`. The re-check offers a ready-to-paste reference block. A PR with no valid reference is "unlinked" and is never fast-laned. (Source: PR-routing review, fix 1.)
- Q: How are required reviewers expressed so a router can act on them? → A: As role IDs from a role vocabulary in `.specify/memory/risk-criteria.md`, which also holds factor-to-role rules. `required_review` uses only those IDs; unknown IDs are validation warnings. Mapping roles to people stays outside the extension. (Fix 2.)
- Q: Should the re-check record which files each obligation is expected to touch? → A: Yes, as a derived, read-only obligation scope: each RVO → the task IDs that cite it → the file paths named in those tasks. Obligations with no citing task or no paths are recorded as `unmapped`, never omitted. Scope is declared expectation, not classification, and never lowers a class. (Fix 3.)
- Q: Does every pull request for a feature inherit the feature's classification? → A: No. The feature class is the declared floor for a PR that is unlinked or addresses a mandatory RVO. A linked PR that addresses no mandatory RVO has a floor of Normal when the feature is Elevated or Critical, and the feature class otherwise. Observed risk can always raise a PR's class. (Fix 4.)
- Q: Without a fingerprint, how do consumers learn a declaration may be out of date? → A: Consumer-side: when a PR changes `spec.md` outside the `## Declared Change Risk` section without a new confirmation, consumers mark declared risk "possibly stale" — a non-blocking warning; the declared floor still applies. The extension itself still performs no staleness detection. (Fix 5.)
- Q: How should routing treat incomplete, missing, malformed, unlinked, or below-recommendation declarations? → A: Incomplete, missing, malformed, and unlinked go to a triage route and are never fast-laned. A below-recommendation confirmation is routed one class higher than confirmed (capped at the higher of the AI recommendation and any applicable factor minimum) for routing only; the recorded class is unchanged. The contract documents these rules; the Workbench applies them. (Fix 6.)
- Q: Must the metadata contract match this spec before downstream tooling is built? → A: Yes. The contract must carry every field the spec requires (below-recommendation flag, criteria version, content provenance, Critical review record, superseded confirmations, role IDs, obligation scope, affected components) plus the PR reference format and routing guidance. (Fix 7.)
- Q: Should the assessment record which parts of the system a change affects? → A: Optionally, as `affected_components`: AI-drafted from the spec and plan, using C4 element IDs when the C4 Model extension is present and free labels otherwise, marked as declared and unverified. It never drives the classification. (Review addition.)
- Q: Does the below-recommendation flag apply only below the AI recommendation, or also below a project factor minimum, and how high does routing raise such a PR? → A: Both. The flag is set when the confirmed class is lower than the AI recommendation or lower than the minimum class of any applicable project factor rule. Routing raises the PR one class above the confirmed class, capped at the higher of the AI recommendation and that minimum. (Cross-artifact analysis I1; aligns FR-011a and FR-033 with US5-AS3 and the data model.)
- Q: If the developer confirms a class below the recommendation or a factor minimum but gives no rationale, what is saved? → A: The assessment is saved as incomplete, with the AI recommendation and drafted content kept and every decision field empty, and the developer is told a rationale is needed to confirm that class. The workflow is not blocked and nothing is ever recorded as Low. (Cross-artifact analysis A1.)
- Q: When a re-check recommends a class higher than the one already confirmed, what happens to the confirmation before the developer reconfirms? → A: It stays confirmed with the class and below-recommendation flag unchanged, and validation warns that a higher recommendation awaits confirmation. The below-recommendation rule applies when the developer confirms. Routing is not raised until the developer acts. (Raised during implementation.)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Confirm a proportionate risk declaration (Priority: P1)

After the specification has been clarified and before planning, a developer invokes the assessment. The extension reviews the latest specification, identifies material risk factors, asks only focused questions where material facts are missing, drafts the whole assessment, recommends one of Low, Normal, Elevated, or Critical with rationale, and asks the developer to confirm or change the classification. The developer may adjust the draft but does not have to. A developer who cannot complete the assessment can leave it explicitly incomplete.

**Why this priority**: A human-confirmed declaration before implementation directs scrutiny without presenting AI judgment as approval.

**Independent Test**: Assess a normal feature and a high-consequence feature. Confirm that the AI recommendation is distinct from the decision, the developer can confirm a different class, and declining confirmation leaves the assessment incomplete rather than Low.

**Acceptance Scenarios**:

1. **Given** a specification with material risk information, **When** the command runs, **Then** it recommends a classification with rationale and identifies the facts supporting it.
2. **Given** material information is missing, **When** the command runs, **Then** it asks only questions needed to resolve that information.
3. **Given** a recommendation is presented, **When** the developer explicitly confirms a classification, **Then** the artifact records that class, confirmer, and date separately from the AI recommendation.
4. **Given** a recommendation is presented, **When** the developer declines, skips, or cannot complete confirmation, **Then** the artifact is marked incomplete and contains no confirmed classification.
5. **Given** a recommendation is presented, **When** the developer confirms a class different from the AI recommendation, **Then** both values and the human rationale remain distinguishable.
6. **Given** a previously confirmed assessment, **When** the command runs again and the AI recommends a lower class, **Then** the confirmed class is retained unless the developer explicitly confirms a change, and the earlier confirmation is visibly superseded rather than silently overwritten.
7. **Given** a Critical recommendation or classification, **When** the developer confirms, **Then** they are shown each failure scenario and mandatory obligation, the confirmation records that they reviewed them, and no second-person sign-off is requested.
8. **Given** the developer confirms a class lower than the AI recommendation, **When** the assessment is saved, **Then** a rationale is required and the record is flagged as below recommendation; the workflow is not blocked.

---

### User Story 2 - See verification obligations and task gaps (Priority: P1)

During the initial assessment, a developer sees potential failure scenarios, their consequences, and specific verification obligations labelled mandatory or recommended, in time for planning to account for them. After tasks are generated, the developer re-runs the command as a re-check: it compares obligations with the plan and task list, reports gaps, flags new risk facts the plan or tasks introduced, and leaves those files unchanged.

**Why this priority**: A classification without a practical verification response is not actionable; producing obligations before planning avoids plan/task rework, and visible gaps prevent a declaration from being mistaken for completed verification.

**Independent Test**: Re-check a feature with an independent-review obligation and a boundary-test obligation, where only the latter is represented in the existing plan/tasks and the plan adds a data migration not mentioned in the spec. Confirm that the re-check reports the missing review task, flags the migration as a new risk fact with a recommendation to raise the classification, and changes only the risk section in `spec.md`.

**Acceptance Scenarios**:

1. **Given** risk factors are identified, **When** obligations are produced, **Then** each has a stable ID, verification description, and mandatory/recommended designation.
2. **Given** an obligation requires human judgment, **When** it is recorded, **Then** it is explicitly identified as manual or independent review rather than implied to be automated.
3. **Given** an obligation is not visibly represented in the existing plan or tasks, **When** the re-check reports alignment, **Then** it is listed as a gap and never reported as satisfied.
4. **Given** any project state, **When** the assessment or re-check runs, **Then** it does not modify `plan.md`, `tasks.md`, test evidence, the project criteria file, or other project files (it may only create the criteria file when absent).
5. **Given** the plan or task list cannot be read during a re-check, **When** alignment is reported, **Then** it is reported as unavailable, not clear.
6. **Given** the plan or tasks introduce a risk fact absent from the confirmed assessment (for example a migration, new external dependency, or trust-boundary change), **When** the re-check runs, **Then** it names the fact and may recommend a higher classification, which takes effect only on explicit human confirmation.
7. **Given** a confirmed assessment, **When** the re-check runs, **Then** it never recommends or applies a lower classification.
8. **Given** recommended obligations, **When** the developer adds, removes, or edits obligations, **Then** the recorded set reflects the developer's decision and identifies which obligations were human-added or human-removed.
9. **Given** an AI-drafted assessment, **When** the developer confirms the classification without editing anything, **Then** the assessment is complete and records the content as AI-drafted and accepted by the developer.

---

### User Story 3 - Preserve a discoverable, machine-readable assessment (Priority: P1)

The assessment is stored with the feature specification in a stable section containing both a human-readable summary and a versioned machine-readable block. Downstream tooling can distinguish confirmed, incomplete, malformed, and unsupported-version data without depending on the extension.

**Why this priority**: The declaration must survive implementation and be discoverable by review tooling while remaining readable to developers.

**Independent Test**: Validate confirmed and incomplete examples, malformed data, unknown fields, and an unsupported schema version. Confirm that invalid or absent data is reported explicitly and never interpreted as Low.

**Acceptance Scenarios**:

1. **Given** a valid assessment, **When** it is saved, **Then** it is stored under the exact `## Declared Change Risk` heading in `spec.md`, in the documented versioned format.
2. **Given** the section is absent, malformed, duplicated, or uses an unsupported schema version, **When** it is validated, **Then** the validator reports the precise problem and does not infer a class.
3. **Given** unknown fields or risk-factor values exist, **When** the assessment is validated or rewritten, **Then** they are preserved in the source artifact and named in validation output.
4. **Given** a downstream consumer reads the assessment, **When** it presents risk, **Then** declared risk remains distinct from observed file-level risk.

---

### User Story 4 - Integrate without coupling (Priority: P2)

The extension works by itself. If other tooling is installed, developers can use the existing TDD verification workflow, architecture artifacts, comprehension checks, and Workbench discovery without creating duplicate ledgers or hard dependencies.

**Why this priority**: Existing tooling already owns related workflows; loose integration avoids incompatible or redundant processes.

**Independent Test**: Install and invoke the extension in a project without the Workbench or other Spec Kit extensions. Separately inspect the documented mappings for a project using Integrated TDD.

**Acceptance Scenarios**:

1. **Given** no downstream extension is installed, **When** risk assessment runs, **Then** all core behavior remains available.
2. **Given** Integrated TDD is installed, **When** obligations are produced, **Then** they can be related to its existing Verification Plan and VO tasks, while its evidence remains the source of execution status.
3. **Given** a material architecture impact is identified, **When** the assessment is recorded, **Then** it may reference existing C4 artifacts but does not require diagrams for every change.
4. **Given** Know Your Spec is installed, **When** the assessment runs, **Then** its comprehension workflow remains unchanged unless a user chooses to include the risk rationale.

---

### User Story 5 - Tailor classification criteria to the project (Priority: P2)

A team lead adjusts what Low, Normal, Elevated, and Critical mean for their project — for example, that any change to fee calculation is at least Elevated — and records why in a decision log kept in the same file. Later assessments in that project use the adjusted criteria and record which version they used.

**Why this priority**: A single built-in definition of "Critical" will not fit every product; per-project criteria with recorded decisions keep classifications consistent within a project and explain them to auditors and new team members.

**Independent Test**: In a project with no criteria file, run the assessment and confirm the default criteria file is created and used. Add a factor rule raising fee-calculation changes to at least Elevated with a decision-log entry, then assess a small fee-calculation change and confirm the recommendation is at least Elevated, cites the rule, and records the criteria version.

**Acceptance Scenarios**:

1. **Given** no project criteria file exists, **When** the assessment first runs, **Then** the file is created from the extension's defaults with an initial decision-log entry, and the assessment says it used default criteria.
2. **Given** project criteria exist, **When** the AI recommends a classification, **Then** the rationale cites the project criteria it relied on.
3. **Given** a project criterion sets a minimum class for a factor, **When** the developer confirms a lower class, **Then** a rationale is required and the record is flagged as below recommendation (FR-011a).
4. **Given** every assessment, **When** it is saved, **Then** it records the criteria version (or "built-in defaults") it was assessed against.
5. **Given** the extension is updated, **When** the update completes, **Then** the project criteria file is unchanged.
6. **Given** the criteria file is malformed or attempts to disable a safety rule, **When** the assessment runs, **Then** it warns visibly, ignores only the invalid part, and the safety rules still apply.

---

### User Story 6 - Give review routing usable signals (Priority: P2)

A PR review router (for example the PR Review Workbench) uses the declared assessment to decide which PRs need which reviewers and which files deserve close inspection, while balancing reviewer load. The extension supplies the signals and documents how to read them; routing and people assignment stay with the consumer.

**Why this priority**: A risk declaration that cannot be joined to a PR, mapped to a reviewer, or scoped to the PR's slice of the feature either misroutes work or sends every slice of a Critical feature to the same senior reviewers.

**Independent Test**: Take a Critical feature with two PRs: one referencing a task that cites a mandatory RVO, one referencing only documentation tasks. Confirm from the contract and metadata alone that the first has a Critical floor, the second a Normal floor, both carry role IDs, the first's RVO maps to file paths, and a third PR with no reference is unlinked and routed to triage.

**Acceptance Scenarios**:

1. **Given** a completed re-check, **When** the developer opens a PR, **Then** a ready-to-paste PR reference block (spec, task IDs, RVO IDs) is available from the re-check output.
2. **Given** project criteria define roles, **When** the assessment drafts required review, **Then** it uses only defined role IDs and reports any unknown ID as a warning.
3. **Given** tasks cite an RVO and name file paths, **When** the re-check runs, **Then** the RVO's obligation scope lists those task IDs and paths; an RVO with no citing task or no paths is recorded as `unmapped`.
4. **Given** a Critical feature, **When** a linked PR addresses no mandatory RVO, **Then** the contract gives its declared floor as Normal; **When** a PR is unlinked or addresses a mandatory RVO, **Then** the floor is Critical.
5. **Given** a PR changes `spec.md` outside the risk section without a new confirmation, **When** a consumer reads the declaration, **Then** the contract directs it to show "possibly stale" without lowering the floor.
6. **Given** a declaration is incomplete, missing, malformed, unlinked, or below recommendation, **When** a consumer routes the PR, **Then** the contract's routing guidance applies and none of these is fast-laned on declared risk alone.

---

### Edge Cases

- EC-01: The specification describes a change with no material risk factors: the AI may recommend Low, but Low still requires explicit human confirmation; the AI drafts a brief rationale.
- EC-02: The developer closes or abandons the session mid-assessment: anything recorded is marked incomplete; no confirmed class is written.
- EC-03: The confirmer field is left empty or filled with an AI/agent name: the assessment is treated as unconfirmed.
- EC-04: A Critical confirmation lacks the record that failure scenarios and mandatory obligations were reviewed: the assessment is treated as incomplete, not as a lower class.
- EC-05: The specification changes materially after confirmation: the extension does not detect this automatically; consumers may flag "possibly stale" from the PR diff (FR-032). When the developer re-runs the assessment or re-check, it shows the prior confirmed class alongside the new recommendation and requires fresh confirmation to change it.
- EC-06: Two `## Declared Change Risk` sections, or two machine-readable blocks, exist in one `spec.md`: reported as ambiguous; neither is trusted.
- EC-07: The human-readable summary and the machine-readable block disagree: reported as a validation error; consumers rely on the machine-readable block and surface the conflict.
- EC-08: An obligation ID appears in tasks but no longer exists in the assessment: reported as an orphaned reference, not a gap.
- EC-09: Metadata contains text that resembles commands or expressions: treated purely as data and never executed.
- EC-10: `plan.md` or `tasks.md` does not exist yet (the normal case for the initial assessment): assessment proceeds; alignment is reported as not yet applicable.
- EC-11: The re-check runs on a feature with no declared assessment: declared risk is reported as missing and the developer is offered the initial assessment; no class is inferred.
- EC-12: Two branches edit the `## Declared Change Risk` section concurrently and both merge: duplicate blocks or leftover conflict markers are validated as ambiguous or malformed, neither version is trusted, and the developer is told to re-run the assessment.
- EC-13: A PR references a task or RVO ID that does not exist in the feature: the reference is reported as invalid and the PR is treated as unlinked for routing.
- EC-14: A task cites an RVO but names no file path: the RVO's scope lists the task with paths `unmapped`.
- EC-15: `required_review` names a role ID not defined in the project criteria: the ID is preserved and reported as unknown; consumers route it to triage rather than dropping it.
- EC-16: The initial assessment is skipped and first run after tasks: it performs a full assessment and the re-check together, and reports that obligations were not available when the plan was written.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The extension MUST provide a `speckit.risk.assess` command with an optional `before_plan` hook prompting the initial assessment and an optional `after_tasks` hook prompting the re-check. The command MUST also be invocable manually at either point.
- **FR-002**: The command MUST resolve and read the active feature's latest `spec.md`; during a re-check it MUST also read `plan.md` and `tasks.md`. If inputs are unavailable, it MUST explain which are missing and avoid claiming alignment.
- **FR-003**: The command MUST assess potential consequences, not code size, implementation complexity, or observed changed-file patterns.
- **FR-004**: The command MUST use the four classifications Low, Normal, Elevated, and Critical, without a numerical score.
- **FR-005**: The command MUST consider all documented risk dimensions and allow multiple applicable factors. A factor MUST NOT automatically force a classification.
- **FR-006**: The command MUST ask follow-up questions only where material information is missing, and MUST NOT require answers to every risk question for every change.
- **FR-007**: The command MUST present an AI recommendation and rationale separately from the human decision.
- **FR-008**: Only explicit human confirmation MAY populate the confirmed classification, confirmer, and confirmation date. The command MUST NOT fabricate a confirmer or treat AI output as confirmation.
- **FR-009**: If confirmation or required material information is unavailable, the artifact MUST be incomplete, with no confirmed classification. Incompleteness MUST NOT be interpreted as Low.
- **FR-010**: Re-running the assessment MUST NOT lower or replace a human-confirmed classification without fresh explicit human confirmation; any superseded confirmation MUST remain visible.
- **FR-011**: Every confirmed classification MUST carry a rationale. The AI-drafted rationale suffices when the developer confirms the recommended class; a developer-written rationale is required only when the confirmed class is lower than the AI recommendation (FR-011a).
- **FR-011a**: The developer MAY confirm any classification without a second person's sign-off, and confirmation MUST NOT block the workflow. A Critical confirmation MUST record that the developer reviewed each failure scenario and mandatory obligation. A confirmed class lower than the AI recommendation, or lower than the minimum class of an applicable project factor rule (FR-023), MUST carry a developer-written rationale and a below-recommendation flag that consumers can read. Without that rationale the assessment MUST be saved as incomplete (FR-009) and the developer told why; the workflow MUST NOT be blocked. Independent approval, where needed, is expressed as Required Review obligations, not as a confirmation gate.
- **FR-012**: The AI MUST draft every section — business impact, potential failure scenarios and consequences, risk factors, verification obligations, required review, and residual risk — at a level of detail proportionate to the class (brief for Low), marking unknown or not-applicable values explicitly. The developer MUST NOT be required to write or edit any section; confirmation is their only mandatory input.
- **FR-012a**: The artifact MUST distinguish AI-drafted content accepted at confirmation from content the developer edited, added, or removed.
- **FR-013**: Verification obligations MUST distinguish mandatory from recommended and identify automated, manual, or independent-review verification where applicable. Developers MAY add, remove, or modify obligations before confirming. Required review MUST be expressed as role IDs (FR-029).
- **FR-014**: The re-check MUST compare obligation IDs with the existing plan and task list, report explicit gaps, and MUST NOT edit either file or claim that a gap is satisfied.
- **FR-014a**: The re-check MUST identify risk facts introduced by the plan or tasks that the confirmed assessment does not cover, and MAY recommend a higher classification. Any change requires explicit human confirmation; the re-check MUST NOT recommend or apply a lower classification.
- **FR-015**: The command MUST write only the declared-risk section in `spec.md`, apart from creating the project criteria file when absent (FR-024). It MUST preserve unrelated specification content.
- **FR-016**: The machine-readable contract MUST be versioned and validated. Malformed, duplicated, unknown, and unsupported metadata MUST produce explicit diagnostics; unknown data MUST NOT be silently discarded.
- **FR-017**: A consumer MUST be able to locate the artifact through the exact heading and the documented block format without requiring this extension to be installed.
- **FR-018**: Workbench integration MUST preserve declared and observed risk as distinct signals. Any combined PR class MUST be at least the higher of observed risk and the PR's declared floor (FR-031), and missing declared risk MUST remain visible as missing.
- **FR-019**: Integrated TDD integration MUST reuse its Verification Plan, VO labels, and evidence lifecycle; obligations from the initial assessment MUST be recorded in `spec.md` before `/speckit-plan` runs, so the planner can cite their RVO IDs in Verification Plan rows and tasks. Citation is a convention: the extension MUST NOT add a plan-template layer, change Integrated TDD, or create a parallel verification-status or evidence ledger. The re-check MUST report every mandatory RVO not cited in the plan or tasks.
- **FR-020**: C4 Model and Know Your Spec integrations MUST remain optional and conditional.
- **FR-021**: Documentation MUST state that the extension supports security risk-management practices but does not establish ISO 27001 compliance.
- **FR-022**: The extension MUST NOT execute scripts or expressions found in metadata or in the project criteria file.
- **FR-023**: The extension MUST read classification criteria from a project-owned, version-controlled file at `.specify/memory/risk-criteria.md`. The file holds class definitions, optional per-factor guidance (including minimum classes), optional default obligations per factor, and a dated decision log recording each change, its rationale, and who decided.
- **FR-024**: If the criteria file is absent, the extension MUST create it from its built-in defaults with an initial decision-log entry, and MUST NOT overwrite or modify it afterwards, including during extension updates.
- **FR-025**: The AI recommendation MUST apply the project criteria and cite the criteria it relied on. Criteria are guidance to the AI and MUST NOT be able to disable the safety rules: missing or incomplete risk is never Low, only a human confirms, a confirmed class is never silently lowered, and declared and observed risk stay separate.
- **FR-026**: Every assessment MUST record the criteria version it used (the date of the latest decision-log entry, or "built-in defaults"). Changing the criteria MUST NOT alter or reopen existing confirmed assessments.
- **FR-027**: A missing, unreadable, or malformed criteria file MUST produce a visible warning; the extension falls back to built-in defaults only for the parts it cannot use and says so in the assessment.
- **FR-028**: The contract MUST define a PR reference format — `Spec: specs/<feature-dir>`, `Implements: Tnnn[, Tnnn…]`, `Addresses: RVO-nnn[, RVO-nnn…]` — readable from a PR description or commit trailers. The re-check MUST output a ready-to-paste reference block. A PR without a valid reference, or whose IDs do not exist in the feature, is unlinked.
- **FR-029**: The project criteria file MUST hold a role vocabulary (role IDs with a short description) and MAY hold factor-to-role rules. `required_review` MUST list role IDs only; unknown IDs MUST be preserved and reported. The extension MUST NOT map roles to named people.
- **FR-030**: The re-check MUST record, inside the declared-risk section, a derived obligation scope: for each RVO, the task IDs citing it and the file paths named in those tasks, read without modifying `tasks.md`. An RVO with no citing task or no named path MUST be recorded as `unmapped`. Obligation scope MUST NOT influence the classification.
- **FR-031**: The contract MUST define a PR's declared floor: the feature's confirmed class when the PR is unlinked or addresses at least one mandatory RVO; otherwise Normal when the feature is Elevated or Critical, and the feature class when it is Low or Normal.
- **FR-032**: The contract MUST direct consumers to mark declared risk "possibly stale" when a PR changes `spec.md` outside the `## Declared Change Risk` section without a new confirmation. The warning MUST NOT lower the declared floor or block the PR.
- **FR-033**: The contract MUST document routing guidance: incomplete, missing, malformed, and unlinked declarations go to a triage route and MUST NOT be fast-laned on declared risk; a below-recommendation confirmation is routed one class higher than confirmed, capped at the higher of the AI recommendation and the highest applicable factor minimum, without changing the recorded class.
- **FR-034**: The assessment MAY record `affected_components`, AI-drafted from the spec and plan, using C4 element IDs when the C4 Model extension is present and free labels otherwise, marked declared and unverified. It MUST NOT drive the classification.
- **FR-035**: The metadata contract MUST include every field this specification requires — below-recommendation flag, criteria version, content provenance, Critical review record, superseded confirmations, role IDs, obligation scope, and affected components — and MUST be updated before downstream routing tooling is built against it.

### Risk Dimensions

The assessment considers financial calculations or reporting; sensitive or personal information; authentication and authorization; data changes, deletion, retention, or migration; external integrations; infrastructure and operations; security controls and trust boundaries; regulatory, contractual, or audit obligations; significant architecture changes; availability and resilience; and customer-facing outcomes that could cause material harm.

### Key Entities

- **Declared Risk Assessment**: The record stored in a feature's `spec.md`. Has a status (confirmed or incomplete), schema version, risk factors, business impact, failure scenarios, obligations, required review, and residual risk.
- **AI Recommendation**: The suggested classification, rationale, and drafted assessment content. Always kept separate from, and never substituting for, the human decision.
- **Human Confirmation**: The confirmed classification, confirmer label, date, rationale, a below-recommendation flag, and (for Critical) a record that failure scenarios and mandatory obligations were reviewed. Absent when the assessment is incomplete; may supersede an earlier confirmation.
- **Risk Factor**: One of the documented risk dimensions, or an unknown value preserved as-is. Many per assessment.
- **Failure Scenario**: A way the change could go wrong, with its consequence.
- **Verification Obligation**: A stable-ID requirement for evidence, marked mandatory or recommended and automated, manual, or independent review. May be related to an Integrated TDD VO.
- **Alignment Gap**: An obligation not visibly represented in the plan or tasks, or a task reference to an obligation that no longer exists.
- **Validation Diagnostic**: An explicit report of a missing, malformed, duplicated, conflicting, unknown, or unsupported element.
- **Project Risk Criteria**: The host project's class definitions, per-factor guidance and minimum classes, and default obligations. One per project; versioned by its decision log.
- **Criteria Decision Record**: A dated entry in the criteria file's decision log: what changed, why, and who decided.
- **Review Role**: A project-defined role ID (for example `tech-lead`, `domain-finance`, `security`) used in required review. Mapped to people only by consumers.
- **PR Reference**: The spec, task IDs, and RVO IDs a pull request declares it implements. Absent or invalid means unlinked.
- **Obligation Scope**: Per RVO, the citing task IDs and file paths, or `unmapped`. Derived by the re-check; declared expectation only.
- **Affected Component**: An optional declared part of the system (C4 element ID or free label) the change is expected to touch.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In behavioral checks, 100% of assessments that lack explicit human confirmation are reported incomplete and have no confirmed class.
- **SC-002**: Every confirmed classification includes a human confirmer and date; an AI recommendation alone never satisfies these fields.
- **SC-003**: Every produced obligation has a stable ID and a mandatory/recommended designation; every manual or independent-review obligation is identified as such.
- **SC-004**: Running the command leaves `plan.md` and `tasks.md` byte-for-byte unchanged.
- **SC-005**: 100% of missing, malformed, duplicate, conflicting, or unsupported metadata cases produce a visible diagnostic and none produce a Low classification.
- **SC-006**: A consumer can tell declared risk apart from observed risk and identify the declared value as absent, incomplete, or confirmed.
- **SC-007**: The extension installs and runs without the Workbench, Integrated TDD, C4 Model, or Know Your Spec.
- **SC-008**: No extension test or documentation claims that a successful assessment establishes ISO 27001 compliance.
- **SC-009**: For a change whose specification already describes its consequences, a developer completes a Low or Normal assessment with no more than 3 follow-up questions and in under 10 minutes, and can complete an assessment of any class without editing any drafted section.
- **SC-010**: In re-run checks, a lower AI recommendation never replaces a confirmed classification without explicit human confirmation.
- **SC-011**: For a feature assessed before planning, 100% of mandatory obligations are recorded in `spec.md` before the plan is generated, and the post-tasks re-check reports 100% of mandatory RVOs not cited in the plan or tasks.
- **SC-012**: 100% of assessments record the criteria version they used, and an extension update leaves the project criteria file byte-for-byte unchanged.
- **SC-013**: No content in the criteria file can make a missing or incomplete assessment read as Low, or cause a classification to be confirmed without a human.
- **SC-014**: After a re-check, 100% of RVOs have an obligation scope or an explicit `unmapped` entry, and 100% of required-review entries are defined role IDs or reported as unknown.
- **SC-015**: In contract examples covering unlinked, stale, incomplete, malformed, and below-recommendation cases, none yields a fast-lane route or a declared floor lower than FR-031 allows.
- **SC-016**: For a Critical feature delivered in several PRs, every PR that addresses no mandatory RVO has a declared floor of Normal, not Critical.

## Assumptions

- The extension uses Spec Kit's manifest command and optional `before_plan` and `after_tasks` hook conventions.
- The risk assessment is advisory in workflow placement: it reports gaps but does not block implementation or modify planning artifacts.
- A developer-provided confirmer label is acceptable evidence of who confirmed the decision; the extension does not authenticate that identity.
- Existing TDD tasks and evidence remain authoritative for whether verification was planned or performed.
- Deterministic validation needs only tooling already expected in a Spec Kit project; no third-party package or service is introduced. Language and version choices are in `plan.md`.
- The machine-readable format and schema are defined in `contracts/declared-risk-metadata.md`.
- The built-in default criteria are the four class definitions, risk dimensions, and risk-to-obligation examples in `setup.md`, with no default minimum classes (setup.md: a factor does not determine the class), plus a small default role vocabulary; the exact default content is in `contracts/risk-criteria-file.md`.
- A single criteria file with an in-file decision log is enough for a small team; separate decision-record files are not needed.
- Spec Kit task lines normally name the file paths they touch, so obligation scope can be derived without code analysis.
- Review effort is estimated by consumers from the PR diff; the declaration deliberately carries no effort or complexity estimate.
- The routing review that motivated User Story 6 and FR-028–FR-035 is recorded in `reviews/`.

## Out of Scope

- File-level or line-level classification of implementation changes.
- Automatically changing classifications based on code diffs, AI model confidence, or numerical scoring.
- Editing `plan.md`, `tasks.md`, tests, TDD evidence, or organizational risk registers.
- Authenticating the human confirmer or providing electronic signatures.
- Automatically detecting specification edits made after confirmation within the extension (no content fingerprint); consumer-side "possibly stale" detection is defined in the contract (FR-032).
- Routing PRs, assigning named reviewers, or balancing reviewer load; the extension supplies signals and the consumer decides.
- Estimating review effort or implementation complexity.
- Enforcing implementation gates or claiming organizational or ISO 27001 compliance.
- Requiring the Workbench, C4 Model, Integrated TDD, or Know Your Spec to be installed.
