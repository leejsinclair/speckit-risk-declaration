# Project purpose

You are an expert software architect and Spec Kit extension developer. Your task is to design and implement a Spec Kit extension that introduces **Declared Change Risk Assessment** into the specification workflow.

The objective is to identify the potential consequences of a change before implementation begins, establish appropriate verification obligations, and make this information available to downstream tooling such as our PR Review Workbench.

This must complement existing risk analysis rather than duplicate it.

## 1. First, inspect the existing ecosystem

Before making design decisions, inspect these repositories:

- PR Review Workbench: <https://github.com/leejsinclair/code-review-interface>
- Spec Kit C4 Model extension: <https://github.com/leejsinclair/speckit-c4Model>
- Spec Kit TDD Integrated extension: <https://github.com/leejsinclair/speckit-tdd-integrated>
- Spec Kit Know Your Spec preset: <https://github.com/leejsinclair/speckit-preset-know-your-spec>

Pay particular attention to:

### PR Review Workbench

- `specs/004-risk-review-focus/spec.md`
- `specs/004-risk-review-focus/research.md`
- `specs/006-spec-context/spec.md`

Understand its existing file-level risk classifications, deterministic risk rules, AI-assisted assessment, review overrides, evidence handling and spec discovery mechanisms.

### Existing Spec Kit extensions

Understand:

- Extension structure and conventions.
- How commands, templates, scripts and configuration are organised.
- How extensions integrate with the Spec Kit lifecycle.
- How TDD verification obligations and evidence are represented.
- How the C4 Model extension handles architectural impact.

Reuse established conventions wherever practical. Do not introduce a new framework or incompatible workflow.

## 2. The problem to solve

AI-assisted development can increase implementation throughput, but it also increases the volume of changes requiring review.

Review capacity is limited. Not every change deserves the same degree of scrutiny.

File-level analysis after implementation is useful, but it cannot fully determine the potential business consequences of a change.

For example:

- A small change to a financial calculation could have significant consequences.
- A large generated-code change may have very little direct business risk.
- A change to authentication or authorisation may expose sensitive information.
- A database migration may result in irreversible data loss.
- A change to an external integration may affect the reliability of downstream services.

We therefore need to assess risk during specification, before implementation starts.

The declared assessment should establish:

1. What could go wrong?
2. What would be the consequences?
3. How significant would those consequences be?
4. What verification is necessary?
5. Who needs to review or approve the change?

The assessment must be proportionate. A small team cannot sustain an elaborate risk-management process for every user story.

## 3. Design principles

The extension must follow these principles:

1. **Human accountability:** AI may recommend a risk classification, but a human must confirm it.
2. **Risk before implementation:** Assessment must happen during specification, not as a retrospective exercise.
3. **Consequences over complexity:** Risk is based on potential business, security, operational and data consequences, not lines of code or implementation complexity.
4. **Explicit rationale:** Every non-trivial classification must have an explanation.
5. **Actionable verification:** Risk must translate into specific verification obligations.
6. **Traceability:** The assessment and its rationale must be preserved in the specification.
7. **Downstream interoperability:** The output must be straightforward for the PR Review Workbench to discover and consume.
8. **Minimal overhead:** Avoid unnecessary questionnaires, duplicated documentation and manual administration.
9. **Fail visibly:** Missing or incomplete risk information must never be interpreted as Low risk.
10. **No false assurance:** Passing automated checks or receiving an AI assessment does not constitute approval.

## 4. Risk classification model

Use four classifications:

| Classification | Meaning |
| --- | --- |
| Low | Limited consequences; straightforward to detect and reverse. |
| Normal | Typical product or technical change with manageable consequences. |
| Elevated | Significant consequences affecting important functionality, data, security or operations. |
| Critical | Potential for substantial financial, regulatory, security, data or business harm. |

Do not introduce a numerical risk score in the initial implementation.

Risk classification should be based on the combination of:

- Likelihood of an adverse outcome.
- Severity of its consequences.
- Scope and reach of the affected functionality.
- Reversibility and ability to detect the outcome.

Do not turn this into an elaborate quantitative risk assessment. The classification is a practical engineering decision, not a formal enterprise risk calculation.

### Risk factors

Consider the following risk dimensions:

- Financial calculations, methodology or reporting.
- Sensitive, confidential or personally identifiable information.
- Authentication and authorisation.
- Data modification, deletion, retention or migration.
- External integrations and third-party dependencies.
- Infrastructure, deployment and operational configuration.
- Security controls and trust boundaries.
- Regulatory, contractual or audit obligations.
- Significant architectural changes.
- Availability, resilience and business continuity.
- Customer-facing functionality where errors could cause material harm.

Allow multiple factors to be selected.

Do not assume that selecting a factor automatically determines the final classification. For example, not every external integration change is Elevated.

## 5. Specification workflow integration

