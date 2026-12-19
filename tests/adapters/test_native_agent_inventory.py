"""Static inventory tests for the eight generated OpenCode native agents.

These are artifact checks, not behavior checks: each reads one fixed repository
file and asserts a structural fact the plan declares stable — the role file is
present, its frontmatter opens in the first lines, it uses the current
``permission:`` key, and its tool boundary says what the role's body says.

The eight role files are generated from ``core/phase-agents/`` bodies by
``scripts/generate-phase-agents.py``; this module reads the rendered paths
because the rendered frontmatter is what the shipped client reads.

What these tests do **not** prove:

* that a live model obeys any agent body, or that prompt text is effective;
* that another client (Claude Code, Codex CLI, dsh) parses these OpenCode agent
  files; they are OpenCode-only roles;
* that all eight frontmatter blocks are **strict YAML**. They are not checked
  with a strict parser. The reader here is a documented structural reader for the
  mapping subset these files use (``key: value``, nested mappings, comments), so
  a permissively-read value is still parsed permissively.

**What is actually asserted about the frontmatter.** Every native role opens with
a ``---`` block that closes inside the first lines, and its ``description``,
``mode``, ``model``, ``variant``, and ``permission`` fields resolve with the
structural reader defined in this module (``_parse_mapping``): the mapping
parses, ``description`` is a non-empty scalar, ``mode`` is present, and
``permission`` is a mapping whose ``read``, ``edit``, ``task``, and ``question``
values are one of ``allow``/``deny``/``ask``. That is the claim this module
supports. It does not invoke the shipped OpenCode client or its reader; that
client-reader resolution is not proved here.

**Recorded strict-YAML exception, exactly one file.** One role file is *not*
strict YAML: ``opsx-split-materializer.md`` carries a one-line, unquoted
``description`` whose text contains ``": "``, which is a mapping indicator to a
strict YAML parser. Its block is asserted as a known exception here rather than
counted as a strict-YAML pass. ``KNOWN_PLAIN_SCALAR_INDICATORS`` pins that single
exception, is declared to name exactly one role file, and the offender check is a
subset assertion, so a second file that regresses fails immediately while a later
change that quotes or wraps the known one keeps passing. The file is owned by
``consolidate-native-agent-instruction-sources``, which may quote the
description; this change does not edit it.

Not applicable here, and recorded rather than dropped: this change adds no API,
no page or route, no CLI surface of its own, no tenant or authentication guard,
and no cache, so none of those inventory categories has a row.
"""

from __future__ import annotations

import unittest
from pathlib import Path

_REPO = Path(__file__).resolve().parents[2]
_AGENTS = _REPO / "adapters" / "opencode" / "agents"
_IMPLEMENTER_TEMPLATE = (
    _REPO / "adapters" / "opencode" / "agent-templates" / "opsx-implementer.md.tmpl"
)

#: The implementer's apply-guidance lookup, in the order the capability
#: requires: the 2.x project skill first, then the 2.x home skill, then the
#: three legacy 1.x ``opsx-apply.md`` command paths as fallbacks.
IMPLEMENTER_APPLY_GUIDANCE_CANDIDATES = (
    "- `<repo>/.agents/skills/openspec-apply-change/SKILL.md`",
    "- `<expanded-home>/.agents/skills/openspec-apply-change/SKILL.md`",
    "- `<repo>/.opencode/commands/opsx-apply.md`",
    "- `<expanded-home>/.config/opencode/commands/opsx-apply.md`",
    "- `<expanded-home>/.config/opencode/command/opsx-apply.md`",
)

#: The external-directory entry that makes candidate 2 reachable. The home-scope
#: skill lives outside the agent workspace, so without this entry the read
#: matches only ``"*": deny`` and can never succeed.
HOME_SKILL_SCOPE = "~/.agents/skills/**"

#: A path under the home skill scope, used to prove the allowance resolves.
HOME_SKILL_READ_PATH = "~/.agents/skills/openspec-apply-change/SKILL.md"

#: An unrelated external path. Nothing but ``"*"`` may match it, so it is the
#: control proving the boundary was widened for one glob and not removed.
UNRELATED_EXTERNAL_PATH = "~/.ssh/id_ed25519"

