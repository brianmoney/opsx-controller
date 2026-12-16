"""Tests for the read-only structural plan validator.

The validator is ``scripts/plan_validator.py``; ``scripts/opsx-validate`` is its
thin executable entry point. These tests cover the whole accepted contract:

* valid documents, including the overhaul plan that governs this change and a
  fixture carrying ``human_gates`` and a well-formed ``split_authorizations``
  entry;
* every rejection class in ``design.md`` D4, one fixture per diagnostic code;
* input and usage errors, distinguished from validation failures by exit code;
* invocation-form parity, diagnostic line format, and whole-document reading;
* a declared-code coverage assertion, both by emitted-set equality and by an
  explicitly enumerated split-code mapping;
* a drift guard binding ``core/plan-authoring.md`` to the validator constants;
* the read-only and no-process proof (worktree manifest plus import allowlist)
  and the instruction-parity check over the owned instruction sources.
"""

from __future__ import annotations

import ast
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_MODULE_PATH = _ROOT / "scripts" / "plan_validator.py"
_SHIM_PATH = _ROOT / "scripts" / "opsx-validate"
_REFERENCE = _ROOT / "core" / "plan-authoring.md"
_OVERHAUL_PLAN = _ROOT / "openspec" / "plans" / "archived" / "agent-first-architecture-overhaul-plan.md"

_DIAGNOSTIC_LINE_RE = re.compile(r"^.+:\d+: [A-Z_]+: .+$")
_CODE_RE = re.compile(r"^.+:\d+: ([A-Z_]+): ")


def _load_validator():
    """Load ``scripts/plan_validator.py`` as a module without importing it."""
    spec = importlib.util.spec_from_file_location(
        "plan_validator_under_test", str(_MODULE_PATH)
    )
    module = importlib.util.module_from_spec(spec)
    loader = spec.loader
    previous = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = previous
    return module


validator = _load_validator()


# ---------------------------------------------------------------------------
# Fixture builders
# ---------------------------------------------------------------------------

_DEFAULT_FRONTMATTER = (
    "title: Fixture Plan",
    "doc_type: implementation-plan",
    "status: proposed",
    "acceptance: phase",
    "updated: 2026-01-01",
)

_TAIL_SECTIONS = (
    ("Recommended Sequence", "Execute in dependency order."),
    ("Overall Completion Criteria", "Every success parameter holds."),
    ("Explicit Non-Goals", "Nothing beyond the scope above."),
    ("Suggested Manual Gates", "No additional operator gate is required."),
)


def _change_block(slug, fields):
    """Render one ``### Change:`` block from ordered ``(label, value)`` pairs."""
    lines = ["### Change: `%s`" % slug, ""]
    for label, value in fields:
        lines.append("**%s:** %s" % (label, value))
        lines.append("")
    return lines


def _default_fields(
    *,
    depends="None.",
    capability="`cap-a`.",
    scope="The change carries the alpha obligation.",
    out_of_scope="Nothing beyond that obligation.",
    success="`python3 -m unittest` exits zero.",
    acceptance=None,
    omit=(),
    extra=(),
):
    fields = [
        ("Purpose", "Deliver one cohesive behaviour."),
        ("Depends on", depends),
        ("Capability", capability),
        ("Scope", scope),
        ("Out of scope", out_of_scope),
        ("Success parameters", success),
    ]
    if acceptance is not None:
        fields.append(("Acceptance", acceptance))
    fields = [pair for pair in fields if pair[0] not in omit]
    fields.extend(extra)
    return fields


def _section(title):
    """Render a section heading, tolerating a title passed with or without ``## ``."""
    stripped = title.strip()
    if stripped.startswith("## "):
        return stripped
    return "## " + stripped


def _plan(
    *,
    frontmatter=_DEFAULT_FRONTMATTER,
    heading="# Fixture Plan",
    purpose=("## Purpose", "Explain why the plan exists."),
    ownership=("## Capability Ownership", "No new capability is proposed."),
    phases=None,
    tail=_TAIL_SECTIONS,
    prefix=(),
):
    """Render a plan document from its parts.

    ``frontmatter`` is a tuple of raw frontmatter lines, or ``None`` to omit the
    block entirely. ``phases`` is a list of ``(title, blocks)`` where ``blocks``
    is a list of rendered change blocks. ``purpose`` and ``ownership`` may be
    ``None`` to omit a section, or a ``(title, body)`` pair.
    """
    lines = list(prefix)
    if frontmatter is not None:
        lines.append("---")
        lines.extend(frontmatter)
        lines.append("---")
        lines.append("")
    lines.append(heading)
    lines.append("")
    if purpose is not None:
        lines.extend([_section(purpose[0]), "", purpose[1], ""])
    if ownership is not None:
        lines.extend([_section(ownership[0]), "", ownership[1], ""])
    if phases is None:
        phases = (
            ("## Phase 1: Delivery", [_change_block("add-alpha", _default_fields())]),
        )
    for title, blocks in phases:
        lines.extend([_section(title), ""])
        for block in blocks:
            lines.extend(block)
    for title, body in tail or ():
        lines.extend([_section(title), "", body, ""])
    return "\n".join(lines) + "\n"


def _two_phase_plan(**kwargs):
    return _plan(
        phases=(
            ("## Phase 1: First", [_change_block("add-alpha", _default_fields())]),
            (
                "## Phase 2: Second",
                [
                    _change_block(
                        "add-beta", _default_fields(depends="`add-alpha`.")
                    )
                ],
            ),
        ),
        **kwargs,
    )


_SPLIT_PARENT_SCOPE = (
    "The parent carries the alpha obligation and the beta obligation."
)
_SPLIT_PARENT_SUCCESS = "The aggregate exit proves both obligations."

_VALID_SPLIT_FRONTMATTER = (
    "title: Fixture Plan",
    "doc_type: implementation-plan",
    "acceptance: phase",
    "human_gates:",
    "  - add-split-parent",
    "split_authorizations:",
    "  - parent: add-split-parent",
    "    children:",
    "      - add-child-one",
    "      - add-child-two",
    "    child_dependencies:",
    "      add-child-one: [add-alpha]",
    "      add-child-two: [add-alpha, add-child-one]",
    "    obligation_map:",
    "      add-child-one: [the alpha obligation]",
    "      add-child-two: [the beta obligation]",
    "    aggregate_exit: both child exits prove the parent's success parameters",
)


def _split_frontmatter(entries, *, extra=()):
    lines = [
        "title: Fixture Plan",
        "doc_type: implementation-plan",
        "acceptance: phase",
    ]
    lines.extend(extra)
    lines.append("split_authorizations:")
    lines.extend(entries)
    return tuple(lines)


def _split_plan(entries, *, parent_fields=None, extra_frontmatter=(), extra_changes=()):
    fields = parent_fields or _default_fields(
        depends="`add-alpha`.",
        scope=_SPLIT_PARENT_SCOPE,
        success=_SPLIT_PARENT_SUCCESS,
    )
    blocks = [
        _change_block("add-alpha", _default_fields()),
        _change_block("add-split-parent", fields),
    ]
    blocks.extend(extra_changes)
    return _plan(
        frontmatter=_split_frontmatter(entries, extra=extra_frontmatter),
        phases=(("## Phase 1: Delivery", blocks),),
    )


def _split_entry(
    *,
    parent="add-split-parent",
    children=("add-child-one", "add-child-two"),
    child_dependencies=None,
    obligation_map=None,
    aggregate_exit="both child exits prove the parent's success parameters",
    omit=(),
    extra=(),
):
    """Render one ``split_authorizations`` entry as raw frontmatter lines."""
    lines = ["  - " + "parent: %s" % parent] if "parent" not in omit else ["  -"]
    if "children" not in omit:
        if children:
            lines.append("    children:")
            for child in children:
                lines.append("      - %s" % child)
        else:
            lines.append("    children: []")
    if "child_dependencies" not in omit:
        lines.append("    child_dependencies:")
        if child_dependencies is not None:
            mapping = child_dependencies
        else:
            mapping = {child: ["add-alpha"] for child in children}
        for key, values in mapping.items():
            lines.append(
                "      %s: [%s]" % (key, ", ".join(str(value) for value in values))
            )
    if "obligation_map" not in omit:
        lines.append("    obligation_map:")
        if obligation_map is not None:
            mapping = obligation_map
        else:
            mapping = {}
            identifiers = ("the alpha obligation", "the beta obligation")
            for position, child in enumerate(children):
                mapping[child] = [
                    identifiers[position]
                    if position < len(identifiers)
                    else "the alpha obligation"
                ]
        for key, values in mapping.items():
            lines.append(
                "      %s: [%s]" % (key, ", ".join(str(value) for value in values))
            )
    if "aggregate_exit" not in omit:
        lines.append("    aggregate_exit: %s" % aggregate_exit)
    lines.extend(extra)
    return lines


# ---------------------------------------------------------------------------
# Harness helpers
# ---------------------------------------------------------------------------