Integrate the assessment into the existing Spec Kit specification workflow.

The proposed lifecycle is:

1. Constitution
2. Specify
3. Clarify
4. Declared risk assessment
5. Plan
6. Tasks
7. Analyse
8. Implement

Investigate the actual Spec Kit lifecycle and extension conventions before deciding how to implement this. The assessment may be integrated into an existing command or implemented as a dedicated command invoked during specification.

The workflow should:

- Identify relevant risk factors from the requirements.
- Ask focused questions only where material information is missing.
- Have the AI propose an initial classification and explain its reasoning.
- Identify potential failure scenarios and their consequences.
- Recommend verification obligations.
- Identify required reviewers or independent approvals.
- Require human confirmation of the classification.
- Record the assessment in the specification.

Do not require users to answer every risk question for every story. Use conditional questions based on the change being described.

If the assessment cannot be completed, record it as incomplete. Do not default to Low.

## 6. Required specification artefact

Create a clearly identifiable section in the generated specification.

Use the following as an initial design example, adapting it to existing Spec Kit conventions:

```markdown
## Declared Change Risk

**Classification:** Critical
**Assessment Status:** Confirmed
**Confirmed By:** [Human reviewer]
**Assessment Date:** [Date]

### Risk Factors

- [x] Financial calculation or methodology
- [ ] Sensitive information
- [ ] Authentication or authorisation
- [ ] Data modification or irreversible deletion
- [ ] External integration
- [ ] Infrastructure or deployment
- [ ] Significant architectural change
- [ ] Regulatory or contractual obligation

### Business Impact

An incorrect calculation could result in inaccurate
financial analysis being presented to customers.

### Potential Failure Scenarios

- Incorrect rounding produces materially inaccurate results.
- Boundary conditions result in incorrect calculations.
- An invalid input produces a plausible but incorrect output.

### Required Verification

- Independent review of calculation methodology.
- Boundary and rounding tests.
- Regression tests against known financial examples.
- Verification of invalid and exceptional inputs.

### Required Review

- Technical lead review.
- Independent domain expert review.

### Residual Risk

[Describe any material risks that remain after verification.]
```

This is illustrative. Improve the structure where appropriate.

The artefact must be:

- Human-readable.
- Machine-readable or reliably extractable.
- Version-controlled with the specification.
- Clearly distinguishable from AI-generated recommendations.
- Easy for the PR Review Workbench to locate.

Consider whether a structured YAML or JSON block embedded in the Markdown specification is appropriate. Prefer the simplest robust solution that fits the existing repository architecture.P

If using structured metadata, define and document a stable schema.

## 7. Risk and verification obligations

The extension must translate risk into specific verification obligations.

Examples:

| Risk area | Potential verification obligations |
| --- | --- |
| Financial calculations | Known-value regression tests, boundary tests, rounding tests, independent methodology review |
| Authentication | Authentication and session tests, negative access tests, privilege escalation tests |
| Authorisation | Role and permission matrix, cross-user access tests, unauthorised operation tests |
| Data deletion | Backup and recovery verification, deletion scope tests, retention policy checks |
| Database migration | Migration testing, rollback or recovery strategy, data integrity validation |
| External integration | Contract tests, failure handling, timeout and retry tests |
| Infrastructure | Configuration review, deployment validation, rollback verification |
| Sensitive information | Data exposure tests, logging review, access-control verification |

These are examples, not an exhaustive or mandatory checklist.

The extension should:

- Recommend obligations based on the declared risk factors.
- Allow users to add, remove or modify recommendations.
- Distinguish mandatory obligations from recommended ones.
- Identify obligations that cannot be verified automatically.
- Preserve obligations for downstream planning and TDD/BDD integration.

Avoid duplicating the functionality of the existing TDD Integrated extension. Investigate how the two extensions can share or reference verification obligations.

## 8. Relationship with observed risk

This is a particularly important design requirement.

The PR Review Workbench already performs file-level risk assessment after implementation.

It uses deterministic rules and AI-assisted analysis to classify changed files into Low, Normal, Elevated and Critical categories.

The new extension must complement this functionality.

There are two distinct assessments:

**Declared risk**

- Established during specification.
- Based on potential business and operational consequences.
- Human-confirmed.
- Establishes the minimum expected scrutiny and verification.

**Observed risk**

- Established during implementation and PR review.
- Based on changed files, sensitive paths, architecture impact and code analysis.
- May identify additional risks not anticipated during specification.

The extension must not attempt to reproduce the Workbench's file-level analysis.

The following integration principles must be preserved:

1. Declared risk establishes a minimum risk level for the change.
2. Observed risk can raise the overall PR risk classification.
3. Observed risk must not silently lower declared risk.
4. Declared and observed risk must remain separately visible.
5. Missing declared risk must be reported as missing, not Low.
6. Unfulfilled verification obligations must remain visible.
7. AI assessments must never be presented as human confirmation.

