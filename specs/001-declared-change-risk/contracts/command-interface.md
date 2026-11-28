# Contract: Command and Helper Interface

Status: Draft.
Traces to: spec FR-001, FR-002, FR-014–FR-016, FR-022, FR-024, FR-028, FR-030; plan research R-1, R-2, R-6–R-10.

## Extension manifest

`extension.yml` declares:

| Item | Value |
|------|-------|
| Command | `speckit.risk.assess` |
| Hook `before_plan` | `optional: true`, prompt: run the initial declared risk assessment |
| Hook `after_tasks` | `optional: true`, prompt: re-check declared risk against plan and tasks |
| Requires | Spec Kit with extension hooks; `python3` ≥ 3.9 |
| Provides | No preset, no template override, no change to core or other extensions' commands |

## `/speckit-risk-assess` (the command)

| Mode | Chosen when | Does |
|------|-------------|------|
| Initial assessment | No declared block exists, or the developer asks to re-assess | Reads `spec.md` and criteria; drafts everything; asks only material questions; writes the draft as incomplete (unless a confirmation is already recorded); asks for confirmation; writes the confirmed result. If `tasks.md` already exists, also runs the re-check and sets `late_assessment` (EC-16). |
| Re-check | A block exists and `tasks.md` exists | Reads `plan.md` and `tasks.md`; reports gaps, orphaned references, new risk facts; writes alignment and obligation scope; prints PR reference blocks. Shows the prior confirmed class beside any new recommendation (EC-05). |

The command never writes a file other than the risk section of `spec.md` and, once, an absent criteria file. It ends by reporting status, class (or "incomplete"), gaps, and next step, and never says verification passed or that the change is approved.

## Helper: `scripts/python/declared_risk.py`

Standard library only. Reads files; writes only through `write` and `criteria init`. All output is JSON on stdout unless `--text` is given; diagnostics follow the data model's Validation Diagnostic shape.

| Subcommand | Input | Output / effect | Exit |
|------------|-------|-----------------|------|
| `extract --spec <path>` | `spec.md` | The parsed block, or diagnostics | 0 found and valid JSON; 2 diagnostic |
| `validate --spec <path> [--criteria <path>]` | `spec.md`, criteria | Diagnostics (errors, warnings); effective status and class (`null` unless valid and confirmed) | 0 no errors; 1 errors |
| `criteria read [--path <path>]` | criteria file | Parsed classes, factor rules, roles, version, warnings | 0; 1 unreadable |
| `criteria init [--path <path>]` | — | Creates the file from defaults only if absent; reports `created` or `exists` | 0 |
| `align --feature-dir <dir>` | `spec.md`, `plan.md`, `tasks.md` | Task alignment, obligation scope, orphaned references, PR reference blocks | 0; 1 no declared block (reported as missing, EC-11) |
| `write --spec <path> --block <json-file> [--mode initial\|recheck]` | new block | Validates, enforces no-downgrade and supersede rules, regenerates the summary, replaces only the section | 0 written; 1 refused (spec unchanged) |
| `pr-ref parse --feature-dir <dir> (--text <file> \| --stdin)` | PR description or commit messages | `{spec, implements, addresses, linked, problems}` | 0 |
| `pr-ref evaluate --feature-dir <dir> --pr <file> [--observed <class>] [--spec-diff <file>]` | parsed reference, optional observed class and diff | Reference reading of the contract: declared floor, combined class, routing guidance, possibly-stale flag | 0 |

`write` refuses (exit 1, `spec.md` byte-for-byte unchanged) when the existing section is malformed, duplicated, or conflicted; when the new block fails validation; or when it would lower or replace a confirmed decision without the earlier one at the head of `superseded_decisions`, or carries a re-check recommendation lower than the confirmed class.

No subcommand evaluates, imports, or executes any value read from `spec.md`, the criteria file, a PR description, or a diff (FR-022).
