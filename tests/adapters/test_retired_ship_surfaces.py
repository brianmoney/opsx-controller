"""Retirement parity for the ``/opsx-ship`` per-change conductor.

The 31 dedicated ship tests were deleted with the conductor, which is a coverage
*removal* by design. This module is the compensating control: it pins the
retirement in both directions.

* **Absence, per owned surface** — the generator keeps no command family, its
  rendered set is exactly the twenty-four phase agents, no ``opsx-ship`` path
  exists on disk under the owned roots, the five retired directories are gone,
  each adapter installer removes its stale ship asset and installs none, and the
  owned documentation set routes to the two native routes.
* **Presence, for history** — archived changes, the plan document, and the
  handoff records keep their ship mentions, proving the change narrowed live
  routes only.
* **No alias** — nothing under the owned roots defines a forwarding
  ``/opsx-ship`` command, skill, or wrapper.

Every assertion reads the WORKTREE. ``git ls-files`` is deliberately not used:
it reports the index, so it keeps listing a path whose worktree file has been
removed and can never prove a deletion.
"""

from __future__ import annotations

import importlib.util
import re
import subprocess
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_GENERATOR = _ROOT / "scripts" / "generate-phase-agents.py"

# The thirteen deleted live paths: eleven ship assets plus the two ship test
# modules. The retired capability spec is amended in place, not deleted.
_RETIRED_PATHS = (
    "core/commands/opsx-ship.md",
    "adapters/opencode/command-templates/opsx-ship.md.tmpl",
    "adapters/claude-code/command-templates/opsx-ship.md.tmpl",
    "adapters/codex-cli/command-templates/opsx-ship.md.tmpl",
    "plugins/opsx-controller/command-templates/opsx-ship.md.tmpl",
    "adapters/opencode/commands/opsx-ship.md",
    "adapters/claude-code/skills/opsx-ship",
    "adapters/codex-cli/skills/opsx-ship",
    "plugins/opsx-controller/skills/opsx-ship",
    "adapters/codex-cli/plugin/skills/opsx-ship",
    "adapters/opencode/agents/opsx-ship.md",
    "tests/adapters/test_ship_command_surfaces.py",
    "tests/adapters/test_ship_conductor_contract.py",
)

_RETIRED_DIRS = (
    "core/commands",
    "adapters/opencode/command-templates",
    "adapters/claude-code/command-templates",
    "adapters/codex-cli/command-templates",
    "plugins/opsx-controller/command-templates",
)

_WALKED_ROOTS = ("core", "adapters", "plugins", "skills", "tests")

# Every installer owned by this change, and the exact stale-asset removal it must
# carry for the ship surface it used to deploy.
_INSTALLER_REMOVALS = {
    "adapters/opencode/install.sh": (
        'for legacy in opsx-author.md opsx-archive-no-prompt.md '
        'opsx-verify-auto.md opsx-review.md opsx-drive.md opsx-ship.md; do',
        'rm -f "$dest_dir/opsx-ship.md"',
    ),
    "adapters/claude-code/install.sh": ('rm -rf "$dest_root/opsx-ship"',),
    "adapters/codex-cli/install.sh": (
        'rm -rf "$dest_root/opsx-ship"',
        'rm -rf "$plugin_dir/skills/opsx-ship"',
    ),
}

_OWNED_DOCS = (
    "README.md",
    "AGENTS.md",
    "core/README.md",
    "core/plan-authoring.md",
    "skills/opsx-controller/SKILL.md",
    "skills/opsx-controller/references/adapters.md",
    "adapters/opencode/agents/opsx-orchestrator.md",
    "docs/adapters.md",
    "plugins/opsx-controller/README.md",
)

# The live-route parity pathspec. Archived changes, plan documents, and
# docs/handoffs/ are outside it by construction.
_LIVE_ROUTE_PATHSPEC = (
    "core",
    "adapters",
    "plugins",
    "skills",
    "README.md",
    "AGENTS.md",
    "docs/adapters.md",
)

_HISTORY_PATHSPEC = (
    "openspec/changes/archive",
    "openspec/plans",
    "docs/handoffs",
)


def _load_generator():
    loader = SourceFileLoader("generate_phase_agents", str(_GENERATOR))
    spec = importlib.util.spec_from_loader("generate_phase_agents", loader)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _git_grep(pattern: str, pathspec: tuple[str, ...]) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "grep", "-l", pattern, "--", *pathspec],
        cwd=_ROOT,
        capture_output=True,
        text=True,
    )


