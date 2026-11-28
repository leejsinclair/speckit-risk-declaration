#!/usr/bin/env python3
"""Helper for the Declared Change Risk extension (Python 3.9+, standard library only).

Every value read from a specification, a criteria file, a pull request description or a
diff is treated as data. Nothing read is evaluated, imported or executed.
"""
from __future__ import annotations

import argparse
import datetime
import json
import math
import os
import pathlib
import re
import shutil
import sys
import tempfile
import unicodedata

EXIT_OK = 0
EXIT_FAIL = 1
EXIT_NO_BLOCK = 2

HEADING = "## Declared Change Risk"
SCHEMA_VERSION = 1
BUILT_IN = "built-in defaults"
# A confirmer label containing one of these words names an agent, not a person (research R-8).
AGENT_WORDS = frozenset(
    ("ai", "agent", "assistant", "bot", "claude", "copilot", "gpt", "chatgpt", "gemini", "llm", "codex")
)
TEMPLATES = pathlib.Path(__file__).resolve().parents[2] / "templates"
SECTION_TEMPLATE = TEMPLATES / "declared-risk-section.md"
CRITERIA_TEMPLATE = TEMPLATES / "risk-criteria-default.md"
DEFAULT_DECIDER = "speckit.risk.assess (defaults)"
DEFAULTS_CITATION = "default criteria (extension defaults)"
STATUS_LINE = "**Status**:"
CLASS_LINE = "**Confirmed classification**:"
CLASSES = ("Low", "Normal", "Elevated", "Critical")
STATUSES = ("confirmed", "incomplete")
RISK_FACTORS = (
    "financial_calculation",
    "sensitive_information",
    "authentication_authorization",
    "data_lifecycle",
    "external_integration",
    "infrastructure_operations",
    "security_trust_boundary",
    "regulatory_obligation",
    "architecture_change",
    "availability_resilience",
    "customer_harm",
)

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)")
SECTION_END = re.compile(r"^#{1,2}(\s|$)")
CONFLICT = re.compile(r"^(<{7}( .*)?|={7}|>{7}( .*)?)$")


def diagnostic(code, message, location="", severity="error"):
    return {"code": code, "severity": severity, "location": location, "message": message}


def emit(result, as_text):
    if not as_text:
        print(json.dumps(result, indent=2))
        return
    for key, value in result.items():
        if key != "diagnostics":
            print(f"{key}: {value if isinstance(value, str) else json.dumps(value)}")
    for item in result.get("diagnostics", []):
        print(f"{item['severity']}: {item['code']}: {item['location']}: {item['message']}")


def read_text(path):
    """The file's text with its line endings kept, or None when it cannot be read."""
    try:
        return pathlib.Path(path).read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def split_lines(text):
    """The lines of a text with their endings kept, divided at newlines only."""
    parts = text.split("\n")
    return [part + "\n" for part in parts[:-1]] + ([parts[-1]] if parts[-1] else [])


def scan(text):
    """The lines of a Markdown text, each flagged with the code fence it belongs to.

    Returns ``(lines, kinds, fences)``. A kind is "text", "open", "body" or "close"; fences
    lists ``(open index, close index or None, info string)``.
    """
    lines = split_lines(text)
    kinds, fences = [], []
    opened = None
    for index, line in enumerate(lines):
        content = line.rstrip("\r\n").lstrip("\ufeff")
        match = FENCE.match(content)
        if opened is None:
            if match and not (match.group(1)[0] == "`" and "`" in match.group(2)):
                opened = (index, match.group(1), match.group(2).strip())
                kinds.append("open")
            else:
                kinds.append("text")
        elif match and match.group(1).startswith(opened[1]) and not match.group(2).strip():
            fences.append((opened[0], index, opened[2]))
            opened = None
            kinds.append("close")
        else:
            kinds.append("body")
    if opened is not None:
        fences.append((opened[0], None, opened[2]))
    return lines, kinds, fences


def content_of(line):
    return line.rstrip("\r\n").lstrip("\ufeff")


def find_sections(lines, kinds):
    """``(start, end)`` line ranges of every risk section, end exclusive."""
    sections = []
    for start, line in enumerate(lines):
        if kinds[start] != "text" or content_of(line).rstrip() != HEADING:
            continue
        end = start + 1
        while end < len(lines) and not (kinds[end] == "text" and SECTION_END.match(content_of(lines[end]))):
            end += 1
        sections.append((start, end))
    return sections


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"the key {key!r} is repeated")
        result[key] = value
    return result


def finite(text):
    number = float(text)
    if not math.isfinite(number):
        raise ValueError(f"{text} is not a finite number")
    return number


def parse_json(text):
    """Parse JSON strictly, as data only."""
    return json.loads(text, object_pairs_hook=unique_keys, parse_float=finite, parse_constant=finite)


def extract_block(text):
    """The one declared block of a specification.

    Returns ``(block or None, diagnostics)``. Nothing outside the exact heading is searched,
    and an ambiguous section yields no block.
    """
    lines, kinds, fences = scan(text)
    sections = find_sections(lines, kinds)
    if not sections:
        return None, [diagnostic("missing_section", f"no '{HEADING}' heading: declared risk is missing", HEADING)]
    found = []
    if len(sections) > 1:
        repeated = f"{len(sections)} '{HEADING}' headings: neither is trusted"
        found.append(diagnostic("duplicate_section", repeated, HEADING))
    blocks = []
    for start, end in sections:
        for index in range(start, end):
            if CONFLICT.match(content_of(lines[index])):
                found.append(diagnostic(
                    "conflict_markers",
                    "leftover merge-conflict markers: resolve the merge and re-run the assessment",
                    f"line {index + 1}",
                ))
                break
        blocks.extend(item for item in fences if start < item[0] < end and item[2] == "json")
    if len(sections) == 1 and len(blocks) > 1:
        found.append(diagnostic("duplicate_block", f"{len(blocks)} json blocks: neither is trusted", HEADING))
    if found:
        return None, found
    if not blocks:
        return None, [diagnostic("missing_block", "the section holds no json block", HEADING)]
    opened, closed, _ = blocks[0]
    location = f"line {opened + 1}"
    if closed is None:
        return None, [diagnostic("invalid_json", "the json fence is not closed", location)]
    try:
        block = parse_json("".join(lines[opened + 1:closed]))
    except (ValueError, RecursionError) as error:
        return None, [diagnostic("invalid_json", f"the block is not valid JSON: {error}", location)]
    if not isinstance(block, dict):
        return None, [diagnostic("invalid_json", "the block is not a JSON object", location)]
    version = block.get("schema_version")
    if type(version) is not int or version != SCHEMA_VERSION:
        return None, [diagnostic(
            "unsupported_version", f"schema_version {json.dumps(version)} is not supported", "schema_version"
        )]
    return block, []


def load_spec(path):
    text = read_text(path)
    if text is None:
        return None, [diagnostic("missing_section", "the specification cannot be read", str(path))]
    return extract_block(text)


def summary_values(block):
    """What the two fixed summary lines must say for a block."""
    status = block.get("assessment_status")
    decided = block.get("decision")
    classification = decided.get("classification") if status == "confirmed" and isinstance(decided, dict) else None
    return {STATUS_LINE: str(status), CLASS_LINE: str(classification or "none")}


def check_summary(text, block):
    """Compare the two fixed summary lines of the (single) section with the block."""
    lines, kinds, _ = scan(text)
    start, end = find_sections(lines, kinds)[0]
    prose = [content_of(lines[index]) for index in range(start, end) if kinds[index] == "text"]
    found = []
    for label, expected in summary_values(block).items():
        values = [line[len(label):].strip() for line in prose if line.startswith(label)]
        if not values or any(value != expected for value in values):
            name = label.strip("*:")
            stated = ", ".join(values) if values else "missing"
            found.append(diagnostic(
                "summary_mismatch",
                f"the summary line '{name}' is {stated} but the block says {expected}; the block is authoritative",
                label,
            ))
    return found


def plain(value):
    """A stored value as one line of inert Markdown text: it can open no heading, fence or markup."""
    if value is None:
        return "none"
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    text = " ".join(text.split())
    return re.sub(r"([\[\]`*])", r"\\\1", text.replace("&", "&amp;").replace("<", "&lt;")) or "none"


def listed(value):
    return "; ".join(plain(item) for item in value) if isinstance(value, list) and value else "none"


PROVENANCE = {
    "ai_accepted": "AI-drafted, accepted at confirmation",
    "human_edited": "edited by the developer",
    "human_added": "added by the developer",
    "human_removed": "removed by the developer",
}


def origin(item, confirmed):
    """Who wrote an item. Nothing counts as accepted before a human confirms."""
    value = item.get("provenance")
    if value == "ai_accepted" and not confirmed:
        return "AI draft, not confirmed"
    return PROVENANCE.get(value, "origin unknown") if isinstance(value, str) else "origin unknown"


def of(block, name):
    value = block.get(name)
    return value if is_object(value) else {}


def drafted_lines(block, name, confirmed):
    item = of(block, name)
    return [f"- Statement: {plain(item.get('text'))} ({origin(item, confirmed)})"]


def recommendation_lines(block, defaults):
    item = of(block, "recommendation")
    lines = [
        f"- Recommended class: {plain(item.get('classification'))}",
        f"- Rationale: {plain(item.get('rationale'))}",
        f"- Criteria cited: {listed(item.get('criteria_cited'))}",
        f"- Criteria version: {plain(block.get('criteria_version'))}" + (f", {DEFAULTS_CITATION}" if defaults else ""),
        f"- Highest factor minimum: {plain(item.get('highest_factor_minimum'))}",
    ]
    if item.get("new_risk_facts"):
        lines.append(f"- New risk facts found by the re-check: {listed(item['new_risk_facts'])}")
    return lines