class _ValidatorCase(unittest.TestCase):
    """Shared helpers: write a fixture, run the entry points, read diagnostics."""

    def setUp(self):
        self._tmp = tempfile.mkdtemp(prefix="opsx-plan-validator-")
        self.addCleanup(shutil.rmtree, self._tmp, True)

    def write(self, text, name="fixture.md"):
        path = Path(self._tmp) / name
        path.write_text(text, encoding="utf-8")
        return path

    def run_module(self, path):
        completed = subprocess.run(
            [sys.executable, str(_MODULE_PATH), str(path)],
            capture_output=True,
            text=True,
            cwd=str(_ROOT),
        )
        return completed

    def run_shim(self, *arguments):
        completed = subprocess.run(
            [str(_SHIM_PATH)] + [str(argument) for argument in arguments],
            capture_output=True,
            text=True,
            cwd=str(_ROOT),
        )
        return completed

    def codes(self, text):
        diagnostics = validator.validate_text(text)
        return [diagnostic.code for diagnostic in diagnostics]

    def assert_rejected(self, text, code, *, subject=None):
        path = self.write(text)
        completed = self.run_module(path)
        self.assertEqual(
            completed.returncode,
            1,
            "expected exit 1, got %d; stdout=%r stderr=%r"
            % (completed.returncode, completed.stdout, completed.stderr),
        )
        lines = [line for line in completed.stdout.splitlines() if line.strip()]
        self.assertTrue(lines, "a rejection must print at least one diagnostic")
        for line in lines:
            self.assertRegex(line, _DIAGNOSTIC_LINE_RE)
        matching = [line for line in lines if ": %s: " % code in line]
        self.assertTrue(
            matching,
            "expected a %s diagnostic, got:\n%s" % (code, completed.stdout),
        )
        if subject is not None:
            self.assertTrue(
                any(subject in line for line in matching),
                "expected %s to name %r, got:\n%s"
                % (code, subject, "\n".join(matching)),
            )
        return completed.stdout

    def assert_valid(self, text):
        path = self.write(text)
        completed = self.run_module(path)
        self.assertEqual(
            completed.returncode,
            0,
            "expected exit 0, got %d; diagnostics:\n%s\nstderr=%r"
            % (completed.returncode, completed.stdout, completed.stderr),
        )
        self.assertEqual(completed.stdout, "")
        return completed


# ---------------------------------------------------------------------------
# 2.1 Valid documents
# ---------------------------------------------------------------------------


class ValidDocumentTests(_ValidatorCase):
    def test_overhaul_plan_is_valid(self):
        self.assertTrue(_OVERHAUL_PLAN.is_file(), "the overhaul plan must exist")
        completed = self.run_module(_OVERHAUL_PLAN)
        self.assertEqual(completed.returncode, 0, completed.stdout)
        self.assertEqual(completed.stdout, "")

    def test_small_valid_plan_exits_zero(self):
        self.assert_valid(_plan())

    def test_valid_plan_with_human_gates_and_split_exits_zero(self):
        text = _plan(
            frontmatter=_VALID_SPLIT_FRONTMATTER,
            phases=(
                (
                    "## Phase 1: Delivery",
                    [
                        _change_block("add-alpha", _default_fields()),
                        _change_block(
                            "add-split-parent",
                            _default_fields(
                                depends="`add-alpha`.",
                                scope=_SPLIT_PARENT_SCOPE,
                                success=_SPLIT_PARENT_SUCCESS,
                            ),
                        ),
                    ],
                ),
            ),
        )
        self.assert_valid(text)

    def test_empty_capability_ownership_section_is_valid(self):
        text = _plan(ownership=("## Capability Ownership", ""))
        self.assert_valid(text)

    def test_capability_ownership_with_a_disposition_table_is_valid(self):
        table = "\n".join(
            [
                "| Capability | Disposition | Owner | Delta |",
                "|---|---|---|---|",
                "| `cap-a` | amend | change 1 | Narrow one clause. |",
            ]
        )
        text = _plan(ownership=("## Capability Ownership", table))
        self.assert_valid(text)

    def test_quoted_aggregate_exit_is_literal_content(self):
        """A quoted `aggregate_exit` is a value, never a comment.

        Regression for the false rejection that stripped the quotes before the
        `#` test: `"# a literal aggregate proof"` is a quoted scalar and must be
        accepted, while an unquoted comment-only value stays empty.
        """
        frontmatter = (
            "title: Fixture Plan",
            "doc_type: implementation-plan",
            "acceptance: phase",
            "split_authorizations:",
            "  - parent: add-split-parent",
            "    children:",
            "      - add-child-one",
            "      - add-child-two",
            "    child_dependencies:",
            "      add-child-one: [add-alpha]",
            "      add-child-two: [add-alpha]",
            "    obligation_map:",
            "      add-child-one: [the alpha obligation]",
            "      add-child-two: [the beta obligation]",
            '    aggregate_exit: "# a literal aggregate proof"',
        )
        text = _plan(
            frontmatter=frontmatter,
            phases=(
                (
                    "## Phase 1: Delivery",
                    [
                        _change_block("add-alpha", _default_fields()),
                        _change_block(
                            "add-split-parent",
                            _default_fields(
                                depends="`add-alpha`.",
                                scope=_SPLIT_PARENT_SCOPE,
                                success=_SPLIT_PARENT_SUCCESS,
                            ),
                        ),
                    ],
                ),
            ),
        )
        self.assert_valid(text)


# ---------------------------------------------------------------------------
# 2.2 Document-shape rejections
# ---------------------------------------------------------------------------


class DocumentShapeTests(_ValidatorCase):
    def test_missing_frontmatter(self):
        text = _plan(frontmatter=None)
        self.assert_rejected(text, "FRONTMATTER_MISSING", subject="frontmatter")

    def test_malformed_frontmatter(self):
        text = _plan(frontmatter=("title: Fixture", "this line has no colon"))
        self.assert_rejected(
            text, "FRONTMATTER_MALFORMED", subject="this line has no colon"
        )

    def test_missing_capability_ownership_section(self):
        text = _plan(ownership=None)
        self.assert_rejected(
            text, "SECTION_MISSING", subject="## Capability Ownership"
        )

    def test_missing_overall_completion_criteria_section(self):
        text = _plan(
            tail=tuple(
                section
                for section in _TAIL_SECTIONS
                if section[0] != "Overall Completion Criteria"
            )
        )
        self.assert_rejected(
            text, "SECTION_MISSING", subject="Overall Completion Criteria"
        )

    def test_duplicated_section(self):
        text = _plan(
            tail=_TAIL_SECTIONS + (("## Purpose", "A second purpose section."),)
        )
        self.assert_rejected(text, "SECTION_DUPLICATE", subject="## Purpose")

    def test_malformed_change_heading(self):
        text = _plan(
            phases=(("## Phase 1: Delivery", [["### Change: add-alpha", ""]]),),
        )
        self.assert_rejected(
            text, "CHANGE_HEADING_MALFORMED", subject="add-alpha"
        )

    def test_duplicate_change_slug(self):
        text = _plan(
            phases=(
                (
                    "## Phase 1: Delivery",
                    [
                        _change_block("add-alpha", _default_fields()),
                        _change_block("add-alpha", _default_fields()),
                    ],
                ),
            ),
        )
        self.assert_rejected(text, "CHANGE_SLUG_DUPLICATE", subject="add-alpha")

    def test_change_outside_phase(self):
        text = _plan(
            ownership=(
                "## Capability Ownership",
                "\n".join(
                    ["Line one.", ""]
                    + _change_block("add-stray", _default_fields())
                ),
            )
        )
        self.assert_rejected(text, "CHANGE_OUTSIDE_PHASE", subject="add-stray")

    def test_phase_without_changes(self):
        text = _plan(phases=(("## Phase 1: Empty", []),))
        self.assert_rejected(
            text, "PHASE_WITHOUT_CHANGES", subject="## Phase 1:"
        )

    def test_missing_change_body_field(self):
        text = _plan(
            phases=(
                (
                    "## Phase 1: Delivery",
                    [
                        _change_block(
                            "add-alpha",
                            _default_fields(omit=("Out of scope",)),
                        )
                    ],
                ),
            ),
        )
        self.assert_rejected(
            text, "CHANGE_FIELD_MISSING", subject="**Out of scope:**"
        )

    def test_duplicated_change_body_field(self):
        text = _plan(
            phases=(
                (
                    "## Phase 1: Delivery",
                    [
                        _change_block(
                            "add-alpha",
                            _default_fields(extra=(("Scope", "A second scope."),)),
                        )
                    ],
                ),
            ),
        )
        self.assert_rejected(
            text, "CHANGE_FIELD_DUPLICATE", subject="**Scope:**"
        )


# ---------------------------------------------------------------------------
# 2.3 Acceptance and gate cases
# ---------------------------------------------------------------------------


class AcceptanceAndGateTests(_ValidatorCase):
    def test_plan_acceptance_out_of_domain(self):
        text = _plan(
            frontmatter=(
                "title: Fixture Plan",
                "doc_type: implementation-plan",
                "acceptance: strict",
            )
        )
        self.assert_rejected(text, "ACCEPTANCE_INVALID", subject="strict")

    def test_node_acceptance_out_of_domain(self):
        text = _plan(
            phases=(
                (
                    "## Phase 1: Delivery",
                    [
                        _change_block(
                            "add-alpha",
                            _default_fields(acceptance="ship-it"),
                        )
                    ],
                ),
            ),
        )
        stdout = self.assert_rejected(text, "ACCEPTANCE_INVALID", subject="ship-it")
        self.assertIn("add-alpha", stdout)

    def test_unknown_human_gate(self):
        text = _plan(
            frontmatter=_DEFAULT_FRONTMATTER
            + ("human_gates:", "  - add-missing-change"),
        )
        self.assert_rejected(
            text, "HUMAN_GATE_UNKNOWN", subject="add-missing-change"
        )

    def test_duplicate_human_gate(self):
        text = _plan(
            frontmatter=_DEFAULT_FRONTMATTER
            + ("human_gates:", "  - add-alpha", "  - add-alpha"),
        )
        self.assert_rejected(text, "HUMAN_GATE_DUPLICATE", subject="add-alpha")

    def test_valid_gate_resolution_exits_zero(self):
        text = _plan(
            frontmatter=_DEFAULT_FRONTMATTER + ("human_gates:", "  - add-alpha")
        )
        self.assert_valid(text)


# ---------------------------------------------------------------------------
# 2.4 Dependency cases
# ---------------------------------------------------------------------------


