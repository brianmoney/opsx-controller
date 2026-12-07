#!/usr/bin/env python3
"""Read-only structural validator for OPSX implementation plan documents.

The validator reads exactly one plan document, checks the documented structural
shape, prints one diagnostic per failure as ``<plan-path>:<line>: <CODE>:
<message>`` on stdout, and exits:

``0``
    The document satisfies every check; no diagnostic is printed.
``1``
    At least one diagnostic was printed.
``2``
    Usage or I/O error: no path, more than one path, a missing path, a
    directory, an unreadable path, or content that is not valid UTF-8.

The exit codes are deliberately distinct so a caller can tell "this plan is
wrong" from "I could not run the check".

It is standard-library only, self-contained, and read-only. It writes no file,
keeps no state between runs, dispatches nothing, spawns no subprocess, opens no
network connection, and never imports the deterministic runtime
(``orchestrator``, ``lib.orchestrator``, or ``lib.supervisor``). The parser is a
small reader for the documented shape — frontmatter scalars and block
sequences, the documented ``split_authorizations`` mapping shape, ATX ``##`` and
``###`` headings, and per-change ``**Field:**`` paragraphs — not a general YAML
or Markdown implementation. It never interprets prose.
"""

from __future__ import annotations

import os
import re
import sys

#: Every diagnostic code this validator can emit. Declared as one constant set
#: so a coverage test can prove the fixture corpus exercises all of them and
#: no test asserts an undeclared code.
DIAGNOSTIC_CODES = frozenset(
    (
        "ACCEPTANCE_INVALID",
        "CHANGE_FIELD_DUPLICATE",
        "CHANGE_FIELD_MISSING",
        "CHANGE_HEADING_MALFORMED",
        "CHANGE_OUTSIDE_PHASE",
        "CHANGE_SLUG_DUPLICATE",
        "DEPENDENCY_CYCLE",
        "DEPENDENCY_PHASE_UNKNOWN",
        "DEPENDENCY_UNKNOWN",
        "FRONTMATTER_MALFORMED",
        "FRONTMATTER_MISSING",
        "HUMAN_GATE_DUPLICATE",
        "HUMAN_GATE_UNKNOWN",
        "PHASE_WITHOUT_CHANGES",
        "SECTION_DUPLICATE",
        "SECTION_MISSING",
        "SPLIT_AGGREGATE_EXIT_EMPTY",
        "SPLIT_CHILD_INVALID",
        "SPLIT_CYCLE",
        "SPLIT_DEPENDENCY_ON_PARENT",
        "SPLIT_DEPENDENCY_UNKNOWN",
        "SPLIT_FIELD_INVALID",
        "SPLIT_FIELD_MISSING",
        "SPLIT_OBLIGATION_DUPLICATE",
        "SPLIT_OBLIGATION_EMPTY",
        "SPLIT_OBLIGATION_UNKNOWN",
        "SPLIT_PARENT_DUPLICATE",
        "SPLIT_PARENT_UNKNOWN",
        "SPLIT_PREDECESSOR_DROPPED",
    )
)

#: The documented fixed section set. ``## Capability Ownership`` is required in
#: every implementation plan; the disposition table inside it is optional and an
#: empty section is valid.
REQUIRED_SECTIONS = (
    "Purpose",
    "Capability Ownership",
    "Recommended Sequence",
    "Overall Completion Criteria",
    "Explicit Non-Goals",
    "Suggested Manual Gates",
)

#: The phase section form: ``## Phase N: <Name>``, at least one of which must
#: contain at least one ``### Change:`` block.
PHASE_SECTION = "Phase N"

#: The change-body fields required exactly once per change.
CHANGE_BODY_FIELDS = (
    "Purpose",
    "Depends on",
    "Capability",
    "Scope",
    "Out of scope",
    "Success parameters",
)

#: Optional change-body fields, each allowed at most once.
OPTIONAL_CHANGE_BODY_FIELDS = ("Acceptance",)

#: Accepted spellings for the capability field.
CHANGE_BODY_FIELD_ALIASES = {"Capabilities": "Capability"}

#: The single acceptance domain for the plan field and for node overrides.
PLAN_ACCEPTANCE_DOMAIN = ("poc", "phase", "release")

#: Exact kebab-case slug form: lower-case, starts with a letter, hyphen
#: separators.
SLUG_RE = re.compile(r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$")

_KEY_RE = re.compile(r"^([^:\s][^:]*):[ \t]*(.*)$")
_H1_RE = re.compile(r"^#\s+")
_H2_RE = re.compile(r"^##\s+(.*)$")
_H3_RE = re.compile(r"^###\s+(.*)$")
_PHASE_RE = re.compile(r"^##\s+Phase\s+(\d+)\s*:(.*)$")
_CHANGE_HEADING_RE = re.compile(r"^###\s+Change:(.*)$")
_FIELD_RE = re.compile(
    r"^\*\*(Purpose|Depends on|Capability|Capabilities|Scope|Out of scope"
    r"|Success parameters|Acceptance):\*\*[ \t]*(.*)$"
)
_BACKTICK_RE = re.compile(r"`([^`\n]+)`")
_PHASE_REFERENCE_RE = re.compile(r"\bPhase\s+(\d+)\b")

_EMPTY_SCALARS = ("", "~", "null", "Null", "NULL")
_WRITE_MODES = ("w", "a", "x", "+")


class Diagnostic:
    """One validation failure, bound to a line and a declared code."""

    __slots__ = ("line", "code", "message")

    def __init__(self, line, code, message):
        self.line = line
        self.code = code
        self.message = message

    def render(self, path):
        return "%s:%d: %s: %s" % (path, self.line, self.code, self.message)


class _Scalar:
    __slots__ = ("text", "line", "quoted")

    def __init__(self, text, line, quoted=False):
        self.text = text
        self.line = line
        #: A quoted scalar is literal content, never a comment or a null: the
        #: quote is what makes `"# proof"` a value rather than a comment.
        self.quoted = quoted


class _Seq:
    __slots__ = ("items", "line")

    def __init__(self, items, line):
        self.items = items
        self.line = line


class _Map:
    __slots__ = ("entries", "lines", "line")

    def __init__(self, line):
        self.entries = {}
        self.lines = {}
        self.line = line


class _FrontmatterError(Exception):
    def __init__(self, line, message):
        Exception.__init__(self, message)
        self.line = line
        self.message = message


class _UsageError(Exception):
    pass


class _Phase:
    __slots__ = ("number", "line", "changes")

    def __init__(self, number, line):
        self.number = number
        self.line = line
        self.changes = []


class _Field:
    __slots__ = ("name", "line", "lines")

    def __init__(self, name, line, first_text):
        self.name = name
        self.line = line
        self.lines = [(line, first_text)]

    def inline_text(self):
        return self.lines[0][1] if self.lines else ""

    def paragraph(self):
        """The field value plus continuation lines, up to the first blank line."""
        parts = []
        started = False
        for _lineno, text in self.lines:
            stripped = text.strip()
            if not stripped:
                if started:
                    break
                continue
            started = True
            parts.append(stripped)
        return " ".join(parts)

    def block(self):
        return "\n".join(text for _lineno, text in self.lines)


class _Change:
    __slots__ = ("slug", "line", "phase", "body", "fields")

    def __init__(self, slug, line, phase):
        self.slug = slug
        self.line = line
        self.phase = phase
        self.body = []
        self.fields = {}


class _Document:
    __slots__ = ("phases", "changes", "sections")

    def __init__(self):
        self.phases = []
        self.changes = []
        self.sections = {}


# ---------------------------------------------------------------------------
# Frontmatter parsing
# ---------------------------------------------------------------------------


def _unquote(text):
    value = text.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1]
    return value


