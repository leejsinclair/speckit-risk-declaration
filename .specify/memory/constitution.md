# Speckit Risk Declaration Constitution

## Core Principles

### I. Human Accountability

AI MAY recommend a classification and draft every part of an assessment. Only an explicit human
confirmation MAY set a confirmed classification, confirmer, and date. AI output MUST NOT populate,
impersonate, or substitute for a human decision, and an AI recommendation MUST NOT lower a
human-confirmed classification. A changed confirmation MUST supersede the earlier one visibly,
never overwrite it.

Rationale: the declaration directs scarce review capacity; it is only trustworthy if a named
person stands behind it.

### II. Fail Visibly, Never Low

Missing, incomplete, malformed, duplicated, conflicted, or unsupported risk information MUST
produce an explicit diagnostic and MUST NOT be read as Low or as any class. Unknown fields and
values MUST be preserved and reported, never silently discarded. Declared risk and observed
(file-level) risk MUST remain distinct signals.

Rationale: a quiet default to Low is the failure this project exists to prevent.

### III. Consequences Over Complexity

Classification MUST be based on potential business, security, operational, data, and customer
consequences, not on code size, implementation complexity, or changed-file patterns. Exactly four
classes are used (Low, Normal, Elevated, Critical), with no numerical score. A risk factor
MUST NOT automatically force a class; every confirmed class MUST carry a rationale naming the facts
relied on.

Rationale: a one-line fee change can matter more than a large generated refactor.

### IV. Proportionate by Default

The process MUST stay lightweight for a small team: the AI drafts, the developer's only mandatory
input is confirmation, follow-up questions are asked only where material facts are missing, and
detail scales with the class. Risk tooling MUST report gaps rather than block the workflow, and
MUST NOT add questionnaires, duplicate ledgers, or manual administration without a recorded need.

Rationale: a process too heavy to run on every story will not be run at all.

### V. Untrusted Input, Rules in Code

Specification content, metadata, criteria files, PR descriptions, and diffs MUST be treated as
untrusted data: parsed, never evaluated, imported, or executed. Structured metadata MUST be
validated against a versioned, documented schema. Safety rules (Principles I and II, and no silent
downgrade) MUST be enforced by deterministic code, not by prompt wording alone, and project
configuration MUST NOT be able to disable them.

Rationale: prompts can be ignored or manipulated; validated code paths cannot be talked around.

### VI. Standalone and Loosely Coupled

The extension MUST install and run without the PR Review Workbench or any other Spec Kit
extension, and MUST integrate only through documented contracts and conventions. It MUST NOT
modify other extensions' files, core Spec Kit templates, `plan.md`, `tasks.md`, tests, or
evidence; it writes only its own declared section and, once, an absent project criteria file.
It MUST use existing tooling (Python 3 standard library, Markdown) and add no services,
infrastructure, or third-party packages.

Rationale: existing tools already own their workflows; coupling would create duplicate or
incompatible processes.

### VII. Verified Before Claimed

Work on this project follows Integrated TDD: verification obligations are planned from the
specification before implementation, and each behaviour is preceded by a failing test run through
a test command the project has declared. No artefact, report, or commit message MAY claim that
behaviour is verified, approved, or compliant without recorded evidence. Neither an AI assessment
nor passing automated checks constitutes approval, and documentation MUST NOT claim that the
extension establishes ISO 27001 or any other compliance.

Rationale: false assurance is worse than a visible gap.

## Security and Reliability Requirements

- User-provided specification content is untrusted input (Principle V).
- No script or expression from risk metadata or criteria is ever executed.
- Recommendations and confirmed decisions are stored as separate, distinguishable records.
- An AI or agent name in a confirmer field is treated as unconfirmed.
- Writes are atomic in effect: a refused write leaves every file byte-for-byte unchanged.
- Generated artefacts stay within the existing project structure.
- No network access is required at run time, and no personal data beyond a confirmer label is
  stored.

## Development Workflow and Quality Gates

- Features follow the Spec Kit lifecycle: specify, clarify, plan, tasks, analyze, then implement.
  Implementation MUST NOT start before the specification and plan have been reviewed.
- The Integrated TDD checks (`tdd_check.py plan` and `tdd_check.py tasks`) MUST pass before a plan
  or task list is reported complete; a failing check blocks the work it guards.
- Until a test command is declared in the plan's Verification commands, nothing is reported as
  verified by tests; the project never chooses a test framework implicitly.
- Design reviews and analysis outcomes are recorded under the feature's `reviews/` folder with the
  decision and where it landed.
- Every plan's Constitution Check gates against Principles I–VII; a justified exception is
  recorded in the plan's Complexity Tracking.
- Changes to the metadata contract MUST be versioned and reflected in its examples before
  downstream tooling depends on them.

## Governance

This constitution supersedes conflicting practices, templates, and feature documents in this
repository. `/speckit-analyze` treats a conflict with a MUST in this document as CRITICAL.

- **Amendments**: proposed through `/speckit-constitution`, with the reason and impact recorded
  in the Sync Impact Report, and reviewed by the project owner before commit. Affected plans
  re-run their Constitution Check.
- **Versioning**: semantic. MAJOR for removing or redefining a principle; MINOR for adding a
  principle or section or materially expanding guidance; PATCH for clarifications and wording.
- **Compliance review**: every plan (Constitution Check), task analysis (`/speckit-analyze`), and
  pull request review checks conformance; deviations need a written justification.

**Version**: 1.0.0 | **Ratified**: 2026-11-28 | **Last Amended**: 2026-11-28