class DependencyTests(_ValidatorCase):
    def test_unknown_dependency(self):
        text = _plan(
            phases=(
                (
                    "## Phase 1: Delivery",
                    [
                        _change_block(
                            "add-alpha",
                            _default_fields(depends="`add-nowhere`."),
                        )
                    ],
                ),
            ),
        )
        stdout = self.assert_rejected(
            text, "DEPENDENCY_UNKNOWN", subject="add-nowhere"
        )
        self.assertIn("add-alpha", stdout)

    def test_dependency_cycle(self):
        text = _plan(
            phases=(
                (
                    "## Phase 1: Delivery",
                    [
                        _change_block(
                            "add-alpha", _default_fields(depends="`add-beta`.")
                        ),
                        _change_block(
                            "add-beta", _default_fields(depends="`add-alpha`.")
                        ),
                    ],
                ),
            ),
        )
        self.assert_rejected(text, "DEPENDENCY_CYCLE", subject="add-alpha")

    def test_self_dependency(self):
        text = _plan(
            phases=(
                (
                    "## Phase 1: Delivery",
                    [
                        _change_block(
                            "add-alpha", _default_fields(depends="`add-alpha`.")
                        )
                    ],
                ),
            ),
        )
        self.assert_rejected(
            text, "DEPENDENCY_CYCLE", subject="add-alpha -> add-alpha"
        )

    def test_dependency_on_undeclared_phase(self):
        text = _plan(
            phases=(
                (
                    "## Phase 1: Delivery",
                    [
                        _change_block(
                            "add-alpha", _default_fields(depends="Phase 4.")
                        )
                    ],
                ),
            ),
        )
        self.assert_rejected(
            text, "DEPENDENCY_PHASE_UNKNOWN", subject="Phase 4"
        )


# ---------------------------------------------------------------------------
# 2.5 Split authorization cases
# ---------------------------------------------------------------------------


class SplitAuthorizationTests(_ValidatorCase):
    def test_split_parent_unknown(self):
        text = _split_plan(
            _split_entry(parent="add-no-such-parent"),
        )
        self.assert_rejected(
            text, "SPLIT_PARENT_UNKNOWN", subject="add-no-such-parent"
        )

    def test_split_parent_duplicate(self):
        text = _split_plan(
            _split_entry() + _split_entry(children=("add-child-three", "add-child-four"))
        )
        self.assert_rejected(
            text, "SPLIT_PARENT_DUPLICATE", subject="add-split-parent"
        )

    def test_split_children_empty(self):
        text = _split_plan(_split_entry(children=()))
        self.assert_rejected(text, "SPLIT_CHILD_INVALID", subject="children")

    def test_split_single_child(self):
        text = _split_plan(
            _split_entry(children=("add-child-one",)),
            parent_fields=_default_fields(
                depends="`add-alpha`.",
                scope=_SPLIT_PARENT_SCOPE,
                success=_SPLIT_PARENT_SUCCESS,
            ),
        )
        self.assert_rejected(text, "SPLIT_CHILD_INVALID", subject="at least two")

    def test_split_child_equals_parent(self):
        text = _split_plan(
            _split_entry(children=("add-split-parent", "add-child-two")),
            parent_fields=_default_fields(
                depends="`add-alpha`.",
                scope=_SPLIT_PARENT_SCOPE,
                success=_SPLIT_PARENT_SUCCESS,
            ),
        )
        self.assert_rejected(
            text, "SPLIT_CHILD_INVALID", subject="equals its parent"
        )

    def test_split_duplicate_child_in_entry(self):
        text = _split_plan(
            _split_entry(children=("add-child-one", "add-child-one")),
            parent_fields=_default_fields(
                depends="`add-alpha`.",
                scope=_SPLIT_PARENT_SCOPE,
                success=_SPLIT_PARENT_SUCCESS,
            ),
        )
        self.assert_rejected(
            text, "SPLIT_CHILD_INVALID", subject="declares child `add-child-one` twice"
        )

    def test_split_child_declared_by_two_entries(self):
        text = _split_plan(
            _split_entry()
            + _split_entry(
                children=("add-child-three", "add-child-one"),
                child_dependencies={
                    "add-child-three": ["add-alpha"],
                    "add-child-one": ["add-alpha"],
                },
                obligation_map={
                    "add-child-three": ["the alpha obligation"],
                    "add-child-one": ["the beta obligation"],
                },
            )
        )
        self.assert_rejected(
            text,
            "SPLIT_CHILD_INVALID",
            subject="already declared by split entry 1",
        )

    def test_split_child_slug_with_underscore(self):
        text = _split_plan(
            _split_entry(children=("add_child_one", "add-child-two")),
        )
        self.assert_rejected(
            text, "SPLIT_CHILD_INVALID", subject="add_child_one"
        )

    def test_split_child_slug_uppercase(self):
        text = _split_plan(
            _split_entry(children=("Add-child-one", "add-child-two")),
        )
        self.assert_rejected(
            text, "SPLIT_CHILD_INVALID", subject="Add-child-one"
        )

    def test_split_child_slug_with_whitespace(self):
        text = _split_plan(
            _split_entry(children=("add child one", "add-child-two")),
        )
        self.assert_rejected(
            text, "SPLIT_CHILD_INVALID", subject="add child one"
        )

    def test_split_child_slug_leading_digit(self):
        text = _split_plan(
            _split_entry(children=("1add-child-one", "add-child-two")),
        )
        self.assert_rejected(
            text, "SPLIT_CHILD_INVALID", subject="1add-child-one"
        )

    def test_split_child_dependencies_foreign_key(self):
        text = _split_plan(
            _split_entry(
                child_dependencies={
                    "add-child-one": ["add-alpha"],
                    "add-child-two": ["add-alpha"],
                    "add-foreign-child": ["add-alpha"],
                }
            ),
        )
        self.assert_rejected(
            text, "SPLIT_FIELD_INVALID", subject="add-foreign-child"
        )

    def test_split_obligation_map_foreign_key(self):
        text = _split_plan(
            _split_entry(
                obligation_map={
                    "add-child-one": ["the alpha obligation"],
                    "add-child-two": ["the beta obligation"],
                    "add-foreign-child": ["the alpha obligation"],
                }
            ),
        )
        self.assert_rejected(
            text, "SPLIT_FIELD_INVALID", subject="add-foreign-child"
        )

    def test_split_child_depends_on_parent(self):
        text = _split_plan(
            _split_entry(
                child_dependencies={
                    "add-child-one": ["add-alpha"],
                    "add-child-two": ["add-alpha", "add-split-parent"],
                }
            ),
        )
        self.assert_rejected(
            text, "SPLIT_DEPENDENCY_ON_PARENT", subject="add-split-parent"
        )

    def test_split_dependency_unknown(self):
        text = _split_plan(
            _split_entry(
                child_dependencies={
                    "add-child-one": ["add-alpha"],
                    "add-child-two": ["add-nowhere"],
                }
            ),
        )
        self.assert_rejected(
            text, "SPLIT_DEPENDENCY_UNKNOWN", subject="add-nowhere"
        )

    def test_split_predecessor_dropped(self):
        text = _split_plan(
            _split_entry(
                child_dependencies={
                    "add-child-one": [],
                    "add-child-two": ["add-child-one"],
                }
            ),
        )
        self.assert_rejected(
            text, "SPLIT_PREDECESSOR_DROPPED", subject="add-alpha"
        )

    def test_split_child_graph_cycle(self):
        text = _split_plan(
            _split_entry(
                child_dependencies={
                    "add-child-one": ["add-alpha", "add-child-two"],
                    "add-child-two": ["add-alpha", "add-child-one"],
                }
            ),
        )
        self.assert_rejected(text, "SPLIT_CYCLE", subject="add-child-one")

    def test_split_cycle_through_a_phase_edge(self):
        """A cycle closed by a `Phase N` edge in a remaining change is a cycle.

        The replacement graph used to be built from exact-slug edges only, so a
        remaining change's `Phase N` dependency contributed no edge and a cycle
        through it passed. The children take the parent's place in the parent's
        phase, so `add-successor`'s `Phase 1` edge resolves to them and closes
        the cycle.
        """
        text = _split_plan(
            (
                "  - parent: add-split-parent",
                "    children:",
                "      - add-child-one",
                "      - add-child-two",
                "    child_dependencies:",
                "      add-child-one: [add-alpha, add-successor]",
                "      add-child-two: [add-alpha, add-successor]",
                "    obligation_map:",
                "      add-child-one: [the alpha obligation]",
                "      add-child-two: [the beta obligation]",
                "    aggregate_exit: both child exits prove the parent's success parameters",
            ),
            extra_changes=(
                _change_block(
                    "add-successor", _default_fields(depends="Phase 1.")
                ),
            ),
        )
        self.assert_rejected(text, "SPLIT_CYCLE", subject="add-successor")

    def test_split_without_a_phase_edge_cycle_is_accepted(self):
        # The control for the case above: the same shapes with the children
        # depending only on the phase predecessor leave the graph acyclic.
        text = _split_plan(
            _split_entry(
                child_dependencies={
                    "add-child-one": ["add-alpha"],
                    "add-child-two": ["add-alpha"],
                }
            ),
            extra_changes=(
                _change_block(
                    "add-successor", _default_fields(depends="Phase 1.")
                ),
            ),
        )
        self.assert_valid(text)

    def test_split_obligation_unknown(self):
        text = _split_plan(
            _split_entry(
                obligation_map={
                    "add-child-one": ["the alpha obligation"],
                    "add-child-two": ["an obligation the parent never states"],
                }
            ),
        )
        self.assert_rejected(
            text,
            "SPLIT_OBLIGATION_UNKNOWN",
            subject="an obligation the parent never states",
        )

    def test_split_obligation_duplicate(self):
        text = _split_plan(
            _split_entry(
                obligation_map={
                    "add-child-one": [
                        "the alpha obligation",
                        "the beta obligation",
                    ],
                    "add-child-two": ["the beta obligation"],
                }
            ),
        )
        self.assert_rejected(
            text, "SPLIT_OBLIGATION_DUPLICATE", subject="the beta obligation"
        )

    def test_split_obligation_empty(self):
        text = _split_plan(
            _split_entry(
                obligation_map={
                    "add-child-one": ["the alpha obligation"],
                    "add-child-two": [],
                }
            ),
        )
        self.assert_rejected(
            text, "SPLIT_OBLIGATION_EMPTY", subject="add-child-two"
        )

    def test_split_aggregate_exit_empty(self):
        text = _split_plan(_split_entry(aggregate_exit=""))
        self.assert_rejected(
            text, "SPLIT_AGGREGATE_EXIT_EMPTY", subject="aggregate_exit"
        )

    def test_split_aggregate_exit_whitespace_only(self):
        text = _split_plan(_split_entry(aggregate_exit='  ""'))
        self.assert_rejected(
            text, "SPLIT_AGGREGATE_EXIT_EMPTY", subject="aggregate_exit"
        )

    def test_split_aggregate_exit_comment_only(self):
        text = _split_plan(_split_entry(aggregate_exit="# to be filled in"))
        self.assert_rejected(
            text, "SPLIT_AGGREGATE_EXIT_EMPTY", subject="aggregate_exit"
        )

    def test_split_field_missing(self):
        text = _split_plan(_split_entry(omit=("aggregate_exit",)))
        self.assert_rejected(
            text, "SPLIT_FIELD_MISSING", subject="aggregate_exit"
        )