class GeneratorRetirementTests(unittest.TestCase):
    """The generator keeps exactly one canonical source family."""

    def setUp(self) -> None:
        self.generator = _load_generator()

    def test_generator_mentions_no_command_family(self) -> None:
        text = _GENERATOR.read_text(encoding="utf-8")
        for token in ("COMMAND_BODY", "_COMMAND_SPECS", "command-templates", "core/commands"):
            with self.subTest(token=token):
                self.assertNotIn(token, text)

    def test_rendered_output_set_is_the_declared_phase_agents_and_dsh_bundle(self) -> None:
        rendered = self.generator.render_outputs(_ROOT)
        declared = sum(
            1 if roles is None else len(roles)
            for _output, _template, _style, roles in self.generator._SPECS
        )
        self.assertEqual(len(rendered), declared)
        self.assertEqual(
            [path for path in rendered if "ship" in path],
            [],
            "no retired ship surface may be part of the rendered set",
        )


class RetiredPathAbsenceTests(unittest.TestCase):
    """Every owned ship surface and directory is gone from the worktree."""

    def test_retired_paths_do_not_exist(self) -> None:
        for relative in _RETIRED_PATHS:
            with self.subTest(path=relative):
                self.assertFalse(
                    (_ROOT / relative).exists(),
                    f"retired ship path is still on disk: {relative}",
                )

    def test_retired_directories_do_not_exist(self) -> None:
        for relative in _RETIRED_DIRS:
            with self.subTest(path=relative):
                self.assertFalse(
                    (_ROOT / relative).exists(),
                    f"retired command directory is still on disk: {relative}",
                )

    def test_no_ship_named_path_under_the_owned_roots(self) -> None:
        """A worktree walk, never ``git ls-files`` — the index still lists them."""
        found: list[str] = []
        for root in _WALKED_ROOTS:
            base = _ROOT / root
            if not base.is_dir():
                continue
            for path in base.rglob("*opsx-ship*"):
                found.append(str(path.relative_to(_ROOT)))
        self.assertEqual(found, [], "no opsx-ship path may exist under the owned roots")


class InstallerRetirementTests(unittest.TestCase):
    """Each adapter installer removes a stale ship asset and installs none."""

    def test_each_installer_removes_its_retired_ship_asset(self) -> None:
        for relative, removals in _INSTALLER_REMOVALS.items():
            text = (_ROOT / relative).read_text(encoding="utf-8")
            for removal in removals:
                with self.subTest(installer=relative, removal=removal):
                    self.assertIn(removal, text)

    def test_no_installer_installs_a_ship_asset(self) -> None:
        for relative in _INSTALLER_REMOVALS:
            text = (_ROOT / relative).read_text(encoding="utf-8")
            for line in text.splitlines():
                if "opsx-ship" not in line:
                    continue
                with self.subTest(installer=relative, line=line.strip()):
                    self.assertRegex(
                        line.strip(),
                        r"^(#|for legacy in .*opsx-ship\.md.*; do$|rm -[rf]+ )",
                        "an opsx-ship mention in an installer must be a removal",
                    )