def _was_quoted(text):
    """Whether a raw frontmatter value was written as a quoted scalar.

    A quoted scalar is literal content: the quote is what stops a leading ``#``
    from being a comment and stops ``null`` from being a null. Without the flag
    the parser would lose that distinction, which is exactly the false negative
    a quoted ``aggregate_exit`` exposed.
    """
    value = text.strip()
    return len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"')


def _tokenize(lines, start, end):
    tokens = []
    for index in range(start, end):
        raw = lines[index]
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        tokens.append((index + 1, indent, stripped))
    return tokens


def _parse_inline(text, line):
    value = text.strip()
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        items = []
        if inner:
            for chunk in inner.split(","):
                item = _unquote(chunk)
                if item:
                    items.append(_Scalar(item, line, _was_quoted(chunk)))
        return _Seq(items, line)
    return _Scalar(_unquote(value), line, _was_quoted(value))


def _parse_value(tokens, index, parent_indent, inline, line):
    if inline:
        return _parse_inline(inline, line), index
    if index < len(tokens) and tokens[index][1] > parent_indent:
        return _parse_node(tokens, index, tokens[index][1])
    return _Scalar("", line), index


def _parse_map(tokens, index, indent):
    node = _Map(tokens[index][0])
    while index < len(tokens) and tokens[index][1] == indent:
        line, _ind, text = tokens[index]
        match = _KEY_RE.match(text)
        if not match:
            raise _FrontmatterError(line, "expected `key: value`, found `%s`" % text)
        key = match.group(1)
        if key in node.entries:
            raise _FrontmatterError(line, "duplicate key `%s`" % key)
        node.lines[key] = line
        index += 1
        value, index = _parse_value(tokens, index, indent, match.group(2).strip(), line)
        node.entries[key] = value
    return node, index


def _parse_seq(tokens, index, indent):
    node = _Seq([], tokens[index][0])
    while (
        index < len(tokens)
        and tokens[index][1] == indent
        and (tokens[index][2] == "-" or tokens[index][2].startswith("- "))
    ):
        line, _ind, text = tokens[index]
        rest = text[1:].strip()
        index += 1
        if not rest:
            if index < len(tokens) and tokens[index][1] > indent:
                item, index = _parse_node(tokens, index, tokens[index][1])
            else:
                item = _Scalar("", line)
            node.items.append(item)
            continue
        match = _KEY_RE.match(rest)
        if match and not rest.startswith(("[", "{", '"', "'")):
            item = _Map(line)
            key = match.group(1)
            item.lines[key] = line
            item_indent = indent + 2
            value, index = _parse_value(
                tokens, index, item_indent, match.group(2).strip(), line
            )
            item.entries[key] = value
            if index < len(tokens) and tokens[index][1] > indent:
                extra, index = _parse_map(tokens, index, tokens[index][1])
                for extra_key, extra_value in extra.entries.items():
                    if extra_key in item.entries:
                        raise _FrontmatterError(
                            extra.lines[extra_key], "duplicate key `%s`" % extra_key
                        )
                    item.entries[extra_key] = extra_value
                    item.lines[extra_key] = extra.lines[extra_key]
            node.items.append(item)
            continue
        node.items.append(_parse_inline(rest, line))
    return node, index


def _parse_node(tokens, index, indent):
    line, ind, text = tokens[index]
    if ind != indent:
        raise _FrontmatterError(line, "unexpected indentation before `%s`" % text)
    if text == "-" or text.startswith("- "):
        return _parse_seq(tokens, index, indent)
    if not _KEY_RE.match(text):
        raise _FrontmatterError(
            line, "expected `key: value` or `- item`, found `%s`" % text
        )
    return _parse_map(tokens, index, indent)