class ObligationCompletenessIsNotClaimedTests(_ValidatorCase):
    """D4a: the validator proves the mapped partition, never map completeness."""

    def test_an_unmapped_parent_obligation_is_not_reported(self):
        # The parent's own text carries two obligations; the entry maps only one
        # and omits the other. Completeness is a review judgment, so the
        # document-checkable checks must all pass.
        text = _plan(
            frontmatter=_split_frontmatter(
                _split_entry(
                    obligation_map={"add-child-one": ["the alpha obligation"]},
                    child_dependencies={"add-child-one": ["add-alpha"]},
                )
            ),
            phases=(
                (
                    "## Phase 1: Delivery",
                    [
                        _change_block("add-alpha", _default_fields()),
                        _change_block(
                            "add-split-parent",
                            _default_fields(
                                depends="`add-alpha`.",
                                scope=_SPLIT_PARENT_SCOPE,
                                success=_SPLIT_PARENT_SUCCESS,
                            ),
                        ),
                    ],
                ),
            ),
        )
        # add-child-two has no key at all, which is a *keyed-map* defect, not a
        # completeness judgment; assert the exact code so the distinction holds.
        codes = self.codes(text)
        self.assertIn("SPLIT_FIELD_INVALID", codes)
        self.assertNotIn("SPLIT_OBLIGATION_UNKNOWN", codes)

    def test_a_mapped_real_obligation_with_an_omitted_one_is_accepted(self):
        # Both children are keyed, each maps a real parent obligation, and one
        # parent obligation is left unmapped. Nothing document-checkable fails.
        text = _plan(
            frontmatter=_split_frontmatter(
                _split_entry(
                    children=("add-child-one", "add-child-two"),
                    child_dependencies={
                        "add-child-one": ["add-alpha"],
                        "add-child-two": ["add-alpha"],
                    },
                    obligation_map={
                        "add-child-one": ["the alpha obligation"],
                        "add-child-two": ["the beta obligation"],
                    },
                )
            ),
            phases=(
                (
                    "## Phase 1: Delivery",
                    [
                        _change_block("add-alpha", _default_fields()),
                        _change_block(
                            "add-split-parent",
                            _default_fields(
                                depends="`add-alpha`.",
                                scope=_SPLIT_PARENT_SCOPE
                                + " A third obligation is described here too.",
                                success=_SPLIT_PARENT_SUCCESS,
                            ),
                        ),
                    ],
                ),
            ),
        )
        # The third obligation is intentionally present in the parent's prose and
        # absent from the map; the validator must not report it.
        self.assert_valid(text)
        self.assertNotIn("SPLIT_OBLIGATION_UNKNOWN", self.codes(text))

    def test_per_child_predecessor_need_is_not_judged(self):
        # Only one child keeps the predecessor; whether each child *needs* it is
        # the materializer's judgment, so no diagnostic is expected.
        text = _split_plan(
            _split_entry(
                child_dependencies={
                    "add-child-one": ["add-alpha"],
                    "add-child-two": ["add-child-one"],
                }
            ),
        )
        self.assert_valid(text)


class TolerantReaderTests(_ValidatorCase):
    def test_unknown_frontmatter_keys_are_tolerated(self):
        text = _plan(
            frontmatter=_DEFAULT_FRONTMATTER
            + ("custom_key: an unmodelled value", "owner: someone")
        )
        self.assert_valid(text)

    def test_leading_byte_order_mark_is_tolerated(self):
        self.assert_valid("\ufeff" + _plan())

    def test_absent_acceptance_resolves_to_poc(self):
        text = _plan(
            frontmatter=(
                "title: Fixture Plan",
                "doc_type: implementation-plan",
            )
        )
        self.assert_valid(text)


class MalformedShapeIsNotSilentlyAcceptedTests(_ValidatorCase):
    """Every malformed shape must name a diagnostic, never pass as zero findings.

    These are the false negatives an independent review found: each fixture is
    a real malformed document that the validator used to accept with an empty
    diagnostic list, so the exit code claimed the plan was structurally sound.
    """

    def test_scalar_split_authorizations_is_rejected(self):
        text = _plan(
            frontmatter=_DEFAULT_FRONTMATTER
            + ("split_authorizations: this-is-not-a-list",)
        )
        stdout = self.assert_rejected(
            text, "FRONTMATTER_MALFORMED", subject="split_authorizations"
        )
        self.assertEqual(
            len([line for line in stdout.splitlines() if line.strip()]),
            1,
            "the shape defect must be reported exactly once",
        )

    def test_mapping_split_authorizations_is_rejected(self):
        text = _plan(
            frontmatter=_DEFAULT_FRONTMATTER
            + ("split_authorizations:", "  parent: add-alpha")
        )
        self.assert_rejected(
            text, "FRONTMATTER_MALFORMED", subject="split_authorizations"
        )

    def test_empty_split_authorizations_is_accepted(self):
        # An omitted or explicitly empty field means "no entries", not a defect.
        self.assert_valid(
            _plan(frontmatter=_DEFAULT_FRONTMATTER + ("split_authorizations:",))
        )

    def test_null_split_authorizations_is_accepted(self):
        self.assert_valid(
            _plan(frontmatter=_DEFAULT_FRONTMATTER + ("split_authorizations: ~",))
        )

    def test_null_human_gates_is_accepted(self):
        self.assert_valid(
            _plan(frontmatter=_DEFAULT_FRONTMATTER + ("human_gates: ~",))
        )

    def test_quoted_non_slug_human_gate_is_rejected(self):
        text = _plan(
            frontmatter=_DEFAULT_FRONTMATTER
            + ('human_gates: "not a slug"',),
            phases=(
                (
                    "## Phase 1: Delivery",
                    [_change_block("add-alpha", _default_fields())],
                ),
            ),
        )
        self.assert_rejected(
            text, "HUMAN_GATE_UNKNOWN", subject="not an exact kebab-case change slug"
        )

    def test_sequence_plan_acceptance_is_rejected(self):
        text = _plan(
            frontmatter=(
                "title: Fixture Plan",
                "doc_type: implementation-plan",
                "acceptance: [unsupported]",
            )
        )
        self.assert_rejected(text, "ACCEPTANCE_INVALID", subject="acceptance")

    def test_mapping_plan_acceptance_is_rejected(self):
        text = _plan(
            frontmatter=(
                "title: Fixture Plan",
                "doc_type: implementation-plan",
                "acceptance:",
                "  tier: phase",
            )
        )
        self.assert_rejected(text, "ACCEPTANCE_INVALID", subject="acceptance")

    def test_sequence_node_acceptance_is_rejected(self):
        text = _plan(
            phases=(
                (
                    "## Phase 1: Delivery",
                    [
                        _change_block(
                            "add-alpha",
                            _default_fields(acceptance="[unsupported]"),
                        )
                    ],
                ),
            ),
        )
        stdout = self.assert_rejected(
            text, "ACCEPTANCE_INVALID", subject="[unsupported]"
        )
        self.assertIn("add-alpha", stdout)

    def test_non_slug_human_gate_entry_is_rejected(self):
        # A mixed sequence used to make `_sequence_items` return None and drop
        # the whole list, silently erasing the declared gate.
        text = _plan(
            frontmatter=_DEFAULT_FRONTMATTER
            + ("human_gates:", "  - add-alpha", "  - ignored: bad"),
            phases=(
                (
                    "## Phase 1: Delivery",
                    [_change_block("add-alpha", _default_fields())],
                ),
            ),
        )
        self.assert_rejected(
            text, "HUMAN_GATE_UNKNOWN", subject="not a change slug"
        )

    def test_inline_non_slug_human_gate_entry_is_rejected(self):
        text = _plan(
            frontmatter=_DEFAULT_FRONTMATTER
            + ("human_gates: [add-alpha, {ignored: bad}]",),
            phases=(
                (
                    "## Phase 1: Delivery",
                    [_change_block("add-alpha", _default_fields())],
                ),
            ),
        )
        self.assert_rejected(
            text, "HUMAN_GATE_UNKNOWN", subject="{ignored: bad}"
        )

    def test_non_sequence_human_gates_is_rejected(self):
        text = _plan(
            frontmatter=_DEFAULT_FRONTMATTER
            + ("human_gates:", "  nested: {a: b}")
        )
        self.assert_rejected(
            text, "FRONTMATTER_MALFORMED", subject="human_gates"
        )

    def test_nested_child_dependency_value_is_rejected(self):
        # A nested mapping used to become an empty dependency list and pass,
        # dropping a declared edge silently.
        text = _split_plan(
            (
                "  - parent: add-split-parent",
                "    children:",
                "      - add-child-one",
                "      - add-child-two",
                "    child_dependencies:",
                "      add-child-one:",
                "        nested: bad",
                "      add-child-two: [add-alpha]",
                "    obligation_map:",
                "      add-child-one: [the alpha obligation]",
                "      add-child-two: [the beta obligation]",
                "    aggregate_exit: both child exits prove the parent's success parameters",
            )
        )
        self.assert_rejected(
            text, "SPLIT_FIELD_INVALID", subject="not a list of dependency slugs"
        )