For example:

```text
PR Risk: Critical

Declared Risk: Critical
Observed Risk: Elevated

Reason:
The specification identifies a financial methodology change
requiring independent verification.

Review obligations:
- Boundary tests: Passed
- Regression tests: Passed
- Independent methodology review: Outstanding
```

The PR Review Workbench remains responsible for combining these signals into its PR-level review experience.

Do not make the extension dependent on the Workbench being installed.

## 9. Integration with existing Spec Kit extensions

Investigate integration points with:

### TDD Integrated

- Map declared verification obligations into test planning.
- Ensure obligations are considered before tasks are generated.
- Identify obligations requiring manual verification.
- Preserve verification evidence and outstanding items.
- Avoid duplicating its existing BDD/TDD workflow.

### C4 Model

- Identify whether Elevated and Critical changes should trigger architecture impact assessment.
- Where appropriate, link risk factors to affected architecture components.
- Do not require C4 diagrams for every change.

### Know Your Spec

- Consider whether risk and verification obligations should be included in comprehension questions.
- Developers should understand why a change is risky and what evidence is required.
- Avoid adding unnecessary questions or increasing the existing comprehension burden.

Prefer loose coupling and documented integration contracts over hard dependencies.

## 10. ISO 27001:2022 considerations

The extension is intended for a small financial analysis software company operating with ISO 27001:2022 requirements.

Consider relevant control objectives and engineering practices, particularly:

- Information security risk assessment and treatment.
- Secure development lifecycle.
- Security requirements in specifications.
- Secure coding and testing.
- Change management.
- Independent review where appropriate.
- Protection of sensitive information.
- Evidence and traceability.

Do not claim that this extension, by itself, establishes ISO 27001 compliance.

The objective is to improve the quality and traceability of engineering decisions and provide useful evidence for the organisation's wider information security management system.

Avoid creating a heavyweight enterprise risk register or duplicating existing organisational risk-management processes.

## 11. Implementation requirements

Before implementation:

1. Inspect the existing repositories and relevant extension conventions.
2. Identify the appropriate integration point in the Spec Kit lifecycle.
3. Identify existing schemas, templates and verification structures that can be reused.
4. Define the machine-readable risk metadata contract.
5. Define how the PR Review Workbench can discover the assessment.
6. Document any compatibility or integration considerations.

Then produce:

- An implementation-ready specification.
- An architecture and integration plan.
- A task breakdown.
- Updated templates and commands.
- Tests covering classification recommendations, human confirmation, incomplete assessments and metadata extraction.
- Example specifications demonstrating Low, Normal, Elevated and Critical changes.
- Documentation explaining how downstream tooling consumes the assessment.

Use the existing repository's language, tooling, conventions and test practices.

Do not introduce additional infrastructure or services.

## 12. Security and reliability requirements

- Treat user-provided specification content as untrusted input.
- Do not execute arbitrary scripts or expressions from risk metadata.
- Validate structured metadata against a defined schema.
- Do not allow AI-generated content to impersonate human confirmation.
- Preserve the distinction between recommendations and confirmed decisions.
- Ensure missing, malformed or ambiguous risk data produces an explicit warning.
- Do not silently discard unknown risk factors or metadata fields.
- Do not allow an AI assessment to downgrade a human-confirmed classification.
- Keep all generated artefacts within the existing project structure.

## 13. Acceptance criteria

The extension is complete when:

1. A developer can assess change risk during specification.
2. The AI can recommend a classification with a clear rationale.
3. A human must confirm the classification.
4. The assessment records relevant risk factors and business impact.
5. The assessment identifies potential failure scenarios.
6. The assessment produces actionable verification obligations.
7. Mandatory and recommended obligations are distinguishable.
8. Incomplete assessments cannot be interpreted as Low risk.
9. The resulting artefact is human-readable and machine-readable.
10. The assessment can be discovered by the PR Review Workbench.
11. Declared and observed risk remain distinct.
12. Existing TDD Integrated functionality can consume the verification obligations without duplication.
13. The extension works independently of the PR Review Workbench.
14. Tests cover normal, incomplete, malformed and high-risk scenarios.
15. Documentation explains the workflow and integration contract.

## 14. How to approach the work

Work incrementally.

First, report your findings from repository inspection and propose the extension architecture.

Then create the Spec Kit specification and plan.

Do not start implementing until the specification and architecture have been reviewed.

Challenge the design where appropriate. In particular, identify opportunities to simplify the workflow, avoid duplicate functionality, and reduce the effort required from developers.

The goal is not to create another compliance checklist. It is to make risk visible early enough that the team can make better engineering decisions and direct limited review capacity towards the changes where it matters most.

## Setup

Speckit: [Speckit](https://github.com/github/spec-kit)

Speckit extensions:

- [TDD integrated](https://github.com/leejsinclair/speckit-tdd-integrated)