def _parse_frontmatter(lines):
    """Return (frontmatter mapping or None, diagnostics)."""
    start = None
    for index, raw in enumerate(lines):
        if raw.strip():
            start = index
            break
    if start is None or lines[start].strip() != "---":
        return None, [
            Diagnostic(
                start + 1 if start is not None else 1,
                "FRONTMATTER_MISSING",
                "the document does not begin with a `---` frontmatter block",
            )
        ]
    end = None
    for index in range(start + 1, len(lines)):
        if lines[index].strip() == "---":
            end = index
            break
    if end is None:
        return None, [
            Diagnostic(
                start + 1,
                "FRONTMATTER_MALFORMED",
                "the frontmatter block opened at line %d is never closed" % (start + 1),
            )
        ]
    tokens = _tokenize(lines, start + 1, end)
    if not tokens:
        return _Map(start + 1), []
    try:
        node, index = _parse_node(tokens, 0, tokens[0][1])
        if index != len(tokens):
            raise _FrontmatterError(
                tokens[index][0], "unexpected content `%s`" % tokens[index][2]
            )
    except _FrontmatterError as error:
        return None, [Diagnostic(error.line, "FRONTMATTER_MALFORMED", error.message)]
    if not isinstance(node, _Map):
        return None, [
            Diagnostic(
                node.line,
                "FRONTMATTER_MALFORMED",
                "the frontmatter root is not a mapping of keys",
            )
        ]
    return node, []


def _scalar_text(node):
    if isinstance(node, _Scalar):
        return node.text.strip()
    return ""


def _sequence_items(node):
    """Return [(text, line)] for a scalar sequence, or None when not a sequence."""
    if not isinstance(node, _Seq):
        return None
    items = []
    for item in node.items:
        if not isinstance(item, _Scalar):
            return None
        text = item.text.strip()
        if text:
            items.append((_unquote(text), item.line))
    return items


def _mapping_of(node):
    if isinstance(node, _Map):
        return node
    return None


def _render_shape(node):
    """A short human name for a parsed node's shape, for shape diagnostics."""
    if isinstance(node, _Seq):
        return "a list"
    if isinstance(node, _Map):
        return "a mapping"
    if isinstance(node, _Scalar):
        text = node.text.strip()
        return text if text else "an empty scalar"
    return "an unexpected value"


def _is_empty_scalar(node):
    """Whether a node is an explicitly empty value (`~`, `null`, or blank).

    An explicit empty is "no entries", not a shape defect: the reference says the
    field is optional and may be left empty, and a null is how YAML spells that.
    """
    if not isinstance(node, _Scalar):
        return False
    text = node.text.strip()
    return not text or text in _EMPTY_SCALARS


# ---------------------------------------------------------------------------
# Document body parsing
# ---------------------------------------------------------------------------


def _extract_fields(change):
    current = None
    for line, text in change.body:
        match = _FIELD_RE.match(text)
        if match:
            name = CHANGE_BODY_FIELD_ALIASES.get(match.group(1), match.group(1))
            field = _Field(name, line, match.group(2))
            change.fields.setdefault(name, []).append(field)
            current = field
        elif current is not None:
            current.lines.append((line, text))


def _parse_change_slug(raw):
    value = raw.strip()
    if len(value) >= 3 and value.startswith("`") and value.endswith("`"):
        candidate = value[1:-1]
        if SLUG_RE.match(candidate):
            return candidate
    return None


def _parse_body(lines):
    document = _Document()
    diagnostics = []
    current_phase = None
    current_change = None
    for index, raw in enumerate(lines):
        line = index + 1
        text = raw.rstrip()
        if _PHASE_RE.match(text):
            number = int(_PHASE_RE.match(text).group(1))
            current_phase = _Phase(number, line)
            document.phases.append(current_phase)
            document.sections.setdefault(PHASE_SECTION, []).append(line)
            current_change = None
            continue
        if _H2_RE.match(text):
            name = _H2_RE.match(text).group(1).strip()
            if name in REQUIRED_SECTIONS:
                document.sections.setdefault(name, []).append(line)
            current_phase = None
            current_change = None
            continue
        if _H3_RE.match(text):
            current_change = None
            change_match = _CHANGE_HEADING_RE.match(text)
            if change_match:
                slug = _parse_change_slug(change_match.group(1))
                if slug is None:
                    diagnostics.append(
                        Diagnostic(
                            line,
                            "CHANGE_HEADING_MALFORMED",
                            "`### Change:` heading has no exact backticked "
                            "kebab-case slug: `%s`" % text,
                        )
                    )
                else:
                    change = _Change(slug, line, current_phase)
                    document.changes.append(change)
                    if current_phase is None:
                        diagnostics.append(
                            Diagnostic(
                                line,
                                "CHANGE_OUTSIDE_PHASE",
                                "change `%s` is not inside a `## Phase N:` "
                                "section" % slug,
                            )
                        )
                    else:
                        current_phase.changes.append(change)
                    current_change = change
            continue
        if _H1_RE.match(text):
            current_change = None
            continue
        if current_change is not None:
            current_change.body.append((line, text))
    return document, diagnostics


# ---------------------------------------------------------------------------
# Structural checks
# ---------------------------------------------------------------------------


def _check_frontmatter_shape(frontmatter, diagnostics):
    if frontmatter is None:
        return
    for key in frontmatter.entries:
        if key == "split_authorizations":
            node = frontmatter.entries[key]
            # Omitted or explicitly empty is "no entries"; anything else must be
            # a list. A scalar such as `split_authorizations: nope` is a shape
            # defect, not an absence, and must not be read as zero entries.
            if _is_empty_scalar(node):
                continue
            if not isinstance(node, _Seq):
                diagnostics.append(
                    Diagnostic(
                        frontmatter.lines.get(key, frontmatter.line),
                        "FRONTMATTER_MALFORMED",
                        "`split_authorizations` must be a list of entries, found "
                        "`%s`" % _render_shape(node),
                    )
                )
        if key == "human_gates":
            node = frontmatter.entries[key]
            # An explicitly empty value is "no gates"; a mapping is a defect.
            if _is_empty_scalar(node):
                continue
            if not isinstance(node, (_Seq, _Scalar)):
                diagnostics.append(
                    Diagnostic(
                        frontmatter.lines.get(key, frontmatter.line),
                        "FRONTMATTER_MALFORMED",
                        "`human_gates` must be a list of change slugs, found `%s`"
                        % _render_shape(node),
                    )
                )