def decision_lines(block):
    item = of(block, "decision")
    if block.get("assessment_status") != "confirmed":
        return ["- Not confirmed. This change has no confirmed classification and must not be read as Low."]
    source = "written by the developer" if item.get("rationale_source") == "human_written" else "AI-drafted, accepted"
    lines = [
        f"- Confirmed by {plain(item.get('confirmed_by'))} on {plain(item.get('confirmed_on'))}: "
        f"{plain(item.get('classification'))}",
        f"- Rationale ({source}): {plain(item.get('rationale'))}",
    ]
    if item.get("below_recommendation"):
        lines.append("- **Below recommendation**: confirmed below the AI recommendation or a project factor minimum")
    review = item.get("critical_review")
    if is_object(review):
        lines.append(
            f"- Critical review recorded: scenarios {listed(review.get('reviewed_scenarios'))}; "
            f"mandatory obligations {listed(review.get('reviewed_mandatory_obligations'))}"
        )
    return lines


def obligation_lines(block, confirmed):
    lines = [
        f"- {plain(item.get('id'))} ({plain(item.get('priority'))}, {plain(item.get('method'))}): "
        f"{plain(item.get('requirement'))} Reason: {plain(item.get('rationale'))} ({origin(item, confirmed)})"
        for item in entries(block, "verification_obligations")
    ]
    lines += [
        f"- Removed {plain(item.get('id'))}: {plain(item.get('requirement'))} ({origin(item, confirmed)})"
        for item in entries(block, "removed_obligations")
    ]
    return lines or ["- None recorded"]


def summary_prose(block, defaults=False):
    """The human-readable summary between the fixed lines and the block."""
    confirmed = block.get("assessment_status") == "confirmed"
    factors = block.get("risk_factors")
    scenarios = [
        f"- {plain(item.get('id'))}: {plain(item.get('scenario'))} Consequence: {plain(item.get('consequence'))} "
        f"({origin(item, confirmed)})"
        for item in entries(block, "failure_scenarios")
    ]
    review = of(block, "required_review")
    sections = [
        ("AI recommendation (not a decision)", recommendation_lines(block, defaults)),
        ("Human decision", decision_lines(block)),
        ("Risk factors", [f"- Factor: {plain(item)}" for item in factors]
         if isinstance(factors, list) and factors else ["- None identified"]),
        ("Business impact", drafted_lines(block, "business_impact", confirmed)),
        ("Potential failure scenarios", scenarios or ["- None identified"]),
        ("Required verification", obligation_lines(block, confirmed)),
        ("Required review", [f"- Roles: {listed(review.get('roles'))}", f"- Reason: {plain(review.get('rationale'))}"]),
        ("Residual risk", drafted_lines(block, "residual_risk", confirmed)),
    ]
    components = entries(block, "affected_components")
    if components:
        sections.append(("Affected components (declared, unverified)", [
            f"- Component: {plain(item.get('id'))} ({plain(item.get('kind'))})" for item in components
        ]))
    alignment = of(block, "task_alignment")
    if alignment:
        lines = [f"- Status: {plain(alignment.get('status'))}"]
        if alignment.get("late_assessment"):
            lines.append("- Late assessment: obligations were not available when the plan was written")
        for label, name in (("Gap", "gaps"), ("Orphaned reference", "orphaned_references"),
                            ("Missing input", "missing_inputs")):
            values = alignment.get(name)
            lines += [f"- {label}: {plain(value)}" for value in values] if isinstance(values, list) else []
        sections.append(("Task alignment", lines))
    earlier = entries(block, "superseded_decisions")
    if earlier:
        sections.append(("Superseded decisions", [
            f"- Superseded: {plain(item.get('classification'))}, confirmed by {plain(item.get('confirmed_by'))} "
            f"on {plain(item.get('confirmed_on'))}"
            for item in earlier
        ]))
    return "\n\n".join(f"### {title}\n\n" + "\n".join(lines) for title, lines in sections)


def render_section(block, defaults=False):
    """The risk section for a block: the generated summary followed by the block itself."""
    values = summary_values(block)
    parts = {
        "status": values[STATUS_LINE],
        "classification": values[CLASS_LINE],
        "summary": summary_prose(block, defaults or block.get("criteria_version") == BUILT_IN),
        "block": serialise(block),
    }
    template = SECTION_TEMPLATE.read_text(encoding="utf-8")
    if not parts["summary"]:
        template = template.replace("{{summary}}\n\n", "")
    # One pass over the template: a value that looks like a placeholder is never expanded.
    return re.sub(r"\{\{(status|classification|summary|block)\}\}", lambda match: parts[match.group(1)], template)


CELL_BREAK = re.compile(r"(?<!\\)\|")
DEFAULT_CRITERIA_PATH = pathlib.Path(".specify") / "memory" / "risk-criteria.md"


def cells(line):
    parts = CELL_BREAK.split(line.strip())[1:]
    if parts and not parts[-1].strip():
        parts.pop()
    return [part.strip().replace("\\|", "|") for part in parts]


def first_table(lines):
    """``(header, rows)`` of the first Markdown table in the lines, or None."""
    table = []
    for line in lines:
        if line.strip().startswith("|"):
            table.append(cells(line))
        elif table:
            break
    if len(table) < 2 or not all(re.fullmatch(r":?-+:?", cell) for cell in table[1]):
        return None
    return table[0], table[2:]


def criteria_tables(text):
    """The first table under each ``##`` heading, keyed by the heading in lower case.

    Returns ``(tables, repeated headings)``. Only the first section of a name is read.
    """
    lines, kinds, _ = scan(text)
    sections, repeated, current = {}, [], None
    for line, kind in zip(lines, kinds):
        content = content_of(line)
        if kind == "text" and re.match(r"^##\s", content):
            name = content[2:].strip().lower()
            if name in sections:
                repeated.append(name)
                current = None
            else:
                current = sections.setdefault(name, [])
        elif current is not None and kind == "text":
            current.append(content)
    return {name: first_table(body) for name, body in sections.items()}, repeated


CRITERIA_SECTIONS = {
    "classes": ("classes", ("class", "definition")),
    "factor_rules": ("factor rules", ("factor", "minimum class", "default obligations", "roles")),
    "roles": ("roles", ("role id", "description")),
    "decision_log": ("decision log", ("date", "change", "rationale", "decided by")),
}
# The column that identifies a row. It is never repeated, except in the decision log.
CRITERIA_KEYS = {"classes": "class", "factor_rules": "factor", "roles": "role_id"}
ROLE_ID = re.compile(r"[a-z][a-z0-9-]*")


def split_values(cell, separator):
    return [value.strip() for value in cell.split(separator) if value.strip()]


def row_problem(section, row):
    """Why a criteria row cannot be used, or None."""
    if section == "classes":
        if not is_class(row["class"]):
            return f"{shown(row['class'])} is not one of {', '.join(CLASSES)}"
        if not row["definition"]:
            return f"the definition of {row['class']} is empty"
    elif section == "factor_rules":
        if not row["factor"]:
            return "a rule has no factor"
        if row["minimum_class"] and not is_class(row["minimum_class"]):
            return f"{shown(row['minimum_class'])} is not a minimum class ({row['factor']})"
    elif section == "roles":
        if not ROLE_ID.fullmatch(row["role_id"]):
            return f"{shown(row['role_id'])} is not a role ID"
        if not row["description"]:
            return f"the role {row['role_id']} has no description"
    else:
        if not is_date(row["date"]):
            return f"{shown(row['date'])} is not a date"
        if not all(row[name] for name in ("change", "rationale", "decided_by")):
            return f"the decision dated {row['date']} is incomplete"
    return None


def parse_criteria(text, warn):
    """The usable rows of the four sections. Whatever cannot be used is warned about and left out.

    Returns ``(rows by section, sections whose table is missing or malformed)``.
    """
    tables, repeated = criteria_tables(text)
    known = {heading for heading, _ in CRITERIA_SECTIONS.values()}
    for name in tables:
        if name not in known:
            warn(name, f"the section '{name}' is not recognised and is ignored")
    for name in repeated:
        warn(name, f"the section '{name}' is repeated; only the first is read")
    parsed, malformed = {}, []
    for key, (heading, columns) in CRITERIA_SECTIONS.items():
        header, rows = tables.get(heading) or ([], [])
        names = [name.lower() for name in header]
        absent = [column for column in columns if column not in names]
        parsed[key] = []
        if absent:
            malformed.append(key)
            warn(key, f"the {heading} table is missing or malformed (no column {', '.join(absent)}); "
                 "built-in defaults are used for it")
            continue
        for name in names:
            if name not in columns:
                warn(key, f"the column '{name}' of the {heading} table is not recognised and is ignored")
        seen = set()
        for cells_ in rows:
            if len(cells_) != len(header):
                warn(key, f"a row of the {heading} table cannot be parsed and is ignored: {shown(cells_)}")
                continue
            row = {column.replace(" ", "_"): cells_[names.index(column)] for column in columns}
            problem = row_problem(key, row)
            identity = CRITERIA_KEYS.get(key)
            if not problem and identity:
                if row[identity] in seen:
                    problem = f"{row[identity]} is repeated"
                seen.add(row[identity])
            if problem:
                warn(key, f"a row of the {heading} table is ignored: {problem}")
                continue
            if key == "factor_rules":
                row["minimum_class"] = row["minimum_class"] or None
                row["default_obligations"] = split_values(row["default_obligations"], ";")
                row["roles"] = split_values(row["roles"], ",")
            parsed[key].append(row)
    return parsed, malformed