# ---------------------------------------------------------------------------
# 2.6 Input and usage errors
# ---------------------------------------------------------------------------


class InputErrorTests(_ValidatorCase):
    def test_no_argument(self):
        completed = self.run_shim()
        self.assertEqual(completed.returncode, 2)
        self.assertIn("usage", completed.stderr)

    def test_second_argument(self):
        path = self.write(_plan())
        completed = self.run_shim(path, path)
        self.assertEqual(completed.returncode, 2)
        self.assertEqual(completed.stdout, "")
        self.assertIn("exactly one plan path", completed.stderr)

    def test_nonexistent_path(self):
        completed = self.run_shim(Path(self._tmp) / "not-a-file.md")
        self.assertEqual(completed.returncode, 2)
        self.assertIn("does not exist", completed.stderr)

    def test_directory_path(self):
        completed = self.run_shim(self._tmp)
        self.assertEqual(completed.returncode, 2)
        self.assertIn("directory", completed.stderr)

    def test_unreadable_file(self):
        if os.geteuid() == 0:
            self.skipTest("running as root: mode 0000 does not deny read")
        path = self.write(_plan())
        path.chmod(0o000)
        self.addCleanup(path.chmod, 0o600)
        completed = self.run_shim(path)
        self.assertEqual(completed.returncode, 2)
        self.assertIn("cannot be read", completed.stderr)

    def test_undecodable_bytes(self):
        path = Path(self._tmp) / "binary.md"
        path.write_bytes(b"---\ntitle: \xff\xfe\x00bad\n---\n")
        completed = self.run_shim(path)
        self.assertEqual(completed.returncode, 2)
        self.assertIn("not valid UTF-8", completed.stderr)


# ---------------------------------------------------------------------------
# Fixture registry: every rejection case, reused by parity and coverage tests
# ---------------------------------------------------------------------------


def _rejection_corpus():
    """Every rejection fixture, keyed by a stable name."""
    corpus = {}

    corpus["missing-frontmatter"] = _plan(frontmatter=None)
    corpus["malformed-frontmatter"] = _plan(
        frontmatter=("title: Fixture", "this line has no colon")
    )
    corpus["missing-capability-ownership"] = _plan(ownership=None)
    corpus["missing-completion-criteria"] = _plan(
        tail=tuple(
            section
            for section in _TAIL_SECTIONS
            if section[0] != "Overall Completion Criteria"
        )
    )
    corpus["duplicate-section"] = _plan(
        tail=_TAIL_SECTIONS + (("## Purpose", "A second purpose section."),)
    )
    corpus["malformed-change-heading"] = _plan(
        phases=(("## Phase 1: Delivery", [["### Change: add-alpha", ""]]),),
    )
    corpus["duplicate-slug"] = _plan(
        phases=(
            (
                "## Phase 1: Delivery",
                [
                    _change_block("add-alpha", _default_fields()),
                    _change_block("add-alpha", _default_fields()),
                ],
            ),
        ),
    )
    corpus["change-outside-phase"] = _plan(
        ownership=(
            "## Capability Ownership",
            "\n".join(
                ["Line one.", ""] + _change_block("add-stray", _default_fields())
            ),
        )
    )
    corpus["phase-without-changes"] = _plan(phases=(("## Phase 1: Empty", []),))
    corpus["missing-body-field"] = _plan(
        phases=(
            (
                "## Phase 1: Delivery",
                [
                    _change_block(
                        "add-alpha", _default_fields(omit=("Out of scope",))
                    )
                ],
            ),
        ),
    )
    corpus["duplicate-body-field"] = _plan(
        phases=(
            (
                "## Phase 1: Delivery",
                [
                    _change_block(
                        "add-alpha",
                        _default_fields(extra=(("Scope", "A second scope."),)),
                    )
                ],
            ),
        ),
    )
    corpus["plan-acceptance"] = _plan(
        frontmatter=(
            "title: Fixture Plan",
            "doc_type: implementation-plan",
            "acceptance: strict",
        )
    )
    corpus["node-acceptance"] = _plan(
        phases=(
            (
                "## Phase 1: Delivery",
                [
                    _change_block(
                        "add-alpha", _default_fields(acceptance="ship-it")
                    )
                ],
            ),
        ),
    )
    corpus["unknown-gate"] = _plan(
        frontmatter=_DEFAULT_FRONTMATTER
        + ("human_gates:", "  - add-missing-change")
    )
    corpus["duplicate-gate"] = _plan(
        frontmatter=_DEFAULT_FRONTMATTER
        + ("human_gates:", "  - add-alpha", "  - add-alpha")
    )
    corpus["unknown-dependency"] = _plan(
        phases=(
            (
                "## Phase 1: Delivery",
                [
                    _change_block(
                        "add-alpha", _default_fields(depends="`add-nowhere`.")
                    )
                ],
            ),
        ),
    )
    corpus["dependency-cycle"] = _plan(
        phases=(
            (
                "## Phase 1: Delivery",
                [
                    _change_block(
                        "add-alpha", _default_fields(depends="`add-beta`.")
                    ),
                    _change_block(
                        "add-beta", _default_fields(depends="`add-alpha`.")
                    ),
                ],
            ),
        ),
    )
    corpus["self-dependency"] = _plan(
        phases=(
            (
                "## Phase 1: Delivery",
                [
                    _change_block(
                        "add-alpha", _default_fields(depends="`add-alpha`.")
                    )
                ],
            ),
        ),
    )
    corpus["unknown-phase"] = _plan(
        phases=(
            (
                "## Phase 1: Delivery",
                [_change_block("add-alpha", _default_fields(depends="Phase 4."))],
            ),
        ),
    )

    split_children_two = _default_fields(
        depends="`add-alpha`.",
        scope=_SPLIT_PARENT_SCOPE,
        success=_SPLIT_PARENT_SUCCESS,
    )
    keep_both_children = {
        "add-child-one": ["add-alpha"],
        "add-child-two": ["add-alpha", "add-child-one"],
    }

    corpus["split-parent-unknown"] = _split_plan(
        _split_entry(parent="add-no-such-parent"),
    )
    corpus["split-parent-duplicate"] = _split_plan(
        _split_entry()
        + _split_entry(children=("add-child-three", "add-child-four"))
    )
    corpus["split-children-empty"] = _split_plan(_split_entry(children=()))
    corpus["split-single-child"] = _split_plan(
        _split_entry(children=("add-child-one",)),
        parent_fields=split_children_two,
    )
    corpus["split-child-equals-parent"] = _split_plan(
        _split_entry(children=("add-split-parent", "add-child-two")),
        parent_fields=split_children_two,
    )
    corpus["split-duplicate-child"] = _split_plan(
        _split_entry(children=("add-child-one", "add-child-one")),
        parent_fields=split_children_two,
    )
    corpus["split-child-reused"] = _split_plan(
        _split_entry()
        + _split_entry(
            children=("add-child-three", "add-child-one"),
            child_dependencies={
                "add-child-three": ["add-alpha"],
                "add-child-one": ["add-alpha"],
            },
            obligation_map={
                "add-child-three": ["the alpha obligation"],
                "add-child-one": ["the beta obligation"],
            },
        )
    )
    corpus["split-child-underscore"] = _split_plan(
        _split_entry(children=("add_child_one", "add-child-two")),
    )
    corpus["split-child-uppercase"] = _split_plan(
        _split_entry(children=("Add-child-one", "add-child-two")),
    )
    corpus["split-child-whitespace"] = _split_plan(
        _split_entry(children=("add child one", "add-child-two")),
    )
    corpus["split-child-leading-digit"] = _split_plan(
        _split_entry(children=("1add-child-one", "add-child-two")),
    )
    corpus["split-foreign-dependency-key"] = _split_plan(
        _split_entry(
            child_dependencies={
                "add-child-one": ["add-alpha"],
                "add-child-two": ["add-alpha"],
                "add-foreign-child": ["add-alpha"],
            }
        ),
    )
    corpus["split-foreign-obligation-key"] = _split_plan(
        _split_entry(
            obligation_map={
                "add-child-one": ["the alpha obligation"],
                "add-child-two": ["the beta obligation"],
                "add-foreign-child": ["the alpha obligation"],
            }
        ),
    )
    corpus["split-dependency-on-parent"] = _split_plan(
        _split_entry(
            child_dependencies={
                "add-child-one": ["add-alpha"],
                "add-child-two": ["add-alpha", "add-split-parent"],
            }
        ),
    )
    corpus["split-dependency-unknown"] = _split_plan(
        _split_entry(
            child_dependencies={
                "add-child-one": ["add-alpha"],
                "add-child-two": ["add-nowhere"],
            }
        ),
    )
    corpus["split-predecessor-dropped"] = _split_plan(
        _split_entry(
            child_dependencies={
                "add-child-one": [],
                "add-child-two": ["add-child-one"],
            }
        ),
    )
    corpus["split-cycle"] = _split_plan(
        _split_entry(
            child_dependencies={
                "add-child-one": ["add-alpha", "add-child-two"],
                "add-child-two": ["add-alpha", "add-child-one"],
            }
        ),
    )
    corpus["split-obligation-unknown"] = _split_plan(
        _split_entry(
            obligation_map={
                "add-child-one": ["the alpha obligation"],
                "add-child-two": ["an obligation the parent never states"],
            }
        ),
    )
    corpus["split-obligation-duplicate"] = _split_plan(
        _split_entry(
            obligation_map={
                "add-child-one": ["the alpha obligation", "the beta obligation"],
                "add-child-two": ["the beta obligation"],
            }
        ),
    )
    corpus["split-obligation-empty"] = _split_plan(
        _split_entry(
            obligation_map={
                "add-child-one": ["the alpha obligation"],
                "add-child-two": [],
            }
        ),
    )
    corpus["split-aggregate-empty"] = _split_plan(_split_entry(aggregate_exit=""))
    corpus["split-aggregate-whitespace"] = _split_plan(
        _split_entry(aggregate_exit='  ""')
    )
    corpus["split-aggregate-comment"] = _split_plan(
        _split_entry(aggregate_exit="# to be filled in")
    )
    corpus["split-field-missing"] = _split_plan(
        _split_entry(omit=("aggregate_exit",))
    )

    # Malformed shapes: each used to pass with zero diagnostics.
    corpus["split-authorizations-scalar"] = _plan(
        frontmatter=_DEFAULT_FRONTMATTER
        + ("split_authorizations: this-is-not-a-list",)
    )
    corpus["split-authorizations-mapping"] = _plan(
        frontmatter=_DEFAULT_FRONTMATTER
        + ("split_authorizations:", "  parent: add-alpha")
    )
    corpus["plan-acceptance-sequence"] = _plan(
        frontmatter=(
            "title: Fixture Plan",
            "doc_type: implementation-plan",
            "acceptance: [unsupported]",
        )
    )
    corpus["node-acceptance-sequence"] = _plan(
        phases=(
            (
                "## Phase 1: Delivery",
                [
                    _change_block(
                        "add-alpha", _default_fields(acceptance="[unsupported]")
                    )
                ],
            ),
        ),
    )
    corpus["human-gate-mixed-entry"] = _plan(
        frontmatter=_DEFAULT_FRONTMATTER
        + ("human_gates:", "  - add-alpha", "  - ignored: bad"),
        phases=(
            (
                "## Phase 1: Delivery",
                [_change_block("add-alpha", _default_fields())],
            ),
        ),
    )
    corpus["human-gates-nested-map"] = _plan(
        frontmatter=_DEFAULT_FRONTMATTER + ("human_gates:", "  nested: {a: b}")
    )
    corpus["split-child-dependencies-nested-map"] = _split_plan(
        (
            "  - parent: add-split-parent",
            "    children:",
            "      - add-child-one",
            "      - add-child-two",
            "    child_dependencies:",
            "      add-child-one:",
            "        nested: bad",
            "      add-child-two: [add-alpha]",
            "    obligation_map:",
            "      add-child-one: [the alpha obligation]",
            "      add-child-two: [the beta obligation]",
            "    aggregate_exit: both child exits prove the parent's success parameters",
        )
    )
    corpus["split-cycle-through-phase-edge"] = _split_plan(
        (
            "  - parent: add-split-parent",
            "    children:",
            "      - add-child-one",
            "      - add-child-two",
            "    child_dependencies:",
            "      add-child-one: [add-alpha, add-successor]",
            "      add-child-two: [add-alpha, add-successor]",
            "    obligation_map:",
            "      add-child-one: [the alpha obligation]",
            "      add-child-two: [the beta obligation]",
            "    aggregate_exit: both child exits prove the parent's success parameters",
        ),
        extra_changes=(
            _change_block("add-successor", _default_fields(depends="Phase 1.")),
        ),
    )
    return corpus


