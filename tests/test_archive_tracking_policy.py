"""Repository-policy regression guard: archived history is tracked.

`openspec/changes/archive/` is history, not run state. This repository tracked
it once, gitignored it in `f44cb3a` (2026-07-26, which deleted 31 archived
changes and stated that new archives stay local), and then force-added a single
archived directory in `92a16d5` as a one-off exception. The policy chosen here
is the opposite: the retained archive tree is committed, so a fresh clone can
read an archived change's delta and design.

Nothing in the shipped runtime can detect a regression to the ignored state.
`lib/orchestrator.groundtruth.archive_dir_ignored` is designed to *branch* on
`git check-ignore --no-index -q openspec/changes/archive/`, and
`core/phase-agents/archiver.md` step 11 tells the worker never to stage an
ignored destination. Re-adding the rule therefore restores the old permissive
behavior silently: no gate fires, no check errors. Only a test that encodes the
policy as an assertion can catch it, which is what this module is for.

Three properties are asserted, and the third exists so the first cannot pass
vacuously:

1. the ignore rule is gone from this repository;
2. the tracked archive set equals the tree retained on disk, so neither the
   back-fill nor a later archive can leave a dated directory local-only;
3. in a throwaway repository whose own `.gitignore` contains the rule, the same
   probe reports the path as ignored — proving the probe in (1) answers from
   the rule and not from something else.
"""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_REL = "openspec/changes/archive"


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args],
        cwd=repo,
        capture_output=True,
        text=True,
        check=False,
    )


def archive_ignored(repo: Path) -> bool:
    """True when `openspec/changes/archive/` is covered by an ignore rule.

    Mirrors the probe the orchestrator and the archiver already make: the
    `--no-index` flag answers purely from the ignore rules, so a tracked legacy
    directory cannot mask the answer, and the trailing slash lets a
    directory-only rule match before the directory exists on disk.
    """
    return _git(repo, "check-ignore", "--no-index", "-q", f"{ARCHIVE_REL}/").returncode == 0


def tracked_archive_files(repo: Path) -> list[str]:
    return [
        line
        for line in _git(repo, "ls-files", "--", ARCHIVE_REL).stdout.splitlines()
        if line.strip()
    ]


class ArchiveTrackingPolicyTests(unittest.TestCase):
    def test_archive_directory_is_not_ignored(self) -> None:
        """A reintroduced `openspec/changes/archive/` rule fails here."""
        self.assertFalse(
            archive_ignored(REPO_ROOT),
            f"{ARCHIVE_REL}/ is gitignored again. Archived history is tracked "
            "policy in this repository: remove the ignore rule from "
            ".gitignore and re-check the archiver's staging rule. See the "
            "policy note in AGENTS.md and "
            "openspec/specs/archive-commit-hygiene/spec.md.",
        )

    def test_tracked_archive_tree_matches_retained_tree(self) -> None:
        """The tracked archive path set equals the retained path set exactly."""
        archive_dir = REPO_ROOT / ARCHIVE_REL
        self.assertTrue(archive_dir.is_dir(), f"{ARCHIVE_REL} is missing on disk")

        on_disk_files = {
            str(path.relative_to(REPO_ROOT))
            for path in archive_dir.rglob("*")
            if path.is_file()
        }
        tracked_files = set(tracked_archive_files(REPO_ROOT))

        missing = sorted(on_disk_files - tracked_files)
        extra = sorted(tracked_files - on_disk_files)
        self.assertEqual(
            tracked_files,
            on_disk_files,
            "tracked archive path set does not equal the retained tree on disk; "
            f"untracked retained files ({len(missing)}): {missing[:10]}; "
            f"tracked paths absent from disk ({len(extra)}): {extra[:10]}",
        )

        on_disk_dirs = {
            str(path.relative_to(REPO_ROOT)) for path in archive_dir.iterdir() if path.is_dir()
        }
        tracked_dirs = {"/".join(path.split("/")[:4]) for path in tracked_files}

        missing_dirs = sorted(on_disk_dirs - tracked_dirs)
        extra_dirs = sorted(tracked_dirs - on_disk_dirs)
        self.assertEqual(
            tracked_dirs,
            on_disk_dirs,
            "tracked dated-directory path set does not equal the dated "
            f"directories on disk; untracked ({len(missing_dirs)}): "
            f"{missing_dirs[:10]}; tracked but absent from disk "
            f"({len(extra_dirs)}): {extra_dirs[:10]}",
        )

    def test_probe_detects_a_reintroduced_ignore_rule(self) -> None:
        """The probe answers from the rule, so assertion 1 is not vacuous."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _git(repo, "init")

            # Before the rule exists the destination is not ignored.
            self.assertFalse(archive_ignored(repo))

            (repo / ".gitignore").write_text(f"{ARCHIVE_REL}/\n", encoding="utf-8")
            self.assertTrue(
                archive_ignored(repo),
                "the ignore probe did not detect a fixture .gitignore containing "
                f"{ARCHIVE_REL}/; assertion 1 cannot be trusted",
            )


if __name__ == "__main__":
    unittest.main()