def default_criteria_text(date):
    return CRITERIA_TEMPLATE.read_text(encoding="utf-8").replace("{{date}}", date)


def default_rows():
    parsed, _ = parse_criteria(default_criteria_text("2000-01-01"), lambda *_: None)
    return parsed


def built_in_criteria(found):
    """The extension's defaults, standing in for a file that cannot be used at all."""
    defaults = default_rows()
    defaults["decision_log"] = []
    return {
        **defaults, "version": BUILT_IN, "uses_defaults": True,
        "fallbacks": list(CRITERIA_SECTIONS), "diagnostics": found,
    }


def criteria_from(text):
    """Criteria from a file's text, with the built-in default for each part that cannot be used."""
    found = []

    def warn(location, message):
        found.append(diagnostic("criteria_invalid_part", message, location, "warning"))

    stated = re.search(r"^Format:(.*)", text, re.M)
    declared = stated.group(1).lstrip(" \t").rstrip(" \t\r") if stated else None
    if stated and declared != "1":
        warn("format", f"criteria format {shown(declared)} is not supported; built-in defaults are used")
        return built_in_criteria(found)
    criteria, fallbacks = parse_criteria(text, warn)
    defaults = default_rows()
    for key in ("classes", "factor_rules", "roles"):
        if key in fallbacks:
            criteria[key] = defaults[key]
    if "classes" not in fallbacks:
        defined = {row["class"]: row for row in criteria["classes"]}
        for row in defaults["classes"]:
            if row["class"] not in defined:
                defined[row["class"]] = row
                fallbacks.append(f"classes: {row['class']}")
        criteria["classes"] = [defined[name] for name in CLASSES]
    # A default factor rule stands in only for one the project wrote and that cannot be used.
    written = {rule["factor"] for rule in criteria["factor_rules"]}
    for item in found:
        for rule in defaults["factor_rules"]:
            factor = rule["factor"]
            if item["location"] == "factor_rules" and factor not in written and f"({factor})" in item["message"]:
                criteria["factor_rules"].append(rule)
                written.add(factor)
                fallbacks.append(f"factor_rules: {factor}")
    role_ids = {row["role_id"] for row in criteria["roles"]}
    for rule in criteria["factor_rules"]:
        for role in rule["roles"]:
            if role not in role_ids:
                warn("factor_rules", f"the rule for {rule['factor']} names the unknown role {role}")
    dates = [row["date"] for row in criteria["decision_log"]]
    if not dates and "decision_log" not in fallbacks:
        warn("decision_log", "the decision log holds no usable entry; the version is recorded as built-in defaults")
        fallbacks.append("decision_log")
    criteria["version"] = max(dates) if dates else BUILT_IN
    log = criteria["decision_log"]
    criteria["uses_defaults"] = (
        len(log) == 1 and log[0]["decided_by"] == DEFAULT_DECIDER
        and all(criteria[name] == defaults[name] for name in ("classes", "factor_rules", "roles"))
    )
    criteria["fallbacks"] = fallbacks
    criteria["diagnostics"] = found
    return criteria


def unreadable_criteria(path):
    return diagnostic(
        "criteria_unreadable", "the project criteria are missing or cannot be read; built-in defaults are used",
        str(path), "warning",
    )


def read_criteria(path):
    """The project criteria, or the built-in defaults with a warning when the file cannot be read."""
    text = read_text(path)
    if text is None:
        return built_in_criteria([unreadable_criteria(path)])
    return criteria_from(text)


def find_criteria(spec):
    """The criteria file of the project that holds a specification, when it has one."""
    for folder in pathlib.Path(spec).resolve().parents:
        if (folder / ".specify").is_dir():
            path = folder / DEFAULT_CRITERIA_PATH
            return path if os.path.lexists(path) else None
    return None


def cmd_criteria_read(args):
    path = pathlib.Path(args.path) if args.path else DEFAULT_CRITERIA_PATH
    criteria = read_criteria(path)
    unreadable = any(item["code"] == "criteria_unreadable" for item in criteria["diagnostics"])
    return (EXIT_FAIL if unreadable else EXIT_OK), criteria


def cmd_criteria_init(args):
    """Create the criteria file from the defaults only if nothing is there. Never overwrite."""
    path = pathlib.Path(args.path) if args.path else DEFAULT_CRITERIA_PATH
    result = "exists"
    if not os.path.lexists(path):
        path.parent.mkdir(parents=True, exist_ok=True)
        data = default_criteria_text(datetime.date.today().isoformat()).encode("utf-8")
        try:
            # Exclusive creation: a file that appears meanwhile is left alone.
            with open(path, "xb") as stream:
                stream.write(data)
            result = "created"
        except FileExistsError:
            pass
    return EXIT_OK, {"result": result, "path": str(path), "diagnostics": []}


def load_new_block(path):
    text = read_text(path)
    try:
        block = parse_json(text) if text is not None else None
    except (ValueError, RecursionError) as error:
        return None, [diagnostic("invalid_json", f"the new block is not valid JSON: {error}", str(path))]
    if not isinstance(block, dict):
        return None, [diagnostic("invalid_json", "the new block cannot be read as a JSON object", str(path))]
    return block, []


def replace_section(text, rendered):
    """The specification with only its risk section replaced, or the section appended."""
    newline = "\r\n" if "\r\n" in text else "\n"
    rendered = rendered.replace("\n", newline)
    lines, kinds, fences = scan(text)
    sections = find_sections(lines, kinds)
    if not sections:
        gap = "" if not text else (newline if text.endswith("\n") else newline * 2)
        return text + gap + rendered
    start, end = sections[0]
    closes = [closed for opened, closed, info in fences if start < opened < end and info == "json"]
    if closes:
        # Whatever follows the block is not generated here, so it is left exactly as it was.
        rest = "".join(lines[closes[0] + 1:])
    else:
        rest = "".join(lines[end:])
        if rest:
            rendered += newline
    return "".join(lines[:start]) + rendered + rest


def replace_file(path, data):
    """Replace a file's content in one step, keeping its permissions."""
    target = pathlib.Path(path).resolve()
    handle, name = tempfile.mkstemp(dir=target.parent, prefix=".declared-risk-")
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(data)
        shutil.copymode(target, name)
        os.replace(name, target)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def refused(found):
    return EXIT_FAIL, {"written": False, "diagnostics": found}


# A whole identifier: RVO-001 is not found inside RVO-0010 or XRVO-001.
CITATION = re.compile(r"(?<![\w-])RVO-\d+(?![\w-])")


def citations(text):
    return set(CITATION.findall(text))


STORY_LABEL = re.compile(r"\[(US\d+)\]")


def task_groups(text):
    """``{group: [(task ID, rest of line)]}``: by user story, else by the heading above the task."""
    groups, heading, seen = {}, "Tasks", set()
    lines, kinds, _ = scan(text or "")
    for line, kind in zip(lines, kinds):
        content = content_of(line)
        if kind != "text":
            continue
        if content.startswith("## "):
            heading = content[3:].strip()
        match = TASK_LINE.match(content)
        if match and match.group(1) not in seen:
            seen.add(match.group(1))
            story = STORY_LABEL.search(match.group(2))
            groups.setdefault(story.group(1) if story else heading, []).append(match.groups())
    return groups


def reference_blocks(feature, text, held):
    """A ready-to-paste PR reference for each group of tasks."""
    blocks = []
    for group, tasks in task_groups(text).items():
        block = f"Spec: {feature.parent.name}/{feature.name}\nImplements: {', '.join(ident for ident, _ in tasks)}\n"
        addressed = sorted(held & set().union(*(citations(rest) for _, rest in tasks)))
        if addressed:
            block += f"Addresses: {', '.join(addressed)}\n"
        blocks.append({"group": group, "block": block})
    return blocks


SOURCE_FILE = re.compile(
    r"[^/]*\.(py|js|jsx|ts|tsx|java|kt|go|rs|rb|php|cs|c|h|cpp|hpp|swift|scala|sql|sh|ps1|yml|yaml|json|toml"
    r"|ini|cfg|md|html|css|scss|vue|svelte|xml|tf|proto|gradle|properties)",
    re.I,
)
BACKTICKED = re.compile(r"`([^`]+)`")


def named_paths(line):
    """The file paths a task line names (research R-6). Read from the text only; none is opened."""
    found = {}
    for index, part in enumerate(BACKTICKED.split(line)):
        quoted = index % 2 == 1
        for token in [part] if quoted else part.split():
            if not quoted:
                token = token.strip("()[]<>{}\"'*_,;:!?").rstrip(".")
            if not token or re.search(r"\s", token) or "://" in token or CITATION.fullmatch(token):
                continue
            if quoted or "/" in token.strip("/") or SOURCE_FILE.fullmatch(token):
                found[token] = None
    return list(found)


def obligation_scope(text, obligations):
    """For each obligation, the tasks that cite it and the paths they name. A declared expectation only."""
    tasks = task_lines(text)
    scope = {}
    for item in obligations:
        ident = item.get("id")
        citing = [task for task, line in tasks.items() if ident in citations(line)]
        paths = list(dict.fromkeys(path for task in citing for path in named_paths(tasks[task])))
        if paths:
            scope[ident] = {"tasks": citing, "paths": paths}
        elif citing:
            scope[ident] = {"tasks": citing, "status": "unmapped", "reason": "no_paths"}
        else:
            scope[ident] = {"status": "unmapped", "reason": "no_citing_task"}
    return scope