def _check_sections(document, diagnostics):
    for name in REQUIRED_SECTIONS:
        occurrences = document.sections.get(name, [])
        if not occurrences:
            diagnostics.append(
                Diagnostic(
                    1,
                    "SECTION_MISSING",
                    "required section `## %s` is missing" % name,
                )
            )
            continue
        for extra in occurrences[1:]:
            diagnostics.append(
                Diagnostic(
                    extra,
                    "SECTION_DUPLICATE",
                    "section `## %s` is declared at line %d and again at line %d"
                    % (name, occurrences[0], extra),
                )
            )
    phases = document.sections.get(PHASE_SECTION, [])
    if not phases:
        diagnostics.append(
            Diagnostic(
                1,
                "SECTION_MISSING",
                "required section `## Phase N: <Name>` is missing",
            )
        )
    numbers = {}
    for phase in document.phases:
        if phase.number in numbers:
            diagnostics.append(
                Diagnostic(
                    phase.line,
                    "SECTION_DUPLICATE",
                    "phase heading `## Phase %d:` is declared at line %d and "
                    "again at line %d"
                    % (phase.number, numbers[phase.number], phase.line),
                )
            )
        else:
            numbers[phase.number] = phase.line


def _check_phases(document, diagnostics):
    for phase in document.phases:
        if not phase.changes:
            diagnostics.append(
                Diagnostic(
                    phase.line,
                    "PHASE_WITHOUT_CHANGES",
                    "phase `## Phase %d:` contains no `### Change:` block"
                    % phase.number,
                )
            )


def _check_change_fields(change, diagnostics):
    for name in CHANGE_BODY_FIELDS:
        entries = change.fields.get(name, [])
        if not entries:
            if name == "Capability":
                message = (
                    "change `%s` has no `**Capability:**` or `**Capabilities:**` "
                    "field" % change.slug
                )
            else:
                message = "change `%s` has no `**%s:**` field" % (change.slug, name)
            diagnostics.append(Diagnostic(change.line, "CHANGE_FIELD_MISSING", message))
            continue
        for extra in entries[1:]:
            diagnostics.append(
                Diagnostic(
                    extra.line,
                    "CHANGE_FIELD_DUPLICATE",
                    "change `%s` declares `**%s:**` more than once (first at "
                    "line %d)" % (change.slug, name, entries[0].line),
                )
            )
    for extra in change.fields.get("Acceptance", [])[1:]:
        diagnostics.append(
            Diagnostic(
                extra.line,
                "CHANGE_FIELD_DUPLICATE",
                "change `%s` declares `**Acceptance:**` more than once "
                "(first at line %d)"
                % (change.slug, change.fields["Acceptance"][0].line),
            )
        )


def _first_token(text):
    stripped = text.strip()
    if not stripped:
        return ""
    token = stripped.split()[0]
    return token.rstrip(".,;:")


def _dependency_paragraph(change):
    entries = change.fields.get("Depends on", [])
    return entries[0].paragraph() if entries else ""


def _field_block(change, name):
    entries = change.fields.get(name, [])
    return entries[0].block() if entries else ""


def _declared_slugs(document):
    ordered = []
    seen = set()
    for change in document.changes:
        if change.slug not in seen:
            seen.add(change.slug)
            ordered.append(change.slug)
    return ordered


def _resolved_dependencies(change, by_slug, phases_by_number, all_changes, report):
    """The dependency slugs of one change: exact slugs plus ``Phase N`` edges.

    ``report`` is called as ``report(line, code, message)`` for a defect, or is
    ``None`` when the caller only wants the resolvable edges (the replacement
    graph's cycle check). Both dependency forms must be present in either use:
    a cycle that closes through a ``Phase N`` edge is a real cycle.
    """
    paragraph = _dependency_paragraph(change)
    deps = []
    for token in _BACKTICK_RE.findall(paragraph):
        candidate = token.strip()
        if not SLUG_RE.match(candidate):
            continue
        if candidate not in by_slug:
            if report is not None:
                report(
                    change.line,
                    "DEPENDENCY_UNKNOWN",
                    "change `%s` depends on `%s`, which no `### Change:` "
                    "heading declares" % (change.slug, candidate),
                )
            continue
        if candidate not in deps:
            deps.append(candidate)
    for number_text in _PHASE_REFERENCE_RE.findall(paragraph):
        number = int(number_text)
        if number not in phases_by_number:
            if report is not None:
                report(
                    change.line,
                    "DEPENDENCY_PHASE_UNKNOWN",
                    "change `%s` depends on `Phase %d`, which the document "
                    "does not declare" % (change.slug, number),
                )
            continue
        if change.phase is not None and change.phase.number == number:
            targets = [
                other
                for other in all_changes
                if other.phase is not None
                and other.phase.number == number
                and other.line < change.line
            ]
        else:
            targets = [
                other
                for other in all_changes
                if other.phase is not None and other.phase.number == number
            ]
        for other in targets:
            if other.slug not in deps:
                deps.append(other.slug)
    return deps


def _build_edges(document, diagnostics):
    ordered = _declared_slugs(document)
    by_slug = {}
    for change in document.changes:
        by_slug.setdefault(change.slug, change)
    phases_by_number = {}
    for phase in document.phases:
        phases_by_number.setdefault(phase.number, []).append(phase)

    def report(line, code, message):
        diagnostics.append(Diagnostic(line, code, message))

    edges = {}
    for slug in ordered:
        change = by_slug[slug]
        edges[slug] = _resolved_dependencies(
            change, by_slug, phases_by_number, document.changes, report
        )
    return ordered, edges


def _find_cycle(nodes, edges):
    state = {}
    stack = []

    def visit(node):
        state[node] = 1
        stack.append(node)
        for dep in edges.get(node, ()):
            if dep not in state:
                found = visit(dep)
                if found:
                    return found
            elif state[dep] == 1:
                return stack[stack.index(dep) :]
        stack.pop()
        state[node] = 2
        return None

    for node in nodes:
        if node not in state:
            found = visit(node)
            if found:
                return found
    return None