#: The eight native roles the plan names. These are the retained roles, each
#: generated from a ``core/phase-agents/<role>.md`` body; the generated
#: controller-round ``opsx-reviewer`` is covered by
#: ``test_generated_phase_agents.py`` and is not part of this inventory.
NATIVE_ROLES = (
    "opsx-orchestrator",
    "opsx-change-writer",
    "opsx-review",
    "opsx-integration-auditor",
    "opsx-repo-hygiene",
    "opsx-split-materializer",
    "opsx-implementer",
    "opsx-archiver",
)

#: The top-level keys an OpenCode agent frontmatter may carry. A new key that is
#: not this set is either a client schema change or a typo, so it fails here.
AGENT_KEYS = frozenset(
    {
        "description",
        "mode",
        "model",
        "variant",
        "steps",
        "hidden",
        "permission",
        "tools",
        "temperature",
        "top_p",
    }
)

#: The delimiter close must appear within this many lines: frontmatter that
#: starts line 1 and runs past this is not "in the first lines".
MAX_FRONTMATTER_LINES = 120

#: A plain, unquoted scalar that contains a mapping indicator is ambiguous YAML.
#: This is the pinned, pre-existing set: the split materializer's one-line
#: description, which contains ``": "``. Whether the shipped OpenCode client
#: resolves this agent is not asserted or tested here; the strict-YAML
#: non-conformance is recorded rather than widened by a future edit, and this
#: module does not invoke that client. The exception is exactly one role
#: file and one key; the change that owns that file —
#: ``consolidate-native-agent-instruction-sources`` — is the one that may quote or
#: wrap it.
KNOWN_PLAIN_SCALAR_INDICATORS = {("opsx-split-materializer", "description")}

#: The role file whose frontmatter is the pinned strict-YAML exception. Named
#: separately so the exception's cardinality is asserted, not just its membership.
STRICT_YAML_EXCEPTION_ROLE = "opsx-split-materializer"


def _text(role: str) -> str:
    return (_AGENTS / f"{role}.md").read_text(encoding="utf-8")


def _frontmatter_lines(role: str) -> list[str]:
    """Return the frontmatter lines between the two ``---`` delimiters.

    Fails when the opening delimiter is not line 1 or when the closing
    delimiter is absent from the first ``MAX_FRONTMATTER_LINES`` lines.
    """

    lines = _text(role).splitlines()
    if not lines or lines[0].strip() != "---":
        raise AssertionError(f"{role}: frontmatter must open on line 1")
    for index in range(1, min(len(lines), MAX_FRONTMATTER_LINES)):
        if lines[index].strip() == "---":
            return lines[1:index]
    raise AssertionError(
        f"{role}: no closing '---' within the first {MAX_FRONTMATTER_LINES} lines"
    )


def _parse_mapping(lines: list[str]) -> dict[str, object]:
    """Parse the mapping subset these files use: scalars and nested mappings.

    Supported: ``key: value``, ``key:`` followed by a more-indented block,
    blank lines, and ``#`` comments. Unsupported shape raises rather than being
    guessed at. A quoted value is kept verbatim, quotes included.
    """

    cleaned = [line for line in lines if line.strip() and not line.strip().startswith("#")]
    if not cleaned:
        return {}
    base = min(len(line) - len(line.lstrip(" ")) for line in cleaned)

    mapping: dict[str, object] = {}
    index = 0
    while index < len(cleaned):
        raw = cleaned[index]
        indent = len(raw) - len(raw.lstrip(" "))
        if indent != base:
            raise AssertionError(
                f"unexpected indentation {indent} (expected {base}): {raw!r}"
            )
        stripped = raw.strip()
        if stripped.startswith('"'):
            # A quoted key may contain the mapping indicator itself.
            close = stripped.find('"', 1)
            if close == -1:
                raise AssertionError(f"unterminated quoted key: {raw!r}")
            key = stripped[1:close]
            rest = stripped[close + 1 :].lstrip()
            if not rest.startswith(":"):
                raise AssertionError(f"quoted key without a colon: {raw!r}")
            separator, value = ":", rest[1:].strip()
        else:
            key, separator, value = stripped.partition(":")
            value = value.strip()
        if not separator:
            raise AssertionError(f"frontmatter line is not a mapping entry: {raw!r}")
        if value:
            mapping[key] = value
            index += 1
            continue
        children: list[str] = []
        cursor = index + 1
        while cursor < len(cleaned):
            child = cleaned[cursor]
            child_indent = len(child) - len(child.lstrip(" "))
            if child_indent <= indent:
                break
            children.append(child)
            cursor += 1
        mapping[key] = _parse_mapping(children)
        index = cursor
    return mapping