class OwnedDocumentationRouteTests(unittest.TestCase):
    """Docs do not route execution through the retired ship conductor."""

    def test_owned_documents_mention_no_ship_route(self) -> None:
        for relative in _OWNED_DOCS:
            text = (_ROOT / relative).read_text(encoding="utf-8")
            with self.subTest(document=relative):
                if relative == "docs/adapters.md":
                    # This exact-path inventory is required upgrade/cleanup
                    # documentation, not a live command route.
                    text = text.replace("opsx-ship", "")
                self.assertNotIn("opsx-ship", text)

    def test_live_route_pathspec_has_no_ship_route(self) -> None:
        """``git grep`` reads the worktree, so an unstaged deletion is visible.

        Tasks 4.1-4.3 require each adapter installer to name the retired asset in
        an exact-path removal, and those installers live under ``adapters/``. The
        parity property is therefore "no live *route* remains": the only files
        the pathspec may match are the three installer scripts, and every
        matching line there must be one of those mandated removals. Design D3
        requires the removals and D6's P2 row forbids a route, so this is the
        satisfiable form of the assertion; a bare "prints nothing" would
        contradict tasks 4.1-4.3.
        """
        proc = _git_grep("opsx-ship", _LIVE_ROUTE_PATHSPEC)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        matched_files = sorted(proc.stdout.strip().splitlines())
        self.assertEqual(
            matched_files,
            sorted((*_INSTALLER_REMOVALS, "docs/adapters.md")),
            "mentions are limited to installer removals and the inherited-path inventory",
        )

        allowed_lines = {
            relative: set(_INSTALLER_REMOVALS[relative]) for relative in _INSTALLER_REMOVALS
        }
        for relative in matched_files:
            text = (_ROOT / relative).read_text(encoding="utf-8")
            if relative == "docs/adapters.md":
                self.assertIn("Inherited exception (no content check)", text)
                self.assertIn("colliding user file", text)
                continue
            for line in text.splitlines():
                if "opsx-ship" not in line:
                    continue
                with self.subTest(installer=relative, line=line.strip()):
                    self.assertIn(
                        line.strip(),
                        allowed_lines[relative],
                        "every opsx-ship mention in an installer must be an "
                        "exact-path removal, never an install or a route",
                    )

    def test_native_routes_are_still_documented(self) -> None:
        readme = (_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("opsx-orchestrator", readme)
        self.assertIn("opsx-run", readme)
        agent = (_ROOT / "adapters/opencode/agents/opsx-orchestrator.md").read_text(
            encoding="utf-8"
        )
        for token in ("START_CHANGE", "opsx-change-writer", "opsx-implementer",
                      "opsx-review", "opsx-archiver"):
            with self.subTest(token=token):
                self.assertIn(token, agent)


class HistoryPreservationTests(unittest.TestCase):
    """Archived changes, plan documents, and handoff records keep their words."""

    def test_historical_trees_still_mention_ship(self) -> None:
        for relative in _HISTORY_PATHSPEC:
            with self.subTest(path=relative):
                proc = _git_grep("opsx-ship", (relative,))
                self.assertEqual(proc.returncode, 0, f"{relative} lost its ship mentions")
                self.assertNotEqual(proc.stdout.strip(), "")

    def test_archive_mention_count_is_preserved(self) -> None:
        proc = subprocess.run(
            ["git", "grep", "-l", "opsx-ship", "--", "openspec/changes/archive"],
            cwd=_ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertGreaterEqual(len(proc.stdout.strip().splitlines()), 17)

    def test_plan_handoff_gate_keeps_its_two_route_exclusions(self) -> None:
        """Change 7 narrowed this from three to two; both survivors exclude the route."""
        text = (_ROOT / "openspec/specs/plan-handoff-gate/spec.md").read_text(
            encoding="utf-8"
        )
        # Before archive, the delegated scenario clause is still live; afterward,
        # its removal leaves the two route exclusions required by the accepted delta.
        expected = 3 if "it routes no work to `/opsx-ship`" in text else 2
        self.assertEqual(text.count("opsx-ship"), expected)


class NoAliasTests(unittest.TestCase):
    """No alias, shim, or forwarding wrapper replaces the retired conductor."""

    _FORWARDING_PATTERNS = (
        re.compile(r"^\s*opsx-ship\s*:", re.MULTILINE),
        re.compile(r"description:.*\bopsx-ship\b", re.IGNORECASE),
        re.compile(r"\bforward(s|ing|ed)?\b.*\bopsx-ship\b", re.IGNORECASE),
        re.compile(r"\bopsx-ship\b.*\b(alias|shim|wrapper|forward(s|ing|ed)?)\b", re.IGNORECASE),
        re.compile(r"\b(deprecat|compatib)\w*\b.*\bopsx-ship\b", re.IGNORECASE),
    )

    def test_no_owned_file_defines_a_ship_command_skill_or_wrapper(self) -> None:
        offenders: list[str] = []
        this_file = Path(__file__).resolve()
        for root in _WALKED_ROOTS:
            base = _ROOT / root
            if not base.is_dir():
                continue
            for path in base.rglob("*"):
                if not path.is_file() or path.suffix not in {".md", ".toml", ".sh", ".js", ".py"}:
                    continue
                # This module states the retirement in prose, so it names the
                # retired route by design and is excluded from its own scan.
                if path.resolve() == this_file:
                    continue
                text = path.read_text(encoding="utf-8", errors="replace")
                if "opsx-ship" not in text:
                    continue
                for pattern in self._FORWARDING_PATTERNS:
                    if pattern.search(text):
                        offenders.append(str(path.relative_to(_ROOT)))
                        break
        self.assertEqual(offenders, [], "no file may define an opsx-ship route or alias")

    def test_no_ship_command_file_exists_anywhere_in_the_owned_roots(self) -> None:
        for root in _WALKED_ROOTS:
            base = _ROOT / root
            if not base.is_dir():
                continue
            for name in ("opsx-ship.md", "opsx-ship.toml", "opsx-ship.js"):
                with self.subTest(root=root, name=name):
                    self.assertEqual(list(base.rglob(name)), [])


if __name__ == "__main__":
    unittest.main()