def _check_dependencies(document, diagnostics):
    ordered, edges = _build_edges(document, diagnostics)
    cycle = _find_cycle(ordered, edges)
    if cycle:
        rendered = " -> ".join(cycle + [cycle[0]])
        line = min(
            change.line for change in document.changes if change.slug in set(cycle)
        )
        diagnostics.append(
            Diagnostic(
                line,
                "DEPENDENCY_CYCLE",
                "dependency cycle among `%s`" % rendered,
            )
        )
    return edges


def _check_human_gates(frontmatter, document, diagnostics):
    if frontmatter is None:
        return
    node = frontmatter.entries.get("human_gates")
    if node is None:
        return
    declared = set(_declared_slugs(document))
    if isinstance(node, _Seq):
        # Every entry must be a resolvable slug. A non-scalar entry is a
        # diagnostic, never silently dropped: dropping it would erase a declared
        # operator gate and let the run proceed past a gate the author wrote.
        entries = []
        for item in node.items:
            if isinstance(item, _Scalar) and item.text.strip():
                entries.append((item.text.strip(), item.line))
            else:
                entries.append((None, item.line, item))
    else:
        text = "" if _is_empty_scalar(node) else _scalar_text(node)
        entries = (
            [(text, frontmatter.lines.get("human_gates", frontmatter.line))]
            if text
            else []
        )
    seen = {}
    for entry in entries:
        text, line = entry[0], entry[1]
        if text is None:
            shape = _render_shape(entry[2]) if len(entry) > 2 else "an empty entry"
            diagnostics.append(
                Diagnostic(
                    line,
                    "HUMAN_GATE_UNKNOWN",
                    "`human_gates` contains an entry that is not a change slug: "
                    "`%s`" % shape,
                )
            )
            continue
        if not SLUG_RE.match(text):
            diagnostics.append(
                Diagnostic(
                    line,
                    "HUMAN_GATE_UNKNOWN",
                    "`human_gates` entry `%s` is not an exact kebab-case change "
                    "slug" % text,
                )
            )
            continue
        if text in seen:
            diagnostics.append(
                Diagnostic(
                    line,
                    "HUMAN_GATE_DUPLICATE",
                    "`human_gates` lists `%s` more than once (first at line %d)"
                    % (text, seen[text]),
                )
            )
            continue
        seen[text] = line
        if text not in declared:
            diagnostics.append(
                Diagnostic(
                    line,
                    "HUMAN_GATE_UNKNOWN",
                    "`human_gates` names `%s`, which no `### Change:` heading "
                    "declares" % text,
                )
            )


def _check_acceptance(frontmatter, document, diagnostics):
    if frontmatter is None:
        return
    node = frontmatter.entries.get("acceptance")
    if node is not None:
        line = frontmatter.lines.get("acceptance", frontmatter.line)
        if not isinstance(node, _Scalar):
            # A present plan-level acceptance must be a scalar in the domain. A
            # list or mapping would otherwise read as "" and pass silently.
            diagnostics.append(
                Diagnostic(
                    line,
                    "ACCEPTANCE_INVALID",
                    "plan `acceptance` is `%s`, not one of poc, phase, release"
                    % _render_shape(node),
                )
            )
        else:
            value = _first_token(node.text)
            if value and value not in PLAN_ACCEPTANCE_DOMAIN:
                diagnostics.append(
                    Diagnostic(
                        line,
                        "ACCEPTANCE_INVALID",
                        "plan `acceptance: %s` is not one of poc, phase, release"
                        % value,
                    )
                )
    for change in document.changes:
        for field in change.fields.get("Acceptance", []):
            raw = field.inline_text().strip()
            if raw.startswith(("[", "{")):
                diagnostics.append(
                    Diagnostic(
                        field.line,
                        "ACCEPTANCE_INVALID",
                        "change `%s` declares a non-scalar `**Acceptance:**` value "
                        "`%s`, not one of poc, phase, release"
                        % (change.slug, raw),
                    )
                )
                continue
            value = _first_token(raw)
            if value not in PLAN_ACCEPTANCE_DOMAIN:
                diagnostics.append(
                    Diagnostic(
                        field.line,
                        "ACCEPTANCE_INVALID",
                        "change `%s` declares `**Acceptance:** %s`, which is not "
                        "one of poc, phase, release"
                        % (change.slug, value or "<empty>"),
                    )
                )


def _aggregate_exit_is_empty(node):
    if not isinstance(node, _Scalar):
        return True
    if node.quoted:
        # A quoted scalar is literal content: `"# proof"` is a value, not a
        # comment, and `"null"` is a string, not a null.
        return not node.text.strip()
    text = node.text.strip()
    if text in _EMPTY_SCALARS:
        return True
    return text.startswith("#")