def _frontmatter_of(title: str, text: str) -> list[str]:
    """Return the frontmatter lines of ``text``, for a named artifact ``title``.

    The same reader as ``_frontmatter_lines``, but over arbitrary text, so the
    generated agent and its template can be asserted as one contract.
    """

    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise AssertionError(f"{title}: frontmatter must open on line 1")
    for index in range(1, min(len(lines), MAX_FRONTMATTER_LINES)):
        if lines[index].strip() == "---":
            return lines[1:index]
    raise AssertionError(
        f"{title}: no closing '---' within the first {MAX_FRONTMATTER_LINES} lines"
    )


def _external_directory_decision(mapping: dict[str, object], path: str) -> str:
    """Resolve ``path`` against an ``external_directory`` permission map.

    An explicit glob entry that matches wins; ``"*"`` is the fallback, so this
    is the deny-preserving shape the capability describes. Only the pattern
    shapes these files actually use are supported: an exact path, ``prefix/**``,
    and ``prefix/*``. An unsupported shape raises rather than being guessed.
    """

    wildcard = mapping.get("*")
    if not isinstance(wildcard, str):
        raise AssertionError("external_directory: '*' is missing or not a scalar")

    for pattern, value in mapping.items():
        if pattern == "*" or not isinstance(value, str):
            continue
        if _external_pattern_matches(pattern, path):
            return value
    return wildcard


def _external_pattern_matches(pattern: str, path: str) -> bool:
    if pattern.endswith("/**"):
        prefix = pattern[: -len("/**")]
        return path == prefix or path.startswith(prefix + "/")
    if pattern.endswith("/*"):
        prefix = pattern[: -len("/*")]
        if not path.startswith(prefix + "/"):
            return False
        return "/" not in path[len(prefix) + 1 :]
    return pattern == path


def _frontmatter(role: str) -> dict[str, object]:
    return _parse_mapping(_frontmatter_lines(role))


def _scalar(role: str, key: str) -> str:
    value = _frontmatter(role)[key]
    if not isinstance(value, str):
        raise AssertionError(f"{role}: {key} is not a scalar")
    return value


def _permission(role: str) -> dict[str, object]:
    value = _frontmatter(role)["permission"]
    if not isinstance(value, dict):
        raise AssertionError(f"{role}: permission is not a mapping")
    return value