#: Split diagnostics must each be exercised deliberately: one named fixture per
#: declared split code. A deleted or renamed fixture, or a split code missing
#: from this mapping, fails the coverage test by name even when the emitted code
#: set still matches by accident.
SPLIT_CODE_FIXTURES = {
    "SPLIT_PARENT_UNKNOWN": "split-parent-unknown",
    "SPLIT_PARENT_DUPLICATE": "split-parent-duplicate",
    "SPLIT_CHILD_INVALID": "split-child-underscore",
    "SPLIT_FIELD_INVALID": "split-foreign-dependency-key",
    "SPLIT_DEPENDENCY_ON_PARENT": "split-dependency-on-parent",
    "SPLIT_DEPENDENCY_UNKNOWN": "split-dependency-unknown",
    "SPLIT_PREDECESSOR_DROPPED": "split-predecessor-dropped",
    "SPLIT_CYCLE": "split-cycle",
    "SPLIT_OBLIGATION_UNKNOWN": "split-obligation-unknown",
    "SPLIT_OBLIGATION_DUPLICATE": "split-obligation-duplicate",
    "SPLIT_OBLIGATION_EMPTY": "split-obligation-empty",
    "SPLIT_AGGREGATE_EXIT_EMPTY": "split-aggregate-empty",
    "SPLIT_FIELD_MISSING": "split-field-missing",
}


# ---------------------------------------------------------------------------
# 2.7 Invocation form, diagnostic format, large document
# ---------------------------------------------------------------------------


class InvocationAndFormatTests(_ValidatorCase):
    def test_invocation_forms_agree(self):
        corpus = _rejection_corpus()
        cases = {"valid": _plan()}
        cases.update(corpus)
        for name in sorted(cases):
            with self.subTest(fixture=name):
                path = self.write(cases[name], name="%s.md" % name)
                module_run = self.run_module(path)
                shim_run = self.run_shim(path)
                self.assertEqual(
                    module_run.stdout,
                    shim_run.stdout,
                    "invocation forms disagree on %s" % name,
                )
                self.assertEqual(
                    module_run.returncode,
                    shim_run.returncode,
                    "invocation forms disagree on exit code for %s" % name,
                )

    def test_every_failure_exits_nonzero_with_formatted_line(self):
        for name, text in sorted(_rejection_corpus().items()):
            with self.subTest(fixture=name):
                path = self.write(text, name="%s.md" % name)
                completed = self.run_module(path)
                self.assertEqual(completed.returncode, 1, name)
                lines = completed.stdout.splitlines()
                self.assertTrue(lines, name)
                for line in lines:
                    self.assertRegex(line, _DIAGNOSTIC_LINE_RE)
                    self.assertTrue(line.startswith(str(path) + ":"), line)

    def test_every_diagnostic_names_an_offending_subject(self):
        for name, text in sorted(_rejection_corpus().items()):
            with self.subTest(fixture=name):
                for diagnostic in validator.validate_text(text):
                    self.assertGreater(
                        len(diagnostic.message.split()), 2, name
                    )
                    self.assertGreaterEqual(diagnostic.line, 1, name)

    def test_large_plan_is_read_whole(self):
        blocks = []
        for index in range(500):
            blocks.append(
                _change_block(
                    "add-generated-%03d" % index,
                    _default_fields(
                        depends="None." if index == 0 else "`add-generated-000`."
                    ),
                )
            )
        blocks.append(
            _change_block("add-generated-000", _default_fields())
        )
        text = _plan(phases=(("## Phase 1: Generated", blocks),))
        path = self.write(text)
        completed = self.run_module(path)
        self.assertEqual(completed.returncode, 1)
        self.assertIn("CHANGE_SLUG_DUPLICATE", completed.stdout)
        self.assertIn("add-generated-000", completed.stdout)


# ---------------------------------------------------------------------------
# 2.8 Declared-code coverage
# ---------------------------------------------------------------------------


class CodeCoverageTests(_ValidatorCase):
    def test_emitted_code_set_equals_declared_constant_set(self):
        emitted = set()
        for text in _rejection_corpus().values():
            emitted.update(diagnostic.code for diagnostic in validator.validate_text(text))
        declared = set(validator.DIAGNOSTIC_CODES)
        self.assertEqual(
            sorted(declared - emitted),
            [],
            "declared diagnostic codes with no rejection fixture",
        )
        self.assertEqual(
            sorted(emitted - declared),
            [],
            "fixtures emitted codes that are not declared",
        )

    def test_each_split_code_has_its_own_named_fixture(self):
        declared_split = {
            code for code in validator.DIAGNOSTIC_CODES if code.startswith("SPLIT_")
        }
        self.assertEqual(
            sorted(declared_split - set(SPLIT_CODE_FIXTURES)),
            [],
            "every declared split code needs an explicitly mapped fixture",
        )
        corpus = _rejection_corpus()
        for code, fixture in sorted(SPLIT_CODE_FIXTURES.items()):
            with self.subTest(code=code, fixture=fixture):
                self.assertIn(fixture, corpus, "fixture %s is missing" % fixture)
                emitted = {
                    diagnostic.code
                    for diagnostic in validator.validate_text(corpus[fixture])
                }
                self.assertIn(code, emitted)

    def test_module_declares_no_extra_code_constants(self):
        self.assertTrue(validator.DIAGNOSTIC_CODES)
        for code in validator.DIAGNOSTIC_CODES:
            self.assertRegex(code, r"^[A-Z][A-Z0-9_]*$")


# ---------------------------------------------------------------------------
# 2.9 Drift guard against core/plan-authoring.md
# ---------------------------------------------------------------------------