def _check_splits(frontmatter, document, diagnostics):
    if frontmatter is None:
        return
    node = frontmatter.entries.get("split_authorizations")
    if node is None:
        return
    if not isinstance(node, _Seq):
        # The shape defect (or an explicitly empty field) is handled by
        # `_check_frontmatter_shape`; reporting it again here would duplicate it.
        return
    by_slug = {}
    for change in document.changes:
        by_slug.setdefault(change.slug, change)
    declared_children = {}
    declared_parents = {}
    entries = []
    for index, raw_entry in enumerate(node.items, start=1):
        if not isinstance(raw_entry, _Map):
            diagnostics.append(
                Diagnostic(
                    raw_entry.line,
                    "SPLIT_FIELD_MISSING",
                    "split entry %d is not a mapping of split fields" % index,
                )
            )
            continue
        record = {
            "index": index,
            "line": raw_entry.line,
            "node": raw_entry,
            "parent": "",
            "parent_line": raw_entry.lines.get("parent", raw_entry.line),
            "parent_ok": False,
            "children": [],
            "children_ok": False,
            "parent_owner": None,
        }
        entries.append(record)

        parent_node = raw_entry.entries.get("parent")
        if parent_node is None:
            diagnostics.append(
                Diagnostic(
                    raw_entry.line,
                    "SPLIT_FIELD_MISSING",
                    "split entry %d has no `parent` field" % index,
                )
            )
        else:
            parent_slug = _scalar_text(parent_node)
            record["parent"] = parent_slug
            if not parent_slug:
                diagnostics.append(
                    Diagnostic(
                        record["parent_line"],
                        "SPLIT_FIELD_MISSING",
                        "split entry %d has an empty `parent` field" % index,
                    )
                )
            elif parent_slug not in by_slug:
                diagnostics.append(
                    Diagnostic(
                        record["parent_line"],
                        "SPLIT_PARENT_UNKNOWN",
                        "split entry %d names parent `%s`, which no "
                        "`### Change:` heading declares" % (index, parent_slug),
                    )
                )
            else:
                record["parent_ok"] = True
                owner_line = declared_parents.get(parent_slug)
                if owner_line is None:
                    declared_parents[parent_slug] = record["parent_line"]
                else:
                    diagnostics.append(
                        Diagnostic(
                            record["parent_line"],
                            "SPLIT_PARENT_DUPLICATE",
                            "split entry %d names parent `%s`, already declared "
                            "by the entry at line %d"
                            % (index, parent_slug, owner_line),
                        )
                    )

        children_node = raw_entry.entries.get("children")
        children_line = raw_entry.lines.get("children", raw_entry.line)
        if children_node is None:
            diagnostics.append(
                Diagnostic(
                    raw_entry.line,
                    "SPLIT_FIELD_MISSING",
                    "split entry %d has no `children` field" % index,
                )
            )
            continue
        items = _sequence_items(children_node)
        if items is None:
            diagnostics.append(
                Diagnostic(
                    children_line,
                    "SPLIT_CHILD_INVALID",
                    "split entry %d `children` is not a list of child slugs"
                    % index,
                )
            )
            continue
        if len(items) < 2:
            diagnostics.append(
                Diagnostic(
                    children_line,
                    "SPLIT_CHILD_INVALID",
                    "split entry %d `children` must declare at least two child "
                    "slugs, found %d" % (index, len(items)),
                )
            )
            continue
        ok = True
        local = {}
        for child_slug, child_line in items:
            if not SLUG_RE.match(child_slug):
                diagnostics.append(
                    Diagnostic(
                        child_line,
                        "SPLIT_CHILD_INVALID",
                        "split entry %d child `%s` is not an exact kebab-case "
                        "slug" % (index, child_slug),
                    )
                )
                ok = False
                continue
            if child_slug in local:
                diagnostics.append(
                    Diagnostic(
                        child_line,
                        "SPLIT_CHILD_INVALID",
                        "split entry %d declares child `%s` twice"
                        % (index, child_slug),
                    )
                )
                ok = False
                continue
            if record["parent"] and child_slug == record["parent"]:
                diagnostics.append(
                    Diagnostic(
                        child_line,
                        "SPLIT_CHILD_INVALID",
                        "split entry %d child `%s` equals its parent"
                        % (index, child_slug),
                    )
                )
                ok = False
                continue
            local[child_slug] = child_line
            record["children"].append((child_slug, child_line))
        record["children_ok"] = ok

    for record in entries:
        for child_slug, child_line in record["children"]:
            owner = declared_children.get(child_slug)
            if owner is None:
                declared_children[child_slug] = record["index"]
                continue
            if owner == record["index"]:
                continue
            diagnostics.append(
                Diagnostic(
                    child_line,
                    "SPLIT_CHILD_INVALID",
                    "split entry %d declares child `%s`, already declared by "
                    "split entry %d" % (record["index"], child_slug, owner),
                )
            )
            record["children_ok"] = False

    all_children = set(declared_children)

    for record in entries:
        if not record["parent_ok"]:
            continue
        parent_change = by_slug[record["parent"]]
        node_map = record["node"]
        entry_line = record["line"]
        child_slugs = [slug for slug, _line in record["children"]]
        expected = set(child_slugs)

        deps_map = {}
        deps_ok = False
        deps_node = node_map.entries.get("child_dependencies")
        deps_line = node_map.lines.get("child_dependencies", entry_line)
        if deps_node is None:
            diagnostics.append(
                Diagnostic(
                    entry_line,
                    "SPLIT_FIELD_MISSING",
                    "split entry %d has no `child_dependencies` field"
                    % record["index"],
                )
            )
        else:
            mapping = _mapping_of(deps_node)
            if mapping is None:
                diagnostics.append(
                    Diagnostic(
                        deps_line,
                        "SPLIT_FIELD_INVALID",
                        "split entry %d `child_dependencies` is not a mapping "
                        "keyed by child slugs" % record["index"],
                    )
                )
            elif not record["children_ok"]:
                deps_ok = False
            else:
                deps_ok = True
                for key in mapping.entries:
                    if key not in expected:
                        diagnostics.append(
                            Diagnostic(
                                mapping.lines.get(key, deps_line),
                                "SPLIT_FIELD_INVALID",
                                "split entry %d `child_dependencies` names `%s`, "
                                "which is not one of its children"
                                % (record["index"], key),
                            )
                        )
                        deps_ok = False
                for key in sorted(expected):
                    if key not in mapping.entries:
                        diagnostics.append(
                            Diagnostic(
                                deps_line,
                                "SPLIT_FIELD_INVALID",
                                "split entry %d `child_dependencies` has no entry "
                                "for child `%s`" % (record["index"], key),
                            )
                        )
                        deps_ok = False
                for key, value_node in mapping.entries.items():
                    value_line = mapping.lines.get(key, deps_line)
                    items = _sequence_items(value_node)
                    if items is None:
                        if isinstance(value_node, _Scalar):
                            text = value_node.text.strip()
                            items = [(text, value_line)] if text else []
                        else:
                            # A nested mapping (or any other non-scalar shape) is
                            # not a dependency list; reading it as [] would drop
                            # it silently and let a malformed map pass.
                            diagnostics.append(
                                Diagnostic(
                                    value_line,
                                    "SPLIT_FIELD_INVALID",
                                    "split entry %d `child_dependencies` value for "
                                    "`%s` is `%s`, not a list of dependency slugs"
                                    % (
                                        record["index"],
                                        key,
                                        _render_shape(value_node),
                                    ),
                                )
                            )
                            deps_ok = False
                            items = []
                    deps_map[key] = items

        obligations = {}
        obligations_ok = False
        obligations_node = node_map.entries.get("obligation_map")
        obligations_line = node_map.lines.get("obligation_map", entry_line)
        if obligations_node is None:
            diagnostics.append(
                Diagnostic(
                    entry_line,
                    "SPLIT_FIELD_MISSING",
                    "split entry %d has no `obligation_map` field"
                    % record["index"],
                )
            )
        else:
            mapping = _mapping_of(obligations_node)
            if mapping is None:
                diagnostics.append(
                    Diagnostic(
                        obligations_line,
                        "SPLIT_FIELD_INVALID",
                        "split entry %d `obligation_map` is not a mapping keyed "
                        "by child slugs" % record["index"],
                    )
                )
            elif not record["children_ok"]:
                obligations_ok = False
            else:
                obligations_ok = True
                for key in mapping.entries:
                    if key not in expected:
                        diagnostics.append(
                            Diagnostic(
                                mapping.lines.get(key, obligations_line),
                                "SPLIT_FIELD_INVALID",
                                "split entry %d `obligation_map` names `%s`, "
                                "which is not one of its children"
                                % (record["index"], key),
                            )
                        )
                        obligations_ok = False
                for key in sorted(expected):
                    if key not in mapping.entries:
                        diagnostics.append(
                            Diagnostic(
                                obligations_line,
                                "SPLIT_FIELD_INVALID",
                                "split entry %d `obligation_map` has no entry for "
                                "child `%s`" % (record["index"], key),
                            )
                        )
                        obligations_ok = False
                for key, value_node in mapping.entries.items():
                    value_line = mapping.lines.get(key, obligations_line)
                    items = _sequence_items(value_node)
                    if items is None:
                        text = _scalar_text(value_node)
                        items = [(text, value_line)] if text else []
                    obligations[key] = items

        aggregate_node = node_map.entries.get("aggregate_exit")
        if aggregate_node is None:
            diagnostics.append(
                Diagnostic(
                    entry_line,
                    "SPLIT_FIELD_MISSING",
                    "split entry %d has no `aggregate_exit` field"
                    % record["index"],
                )
            )
        else:
            aggregate_line = node_map.lines.get("aggregate_exit", entry_line)
            if _aggregate_exit_is_empty(aggregate_node):
                diagnostics.append(
                    Diagnostic(
                        aggregate_line,
                        "SPLIT_AGGREGATE_EXIT_EMPTY",
                        "split entry %d has an empty `aggregate_exit`"
                        % record["index"],
                    )
                )

        if deps_ok and record["children_ok"]:
            for child_slug in child_slugs:
                for dep_slug, _dep_line in deps_map.get(child_slug, []):
                    if dep_slug == record["parent"]:
                        diagnostics.append(
                            Diagnostic(
                                entry_line,
                                "SPLIT_DEPENDENCY_ON_PARENT",
                                "split entry %d child `%s` depends on its parent "
                                "`%s`"
                                % (record["index"], child_slug, dep_slug),
                            )
                        )
                    elif dep_slug not in by_slug and dep_slug not in all_children:
                        diagnostics.append(
                            Diagnostic(
                                entry_line,
                                "SPLIT_DEPENDENCY_UNKNOWN",
                                "split entry %d child `%s` depends on `%s`, which "
                                "no declared change or authorized child provides"
                                % (record["index"], child_slug, dep_slug),
                            )
                        )
            predecessors = []
            for token in _BACKTICK_RE.findall(_dependency_paragraph(parent_change)):
                candidate = token.strip()
                if SLUG_RE.match(candidate) and candidate not in predecessors:
                    predecessors.append(candidate)
            kept = set()
            for child_slug in child_slugs:
                for dep_slug, _dep_line in deps_map.get(child_slug, []):
                    kept.add(dep_slug)
            for predecessor in predecessors:
                if predecessor not in kept:
                    diagnostics.append(
                        Diagnostic(
                            entry_line,
                            "SPLIT_PREDECESSOR_DROPPED",
                            "split entry %d drops predecessor `%s`: no child "
                            "declares it in `child_dependencies`"
                            % (record["index"], predecessor),
                        )
                    )

            nodes = [slug for slug in _declared_slugs(document) if slug != record["parent"]]
            nodes.extend(child_slugs)
            edges = {}
            for other_slug in nodes:
                if other_slug in child_slugs:
                    deps = [
                        dep_slug
                        for dep_slug, _dep_line in deps_map.get(other_slug, [])
                    ]
                else:
                    deps = _replacement_dependencies(
                        document, by_slug[other_slug], parent_change, child_slugs
                    )
                edges[other_slug] = [
                    dep for dep in deps if dep in nodes and dep != other_slug
                ]

            cycle = _find_cycle(nodes, edges)
            if cycle:
                diagnostics.append(
                    Diagnostic(
                        entry_line,
                        "SPLIT_CYCLE",
                        "split entry %d produces a cycle among `%s`"
                        % (record["index"], " -> ".join(cycle + [cycle[0]])),
                    )
                )

        if obligations_ok and record["children_ok"]:
            parent_text = _field_block(parent_change, "Scope") + "\n" + _field_block(
                parent_change, "Success parameters"
            )
            owner = {}
            for child_slug in child_slugs:
                identifiers = obligations.get(child_slug, [])
                if not identifiers:
                    diagnostics.append(
                        Diagnostic(
                            entry_line,
                            "SPLIT_OBLIGATION_EMPTY",
                            "split entry %d child `%s` maps no parent obligation"
                            % (record["index"], child_slug),
                        )
                    )
                for identifier, identifier_line in identifiers:
                    if identifier not in parent_text:
                        diagnostics.append(
                            Diagnostic(
                                identifier_line,
                                "SPLIT_OBLIGATION_UNKNOWN",
                                "split entry %d child `%s` maps obligation `%s`, "
                                "which does not appear in parent `%s`'s "
                                "`**Scope:**` or `**Success parameters:**` text"
                                % (
                                    record["index"],
                                    child_slug,
                                    identifier,
                                    record["parent"],
                                ),
                            )
                        )
                    previous = owner.get(identifier)
                    if previous is not None and previous != child_slug:
                        diagnostics.append(
                            Diagnostic(
                                identifier_line,
                                "SPLIT_OBLIGATION_DUPLICATE",
                                "split entry %d maps obligation `%s` to both "
                                "`%s` and `%s`"
                                % (
                                    record["index"],
                                    identifier,
                                    previous,
                                    child_slug,
                                ),
                            )
                        )
                    else:
                        owner[identifier] = child_slug