class NativeRoleInventoryTests(unittest.TestCase):
    """All eight native roles exist and open with a usable frontmatter block."""

    def test_all_eight_native_role_files_exist(self) -> None:
        self.assertEqual(len(NATIVE_ROLES), 8)
        for role in NATIVE_ROLES:
            with self.subTest(role=role):
                path = _AGENTS / f"{role}.md"
                self.assertTrue(path.is_file(), f"missing native role file {path}")

    def test_explore_scout_is_dsh_only_not_an_opencode_native_role(self) -> None:
        self.assertNotIn("opsx-explore", NATIVE_ROLES)
        self.assertFalse(
            (_AGENTS / "opsx-explore.md").exists(),
            "OpenCode installs no opsx-explore agent",
        )
        dsh_explore = (
            _REPO / "adapters/dsh/opsx-modes/modes/opsx-explore.md"
        )
        self.assertTrue(dsh_explore.is_file(), "DSH must render the explore scout")
        self.assertIn(
            (_REPO / "core/phase-agents/explore.md").read_text(encoding="utf-8").strip("\n"),
            dsh_explore.read_text(encoding="utf-8"),
        )

    def test_every_role_opens_with_frontmatter_delimiters(self) -> None:
        for role in NATIVE_ROLES:
            with self.subTest(role=role):
                lines = _text(role).splitlines()
                self.assertEqual(lines[0].strip(), "---")
                self.assertGreater(len(_frontmatter_lines(role)), 0)

    def test_every_frontmatter_parses_and_declares_a_description(self) -> None:
        """This module's structural reader resolves the fields the contract needs.

        This asserts the structural reading of ``description``, ``mode``,
        ``model``, ``variant``, and ``permission`` — the fields task 5.1 names —
        using ``_parse_mapping``. It does **not** assert strict YAML and it does
        **not** invoke the shipped OpenCode client or its reader; client-reader
        resolution is not proved here. The one strict-YAML exception is recorded
        separately.
        """

        for role in NATIVE_ROLES:
            with self.subTest(role=role):
                data = _frontmatter(role)
                # The five fields task 5.1 names must resolve with this reader.
                for key in ("description", "mode", "model", "variant", "permission"):
                    self.assertIn(key, data, f"{role}: {key} did not resolve")
                self.assertIsInstance(data["description"], str)
                self.assertTrue(str(data["description"]).strip())
                self.assertIsInstance(data["mode"], str)
                self.assertTrue(str(data["mode"]).strip())
                self.assertIsInstance(data["permission"], dict)
                self.assertTrue(data["permission"])

    def test_every_top_level_key_is_a_known_agent_key(self) -> None:
        for role in NATIVE_ROLES:
            with self.subTest(role=role):
                self.assertLessEqual(set(_frontmatter(role)), AGENT_KEYS)

    def test_the_current_permission_key_is_used_and_the_retired_key_is_absent(
        self,
    ) -> None:
        for role in NATIVE_ROLES:
            with self.subTest(role=role):
                frontmatter = "\n".join(_frontmatter_lines(role))
                self.assertRegex(frontmatter, r"(?m)^permission:")
                self.assertNotRegex(frontmatter, r"(?m)^permissions:")
                self.assertIn("permission", _frontmatter(role))
                self.assertNotIn("permissions", _frontmatter(role))
                # The retired per-tool action schema must not come back either.
                self.assertNotIn("- action:", frontmatter)
                self.assertNotIn("resource:", frontmatter)
                self.assertNotIn("effect:", frontmatter)

    def test_no_new_plain_scalar_uses_a_mapping_indicator(self) -> None:
        """Exactly one role file is the pinned strict-YAML exception.

        The reader here tolerates a plain scalar containing ``": "`` because the
        parse stays deterministic for the mapping subset these files use; this
        case pins the exception's exact shape so a new file cannot add one
        silently. Three assertions hold it:
        the discovered offender set is a subset of the pinned set (a second
        offender fails), the pinned set names exactly one role file (the
        exception cannot quietly grow), and the exception is that one named role.
        A later change that quotes or wraps the known value keeps passing, because
        the subset assertion then finds nothing.
        """

        found: set[tuple[str, str]] = set()
        for role in NATIVE_ROLES:
            for line in _frontmatter_lines(role):
                stripped = line.strip()
                if not stripped or stripped.startswith("#") or stripped.startswith("-"):
                    continue
                key, separator, value = stripped.partition(":")
                if not separator:
                    continue
                value = value.strip()
                if not value or value[0] in "\"'[{":
                    continue
                if ": " in value:
                    found.add((role, key))
        self.assertLessEqual(
            found,
            KNOWN_PLAIN_SCALAR_INDICATORS,
            "a new frontmatter plain scalar contains ': ' and is not strict YAML; "
            "quote or wrap the value",
        )

        # The exception is cardinality one, in one named role file. This fails if
        # a second role file is added to the pinned set, or if the pinned set names
        # more than one role.
        self.assertEqual(
            {role for role, _key in KNOWN_PLAIN_SCALAR_INDICATORS},
            {STRICT_YAML_EXCEPTION_ROLE},
            "the strict-YAML exception must be exactly one named role file",
        )
        self.assertEqual(len(KNOWN_PLAIN_SCALAR_INDICATORS), 1)
        self.assertEqual(
            {role for role, _key in found} - {STRICT_YAML_EXCEPTION_ROLE},
            set(),
            "no role other than the recorded exception may carry the ambiguity",
        )

        # The recorded exception is the split materializer's unquoted one-line
        # description: the value carries ': ' and is not quoted or a block scalar.
        exception_lines = [
            line
            for line in _frontmatter_lines(STRICT_YAML_EXCEPTION_ROLE)
            if line.strip().startswith("description:")
        ]
        self.assertEqual(len(exception_lines), 1)
        value = exception_lines[0].split(":", 1)[1].strip()
        self.assertNotIn(value[:1], ("\"", "'", "|", ">"))
        self.assertIn(": ", value)


