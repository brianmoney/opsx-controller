"""No shipped file names a retired (1.x) upstream OpenSpec command.

OpenSpec 2.x installs workflow **skills** only: it deletes the 1.x ``/opsx:*``
and ``/opsx-*`` command files and renames the Codex per-change invocations. A
shipped adapter template, plugin skill, or plan-authoring reference that still
names a retired spelling sends plan authors and agents at a command that no
longer exists.

The scan surface is every **tracked** file under ``adapters/``, ``core/``, and
``plugins/`` — generated ``adapters/opencode/agents/*.md`` included. ``README.md``
and ``docs/`` sit outside it because they carry none of these names; the
scanner is a coarse textual net, and widening it to prose that quotes a retired
name as history would produce noise rather than a gate.

**Whole-token anchoring.** Each retired name is matched as a command token, not
as an arbitrary substring:

* the character *before* the name may not be alphanumeric, ``_``, ``.``, ``/``,
  or ``-`` — so legacy path text such as ``.opencode/commands/opsx-apply.md``
  does not match;
* the character *after* the name may not be ``-`` or alphanumeric — so
  ``$openspec-apply-change``, ``/openspec-apply-change``, and the controller's
  own ``/opsx-archive-no-prompt`` helper do not match.

Controller-owned names are not upstream names and are asserted as permitted
survivors: ``/opsx-plan``, ``$opsx-plan``, ``/opsx-archive-no-prompt``,
``opsx-validate``, and legacy command paths. ``$opspec-…`` is a typo form with
zero occurrences today; it is carried as a guard so a future edit cannot
introduce it.
"""

from __future__ import annotations

import re
import subprocess
import unittest
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]

#: The whole scan surface. These three trees are the repository's shipped
#: payload; nothing outside them is scanned by this module.
SCAN_ROOTS = ("adapters", "core", "plugins")

#: The character before a command name must not continue a path, an identifier,
#: or another command name.
_BEFORE = r"(?<![A-Za-z0-9_./-])"

#: The character after a command name must not extend it into a 2.x name
#: (``-change``) or a longer identifier.
_AFTER = r"(?![A-Za-z0-9-])"

#: The three retired upstream name families, plus the ``$opspec`` typo guard.
#: Each pattern is anchored as a whole command token.
RETIRED_PATTERNS = {
    "colon form": re.compile(_BEFORE + r"/opsx:(?:propose|apply|archive)" + _AFTER),
    "hyphen form": re.compile(_BEFORE + r"/opsx-(?:propose|apply|archive)" + _AFTER),
    "codex form": re.compile(
        _BEFORE + r"\$(?:openspec-(?:apply|archive))" + _AFTER
    ),
    # A dropped ``n`` (``$opspec-``) never appears today; it is a guard.
    "codex typo form": re.compile(_BEFORE + r"\$opspec\b"),
}

#: Controller-owned names, which are not upstream names. Each must survive the
#: scan, and each must still appear somewhere in the scan surface — an allowlist
#: entry that has quietly vanished would otherwise hide a rename, not a fix.
PERMITTED_SURVIVORS = {
    "/opsx-plan": "the controller's plan-authoring command name",
    "$opsx-plan": "the Codex spelling of the controller's plan-authoring name",
    "/opsx-archive-no-prompt": "the controller's archive helper",
    "opsx-validate": "the controller's plan-structure validator",
    ".opencode/commands/opsx-apply.md": "legacy command path text, not a command name",
}


def _tracked_files() -> list[str]:
    """Every tracked path under ``SCAN_ROOTS``, repository-relative."""

    result = subprocess.run(
        ["git", "ls-files", "--", *SCAN_ROOTS],
        cwd=_ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    return [line for line in result.stdout.splitlines() if line]


def _find_retired_names(path: str, text: str) -> list[str]:
    """Return one ``path:line: family: text`` report per hit in ``text``."""

    hits: list[str] = []
    for number, line in enumerate(text.splitlines(), start=1):
        for family, pattern in RETIRED_PATTERNS.items():
            match = pattern.search(line)
            if match is not None:
                hits.append(
                    f"{path}:{number}: {family}: {match.group(0)!r} in {line.strip()!r}"
                )
    return hits


class ShippedCommandNameTests(unittest.TestCase):
    """Shipped payload names only 2.x upstream skills."""

    def test_no_shipped_file_names_a_retired_upstream_command(self) -> None:
        paths = _tracked_files()
        # The scan must not be vacuous: an empty or narrowed file set would let
        # this gate pass while every shipped file still carried a retired name.
        self.assertGreater(len(paths), 40, f"scan surface collapsed: {paths}")
        for root in SCAN_ROOTS:
            with self.subTest(root=root):
                self.assertTrue(
                    any(path.startswith(root + "/") for path in paths),
                    f"no tracked files under {root}/ were scanned",
                )

        hits: list[str] = []
        for path in paths:
            try:
                text = (_ROOT / path).read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            hits.extend(_find_retired_names(path, text))

        self.assertEqual(
            hits,
            [],
            "shipped files name a retired upstream OpenSpec command; use "
            "/openspec-propose, /openspec-apply-change, /openspec-archive-change "
            "(Codex: $openspec-propose, $openspec-apply-change, "
            "$openspec-archive-change):\n" + "\n".join(hits),
        )

    def test_the_detector_reports_file_and_line(self) -> None:
        """A self-check: the gate above is only as good as this detector."""

        for family, needle in (
            ("colon form", "run /opsx:apply now"),
            ("hyphen form", "run /opsx-archive now"),
            ("codex form", "run $openspec-apply now"),
            ("codex typo form", "run $opspec-apply now"),
        ):
            with self.subTest(family=family):
                hits = _find_retired_names("some/file.md", needle + "\n")
                self.assertEqual(len(hits), 1, hits)
                self.assertIn("some/file.md:1:", hits[0])
                self.assertIn(family, hits[0])

    def test_permitted_controller_names_are_not_matched(self) -> None:
        for survivor, description in PERMITTED_SURVIVORS.items():
            with self.subTest(survivor=survivor):
                self.assertEqual(
                    _find_retired_names("probe", f"see {survivor} here"),
                    [],
                    f"{survivor} ({description}) is controller-owned, not a "
                    "retired upstream name",
                )

    def test_permitted_controller_names_still_exist_in_the_scan_surface(self) -> None:
        for survivor, description in PERMITTED_SURVIVORS.items():
            with self.subTest(survivor=survivor):
                carriers = [
                    path
                    for path in _tracked_files()
                    if survivor
                    in (_ROOT / path).read_text(encoding="utf-8", errors="replace")
                ]
                self.assertTrue(
                    carriers,
                    f"{survivor} ({description}) is allowlisted but no longer "
                    "appears in the scan surface; the allowlist entry is stale",
                )


if __name__ == "__main__":
    unittest.main()