def _edges_for_slug(document, slug):
    """The resolved dependency slugs of one change, without diagnostics.

    Both dependency forms count: exact slugs and ``Phase N`` edges. The
    replacement-graph cycle check uses this, and a cycle closed through a
    ``Phase N`` edge is a real cycle that an exact-slug-only reader would miss.
    """
    by_slug = {}
    for change in document.changes:
        by_slug.setdefault(change.slug, change)
    change = by_slug.get(slug)
    if change is None:
        return []
    phases_by_number = {}
    for phase in document.phases:
        phases_by_number.setdefault(phase.number, []).append(phase)
    deps = _resolved_dependencies(
        change, by_slug, phases_by_number, document.changes, None
    )
    return [dep for dep in deps if dep != slug]


def _replacement_dependencies(document, change, parent, child_slugs):
    """Resolve one remaining change's edges as they stand after replacement.

    The children take the parent's place in the parent's phase, so a ``Phase N``
    reference to that phase resolves to the children too. Reading only exact
    slugs would miss a cycle that closes through such a phase edge. A same-phase
    reference binds only to earlier changes, so a parent listed *after* the
    referencing change contributes nothing to it.
    """
    deps = _edges_for_slug(document, change.slug)
    parent_phase = parent.phase.number if parent.phase is not None else None
    if parent_phase is None:
        return deps
    references = {
        int(number)
        for number in _PHASE_REFERENCE_RE.findall(_dependency_paragraph(change))
    }
    if parent_phase not in references:
        return deps
    if (
        change.phase is not None
        and change.phase.number == parent_phase
        and change.line < parent.line
    ):
        return deps
    for child in child_slugs:
        if child not in deps:
            deps.append(child)
    return deps


