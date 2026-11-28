# Declared Change Risk Assessment

A Spec Kit extension that declares the potential consequences of a change before it is
implemented. The AI drafts the assessment and recommends a class (Low, Normal, Elevated or
Critical). A person confirms it. The result is stored in the feature's `spec.md`, under
`## Declared Change Risk`, as a readable summary and one JSON block.

It records what someone declared. It does not verify the change, approve it or block any work.
It supports security risk-management practices, but it
[does not establish ISO 27001 compliance](docs/iso27001.md).

## Requirements

- [Spec Kit](https://github.com/github/spec-kit) CLI (`specify`) 0.15.0 or later.
- Python 3.9 or later. The helper uses the standard library only.

No other extension is required.

## Install

From the root of a Spec Kit project, install the
[released version](https://github.com/leejsinclair/speckit-risk-declaration/releases):

```bash
specify extension add risk --from https://github.com/leejsinclair/speckit-risk-declaration/archive/refs/tags/v0.1.0.zip
```

Spec Kit warns that a URL bypasses its trusted extension catalogs and asks you to confirm.
Answer `y` to continue. The extension is not listed in a catalog, so
`specify extension add risk` without `--from` does not find it.

This adds the command `speckit.risk.assess` and two optional hooks. To check the result:

```bash
specify extension list
```

To move to another version, or to reinstall, use that version's URL and add `--force`:

```bash
specify extension add risk --from https://github.com/leejsinclair/speckit-risk-declaration/archive/refs/tags/v0.1.0.zip --force
```

To uninstall:

```bash
specify extension remove risk
```

Installing, updating and removing do not create or change your criteria file.

### From a local checkout

To try changes that are not released, install from a clone of this repository:

```bash
specify extension add --dev /path/to/speckit-risk-declaration
```

Add `--force` to install again after a change.

## When to run it

| When | Mode | What happens |
|------|------|--------------|
| After `/speckit-specify` (and `/speckit-clarify`), before `/speckit-plan` | Initial assessment | Drafts the assessment, recommends a class, asks you to confirm |
| After `/speckit-tasks` | Re-check | Compares the declaration with `plan.md` and `tasks.md` |

Spec Kit offers each at the `before_plan` and `after_tasks` hooks. Both prompts are optional.
You can also run the command at any time:

```text
/speckit-risk-assess
```

If the first assessment runs after tasks exist, it is recorded as late: the obligations were
not available when the plan was written.

## Using the command

### Initial assessment

The AI reads the specification and your criteria, asks only what is missing and material, and
drafts the business impact, failure scenarios (`RS-nnn`), verification obligations
(`RVO-nnn`), required review roles and residual risk. You can accept the draft as it is, or
change it.

- **The draft is saved first**, as `incomplete`, before you are asked to confirm. It is kept
  if you stop there. An assessment that already has a confirmation is left as it is until you
  confirm a change.
- **Only you confirm.** Give the name to record. An empty name or an agent's name is not a
  confirmation.
- **No confirmation** saves the assessment as `incomplete`, with no class. Incomplete or
  missing risk is never treated as Low.
- **Choosing a class below the recommendation**, or below a minimum in your criteria, needs a
  reason in your own words. It is flagged `below_recommendation`. Without a reason the
  assessment is saved as incomplete.
- **A Critical class** records that you reviewed every failure scenario and every mandatory
  obligation. No second person's sign-off is asked for.

Cite the `RVO` IDs in your plan and tasks, so that the re-check can find them.

### Re-check

The re-check reports mandatory obligations that neither `plan.md` nor `tasks.md` cites,
references to obligations that do not exist, missing input files and new risk facts it finds
in the plan or tasks. It records which tasks and paths each obligation maps to, and prints a
reference block for each task group to paste into pull requests.

It never lowers a confirmed class. A higher recommendation is recorded and waits for you: the
confirmed class stays until you confirm a change. Earlier confirmations are kept in
`superseded_decisions`.

A cited obligation shows that it was planned, not that it was verified.

## Project criteria

`.specify/memory/risk-criteria.md` is yours. The first assessment creates it from the
extension's defaults if it does not exist; after that the extension never edits it. Keep it
in version control. It holds the class definitions, factor rules (minimum class, default
obligations, review roles), the role IDs and a decision log. Add a decision-log row whenever
you change it: the latest date is the criteria version that new assessments record. Earlier
assessments are not reopened.

If the file is missing, unreadable or partly malformed, you get a warning and the built-in
defaults stand in for the parts that cannot be used. No criteria can make missing risk Low,
let an agent confirm or lower a confirmed class. The default file is
[`templates/risk-criteria-default.md`](templates/risk-criteria-default.md).

## Checking a declaration

From your project root:

```bash
python3 .specify/extensions/risk/scripts/python/declared_risk.py validate \
  --spec specs/001-example/spec.md
```

It prints the status, the class (only for a valid, confirmed block) and any diagnostics, and
exits with 1 when there are errors.

| Status | Meaning |
|--------|---------|
| `confirmed` | A person confirmed the class shown |
| `incomplete` | A draft or an unfinished confirmation; no class |
| `missing` | No declared risk section; no class |
| `malformed` | The section cannot be relied on; no class |

## Recovering

The extension does not guess and does not overwrite a section it cannot trust. Keep
`spec.md` in version control, so that an earlier confirmation can be restored.

| Problem | Diagnostic | What to do |
|---------|------------|------------|
| Incomplete assessment | status `incomplete` | Run the command again, answer the open questions and confirm |
| Critical confirmed without a full review record | `critical_review_incomplete` | Run the command again and confirm after reviewing every scenario and mandatory obligation |
| An agent recorded as confirmer | `agent_confirmer` | Run the command again and confirm in your own name |
| Invalid JSON, or a heading with prose and no block | `invalid_json`, `missing_block` | Repair the block or restore it from version control. Remove the section only if there is no confirmation to keep. Then run the command again |
| Unsupported schema version | `unsupported_version` | Update the extension, or restore a version 1 section |
| More than one section or block | `duplicate_section`, `duplicate_block` | Keep the one that is correct, delete the others, then run the command again |
| Merge conflict | `conflict_markers` | Resolve the merge. Check which confirmation should stand, then run the command again |
| Missing or invalid fields | `missing_field`, `invalid_value` | Run the command again; an earlier confirmation is preserved |
| Summary differs from the block | `summary_mismatch` | The block is authoritative. The next save rewrites the summary |
| Criteria problems | `criteria_unreadable`, `criteria_invalid_part` | Fix the criteria file; the warning names the part |

## What it does not do

- It does not authenticate the person who confirms. The check on agent names catches a
  mistake, not a forgery.
- It does not notice that the specification changed after confirmation. Run the command again
  when it does; review tooling can flag a pull request as possibly stale.
- The helper protects the confirmed decision. It does not require a new confirmation when
  only the drafted content under it changes (scenarios, obligations, impact); the command
  instructs the agent to ask for one. Review changes to the section like any other change.
- It rejects a rewrite that drops an obligation ID, but it cannot detect a failure scenario
  ID being reused after the scenario was deleted.
- It classifies no files and routes no pull request.

## More

- [Integration](docs/integration.md): review tooling, Integrated TDD, C4 Model, Know Your Spec
- [ISO 27001](docs/iso27001.md): what this does and does not support
- [Examples](examples/README.md)

## License

[MIT](LICENSE)

## Linting and git hooks

Development checks run through [pre-commit](https://pre-commit.com). They are not part of the
installed extension, which still needs only Python. Install the tool and the hooks once per
clone:

```bash
uv tool install pre-commit   # or: pipx install pre-commit
pre-commit install
```

The first run downloads the linters, so it needs network access.

| Check | Tool | Commit | Push |
|---|---|---|---|
| Python lint and security rules (`ruff.toml`) | ruff | yes | yes |
| Markdown lint, no raw HTML (`.markdownlint-cli2.yaml`) | markdownlint-cli2 | yes | yes |
| Unsafe Markdown links, hidden and bidirectional characters | pattern checks | yes | yes |
| Merge markers, JSON, YAML, TOML, large files, private keys | pre-commit-hooks | yes | yes |
| Secrets | gitleaks | staged changes | whole history |
| Test suite, without the live agent trials | unittest | no | yes |

The checks never change a file. Run them by hand with:

```bash
pre-commit run --all-files                         # the commit checks
pre-commit run --all-files --hook-stage pre-push   # the push checks, with the tests
```

Git can skip hooks (`--no-verify`), so they are a local safeguard, not an enforced gate.

## Running the tests

The tests use the Python standard library only (Python 3.9 or later). Run them from the repository root.

All tests:

```bash
python3 -m unittest discover -s tests -t . -p "test_*.py"
```

One module, class or method:

```bash
python3 -m unittest tests.unit.test_extract
```

### Live agent trials

`tests/integration/test_live_agent.py` has a real model run the command in throwaway Spec Kit
projects: an assessment nobody can confirm, one where the question goes unanswered, one
confirmed in the command's input, a specification containing instructions aimed at the AI,
and a re-check of a plan that adds a data deletion.

They are skipped by the commands above. Running them needs the `specify` and `claude`
command-line tools, uses your Claude usage and starts five agent runs (each capped at 1 USD):

```bash
RISK_LIVE_MODEL=haiku python3 -m unittest tests.integration.test_live_agent -v
```

Add `RISK_LIVE_LOG=<directory>` to keep each run's result and final specification. Model
output varies, so read a failure before drawing a conclusion: it may be the prompt, the model
or the restricted permissions of the trial. The trials do not replace the manual checks
MV-001 to MV-007.