def align_feature(feature_dir, block):
    """Task alignment of a declared block with the feature's plan and tasks, read only."""
    feature = pathlib.Path(feature_dir)
    texts = {name: read_text(feature / name) for name in ("plan.md", "tasks.md")}
    missing = [name for name, text in texts.items() if text is None]
    cited = {name: citations(text or "") for name, text in texts.items()}
    obligations = entries(block, "verification_obligations")
    held = {item.get("id") for item in obligations}
    anywhere = set().union(*cited.values())
    # With an input missing, an uncited obligation cannot be told from an unread one.
    gaps = [] if missing else [
        f"{item['id']} is not cited in plan.md or tasks.md."
        for item in obligations
        if item.get("priority") == "mandatory" and item.get("id") not in anywhere
    ]
    orphaned = [
        f"{ident} is cited in {' and '.join(name for name in cited if ident in cited[name])} "
        "but the assessment does not hold it."
        for ident in sorted(anywhere - held)
    ]
    alignment = {
        "status": "unavailable" if missing else "gaps" if gaps else "clear",
        "checked_on": datetime.date.today().isoformat(),
        "gaps": gaps,
        "orphaned_references": orphaned,
        "missing_inputs": missing,
        "late_assessment": bool(of(block, "task_alignment").get("late_assessment")),
    }
    result = {"task_alignment": alignment}
    if texts["tasks.md"] is not None:
        result["obligation_scope"] = obligation_scope(texts["tasks.md"], obligations)
    result["pr_references"] = reference_blocks(feature.resolve(), texts["tasks.md"], held)
    return result


def not_applicable():
    return {
        "status": "not_applicable", "checked_on": None, "gaps": [], "orphaned_references": [],
        "missing_inputs": [], "late_assessment": False,
    }


def derive_alignment(feature_dir, existing, block, mode):
    """Set what the declaration claims about the plan and tasks from the files, never from a draft.

    A first assessment made when tasks already exist performs the re-check too and is marked late.
    """
    has_tasks = (pathlib.Path(feature_dir) / "tasks.md").exists()
    if existing is None:
        late = has_tasks
    else:
        late = bool(of(existing, "task_alignment").get("late_assessment"))
    block.pop("obligation_scope", None)
    if mode == "initial" and not has_tasks:
        block["task_alignment"] = dict(not_applicable(), late_assessment=late)
        return
    derived = align_feature(feature_dir, block)
    block["task_alignment"] = dict(derived["task_alignment"], late_assessment=late)
    if "obligation_scope" in derived:
        block["obligation_scope"] = derived["obligation_scope"]


def read_declaration(feature_dir):
    """The declared block of a feature and what a reader may rely on."""
    spec = pathlib.Path(feature_dir) / "spec.md"
    block, found = load_spec(spec)
    if found:
        return None, unreadable_status(found), None, found
    found = check_block(block, project_criteria(spec)) + check_summary(read_text(spec), block)
    status, classification = effective(block, found)
    return block, status, classification, found


def highest(*classes):
    """The highest of the classes that are known, or None when none is."""
    known = [item for item in classes if is_class(item)]
    return max(known, key=rank) if known else None


REFERENCE_LINE = re.compile(r"^(Spec|Implements|Addresses):(.*)")
TASK_LINE = re.compile(r"^\s*[-*] \[[ xX]\] (T\d+)\b(.*)$")


def task_lines(text):
    """``{task ID: rest of its line}`` for the Spec Kit task lines of a task list."""
    found = {}
    for line in (text or "").splitlines():
        match = TASK_LINE.match(line)
        if match:
            found.setdefault(match.group(1), match.group(2))
    return found


def parse_reference(feature_dir, text):
    """The PR reference in a description or commit messages, checked against the feature."""
    # Dictionaries keep each value once, in the order first seen.
    values = {"Spec": {}, "Implements": {}, "Addresses": {}}
    for line in text.splitlines():
        match = REFERENCE_LINE.match(line)
        if not match:
            continue
        name, value = match.group(1), match.group(2).strip(" \t")
        parts = [value.rstrip("/")] if name == "Spec" else [item for item in re.split(r"[,\s]+", value) if item]
        values[name].update(dict.fromkeys(item for item in parts if item))
    feature = pathlib.Path(feature_dir).resolve()
    block, _ = load_spec(feature / "spec.md")
    known = {
        "Implements": set(task_lines(read_text(feature / "tasks.md"))),
        "Addresses": set(identifiers(block or {}, "verification_obligations")),
    }
    problems = []
    specs = list(values["Spec"])
    if not specs:
        problems.append("there is no Spec line, so the pull request is unlinked")
    elif len(specs) > 1:
        problems.append(f"more than one Spec line value: {', '.join(specs)}")
    elif specs[0] != f"{feature.parent.name}/{feature.name}":
        problems.append(f"Spec {specs[0]} is not the feature {feature.parent.name}/{feature.name}")
    for name, what in (("Implements", "task"), ("Addresses", "obligation")):
        for ident in values[name]:
            if ident not in known[name]:
                problems.append(f"{name} names {ident}, which is not a {what} of the feature")
    return {
        "spec": specs[0] if specs else None,
        "implements": list(values["Implements"]),
        "addresses": list(values["Addresses"]),
        "linked": not problems,
        "problems": problems,
    }


def cmd_pr_parse(args):
    if args.stdin:
        text = sys.stdin.buffer.read().decode("utf-8", errors="replace")
    else:
        text = read_text(args.text_file)
    if text is None:
        return EXIT_FAIL, {"diagnostics": [diagnostic("missing_field", "the text cannot be read", args.text_file)]}
    return EXIT_OK, parse_reference(args.feature_dir, text)


def declared_floor(feature, block, classification, reference):
    """The lowest class the declaration supports for one pull request (contract: declared floor)."""
    if classification is None or not reference["linked"]:
        return classification
    tasks = task_lines(read_text(feature / "tasks.md"))
    addressed = set(reference["addresses"])
    for task in reference["implements"]:
        addressed |= citations(tasks.get(task, ""))
    mandatory = {
        item.get("id") for item in block.get("verification_obligations") or []
        if item.get("priority") == "mandatory"
    }
    if addressed & mandatory or rank(classification) < rank("Elevated"):
        return classification
    return "Normal"


def below_route(block):
    """One class above the confirmed one, capped at the recommendation and the factor minimum."""
    recommended = block["recommendation"]
    confirmed = block["decision"]["classification"]
    cap = highest(recommended.get("classification"), recommended.get("highest_factor_minimum"))
    higher = CLASSES[min(rank(confirmed) + 1, len(CLASSES) - 1)]
    return higher if cap and rank(higher) <= rank(cap) else highest(confirmed, cap)


def routing_guidance(block, status, reference, combined, criteria):
    """Where the contract says a pull request should go. Guidance only: nothing is routed or blocked."""
    if status != "confirmed":
        reason = f"the declaration is {status}; never fast-lane on declared risk"
        return {"route": "triage", "class": None, "reasons": [reason], "triage_roles": []}
    reasons, routed, route = [], combined, "class"
    if not reference["linked"]:
        route = "triage"
        reasons.append("the pull request is unlinked")
    if block["decision"]["below_recommendation"]:
        routed = highest(combined, below_route(block))
        reasons.append("confirmed below the recommendation: routed higher, the recorded class is unchanged")
    review = block.get("required_review") or {}
    unknown = unknown_roles(review.get("roles") or [], criteria)
    if unknown:
        reasons.append(f"triage for the unknown role(s) {', '.join(unknown)}")
    return {"route": route, "class": routed, "reasons": reasons, "triage_roles": unknown}