class PermissionBoundaryTests(unittest.TestCase):
    """Each role's tool boundary says what the plan claims."""

    def test_the_orchestrator_holds_no_edit_or_shell_and_may_delegate(self) -> None:
        permission = _permission("opsx-orchestrator")
        self.assertEqual(permission["edit"], "deny")
        self.assertEqual(permission["bash"], "deny")
        self.assertEqual(permission["task"], "allow")
        self.assertNotIn("edit: allow", "\n".join(_frontmatter_lines("opsx-orchestrator")))
        # Read-side capability is what makes it a delegation-only conductor.
        for capability in ("read", "glob", "grep"):
            with self.subTest(capability=capability):
                self.assertEqual(permission[capability], "allow")

    def test_the_split_materializer_denies_task_and_question(self) -> None:
        permission = _permission("opsx-split-materializer")
        self.assertEqual(permission["task"], "deny")
        self.assertEqual(permission["question"], "deny")
        # It is a writer: it needs edit and shell to materialize the split.
        self.assertEqual(permission["edit"], "allow")
        self.assertEqual(permission["bash"], "allow")

    def test_the_reviewer_is_read_only_with_a_denied_shell_class(self) -> None:
        permission = _permission("opsx-review")
        self.assertEqual(permission["edit"], "deny")
        self.assertEqual(permission["task"], "deny")
        self.assertEqual(permission["question"], "deny")
        # Shell is allow-by-default with mutators denied; the body states that.
        self.assertIsInstance(permission["bash"], dict)
        self.assertEqual(permission["bash"]["*"], "allow")
        for denied in ("git commit*", "git push*", "rm *"):
            with self.subTest(denied=denied):
                self.assertEqual(permission["bash"][denied], "deny")
        body = _text("opsx-review")
        self.assertIn("Never edit, stage, commit, push, or discard.", body)
        self.assertIn("read-only contract", body)

    def test_the_auditor_is_read_only_and_denies_dispatch(self) -> None:
        permission = _permission("opsx-integration-auditor")
        self.assertEqual(permission["edit"], "deny")
        self.assertEqual(permission["task"], "deny")
        self.assertEqual(permission["question"], "deny")
        self.assertIsInstance(permission["bash"], dict)
        self.assertEqual(permission["bash"]["*"], "allow")
        self.assertEqual(permission["bash"]["openspec archive*"], "deny")
        body = _text("opsx-integration-auditor")
        self.assertIn("You SHALL NOT edit, create, delete, move, stage, commit", body)

    def test_the_change_writer_writes_artifacts_and_never_source_or_commits(self) -> None:
        permission = _permission("opsx-change-writer")
        # It writes change artifacts, so edit is allowed; it is not a source or
        # commit actor, and its body states both limits.
        self.assertEqual(permission["edit"], "allow")
        self.assertEqual(permission["task"], "deny")
        self.assertEqual(permission["question"], "deny")
        body = _text("opsx-change-writer")
        self.assertIn("Do not edit source code, tests, archived changes", body)
        self.assertIn("Do not\n  commit, push, branch, archive", body)

    def test_the_implementer_and_archiver_are_writers_that_cannot_delegate(
        self,
    ) -> None:
        for role in ("opsx-implementer", "opsx-archiver"):
            with self.subTest(role=role):
                permission = _permission(role)
                self.assertEqual(permission["edit"], "allow")
                self.assertEqual(permission["bash"], "allow")
                self.assertEqual(permission["task"], "deny")
                self.assertEqual(permission["question"], "deny")

    def test_the_hygiene_writer_is_scoped_and_cannot_delegate(self) -> None:
        permission = _permission("opsx-repo-hygiene")
        self.assertEqual(permission["edit"], "allow")
        self.assertEqual(permission["bash"], "allow")
        self.assertEqual(permission["task"], "deny")
        self.assertEqual(permission["question"], "deny")
        body = _text("opsx-repo-hygiene")
        self.assertIn("Do not invent scope", body)

    def test_no_role_grants_a_blanket_edit_or_shell_escape_to_the_conductor(
        self,
    ) -> None:
        """A widened tool grant on the conductor is the failure this catches."""

        frontmatter = "\n".join(_frontmatter_lines("opsx-orchestrator"))
        for widened in ("edit: allow", "bash: allow", "write: allow"):
            with self.subTest(widened=widened):
                self.assertNotIn(widened, frontmatter)
        # Its MCP mutators are disabled as defense in depth.
        tools = _frontmatter("opsx-orchestrator")["tools"]
        self.assertIsInstance(tools, dict)
        self.assertEqual(tools["serena_execute_shell_command"], "false")
        self.assertEqual(tools["serena_replace_content"], "false")

    def test_every_role_permission_block_parses_as_a_mapping(self) -> None:
        for role in NATIVE_ROLES:
            with self.subTest(role=role):
                permission = _permission(role)
                self.assertTrue(permission)
                for key in ("read", "edit", "task", "question"):
                    self.assertIn(key, permission)
                for value in permission.values():
                    if isinstance(value, str):
                        self.assertIn(value, {"allow", "deny", "ask"})