def _check_change_slugs(document, diagnostics):
    seen = {}
    for change in document.changes:
        first = seen.get(change.slug)
        if first is not None:
            diagnostics.append(
                Diagnostic(
                    change.line,
                    "CHANGE_SLUG_DUPLICATE",
                    "change slug `%s` is declared at line %d and again at "
                    "line %d" % (change.slug, first, change.line),
                )
            )
            continue
        seen[change.slug] = change.line
    return seen


# ---------------------------------------------------------------------------
# Public entry points
# ---------------------------------------------------------------------------


def validate_text(text):
    """Return the sorted diagnostics for one plan document's text."""
    diagnostics = []
    # A leading UTF-8 BOM is not part of the document shape; tolerate it rather
    # than reporting the whole frontmatter block as absent.
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.splitlines()
    frontmatter, frontmatter_diagnostics = _parse_frontmatter(lines)
    diagnostics.extend(frontmatter_diagnostics)
    document, body_diagnostics = _parse_body(lines)
    diagnostics.extend(body_diagnostics)
    _check_frontmatter_shape(frontmatter, diagnostics)
    _check_sections(document, diagnostics)
    _check_phases(document, diagnostics)
    for change in document.changes:
        _extract_fields(change)
        _check_change_fields(change, diagnostics)
    _check_change_slugs(document, diagnostics)
    _check_dependencies(document, diagnostics)
    _check_human_gates(frontmatter, document, diagnostics)
    _check_acceptance(frontmatter, document, diagnostics)
    _check_splits(frontmatter, document, diagnostics)
    return sorted(diagnostics, key=lambda item: (item.line, item.code, item.message))


def _read_document(path):
    if os.path.isdir(path):
        raise _UsageError("`%s` is a directory, not a plan document" % path)
    try:
        with open(path, "rb") as handle:
            data = handle.read()
    except FileNotFoundError:
        raise _UsageError("`%s` does not exist" % path)
    except IsADirectoryError:
        raise _UsageError("`%s` is a directory, not a plan document" % path)
    except OSError as error:
        raise _UsageError(
            "`%s` cannot be read: %s" % (path, error.strerror or error)
        )
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as error:
        raise _UsageError("`%s` is not valid UTF-8: %s" % (path, error))


def _program_name():
    """The name to prefix diagnostics with: the invoked program, or a neutral one.

    The module is both runnable directly (``python3 scripts/plan_validator.py``)
    and delegated to by the ``scripts/opsx-validate`` shim, so the prefix states
    which entry point a caller actually used instead of hard-coding one name.
    """
    argv0 = sys.argv[0] if sys.argv else ""
    name = os.path.basename(argv0) if argv0 else ""
    if not name or name in ("-", "-c"):
        return "opsx-validate"
    return name


def main(argv=None):
    program = _program_name()
    arguments = list(sys.argv[1:] if argv is None else argv)
    if len(arguments) != 1:
        sys.stderr.write("usage: %s <plan-path>\n" % program)
        sys.stderr.write(
            "error: expected exactly one plan path, received %d\n" % len(arguments)
        )
        return 2
    path = arguments[0]
    try:
        text = _read_document(path)
    except _UsageError as error:
        sys.stderr.write("%s: %s\n" % (program, error))
        return 2
    diagnostics = validate_text(text)
    for diagnostic in diagnostics:
        sys.stdout.write(diagnostic.render(path) + "\n")
    sys.stdout.flush()
    return 1 if diagnostics else 0


if __name__ == "__main__":
    sys.exit(main())