_BACKTICKED = re.compile(r"`([^`\n]+)`")
_PHASE_SECTION_LABEL = re.compile(r"^Phase\s+(\d+|N)\s*:")


class ReferenceParityTests(unittest.TestCase):
    def test_reference_sections_appear_in_validator_constants(self):
        self.assertTrue(_REFERENCE.is_file(), "the reference must exist")
        text = _REFERENCE.read_text(encoding="utf-8")
        documented_sections = set()
        for token in _BACKTICKED.findall(text):
            stripped = token.strip()
            if not stripped.startswith("## "):
                continue
            name = stripped[3:].strip()
            if _PHASE_SECTION_LABEL.match(name):
                documented_sections.add(validator.PHASE_SECTION)
            else:
                documented_sections.add(name)
        known = set(validator.REQUIRED_SECTIONS) | {validator.PHASE_SECTION}
        self.assertEqual(
            sorted(documented_sections - known),
            [],
            "the reference documents a section the validator does not check",
        )
        self.assertEqual(
            sorted(set(validator.REQUIRED_SECTIONS) - documented_sections),
            [],
            "the validator requires a section the reference does not document",
        )

    def test_reference_change_fields_appear_in_validator_constants(self):
        text = _REFERENCE.read_text(encoding="utf-8")
        documented_fields = set()
        for token in _BACKTICKED.findall(text):
            stripped = token.strip()
            match = re.match(r"^\*\*([^*]+):\*\*$", stripped)
            if match:
                documented_fields.add(
                    validator.CHANGE_BODY_FIELD_ALIASES.get(
                        match.group(1), match.group(1)
                    )
                )
        known = set(validator.CHANGE_BODY_FIELDS) | set(
            validator.OPTIONAL_CHANGE_BODY_FIELDS
        )
        self.assertEqual(
            sorted(documented_fields - known),
            [],
            "the reference documents a change field the validator does not check",
        )
        self.assertEqual(
            sorted(set(validator.CHANGE_BODY_FIELDS) - documented_fields),
            [],
            "the validator requires a change field the reference does not document",
        )


# ---------------------------------------------------------------------------
# 2.10 Read-only and no-process proof
# ---------------------------------------------------------------------------


def _worktree_manifest(root):
    """Recursive path -> (size, mtime_ns) over the repository root, excluding nothing."""
    entries = []
    for current, directories, files in os.walk(root):
        directories.sort()
        for name in sorted(files):
            path = os.path.join(current, name)
            relative = os.path.relpath(path, root)
            try:
                stat = os.stat(path, follow_symlinks=False)
            except OSError:
                entries.append((relative, "unstattable", 0))
                continue
            entries.append((relative, stat.st_size, stat.st_mtime_ns))
        for name in sorted(directories):
            path = os.path.join(current, name)
            relative = os.path.relpath(path, root)
            try:
                stat = os.stat(path, follow_symlinks=False)
            except OSError:
                entries.append((relative + "/", "unstattable", 0))
                continue
            entries.append((relative + "/", stat.st_size, stat.st_mtime_ns))
    return entries


def _git_status():
    completed = subprocess.run(
        ["git", "status", "--porcelain", "--ignored"],
        cwd=str(_ROOT),
        capture_output=True,
        text=True,
    )
    return completed.stdout


def _snapshot():
    """The full worktree manifest, taken with no git command interleaved.

    ``git status`` itself rewrites entries under ``.git/``, so the manifest is
    captured on both sides of the validator runs with no git invocation between
    them: the only variable across the pair is the validator's own behaviour.
    The status outputs are captured separately, immediately around the same pair
    of runs.
    """
    return _worktree_manifest(str(_ROOT))


#: The `os.open` write flags, by name, that the static scan rejects.
_OS_OPEN_WRITE_FLAG_NAMES = frozenset(
    ("O_WRONLY", "O_RDWR", "O_CREAT", "O_TRUNC", "O_APPEND")
)

#: The same flags' documented numeric values, for a bare integer argument.
_OS_OPEN_WRITE_FLAG_BITS = (
    0o1,  # O_WRONLY
    0o2,  # O_RDWR
    0o100,  # O_CREAT
    0o1000,  # O_TRUNC
    0o2000,  # O_APPEND
)


def _os_open_write_flag_violations(tree, os_aliases):
    """Every `os.open` call in the tree that passes a statically visible write flag.

    One entry per offending call, naming every write flag found on any of its
    arguments or keywords: the `os.O_*` attribute form and a bare integer
    constant carrying any write bit. A flag computed at runtime is not resolved,
    which is why the read-only claim is documented as a reduction rather than a
    proof.
    """
    violations = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        if not (
            isinstance(func, ast.Attribute)
            and func.attr == "open"
            and isinstance(func.value, ast.Name)
            and func.value.id in os_aliases
        ):
            continue
        flags = []
        arguments = list(node.args) + [keyword.value for keyword in node.keywords]
        for argument in arguments:
            for inner in ast.walk(argument):
                if (
                    isinstance(inner, ast.Attribute)
                    and isinstance(inner.value, ast.Name)
                    and inner.value.id in os_aliases
                    and inner.attr in _OS_OPEN_WRITE_FLAG_NAMES
                ):
                    flags.append(inner.attr)
                if (
                    isinstance(inner, ast.Constant)
                    and isinstance(inner.value, int)
                    and any(
                        inner.value & bit == bit for bit in _OS_OPEN_WRITE_FLAG_BITS
                    )
                ):
                    flags.append(inner.value)
        if flags:
            violations.append((getattr(node, "lineno", 0), tuple(flags)))
    return violations