class ImplementerApplyGuidanceTests(unittest.TestCase):
    """The implementer finds 2.x apply guidance, and the boundary admits it.

    Every assertion runs twice: against the template the change owns and
    against the generated agent the shipped client reads. The template is the
    authored source, so a re-tightening of its map fails here even before
    regeneration; the generated file is what ships, so drift between the two
    fails here too.
    """

    def _surfaces(self) -> tuple[tuple[str, str], ...]:
        return (
            ("template", _IMPLEMENTER_TEMPLATE.read_text(encoding="utf-8")),
            ("generated", _text("opsx-implementer")),
        )

    def test_the_five_candidates_are_listed_in_skill_first_order(self) -> None:
        """Project skill, home skill, then the three legacy command paths."""

        self.assertEqual(len(IMPLEMENTER_APPLY_GUIDANCE_CANDIDATES), 5)
        for title, text in self._surfaces():
            with self.subTest(surface=title):
                positions: list[int] = []
                for candidate in IMPLEMENTER_APPLY_GUIDANCE_CANDIDATES:
                    self.assertEqual(
                        text.count(candidate),
                        1,
                        f"{title}: candidate {candidate!r} must appear exactly once",
                    )
                    positions.append(text.index(candidate))
                self.assertEqual(
                    positions,
                    sorted(positions),
                    f"{title}: candidates are out of order; expected "
                    "project skill, home skill, then the legacy command paths",
                )

    def test_the_skill_tool_stays_denied(self) -> None:
        for title, text in self._surfaces():
            with self.subTest(surface=title):
                permission = _parse_mapping(_frontmatter_of(title, text))["permission"]
                self.assertIsInstance(permission, dict, f"{title}: permission mapping")
                self.assertEqual(
                    permission.get("skill"),
                    "deny",
                    f"{title}: the Skill tool must stay denied; the skill is read "
                    "by exact path, not invoked",
                )

    def test_the_external_boundary_admits_the_home_skill_scope_only(self) -> None:
        for title, text in self._surfaces():
            with self.subTest(surface=title):
                permission = _parse_mapping(_frontmatter_of(title, text))["permission"]
                self.assertIsInstance(permission, dict, f"{title}: permission mapping")
                external = permission.get("external_directory")
                self.assertIsInstance(
                    external, dict, f"{title}: external_directory must be a mapping"
                )
                self.assertEqual(
                    external.get("*"),
                    "deny",
                    f"{title}: '*' must stay deny; the boundary is widened per glob",
                )
                self.assertEqual(
                    external.get(HOME_SKILL_SCOPE),
                    "allow",
                    f"{title}: {HOME_SKILL_SCOPE} must be allow, or candidate 2 "
                    "matches only '*' and the home-scope read can never succeed",
                )
                # Every pre-existing allowance is still present.
                for existing in (
                    "~/.config/opencode/**",
                    "~/.config/opencode/command/*",
                    "~/.config/opencode/commands/*",
                ):
                    with self.subTest(surface=title, entry=existing):
                        self.assertEqual(external.get(existing), "allow")
                # The allowance resolves for the skill path ...
                self.assertEqual(
                    _external_directory_decision(external, HOME_SKILL_READ_PATH),
                    "allow",
                    f"{title}: the home-scope skill path must resolve to allow",
                )
                # ... and an unrelated external path still resolves to deny.
                self.assertEqual(
                    _external_directory_decision(external, UNRELATED_EXTERNAL_PATH),
                    "deny",
                    f"{title}: {UNRELATED_EXTERNAL_PATH} must still resolve to deny",
                )


if __name__ == "__main__":
    unittest.main()