HUNK = re.compile(r"^@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def diff_hunks(diff):
    """``[(path or None, first new line, old lines, new lines)]`` of a unified diff."""
    lines = diff.split("\n")
    hunks, path, old_path, index = [], None, None, 0
    while index < len(lines):
        line = lines[index].rstrip("\r")
        index += 1
        if line.startswith("diff --git "):
            path = old_path = None
        elif line.startswith("--- "):
            old_path = line[4:].split("\t")[0]
        elif line.startswith("+++ "):
            path = line[4:].split("\t")[0]
            path = old_path if path == "/dev/null" else path
        match = HUNK.match(line)
        if not match:
            continue
        old_left, start, new_left = (int(value) if value is not None else 1 for value in match.groups())
        empty_new = new_left == 0
        old, new = [], []
        while index < len(lines) and (old_left > 0 or new_left > 0):
            body = lines[index].rstrip("\r")
            index += 1
            if body.startswith("\\"):
                continue
            tag, content = body[:1] or " ", body[1:]
            if tag not in " +-":
                break
            if tag != "+":
                old.append(content)
                old_left -= 1
            if tag != "-":
                new.append(content)
                new_left -= 1
        complete = old_left == 0 and new_left == 0
        # A hunk that adds no line names the line it follows, not the line it starts at.
        hunks.append((path, start if empty_new else start - 1, old, new if complete else None))
    return hunks


def reverse_apply(current, hunks):
    """The lines before the change, or None when the diff does not fit the current file."""
    before, position = [], 0
    for _, start, old, new in sorted(hunks, key=lambda hunk: hunk[1]):
        if new is None or start < position or start > len(current) or current[start:start + len(new)] != new:
            return None
        before += current[position:start] + old
        position = start + len(new)
    return before + current[position:]


def outside_section(lines):
    parsed, kinds, _ = scan("".join(line + "\n" for line in lines))
    inside = {index for start, end in find_sections(parsed, kinds) for index in range(start, end)}
    return [content_of(line) for index, line in enumerate(parsed) if index not in inside]


def staleness(feature, block, status, diff_path):
    """``(possibly stale, why)``: the specification changed outside the section without a new confirmation."""
    unknown = "the diff cannot be read against the current spec.md, so a change outside the section cannot be ruled out"
    try:
        diff = pathlib.Path(diff_path).read_bytes().decode("utf-8", errors="replace")
    except OSError:
        return True, unknown
    hunks = diff_hunks(diff)
    target = f"{feature.parent.name}/{feature.name}/spec.md"
    named = [hunk for hunk in hunks if hunk[0] is not None]
    if named:
        hunks = [hunk for hunk in named if hunk[0] == target or hunk[0].endswith("/" + target)]
    if not hunks:
        if diff.strip() and (not named or re.search(rf"^diff --git .*{re.escape(target)}", diff, re.M)):
            return True, unknown
        return False, None
    current = (read_text(feature / "spec.md") or "").splitlines()
    before = reverse_apply(current, hunks)
    if before is None:
        return True, unknown
    if outside_section([line.lstrip("\ufeff") for line in before]) == outside_section(current):
        return False, None
    earlier, problems = extract_block("".join(line + "\n" for line in before))
    absent = [item["code"] for item in problems] in (["missing_section"], ["missing_block"])
    confirmed_anew = (
        status == "confirmed" and (not problems or absent)
        and not same_decision(recorded_decision(earlier), block.get("decision"))
    )
    if confirmed_anew:
        return False, None
    return True, "spec.md changed outside the risk section without a new confirmation"


def cmd_pr_evaluate(args):
    """A reference reading of the contract's consumer rules. It routes nothing and blocks nothing."""
    text = read_text(args.pr)
    if text is None:
        return EXIT_FAIL, {"diagnostics": [diagnostic("missing_field", "the text cannot be read", args.pr)]}
    feature = pathlib.Path(args.feature_dir).resolve()
    block, status, classification, found = read_declaration(args.feature_dir)
    reference = parse_reference(feature, text)
    floor = declared_floor(feature, block, classification, reference)
    combined = highest(floor, args.observed)
    criteria = project_criteria(feature / "spec.md")
    stale, why = (None, None) if args.spec_diff is None else staleness(feature, block, status, args.spec_diff)
    return EXIT_OK, {
        "declared_status": status,
        "declared_class": classification,
        "declared_floor": floor,
        "observed_class": args.observed,
        "combined_class": combined,
        "below_recommendation": block["decision"]["below_recommendation"] if status == "confirmed" else None,
        "reference": reference,
        "routing": routing_guidance(block, status, reference, combined, criteria),
        "possibly_stale": stale,
        "stale_reason": why,
        "diagnostics": found,
    }


def cmd_align(args):
    spec = pathlib.Path(args.feature_dir) / "spec.md"
    block, found = load_spec(spec)
    if found:
        status, classification = unreadable_status(found), None
    else:
        found = check_block(block, project_criteria(spec))
        status, classification = effective(block, found)
    if status in ("missing", "malformed"):
        if block is None and [item["code"] for item in found] in (["missing_section"], ["missing_block"]):
            found.append(diagnostic(
                found[0]["code"], "declared risk is missing: run the initial assessment; no class is inferred", HEADING
            ))
        result = {"status": status, "classification": None, "task_alignment": None, "diagnostics": found}
        return EXIT_FAIL, result
    result = {"status": status, "classification": classification}
    result.update(align_feature(args.feature_dir, block))
    result["diagnostics"] = found
    return EXIT_OK, result


def without_comments(text):
    """The text without its closed HTML comments, found in one pass."""
    kept, position = [], 0
    while True:
        start = text.find("<!--", position)
        end = text.find("-->", start + 4) if start >= 0 else -1
        if end < 0:
            return "".join(kept) + text[position:]
        kept.append(text[position:start])
        position = end + 3


def read_existing(text):
    """The block already stored, or the reasons the section must not be overwritten."""
    block, found = extract_block(text)
    codes = [item["code"] for item in found]
    if codes == ["missing_section"]:
        return None, []
    if codes == ["missing_block"]:
        lines, kinds, _ = scan(text)
        start, end = find_sections(lines, kinds)[0]
        body = without_comments("".join(lines[start + 1:end]))
        if not body.strip():
            return None, []
    if found:
        advice = diagnostic(
            codes[0], "the existing section cannot be trusted and is left unchanged: "
            "repair or remove it, then re-run the assessment", HEADING,
        )
        return None, [*found, advice]
    return block, []


def recorded_decision(block):
    """The human confirmation a block holds, which must never be dropped, or None."""
    decided = block.get("decision") if block else None
    if is_object(decided) and is_class(decided.get("classification")) and is_human(decided.get("confirmed_by")):
        return decided
    return None


def same_decision(first, second):
    if not is_object(first) or not is_object(second):
        return False
    return all(first.get(name) == second.get(name) for name in DECISION_FIELDS)


def carry_over(old, new, known, location, notes):
    """Copy the fields the contract does not define from an old object into its replacement."""
    if not is_object(old) or not is_object(new):
        return
    for name, value in old.items():
        if name not in known and name not in new:
            new[name] = value
            notes.append(diagnostic(
                "unknown_field", f"{location}{name} was kept from the existing block", location + name, "warning"
            ))


def keep_unknown(existing, block, unchanged):
    """Unknown data in the stored block is never dropped by a rewrite."""
    notes = []
    carry_over(existing, block, BLOCK_FIELDS, "", notes)
    carry_over(existing.get("recommendation"), block.get("recommendation"), RECOMMENDATION_FIELDS,
               "recommendation.", notes)
    if unchanged:
        carry_over(existing.get("decision"), block.get("decision"), DECISION_FIELDS, "decision.", notes)
    for name in ("verification_obligations", "removed_obligations", "failure_scenarios"):
        replacements = {item.get("id"): item for item in entries(block, name) if is_text(item.get("id"))}
        for item in entries(existing, name):
            ident = item.get("id")
            if is_text(ident) and ident in replacements:
                carry_over(item, replacements[ident], ENTRY_FIELDS, f"{name}.{ident}.", notes)
    old_factors, factors = existing.get("risk_factors"), block.get("risk_factors")
    if is_text_list(old_factors) and isinstance(factors, list):
        for factor in old_factors:
            if factor not in RISK_FACTORS and factor not in factors:
                factors.append(factor)
                notes.append(diagnostic(
                    "unknown_factor", f"unknown risk factor {shown(factor)} was kept from the existing block",
                    "risk_factors", "warning",
                ))
    return notes


def refusal(message, location="decision"):
    return diagnostic("downgrade_refused", message, location)


def empty_decision(block):
    """An unconfirmed assessment is saved with every decision field present and null."""
    if block.get("assessment_status") != "incomplete":
        return
    decided = block.get("decision")
    if decided is None:
        block["decision"] = dict.fromkeys(DECISION_FIELDS)
    elif is_object(decided):
        for name in DECISION_FIELDS:
            decided.setdefault(name, None)


def check_supersede(existing, block):
    """A confirmed decision changes only through a new confirmation that keeps the old one first."""
    recorded = recorded_decision(existing)
    history = existing.get("superseded_decisions", []) if existing else []
    if not isinstance(history, list):
        return [refusal("the existing superseded decisions cannot be read", "superseded_decisions")]
    expected = history
    if recorded and not same_decision(recorded, block.get("decision")):
        if block.get("assessment_status") != "confirmed":
            return [refusal(
                f"the confirmed class {recorded['classification']} stays until the developer confirms a change"
            )]
        expected = [recorded, *history]
        decided = block.get("decision")
        when = decided.get("confirmed_on") if is_object(decided) else None
        if is_date(when) and is_date(recorded.get("confirmed_on")) and when < recorded["confirmed_on"]:
            return [refusal("a new confirmation cannot be dated before the one it replaces", "decision.confirmed_on")]
    if block.get("superseded_decisions") != expected:
        return [refusal(
            "superseded_decisions must hold every earlier confirmation, newest first, and nothing else; "
            "a changed decision puts the one it replaces first",
            "superseded_decisions",
        )]
    return []


def identifiers(block, name):
    return [item["id"] for item in entries(block, name) if isinstance(item.get("id"), str)]


def applied_defaults(block, criteria):
    """Whether the criteria this assessment applied were the extension's own defaults."""
    version = block.get("criteria_version")
    if version == BUILT_IN:
        return True
    return bool(criteria) and criteria["uses_defaults"] and version == criteria["version"]


def check_current_version(existing, block, criteria):
    """A newly assessed block records the version of the criteria in force."""
    version = block.get("criteria_version")
    current = criteria["version"] if criteria else BUILT_IN
    if version == current or (existing and version == existing.get("criteria_version")):
        return []
    return [diagnostic(
        "invalid_value", f"criteria_version must be {shown(current)}, the criteria in force, not {shown(version)}",
        "criteria_version",
    )]


def check_identifiers_kept(existing, block):
    """An obligation ID is never dropped from the record, and a removed one never returns."""
    if not existing:
        return []
    current = identifiers(block, "verification_obligations")
    removed = identifiers(block, "removed_obligations")
    found = []
    for ident in identifiers(existing, "verification_obligations"):
        if ident not in current and ident not in removed:
            found.append(diagnostic(
                "invalid_value", f"{ident} is missing: move a removed obligation to removed_obligations",
                "verification_obligations",
            ))
    for ident in identifiers(existing, "removed_obligations"):
        if ident not in removed:
            found.append(diagnostic(
                "invalid_value", f"{ident} was removed earlier: its record stays and the ID is never reused",
                "removed_obligations",
            ))
    return found


def check_recheck(existing, block):
    """A re-check never recommends or applies a lower classification."""
    if existing is None:
        return [diagnostic("missing_section", "there is no declared assessment to re-check", HEADING)]
    recorded = recorded_decision(existing)
    if not recorded:
        return []
    found = []
    confirmed = recorded["classification"]
    recommended = of(block, "recommendation").get("classification")
    if is_class(recommended) and rank(recommended) < rank(confirmed):
        found.append(refusal(
            f"a re-check cannot recommend {recommended}, below the confirmed {confirmed}",
            "recommendation.classification",
        ))
    earlier = of(existing, "recommendation").get("classification")
    if recorded.get("below_recommendation") and is_class(recommended) and is_class(earlier) \
            and rank(recommended) < rank(earlier):
        found.append(refusal(
            f"a re-check cannot lower the recommendation the confirmation was flagged against ({earlier})",
            "recommendation.classification",
        ))
    applied = of(block, "decision").get("classification")
    if is_class(applied) and rank(applied) < rank(confirmed):
        found.append(refusal(f"a re-check cannot apply {applied}, below the confirmed {confirmed}"))
    return found


def cmd_write(args):
    text = read_text(args.spec)
    if text is None:
        return refused([diagnostic("missing_section", "the specification cannot be read", args.spec)])
    existing, found = read_existing(text)
    if found:
        return refused(found)
    block, found = load_new_block(args.block)
    if found:
        return refused(found)
    criteria = project_criteria(args.spec, args.criteria)
    warnings = criteria_warnings(criteria) if criteria else [unreadable_criteria(DEFAULT_CRITERIA_PATH)]
    empty_decision(block)
    accept_rationale(block)
    recorded = recorded_decision(existing)
    unchanged = bool(recorded) and same_decision(recorded, block.get("decision"))
    notes = keep_unknown(existing, block, unchanged) if existing else []
    if not unchanged:
        notes += apply_below_rule(block, criteria)
    derive_alignment(pathlib.Path(args.spec).parent, existing, block, args.mode)
    found = check_block(block, criteria)
    if not unchanged:
        found += check_current_version(existing, block, criteria)
        for item in found:
            # A new assessment must record the minimum its criteria give; reading an old one only warns.
            if item["location"] == "recommendation.highest_factor_minimum":
                item["severity"] = "error"
    found += check_supersede(existing, block) + check_identifiers_kept(existing, block)
    if args.mode == "recheck":
        found += check_recheck(existing, block)
    if has_errors(found):
        return refused(notes + found + warnings)
    notes += warnings
    rendered = render_section(block, applied_defaults(block, criteria))
    replace_file(args.spec, replace_section(text, rendered).encode("utf-8"))
    status, classification = effective(block, found)
    return EXIT_OK, {"written": True, "status": status, "classification": classification, "diagnostics": notes + found}


def cmd_extract(args):
    block, found = load_spec(args.spec)
    return (EXIT_NO_BLOCK if found else EXIT_OK), {"block": block, "diagnostics": found}


def is_text(value):
    return isinstance(value, str) and bool(value.strip())


def is_date(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return False
    try:
        datetime.date.fromisoformat(value)
    except ValueError:
        return False
    return True


def shown(value):
    return json.dumps(value)[:80]


class Checker:
    """Collects the diagnostics of one declared block."""

    def __init__(self, block, criteria=None):
        self.block = block
        self.criteria = criteria
        self.found = []
        self.factors = set(RISK_FACTORS)
        if criteria:
            self.factors.update(rule["factor"] for rule in criteria["factor_rules"])

    def error(self, code, location, message):
        self.found.append(diagnostic(code, message, location))

    def warning(self, code, location, message):
        self.found.append(diagnostic(code, message, location, "warning"))

    def field(self, holder, name, test, expected, prefix=""):
        """Require a field of an object and test its value. Returns whether it passed."""
        location = prefix + name
        if name not in holder:
            self.error("missing_field", location, f"{location} is required")
            return False
        if not test(holder[name]):
            self.error("invalid_value", location, f"{location} must be {expected}, not {shown(holder[name])}")
            return False
        return True

    def known(self, holder, names, prefix=""):
        """Report fields the contract does not define. They are kept, never dropped."""
        for name in holder:
            if name not in names:
                location = prefix + name
                if "score" in name.lower():
                    self.error("invalid_value", location, f"{location}: a numeric risk score is not accepted")
                else:
                    self.warning("unknown_field", location, f"{location} is not a known field; it is kept")


BLOCK_FIELDS = (
    "schema_version", "assessment_status", "assessed_on", "criteria_version", "recommendation", "decision",
    "superseded_decisions", "risk_factors", "affected_components", "business_impact", "failure_scenarios",
    "verification_obligations", "removed_obligations", "required_review", "residual_risk", "task_alignment",
    "obligation_scope",
)
RECOMMENDATION_FIELDS = (
    "source", "classification", "rationale", "criteria_cited", "highest_factor_minimum", "new_risk_facts",
)
DECISION_FIELDS = (
    "classification", "confirmed_by", "confirmed_on", "rationale", "rationale_source", "below_recommendation",
    "critical_review",
)
# The fields of an obligation, a removed obligation or a failure scenario.
ENTRY_FIELDS = ("id", "requirement", "priority", "method", "rationale", "provenance", "scenario", "consequence")

A_CLASS = "one of " + ", ".join(CLASSES)


def is_class(value):
    return isinstance(value, str) and value in CLASSES


def is_object(value):
    return isinstance(value, dict)


def is_text_list(value):
    return isinstance(value, list) and all(is_text(item) for item in value)


SECTION_FIELDS = (
    ("failure_scenarios", lambda value: isinstance(value, list), "a list"),
    ("verification_obligations", lambda value: isinstance(value, list), "a list"),
    ("required_review", lambda value: isinstance(value, dict), "an object with roles and a rationale"),
)


def check_sections(check):
    """Every drafted section is present; what is unknown is said, not left out."""
    for name, test, expected in SECTION_FIELDS:
        check.field(check.block, name, test, expected)


PRIORITIES = ("mandatory", "recommended")
METHODS = ("automated", "manual", "independent_review", "other")
OBLIGATION_ID = re.compile(r"RVO-\d{3,}")
SCENARIO_ID = re.compile(r"RS-\d{3,}")


def identifier(pattern):
    return lambda value: isinstance(value, str) and bool(pattern.fullmatch(value))


def one_of(values):
    return lambda value: isinstance(value, str) and value in values


OBLIGATION = (
    ("id", identifier(OBLIGATION_ID), "an ID such as RVO-001"),
    ("requirement", is_text, "non-empty text"),
    ("priority", one_of(PRIORITIES), "mandatory or recommended"),
    ("method", one_of(METHODS), ", ".join(METHODS)),
    ("rationale", is_text, "non-empty text"),
)
SCENARIO = (
    ("id", identifier(SCENARIO_ID), "an ID such as RS-001"),
    ("scenario", is_text, "non-empty text"),
    ("consequence", is_text, "non-empty text"),
)


CURRENT_PROVENANCE = ("ai_accepted", "human_edited", "human_added")
REMOVED_PROVENANCE = ("human_removed",)
TEXT_PROVENANCE = ("ai_accepted", "human_edited")


def by(values):
    return ("provenance", one_of(values), " or ".join(values))


def check_list(check, name, rules):
    """Check every object of a list field. Returns ``(prefix, item)`` for each object."""
    value = check.block.get(name)
    found = []
    for index, item in enumerate(value if isinstance(value, list) else []):
        prefix = f"{name}[{index}]"
        if not is_object(item):
            check.error("invalid_value", prefix, f"{prefix} must be an object")
            continue
        check.known(item, ENTRY_FIELDS, prefix + ".")
        for field, test, expected in rules:
            check.field(item, field, test, expected, prefix + ".")
        found.append((prefix, item))
    return found


def check_unique(check, items):
    seen = set()
    for prefix, item in items:
        ident = item.get("id")
        if not isinstance(ident, str):
            continue
        if ident in seen:
            check.error("invalid_value", f"{prefix}.id", f"{ident} is used more than once; IDs are never reused")
        seen.add(ident)


def check_items(check):
    current = check_list(check, "verification_obligations", (*OBLIGATION, by(CURRENT_PROVENANCE)))
    check.field(check.block, "removed_obligations", lambda value: isinstance(value, list), "a list")
    removed = check_list(check, "removed_obligations", (*OBLIGATION, by(REMOVED_PROVENANCE)))
    check_unique(check, current + removed)
    check_unique(check, check_list(check, "failure_scenarios", (*SCENARIO, by(CURRENT_PROVENANCE))))
    for name in ("business_impact", "residual_risk"):
        item = check.block.get(name)
        if is_object(item):
            check.known(item, ("text", "provenance"), name + ".")
            check.field(item, "text", is_text, "non-empty text (Unknown when unknown)", name + ".")
            check.field(item, *by(TEXT_PROVENANCE), prefix=name + ".")


COMPONENT_FIELDS = ("id", "kind", "status")


def check_components(check):
    """Optional, declared and unverified. Classification never reads them."""
    if "affected_components" not in check.block:
        return
    if not check.field(check.block, "affected_components", lambda value: isinstance(value, list), "a list"):
        return
    for index, item in enumerate(check.block["affected_components"]):
        prefix = f"affected_components[{index}]"
        if not is_object(item):
            check.error("invalid_value", prefix, f"{prefix} must be an object")
            continue
        prefix += "."
        check.known(item, COMPONENT_FIELDS, prefix)
        check.field(item, "id", is_text, "a C4 element ID or a label", prefix)
        check.field(item, "kind", one_of(("c4", "label")), "c4 or label", prefix)
        check.field(item, "status", one_of(("declared_unverified",)), "declared_unverified", prefix)


def unknown_roles(roles, criteria):
    """The role IDs that the project's vocabulary, or the default one, does not define."""
    vocabulary = (criteria or {}).get("roles") or default_rows()["roles"]
    known = {row["role_id"] for row in vocabulary}
    return [role for role in roles if role not in known]


def check_review(check):
    """Required review is expressed as role IDs; who holds a role is the consumer's business."""
    review = check.block.get("required_review")
    if not is_object(review):
        return
    prefix = "required_review."
    check.known(review, ("roles", "rationale"), prefix)
    check.field(review, "rationale", lambda value: isinstance(value, str), "text", prefix)
    if not check.field(review, "roles", is_text_list, "a list of role IDs", prefix):
        return
    for role in unknown_roles(review["roles"], check.criteria):
        check.warning("unknown_role", prefix + "roles", f"the role {shown(role)} is not defined; it is kept")
    if not review["roles"] and not is_text(review.get("rationale")):
        check.error("invalid_value", prefix + "rationale", "required_review.rationale must say why no role is needed")


def scope_form(entry):
    """Whether a scope entry is exactly one of the three documented forms."""
    if not is_object(entry):
        return False
    names = set(entry)
    tasks_listed = is_text_list(entry.get("tasks")) and bool(entry.get("tasks"))
    if names == {"tasks", "paths"}:
        return tasks_listed and is_text_list(entry["paths"]) and bool(entry["paths"])
    if entry.get("status") != "unmapped":
        return False
    if names == {"tasks", "status", "reason"}:
        return tasks_listed and entry["reason"] == "no_paths"
    return names == {"status", "reason"} and entry["reason"] == "no_citing_task"


def check_scope(check):
    """Written by the re-check only. Classification never reads it."""
    if "obligation_scope" not in check.block:
        return
    if not check.field(check.block, "obligation_scope", is_object, "an object keyed by obligation ID"):
        return
    scope = check.block["obligation_scope"]
    held = identifiers(check.block, "verification_obligations")
    for ident, entry in scope.items():
        location = f"obligation_scope.{ident}"
        if not scope_form(entry):
            check.error(
                "invalid_value", location,
                f"{location} must be tasks and paths, tasks unmapped with no_paths, or unmapped with no_citing_task",
            )
        if ident not in held:
            check.warning("invalid_value", location, f"{ident} is not a current obligation; re-run the re-check")
    for ident in held:
        if ident not in scope:
            check.warning(
                "invalid_value", "obligation_scope", f"{ident} has no scope entry; re-run the re-check"
            )


ALIGNMENT_STATUSES = ("not_applicable", "unavailable", "clear", "gaps")
ALIGNMENT_FIELDS = ("status", "checked_on", "gaps", "orphaned_references", "missing_inputs", "late_assessment")


def check_alignment(check):
    if not check.field(check.block, "task_alignment", is_object, "an object"):
        return
    alignment = check.block["task_alignment"]
    prefix = "task_alignment."
    check.known(alignment, ALIGNMENT_FIELDS, prefix)
    check.field(alignment, "status", one_of(ALIGNMENT_STATUSES), ", ".join(ALIGNMENT_STATUSES), prefix)
    check.field(alignment, "checked_on", lambda value: value is None or is_date(value), "a date or null", prefix)
    for name in ("gaps", "orphaned_references", "missing_inputs"):
        check.field(alignment, name, is_text_list, "a list of text", prefix)
    check.field(alignment, "late_assessment", lambda value: isinstance(value, bool), "true or false", prefix)
    if alignment.get("status") == "clear" and (alignment.get("missing_inputs") or alignment.get("gaps")):
        check.error("invalid_value", prefix + "status", "alignment cannot be clear with a gap or a missing input")


def check_core(check):
    block = check.block
    check.known(block, BLOCK_FIELDS)
    check.field(block, "assessment_status", lambda value: value in STATUSES, "confirmed or incomplete")
    check.field(block, "assessed_on", is_date, "an ISO 8601 date")
    if check.field(block, "risk_factors", is_text_list, "a list of risk factor IDs"):
        for factor in block["risk_factors"]:
            if factor not in check.factors:
                check.warning("unknown_factor", "risk_factors", f"unknown risk factor {shown(factor)}; it is kept")
    for name in ("business_impact", "residual_risk"):
        check.field(block, name, is_object, "an object with text and provenance")


RATIONALE_SOURCES = ("ai_accepted", "human_written")
ACCEPTED_RATIONALE = "Accepted AI rationale."


def accept_rationale(block):
    """Confirming the recommended class with no rationale of one's own accepts the AI's rationale."""
    decided, recommended = block.get("decision"), block.get("recommendation")
    if block.get("assessment_status") != "confirmed" or not is_object(decided) or not is_object(recommended):
        return
    if decided.get("classification") == recommended.get("classification") and not is_text(decided.get("rationale")):
        decided["rationale"] = recommended.get("rationale")
        decided["rationale_source"] = "ai_accepted"

CONFIRMATION = (
    ("classification", is_class, A_CLASS),
    ("confirmed_on", is_date, "an ISO 8601 date"),
    ("rationale", is_text, "non-empty text"),
    ("rationale_source", lambda value: value in RATIONALE_SOURCES, "ai_accepted or human_written"),
    ("below_recommendation", lambda value: isinstance(value, bool), "true or false"),
)


def check_recommendation(check):
    if not check.field(check.block, "recommendation", is_object, "an object"):
        return
    recommended = check.block["recommendation"]
    check.known(recommended, RECOMMENDATION_FIELDS, "recommendation.")
    check.field(recommended, "source", lambda value: value == "AI", '"AI"', "recommendation.")
    check.field(recommended, "classification", is_class, A_CLASS, "recommendation.")
    check.field(recommended, "rationale", is_text, "non-empty text", "recommendation.")
    for name in ("criteria_cited", "new_risk_facts"):
        if name in recommended:
            check.field(recommended, name, is_text_list, "a list of text", "recommendation.")


def is_human(label):
    """Whether a confirmer label names someone other than an agent. It does not authenticate anyone."""
    if not isinstance(label, str):
        return False
    # Invisible characters and look-alike widths must not hide an agent's name.
    plain = "".join(char for char in unicodedata.normalize("NFKC", label) if unicodedata.category(char) != "Cf")
    words = [word for word in re.split(r"[\W\d_]+", plain.casefold()) if word]
    return bool(words) and not AGENT_WORDS.intersection(words)


def check_confirmer(check, decided):
    if not is_human(decided.get("confirmed_by")):
        check.error(
            "agent_confirmer", "decision.confirmed_by",
            f"{shown(decided.get('confirmed_by'))} is empty or names an agent: the assessment is unconfirmed",
        )


def check_rationale_source(check, decided):
    """The AI's words are never recorded as the developer's."""
    recommended = check.block.get("recommendation")
    drafted = {ACCEPTED_RATIONALE, recommended.get("rationale") if is_object(recommended) else None}
    rationale = decided.get("rationale")
    if decided.get("rationale_source") == "human_written" and isinstance(rationale, str) and rationale in drafted:
        check.error(
            "invalid_value", "decision.rationale_source",
            "the rationale is the AI's own text, so it cannot be recorded as human_written",
        )


def rank(classification):
    return CLASSES.index(classification)


def is_below(confirmed, recommended, minimum):
    return any(is_class(other) and rank(confirmed) < rank(other) for other in (recommended, minimum))


def factor_minimum(factors, criteria):
    """The highest minimum class of the project factor rules that apply, or None."""
    minimums = [
        rule["minimum_class"]
        for rule in (criteria["factor_rules"] if criteria else [])
        if rule["factor"] in factors and is_class(rule["minimum_class"])
    ]
    return max(minimums, key=rank) if minimums else None


def check_recorded_minimum(check):
    """The recorded factor minimum agrees with the criteria the assessment says it used.

    Criteria that have changed since are not applied to an earlier assessment (FR-026).
    """
    block = check.block
    recommended, factors = block.get("recommendation"), block.get("risk_factors")
    if not is_object(recommended) or not is_text_list(factors):
        return
    recorded = recommended.get("highest_factor_minimum")
    if recorded is not None and not is_class(recorded):
        field = "recommendation.highest_factor_minimum"
        check.error("invalid_value", field, f"highest_factor_minimum must be {A_CLASS} or null")
        return
    version = block.get("criteria_version")
    if check.criteria:
        applies = version == check.criteria["version"]
    else:
        applies = version == BUILT_IN
    expected = factor_minimum(factors, check.criteria)
    if applies and recorded != expected:
        check.warning(
            "invalid_value", "recommendation.highest_factor_minimum",
            f"highest_factor_minimum is {shown(recorded)} but the criteria give {shown(expected)}",
        )


def check_below(check, decided):
    """below_recommendation is true exactly when confirmed below the recommendation or a minimum."""
    recommended = check.block.get("recommendation")
    flag, confirmed = decided.get("below_recommendation"), decided.get("classification")
    if not is_object(recommended) or not isinstance(flag, bool) or not is_class(confirmed):
        return
    minimum = recommended.get("highest_factor_minimum")
    below = is_below(confirmed, recommended.get("classification"), minimum)
    if below and not flag and recommended.get("new_risk_facts") and not is_below(confirmed, None, minimum):
        # A re-check raised the recommendation after the confirmation; only the developer changes it.
        check.warning(
            "invalid_value", "recommendation.classification",
            f"the re-check recommends {recommended.get('classification')}, above the confirmed {confirmed}: "
            "a higher recommendation awaits confirmation",
        )
    elif flag != below:
        check.error(
            "invalid_value", "decision.below_recommendation",
            f"below_recommendation must be {shown(below)} for this class",
        )
    if flag and decided.get("rationale_source") != "human_written":
        check.error(
            "invalid_value", "decision.rationale_source",
            "a class below the recommendation needs a rationale written by the developer",
        )


def apply_below_rule(block, criteria):
    """Set the flag on a new confirmation; without the developer's reason, save it as incomplete.

    Returns the diagnostics that tell the developer what happened.
    """
    decided, recommended = block.get("decision"), block.get("recommendation")
    if block.get("assessment_status") != "confirmed" or not is_object(decided) or not is_object(recommended):
        return []
    confirmed = decided.get("classification")
    if not is_class(confirmed) or not is_human(decided.get("confirmed_by")):
        return []
    minimum = factor_minimum(block.get("risk_factors") or [], criteria) if criteria else None
    below = is_below(confirmed, recommended.get("classification"), minimum or recommended.get("highest_factor_minimum"))
    decided["below_recommendation"] = below
    own = (
        decided.get("rationale_source") == "human_written"
        and is_text(decided.get("rationale"))
        and decided["rationale"] not in (ACCEPTED_RATIONALE, recommended.get("rationale"))
    )
    if not below or own:
        return []
    block["assessment_status"] = "incomplete"
    block["decision"] = dict.fromkeys(DECISION_FIELDS)
    return [diagnostic(
        "missing_field",
        f"saved as incomplete: confirming {confirmed} below the recommendation or a factor minimum "
        "needs a rationale you write yourself",
        "decision.rationale",
        "warning",
    )]


def entries(block, name):
    """The objects of a list field of a block, ignoring anything else."""
    value = block.get(name)
    return [item for item in value if is_object(item)] if isinstance(value, list) else []


def check_critical_review(check, decided):
    """Confirming Critical records a review of every failure scenario and mandatory obligation."""
    if decided.get("classification") != "Critical":
        return
    review = decided.get("critical_review")
    review = review if is_object(review) else {}
    required = {
        "reviewed_scenarios": [item.get("id") for item in entries(check.block, "failure_scenarios")],
        "reviewed_mandatory_obligations": [
            item.get("id") for item in entries(check.block, "verification_obligations")
            if item.get("priority") == "mandatory"
        ],
    }
    for name, wanted in required.items():
        listed = review.get(name)
        if not isinstance(listed, list):
            problem = "has no list"
        else:
            missing = [str(ident) for ident in wanted if ident not in listed]
            if not missing:
                continue
            problem = "does not list " + ", ".join(missing)
        check.error(
            "critical_review_incomplete", f"decision.critical_review.{name}",
            f"the Critical review record {problem}: the assessment is incomplete",
        )


def check_decision(check):
    """Only a human decision confirms. An incomplete assessment holds no part of one."""
    if not check.field(check.block, "decision", is_object, "an object"):
        return
    decided = check.block["decision"]
    check.known(decided, DECISION_FIELDS, "decision.")
    status = check.block.get("assessment_status")
    if status == "incomplete":
        for name in DECISION_FIELDS:
            if decided.get(name) is not None:
                check.error(
                    "invalid_value", f"decision.{name}", f"decision.{name} must be null while incomplete"
                )
    elif status == "confirmed":
        for name, test, expected in CONFIRMATION:
            check.field(decided, name, test, expected, "decision.")
        check_confirmer(check, decided)
        check_rationale_source(check, decided)
        check_below(check, decided)
        check_critical_review(check, decided)


def check_history(check):
    """Superseded decisions are earlier human confirmations."""
    if not check.field(check.block, "superseded_decisions", lambda value: isinstance(value, list), "a list"):
        return
    for index, earlier in enumerate(check.block["superseded_decisions"]):
        prefix = f"superseded_decisions[{index}]"
        if not is_object(earlier):
            check.error("invalid_value", prefix, f"{prefix} must be an object")
            continue
        check.field(earlier, "classification", is_class, A_CLASS, prefix + ".")
        check.field(earlier, "confirmed_by", is_human, "a person's name", prefix + ".")
        check.field(earlier, "confirmed_on", is_date, "an ISO 8601 date", prefix + ".")


def check_version(check):
    """The criteria version an assessment used: a decision-log date or the built-in defaults."""
    valid = check.field(
        check.block, "criteria_version", lambda value: value == BUILT_IN or is_date(value),
        f'a decision-log date or "{BUILT_IN}"',
    )
    version = check.block.get("criteria_version")
    dated = valid and check.criteria and is_date(version)
    if dated and version not in [row["date"] for row in check.criteria["decision_log"]]:
        check.warning("invalid_value", "criteria_version", f"the criteria decision log holds no entry dated {version}")


def check_citations(check):
    """An assessment made with a project criteria file names the criteria it relied on."""
    recommended = check.block.get("recommendation")
    if not is_object(recommended) or not is_date(check.block.get("criteria_version")):
        return
    if not recommended.get("criteria_cited"):
        check.error(
            "invalid_value", "recommendation.criteria_cited",
            "recommendation.criteria_cited is empty although project criteria were used",
        )


def check_block(block, criteria=None):
    """Every diagnostic of a parsed block."""
    check = Checker(block, criteria)
    check_core(check)
    check_sections(check)
    check_items(check)
    check_alignment(check)
    check_components(check)
    check_review(check)
    check_scope(check)
    check_recommendation(check)
    check_decision(check)
    check_history(check)
    check_version(check)
    check_citations(check)
    check_recorded_minimum(check)
    return check.found


def project_criteria(spec, explicit=None):
    """The criteria that apply to a specification, or None when its project has no file."""
    path = explicit or find_criteria(spec)
    return read_criteria(path) if path else None


def criteria_warnings(criteria):
    return list(criteria["diagnostics"]) if criteria else []


# Errors that mean "no human has confirmed this", as opposed to a block that cannot be understood.
UNCONFIRMED = ("agent_confirmer", "critical_review_incomplete")
# An error that is surfaced while the block stays authoritative.
SURFACED = ("summary_mismatch",)


def effective(block, found):
    """The status and class a reader may rely on. Only a valid confirmed block yields a class."""
    errors = [item["code"] for item in found if item["severity"] == "error" and item["code"] not in SURFACED]
    if errors:
        return ("incomplete" if all(code in UNCONFIRMED for code in errors) else "malformed"), None
    if block.get("assessment_status") != "confirmed":
        return "incomplete", None
    return "confirmed", block["decision"]["classification"]


def serialise(block):
    """The block as JSON, keeping field order, unknown fields and unknown values."""
    text = json.dumps(block, indent=2, ensure_ascii=False)
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        return json.dumps(block, indent=2)
    return text


def has_errors(found):
    return any(item["severity"] == "error" for item in found)


def unreadable_status(found):
    return "missing" if [item["code"] for item in found] == ["missing_section"] else "malformed"


def cmd_validate(args):
    block, found = load_spec(args.spec)
    if found:
        result = {"status": unreadable_status(found), "classification": None, "block": None, "diagnostics": found}
        return EXIT_FAIL, result
    criteria = project_criteria(args.spec, args.criteria)
    found = check_block(block, criteria) + check_summary(read_text(args.spec), block)
    found += criteria_warnings(criteria)
    status, classification = effective(block, found)
    result = {"status": status, "classification": classification, "block": block, "diagnostics": found}
    return (EXIT_FAIL if has_errors(found) else EXIT_OK), result


def not_implemented(args):
    return EXIT_FAIL, {"diagnostics": [diagnostic("not_implemented", "this subcommand is not implemented yet")]}


def build_parser():
    output = argparse.ArgumentParser(add_help=False)
    output.add_argument("--text", action="store_true", help="human-readable output instead of JSON")
    parser = argparse.ArgumentParser(prog="declared_risk.py", description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)

    def add(group, name, handler):
        sub = group.add_parser(name, parents=[output])
        sub.set_defaults(handler=handler)
        return sub

    add(commands, "extract", cmd_extract).add_argument("--spec", required=True)
    sub = add(commands, "validate", cmd_validate)
    sub.add_argument("--spec", required=True)
    sub.add_argument("--criteria")

    criteria = commands.add_parser("criteria").add_subparsers(dest="action", required=True)
    add(criteria, "read", cmd_criteria_read).add_argument("--path")
    add(criteria, "init", cmd_criteria_init).add_argument("--path")

    add(commands, "align", cmd_align).add_argument("--feature-dir", required=True)
    sub = add(commands, "write", cmd_write)
    sub.add_argument("--spec", required=True)
    sub.add_argument("--block", required=True)
    sub.add_argument("--mode", choices=("initial", "recheck"), default="initial")
    sub.add_argument("--criteria")

    pr_ref = commands.add_parser("pr-ref").add_subparsers(dest="action", required=True)
    # Here --text names the input file, as the contract defines it, so output is always JSON.
    sub = pr_ref.add_parser("parse")
    sub.set_defaults(handler=cmd_pr_parse)
    sub.add_argument("--feature-dir", required=True)
    source = sub.add_mutually_exclusive_group(required=True)
    source.add_argument("--text", dest="text_file")
    source.add_argument("--stdin", action="store_true")
    sub = add(pr_ref, "evaluate", cmd_pr_evaluate)
    sub.add_argument("--feature-dir", required=True)
    sub.add_argument("--pr", required=True)
    sub.add_argument("--observed", choices=("Low", "Normal", "Elevated", "Critical"))
    sub.add_argument("--spec-diff")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    code, result = args.handler(args)
    emit(result, getattr(args, "text", False) is True)
    return code


if __name__ == "__main__":
    sys.exit(main())