class ReadOnlyProofTests(unittest.TestCase):
    """Static-plus-manifest reduction of the read-only, no-process invariant.

    This is a reduction, not a proof. A write performed by an allowed module
    through an unanalysed call path, or a process started outside the scanned
    syntax tree, would not be caught. What is asserted here is that two runs over
    the overhaul plan and a rejection fixture leave the whole worktree
    byte-identical, produce byte-identical output, and that the module's import
    set is an allowlist with no write-mode `open`, no `os.open` write flag, no
    filesystem-mutating call, no process-execution attribute, and no
    deterministic-runtime import.
    """

    ALLOWED_IMPORTS = frozenset(("__future__", "os", "re", "sys", "importlib"))

    FORBIDDEN_OS_ATTRIBUTES = frozenset(
        (
            "chmod",
            "chown",
            "execv",
            "execve",
            "execvp",
            "execvpe",
            "execl",
            "execle",
            "execlp",
            "execlpe",
            "fork",
            "forkpty",
            "link",
            "makedirs",
            "mkdir",
            "popen",
            "posix_spawn",
            "posix_spawnp",
            "remove",
            "removedirs",
            "rename",
            "renames",
            "replace",
            "rmdir",
            "spawnl",
            "spawnle",
            "spawnlp",
            "spawnlpe",
            "spawnv",
            "spawnve",
            "spawnvp",
            "spawnvpe",
            "symlink",
            "system",
            "truncate",
            "unlink",
            "utime",
        )
    )

    FORBIDDEN_PATHLIB_ATTRIBUTES = frozenset(
        (
            "mkdir",
            "rename",
            "replace",
            "rmdir",
            "touch",
            "unlink",
            "write_bytes",
            "write_text",
        )
    )

    def _sources(self):
        return (
            ("plan_validator.py", _MODULE_PATH),
            ("opsx-validate", _SHIM_PATH),
        )

    def test_imports_are_an_allowlist(self):
        for name, path in self._sources():
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            imported = set()
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imported.add(alias.name.split(".")[0])
                elif isinstance(node, ast.ImportFrom):
                    if node.level == 0 and node.module:
                        imported.add(node.module.split(".")[0])
            self.assertEqual(
                sorted(imported - self.ALLOWED_IMPORTS),
                [],
                "%s imports a module outside the allowlist" % name,
            )
            for forbidden in ("subprocess", "pty", "multiprocessing", "commands", "asyncio"):
                self.assertNotIn(forbidden, imported, "%s imports %s" % (name, forbidden))

    def test_no_deterministic_runtime_import(self):
        for name, path in self._sources():
            text = path.read_text(encoding="utf-8")
            tree = ast.parse(text, filename=str(path))
            modules = set()
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    modules.update(alias.name for alias in node.names)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    modules.add(node.module)
            for runtime in ("orchestrator", "lib.orchestrator", "lib.supervisor"):
                self.assertFalse(
                    any(
                        module == runtime or module.startswith(runtime + ".")
                        for module in modules
                    ),
                    "%s imports the deterministic runtime module %s"
                    % (name, runtime),
                )

    def test_no_write_mode_open_and_no_mutating_call(self):
        declared = frozenset(("plan_validator.py", "opsx-validate"))
        self.assertEqual(declared, {name for name, _path in self._sources()})
        for name, path in self._sources():
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                    if node.func.id == "open":
                        mode = None
                        if len(node.args) >= 2 and isinstance(
                            node.args[1], ast.Constant
                        ):
                            mode = node.args[1].value
                        for keyword in node.keywords:
                            if keyword.arg == "mode" and isinstance(
                                keyword.value, ast.Constant
                            ):
                                mode = keyword.value.value
                        if isinstance(mode, str):
                            self.assertFalse(
                                any(flag in mode for flag in "wax+"),
                                "%s opens a file with write mode %r"
                                % (name, mode),
                            )
                if isinstance(node, ast.Attribute):
                    if isinstance(node.value, ast.Name) and node.value.id == "os":
                        self.assertNotIn(
                            node.attr,
                            self.FORBIDDEN_OS_ATTRIBUTES,
                            "%s calls os.%s" % (name, node.attr),
                        )
                    self.assertNotIn(
                        node.attr,
                        self.FORBIDDEN_PATHLIB_ATTRIBUTES,
                        "%s uses the pathlib write surface .%s" % (name, node.attr),
                    )

    def test_no_os_open_call_passes_a_write_flag(self):
        """`open(` is not the only reader surface: `os.open` takes numeric flags.

        An `os.open(path, os.O_WRONLY)` call writes through a module this test's
        import allowlist permits (`os`), so the allowlist alone does not reduce
        it. Each `os.open` call is inspected for every way a write flag can be
        spelled: the `os.O_*` attribute form, a bare integer constant carrying a
        write bit, and a masked expression such as `os.O_WRONLY | os.O_CREAT`.

        This is a static reduction, not a proof. A flag computed at runtime from
        names this test cannot resolve, or an `os.open` reached through `getattr`
        or a dynamic import, would not be caught; an alias of `os` is rejected
        outright so that case cannot pass silently. What is asserted is that no
        `os.open` call in the deployed source carries a write flag in any
        statically visible form.
        """
        for name, path in self._sources():
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            os_aliases = set()
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name == "os":
                            os_aliases.add(alias.asname or "os")
                elif isinstance(node, ast.ImportFrom) and node.module == "os":
                    os_aliases.update(alias.name for alias in node.names)
            self.assertIn(
                os_aliases,
                (set(), {"os"}),
                "%s imports `os` under an alias, which would hide an `os.open` "
                "write flag from the static check" % name,
            )
            self.assertEqual(
                _os_open_write_flag_violations(tree, os_aliases or {"os"}),
                [],
                "%s calls os.open with a write flag" % name,
            )

    def test_os_open_write_flag_check_rejects_an_adversarial_source(self):
        """The scan itself is proven: a synthetic write flag is caught."""
        tree = ast.parse(
            "import os\n"
            "fd = os.open(path, os.O_WRONLY | os.O_CREAT)\n"
            "fd = os.open(path, os.O_RDWR)\n"
            "fd = os.open(path, os.O_TRUNC)\n"
            "fd = os.open(path, os.O_APPEND)\n"
            "fd = os.open(path, 0o101)\n"
            "fd = os.open(path, flags=os.O_WRONLY)\n"
        )
        violations = _os_open_write_flag_violations(tree, {"os"})
        self.assertEqual(len(violations), 6, violations)

    def test_os_open_write_flag_check_accepts_a_read_only_source(self):
        tree = ast.parse(
            "import os\n"
            "fd = os.open(path, os.O_RDONLY)\n"
            "fd = os.open(path, os.O_RDONLY | os.O_CLOEXEC)\n"
        )
        self.assertEqual(_os_open_write_flag_violations(tree, {"os"}), [])

    def test_two_runs_leave_the_worktree_unchanged(self):
        rejection = _rejection_corpus()["duplicate-slug"]
        fixture = Path(tempfile.mkdtemp(prefix="opsx-no-write-"))
        self.addCleanup(shutil.rmtree, fixture, True)
        fixture_path = fixture / "duplicate-slug.md"
        fixture_path.write_text(rejection, encoding="utf-8")

        environment = dict(os.environ)
        environment["PYTHONDONTWRITEBYTECODE"] = "1"

        def run(path):
            return subprocess.run(
                [sys.executable, str(_MODULE_PATH), str(path)],
                capture_output=True,
                text=True,
                cwd=str(_ROOT),
                env=environment,
            )

        status_before = _git_status()
        before = _snapshot()
        first_plan = run(_OVERHAUL_PLAN)
        first_fixture = run(fixture_path)
        second_plan = run(_OVERHAUL_PLAN)
        second_fixture = run(fixture_path)
        after = _snapshot()
        status_after = _git_status()

        self.assertEqual(status_before, status_after, "git status changed")
        self.assertEqual(before, after, "the worktree manifest changed")
        self.assertEqual(first_plan.stdout, second_plan.stdout)
        self.assertEqual(first_fixture.stdout, second_fixture.stdout)
        self.assertEqual(first_plan.returncode, 0)
        self.assertEqual(second_plan.returncode, 0)
        self.assertEqual(first_fixture.returncode, 1)
        self.assertEqual(second_fixture.returncode, 1)

    def test_module_has_no_module_level_state_between_calls(self):
        text = _overhaul_text = _OVERHAUL_PLAN.read_text(encoding="utf-8")
        first = [diagnostic.render("plan.md") for diagnostic in validator.validate_text(text)]
        second = [diagnostic.render("plan.md") for diagnostic in validator.validate_text(_overhaul_text)]
        self.assertEqual(first, second)
        self.assertEqual(first, [])

    def test_shim_run_writes_no_bytecode_without_an_env_hint(self):
        """The entry point must be read-only on its own, not because a caller set an env var."""
        cache_dirs = [
            _ROOT / "scripts" / "__pycache__",
        ]
        existing = {path: path.exists() for path in cache_dirs}
        environment = dict(os.environ)
        environment.pop("PYTHONDONTWRITEBYTECODE", None)
        for _ in range(2):
            completed = subprocess.run(
                [str(_SHIM_PATH), str(_OVERHAUL_PLAN)],
                capture_output=True,
                text=True,
                cwd=str(_ROOT),
                env=environment,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
        for path, existed in existing.items():
            if existed:
                continue
            self.assertFalse(
                path.exists(),
                "%s appeared during a validator run: the entry point wrote "
                "bytecode into the deployed tree" % path,
            )


# ---------------------------------------------------------------------------
# 3.7 Instruction parity
# ---------------------------------------------------------------------------

_OWNED_INSTRUCTION_SOURCES = (
    "adapters/opencode/commands/opsx-plan.md",
    "core/plan-authoring.md",
    "adapters/claude-code/skills/opsx-plan/SKILL.md",
    "adapters/claude-code/agents/opsx-plan-author.md",
    "plugins/opsx-controller/skills/opsx-plan/SKILL.md",
    "adapters/codex-cli/skills/opsx-plan/SKILL.md",
    "adapters/opencode/agents/opsx-orchestrator.md",
    "adapters/opencode/agents/opsx-split-materializer.md",
)

#: The plugin bundle ships a second hand-authored copy of the Claude authoring
#: agent. It is not in the eight-path owned set above (that set is exact), but a
#: stale copy would keep a live compile requirement on a Claude authoring
#: surface, so it is guarded here as a distribution mirror.
_PLUGIN_AUTHOR_MIRROR = "plugins/opsx-controller/agents/opsx-plan-author.md"

_COMPILE_REQUIREMENT_MARKERS = (
    "opsx-plan compile",
    "Compile self-check",
    "compiled graph",
    "compile_exit",
    "opsx-plan-manifest",
)


class InstructionParityTests(unittest.TestCase):
    def test_no_owned_instruction_requires_a_compile(self):
        for relative in _OWNED_INSTRUCTION_SOURCES:
            path = _ROOT / relative
            self.assertTrue(path.is_file(), "%s must exist" % relative)
            text = path.read_text(encoding="utf-8")
            for marker in _COMPILE_REQUIREMENT_MARKERS:
                self.assertNotIn(
                    marker,
                    text,
                    "%s still states a compile requirement (%r)"
                    % (relative, marker),
                )
            self.assertIn(
                "opsx-validate",
                text,
                "%s does not name the read-only validator" % relative,
            )

    def test_plugin_author_mirror_carries_no_compile_requirement(self):
        path = _ROOT / _PLUGIN_AUTHOR_MIRROR
        self.assertTrue(path.is_file(), "%s must exist" % _PLUGIN_AUTHOR_MIRROR)
        text = path.read_text(encoding="utf-8")
        for marker in _COMPILE_REQUIREMENT_MARKERS:
            self.assertNotIn(marker, text, "%s (%r)" % (_PLUGIN_AUTHOR_MIRROR, marker))
        self.assertIn("opsx-validate", text)

    def test_shipped_guidance_names_the_installed_global_entry_point(self):
        """An OpenCode service shell may not have ``~/.local/bin`` on PATH.

        The installed global validator therefore has to be named by its absolute
        path in the guidance agents read, so an agent does not conclude the
        validator is unavailable when it is installed but off PATH. Project scope
        uses ``.opsx-controller/bin/opsx-validate`` from the repository checkout.
        """
        for relative in (
            "core/plan-authoring.md",
            "adapters/opencode/commands/opsx-plan.md",
            "adapters/claude-code/agents/opsx-plan-author.md",
            "plugins/opsx-controller/agents/opsx-plan-author.md",
            "adapters/claude-code/skills/opsx-plan/SKILL.md",
            "plugins/opsx-controller/skills/opsx-plan/SKILL.md",
            "adapters/codex-cli/skills/opsx-plan/SKILL.md",
            "adapters/codex-cli/plugin/skills/opsx-plan/SKILL.md",
        ):
            with self.subTest(path=relative):
                text = (_ROOT / relative).read_text(encoding="utf-8")
                self.assertIn("~/.local/bin/opsx-validate", text)
                self.assertIn(".opsx-controller/bin/opsx-validate", text)

    def test_every_owned_source_names_both_invocation_forms(self):
        """D7 parity: the same two invocation forms and exit contract everywhere."""
        shared_reference = (_ROOT / "core" / "plan-authoring.md").read_text(
            encoding="utf-8"
        )
        for form in ("opsx-validate <doc>", "scripts/opsx-validate <doc>"):
            self.assertIn(form, shared_reference, form)
        self.assertIn("exits `0`", shared_reference)
        self.assertIn("`1`", shared_reference)
        self.assertIn("`2`", shared_reference)
        # The split instruction and the materializer verification name the same
        # command.
        for relative in (
            "adapters/opencode/agents/opsx-orchestrator.md",
            "adapters/opencode/agents/opsx-split-materializer.md",
        ):
            text = (_ROOT / relative).read_text(encoding="utf-8")
            self.assertIn("opsx-validate <PLAN_PATH>", text, relative)
