# Contract: Project Risk Criteria File

Status: Draft, format version 1.
Traces to: spec FR-023–FR-027, FR-029, US5, US6-AS2; plan research R-5.

## Location and ownership

`.specify/memory/risk-criteria.md` in the host project. The project owns it and keeps it under version control. The extension creates it once, from built-in defaults, when it is absent, and never modifies, overwrites, or deletes it afterwards, including during extension install, update, or removal (FR-024, SC-012).

## Structure

Markdown. The parser reads only the four `##` sections below, each as the first Markdown table under its heading. Headings and column names are matched exactly (case-insensitive). Prose anywhere in the file is ignored by the parser and is for people. Field names for each column are in [data-model.md](../data-model.md#project-risk-criteria).

### Built-in defaults

The file the extension creates when none exists is exactly this, with the creation date in the decision log. Class definitions and default obligations come from `setup.md` (§4, §7). No factor rule has a minimum class by default, because a factor does not determine the class (setup.md §4, FR-005); a project adds minimums as its own decisions (see the [examples](../examples/risk-assessment-examples.md)).

````markdown
# Risk Criteria

Format: 1

## Classes

| Class | Definition |
|-------|------------|
| Low | Limited consequences; straightforward to detect and reverse. |
| Normal | Typical product or technical change with manageable consequences. |
| Elevated | Significant consequences affecting important functionality, data, security or operations. |
| Critical | Potential for substantial financial, regulatory, security, data or business harm. |

## Factor rules

| Factor | Minimum class | Default obligations | Roles |
|--------|---------------|---------------------|-------|
| financial_calculation | | Known-value regression tests; boundary tests; rounding tests; independent methodology review | tech-lead, domain-finance |
| sensitive_information | | Data exposure tests; logging review; access-control verification | security, data-owner |
| authentication_authorization | | Authentication and session tests; negative access tests; privilege escalation tests; role and permission matrix; cross-user access tests | security |
| data_lifecycle | | Backup and recovery verification; deletion scope tests; retention policy checks; migration testing; rollback or recovery strategy; data integrity validation | data-owner, tech-lead |
| external_integration | | Contract tests; failure handling tests; timeout and retry tests | tech-lead, operations |
| infrastructure_operations | | Configuration review; deployment validation; rollback verification | operations |
| security_trust_boundary | | | security |
| regulatory_obligation | | | tech-lead |
| architecture_change | | | tech-lead |
| availability_resilience | | | operations |
| customer_harm | | | tech-lead |

## Roles

| Role ID | Description |
|---------|-------------|
| tech-lead | Technical lead for the affected area |
| security | Security reviewer |
| domain-finance | Finance domain expert |
| data-owner | Owner of the affected data |
| operations | On-call or operations representative |

## Decision log

| Date | Change | Rationale | Decided by |
|------|--------|-----------|------------|
| 2026-11-28 | Created from extension defaults | Initial criteria | speckit.risk.assess (defaults) |
````

An empty Default obligations cell means the AI drafts obligations from the spec. With these defaults and no project edits, `recommendation.highest_factor_minimum` is always `null`.

### Column rules

| Section | Column | Rule |
|---------|--------|------|
| Classes | Class | Exactly `Low`, `Normal`, `Elevated`, `Critical`. A missing class falls back to the built-in definition. |
| Factor rules | Factor | A documented risk dimension value (see [data-model.md](../data-model.md)) or a project-specific value, which is preserved and reported as unknown to the defaults. |
| Factor rules | Minimum class | Empty or one of the four classes. A minimum is guidance to the AI and the threshold for `below_recommendation`; it never forces or blocks a confirmation (FR-005). |
| Factor rules | Default obligations | `;`-separated text. The AI may draft these as obligations; they are not mandatory unless the AI or developer marks them so. |
| Factor rules | Roles | `,`-separated role IDs that must exist in Roles; unknown IDs produce a warning. |
| Roles | Role ID | `[a-z][a-z0-9-]*`, unique. No column maps a role to a person (FR-029). |
| Decision log | Date | ISO 8601. The latest date is the `criteria_version` recorded by each assessment (FR-026). |
| Decision log | Decided by | A person or group label. The initial entry names the extension defaults. |

## What the file cannot do

The criteria guide the AI recommendation. They cannot change the safety rules (FR-025, SC-013):

- A missing, incomplete, or invalid assessment is never Low.
- Only a human confirms a classification.
- A confirmed class is never silently lowered.
- Declared and observed risk stay separate.

There is no section or column that controls any of these. Unrecognised sections, columns, and values, and any table row that cannot be parsed, produce a visible `criteria_invalid_part` warning and are ignored; the built-in default is used for that part only, and the assessment says so (FR-027). A missing or unreadable file produces `criteria_unreadable`, after which the extension creates the file only if it is absent (never if it is unreadable) and uses built-in defaults, recorded as `criteria_version: "built-in defaults"`.

## Changing the criteria

Edit the tables and add a decision-log row in the same commit. Existing confirmed assessments keep the `criteria_version` they were assessed against and are not reopened (FR-026); re-run the assessment to apply new criteria to a feature.
