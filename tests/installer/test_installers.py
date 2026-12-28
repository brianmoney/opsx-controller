"""Verify adapter installers' retained native inventory and retirement rules.

Each test uses a temporary HOME. Coverage includes the eight named OpenCode
agents, controller skill and plan command; support README, ``plan-authoring.md``
and validator pair; absence of retired inventory; two-tier attributed removal
plus the inherited exact-path exception; per-path ``--dry-run`` preview;
aggregated ``--verify`` behavior; and the seeded legacy-upgrade guard.
"""

from __future__ import annotations

import hashlib
import io
import json
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import tarfile
import time
import unittest
from pathlib import Path
from unittest import mock

_THIS_FILE = Path(__file__).resolve()
_REPO = _THIS_FILE.parents[2]
_SCRIPT = _REPO / "core" / "plan-authoring.md"

_OPENCODE_INSTALLER = _REPO / "adapters" / "opencode" / "install.sh"
_CLAUDE_INSTALLER = _REPO / "adapters" / "claude-code" / "install.sh"
_CODEX_INSTALLER = _REPO / "adapters" / "codex-cli" / "install.sh"
_DSH_INSTALLER = _REPO / "adapters" / "dsh" / "install.sh"
_UNIVERSAL_INSTALLER = _REPO / "install.sh"
_LEGACY_BASE_COMMIT = "c09e72ca78b0d579b57e56620ca820de02650122"


def _clean_environ() -> dict[str, str]:
    """Return the process environment without ambient DSH profile selection.

    A developer's real ``DSH_HOME``/``DSH_PROFILE`` must not leak into an
    installer fixture whose ``HOME`` points at a temporary directory. Tests that
    exercise DSH pass those variables explicitly in their own ``env`` mapping.
    """
    env = dict(os.environ)
    env.pop("DSH_HOME", None)
    env.pop("DSH_PROFILE", None)
    return env


def _bundle_snapshot(plugin_dir: Path) -> dict[str, str]:
    """Return ``{relative path: sha256}`` for every file under *plugin_dir*."""
    if not plugin_dir.is_dir():
        return {}
    return {
        str(path.relative_to(plugin_dir)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(plugin_dir.rglob("*"))
        if path.is_file()
    }


def _model_env() -> dict[str, str]:
    """Return env vars that let `load_model_env` succeed for every adapter."""
    return {
        "OPSX_CONTROLLER_MODEL": "test-provider/test-controller",
        "OPSX_IMPLEMENTER_MODEL": "test-provider/test-implementer",
        "OPSX_REVIEWER_MODEL": "test-provider/test-reviewer",
        "OPSX_ARCHIVER_MODEL": "test-provider/test-archiver",
    }


def _run_installer(installer: Path, home: Path, env: dict[str, str]) -> subprocess.CompletedProcess:
    """Run a global installer pointing at *home*.

    ``env`` must include ``HOME`` (pointing at *home*) plus the
    ``OPSX_*_MODEL`` overrides.
    """
    return subprocess.run(
        ["bash", str(installer), "--global"],
        cwd=_REPO,
        env={**_clean_environ(), **env},
        check=True,
        capture_output=True,
        text=True,
    )


def _run_installer_project(
    installer: Path, project: Path, home: Path, env: dict[str, str]
) -> subprocess.CompletedProcess:
    """Run a project installer pointing at *project* with *home* as HOME.

    Returns the ``CompletedProcess`` so callers can inspect stdout/stderr.
    """
    return subprocess.run(
        ["bash", str(installer), "--project", str(project)],
        cwd=_REPO,
        env={**_clean_environ(), **env},
        check=True,
        capture_output=True,
        text=True,
    )


def _run_installer_verify(
    installer: Path, home: Path, env: dict[str, str]
) -> subprocess.CompletedProcess:
    """Run a global installer with --verify.

    Returns the ``CompletedProcess`` so callers can inspect stdout and
    return code (verification failures produce non-zero exits).
    """
    return subprocess.run(
        ["bash", str(installer), "--global", "--verify"],
        cwd=_REPO,
        env={**_clean_environ(), **env},
        capture_output=True,
        text=True,
    )


def _run_universal(
    home: Path, env: dict[str, str], *args: str
) -> subprocess.CompletedProcess:
    """Run the repo-root universal installer against *home*.

    *env* must include ``HOME`` (pointing at *home*) plus the
    ``OPSX_*_MODEL`` overrides. Returns the ``CompletedProcess`` so callers
    can inspect stdout/stderr and the return code (delegated adapter
    failures and usage errors produce non-zero exits).
    """
    return subprocess.run(
        ["bash", str(_UNIVERSAL_INSTALLER), *args],
        cwd=_REPO,
        env={**_clean_environ(), **env},
        capture_output=True,
        text=True,
    )


class SharedInstallerHelperTests(unittest.TestCase):
    def test_install_agent_aborts_on_unresolved_placeholder_without_creating_destination(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            source = home / "agent.md"
            destination = home / ".config/opencode/agents/agent.md"
            source.write_text("model: {env:OPSX_UNKNOWN_ROLE_MODEL}\n")
            destination.parent.mkdir(parents=True)
            proc = subprocess.run(
                ["bash", "-c", 'source "$1"; install_agent "$2" "$3"',
                 "install-agent-test", str(_REPO / "lib/install-common.sh"),
                 str(source), str(destination)],
                cwd=_REPO,
                env={**_clean_environ(), "HOME": str(home), "OPSX_CONTROLLER_ROOT": str(_REPO)},
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("Unresolved model placeholder", proc.stderr)
            self.assertFalse(destination.exists())

    def test_validator_pair_installed_and_executable(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            _run_installer(_OPENCODE_INSTALLER, home, {**_model_env(), "HOME": str(home)})
            self.assertTrue((home / ".local/bin/opsx-validate").is_file())
            self.assertTrue(os.access(home / ".local/bin/opsx-validate", os.X_OK))
            self.assertTrue((home / ".local/lib/opsx-controller/plan_validator.py").is_file())

    def test_install_is_idempotent_and_verify_detects_divergence(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp); env = {**_model_env(), "HOME": str(home)}
            _run_installer(_OPENCODE_INSTALLER, home, env)
            first = {str(p.relative_to(home)): (p.stat().st_mode, p.read_bytes()) for p in home.rglob("*") if p.is_file()}
            _run_installer(_OPENCODE_INSTALLER, home, env)
            second = {str(p.relative_to(home)): (p.stat().st_mode, p.read_bytes()) for p in home.rglob("*") if p.is_file()}
            self.assertEqual(first, second)
            validator = home / ".local/lib/opsx-controller/plan-authoring.md"
            validator.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(_REPO / "core/plan-authoring.md", validator)
            proc = _run_installer_verify(_OPENCODE_INSTALLER, home, env)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn(str(validator), proc.stdout + proc.stderr)

    def test_attributable_retired_copy_removed_but_unattributable_kept(self):
        with tempfile.TemporaryDirectory() as tmp:
            home=Path(tmp); env={**_model_env(), "HOME":str(home)}
            target=home/".local/lib/opsx-controller/plan-authoring.md"; target.parent.mkdir(parents=True)
            shutil.copy2(_REPO / "core/plan-authoring.md", target)
            out=_run_installer(_OPENCODE_INSTALLER, home, env)
            self.assertFalse(target.exists()); self.assertIn(str(target), out.stdout+out.stderr)
            target.write_text("operator-owned\n")
            out=_run_installer(_OPENCODE_INSTALLER, home, env)
            self.assertTrue(target.exists()); self.assertIn(str(target), out.stdout+out.stderr)


class InstallerAttributionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name) / "home"
        self.home.mkdir()
        self.env = {**_model_env(), "HOME": str(self.home)}

    @staticmethod
    def manifest(root):
        return {str(p.relative_to(root)): p.read_bytes() for p in root.rglob("*") if p.is_file()}

    @staticmethod
    def tree_manifest(root):
        return {(str(p.relative_to(root)), "dir" if p.is_dir() else "file", p.read_bytes() if p.is_file() else None) for p in root.rglob("*")}

    def run_installer(self, installer=_OPENCODE_INSTALLER, *args, env=None):
        return subprocess.run(["bash", str(installer), "--global", *args], cwd=_REPO,
                              env={**_clean_environ(), **self.env, **(env or {})},
                              capture_output=True, text=True)

    def test_preview_pristine_home_is_write_free(self):
        before = self.tree_manifest(self.home)
        proc = self.run_installer(_OPENCODE_INSTALLER, "--dry-run")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self.tree_manifest(self.home), before)

    def test_invalid_arguments_do_not_write(self):
        before = self.tree_manifest(self.home)
        unknown = self.run_installer(_OPENCODE_INSTALLER, "--nonsense")
        self.assertNotEqual(unknown.returncode, 0)
        self.assertIn("Usage:", unknown.stderr)
        missing = self.run_installer(_OPENCODE_INSTALLER, "--project", str(self.home / "missing"))
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("Project directory does not exist", missing.stderr)
        self.assertEqual(self.tree_manifest(self.home), before)

    def test_dry_run_reports_retained_remove_and_keep_verdicts(self):
        attributed = self.home / ".local/lib/opsx-controller/plan-authoring.md"
        attributed.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(_REPO / "core/plan-authoring.md", attributed)
        kept = self.home / ".local/lib/opsx-controller/lib/models/operator.py"
        kept.parent.mkdir(parents=True, exist_ok=True); kept.write_text("operator-owned\n")
        proc = self.run_installer(_OPENCODE_INSTALLER, "--dry-run")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        output = proc.stdout + proc.stderr
        self.assertIn("Retained absent:", output)
        self.assertIn(f"Would remove: {attributed}", output)
        self.assertIn(f"Would report and keep: {self.home / '.local/lib/opsx-controller/lib/models'}", output)
        self.assertTrue(attributed.exists()); self.assertTrue(kept.exists())

    def test_verify_is_write_free_in_adapter_and_universal_aggregate(self):
        _run_installer(_OPENCODE_INSTALLER, self.home, self.env)
        before = self.tree_manifest(self.home)
        proc = _run_installer_verify(_OPENCODE_INSTALLER, self.home, self.env)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(self.tree_manifest(self.home), before)
        aggregate_home = self.home / "aggregate"; aggregate_home.mkdir()
        _run_universal(aggregate_home, {**_model_env(), "HOME": str(aggregate_home)}, "--global")
        before = self.tree_manifest(aggregate_home)
        proc = _run_universal(aggregate_home, {**_model_env(), "HOME": str(aggregate_home)}, "--global", "--verify")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(self.tree_manifest(aggregate_home), before)

    def test_verify_pristine_home_names_missing_retained_artifacts(self):
        proc = self.run_installer(_OPENCODE_INSTALLER, "--verify")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("retained artifact missing", proc.stdout + proc.stderr)
        self.assertIn("opsx-validate", proc.stdout + proc.stderr)

    def test_verify_after_install_and_validator_outside_checkout(self):
        proc = self.run_installer()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        proc = self.run_installer(_OPENCODE_INSTALLER, "--verify")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        plan = _REPO / "openspec/plans/archived/agent-first-architecture-overhaul-plan.md"
        outside = subprocess.run([str(self.home / ".local/bin/opsx-validate"), str(plan)],
                                 cwd="/tmp", env={**_clean_environ(), "HOME": str(self.home)},
                                 capture_output=True, text=True)
        self.assertEqual(outside.returncode, 0, outside.stdout + outside.stderr)

    def test_shared_adapters_and_universal_have_identical_validator_pair(self):
        digests = []
        for installer in (_OPENCODE_INSTALLER, _CLAUDE_INSTALLER, _CODEX_INSTALLER):
            home = self.home / installer.parent.name; home.mkdir()
            proc = subprocess.run(["bash", str(installer), "--global"], cwd=_REPO,
                                  env={**_clean_environ(), **_model_env(), "HOME": str(home)},
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            digests.append(tuple(hashlib.sha256((home / path).read_bytes()).hexdigest() for path in
                                 (".local/bin/opsx-validate", ".local/lib/opsx-controller/plan_validator.py")))
        home = self.home / "universal"; home.mkdir()
        proc = _run_universal(home, {**_model_env(), "HOME": str(home)}, "--global")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        digests.append(tuple(hashlib.sha256((home / path).read_bytes()).hexdigest() for path in
                             (".local/bin/opsx-validate", ".local/lib/opsx-controller/plan_validator.py")))
        self.assertEqual(len(set(digests)), 1)

    def test_dsh_installs_neither_validator_file(self):
        proc = self.run_installer(_DSH_INSTALLER)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertFalse((self.home / ".local/bin/opsx-validate").exists())
        self.assertFalse((self.home / ".local/lib/opsx-controller/plan_validator.py").exists())

    def test_tier_one_plain_copied_artifact_is_removed_and_reported(self):
        target = self.home / ".local/lib/opsx-controller/plan-authoring.md"; target.parent.mkdir(parents=True)
        shutil.copy2(_REPO / "core/plan-authoring.md", target)
        proc = self.run_installer()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertFalse(target.exists())
        self.assertIn(str(target), proc.stdout + proc.stderr)

    def test_source_absent_bin_is_reported_and_kept(self):
        target = self.home / ".local/bin/opsx-plan"; target.parent.mkdir(parents=True)
        target.write_text("legacy binary\n")
        proc = self.run_installer()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(target.read_text(), "legacy binary\n")
        self.assertIn(f"Unattributed; keeping: {target}", proc.stdout + proc.stderr)
        verify = self.run_installer(_OPENCODE_INSTALLER, "--verify")
        self.assertEqual(verify.returncode, 0, verify.stdout + verify.stderr)

    def test_tier_two_generated_marker_removes_changed_copy(self):
        target = self.home / ".config/opencode/agents/opsx-supervisor.md"
        target.parent.mkdir(parents=True)
        target.write_text("# Generated by scripts/generate-phase-agents.py from old source; do not edit by hand.\nchanged\n")
        proc = self.run_installer()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertFalse(target.exists())
        self.assertIn(str(target), proc.stdout + proc.stderr)

    def test_no_path_only_or_content_check_attribution_remains(self):
        proc = subprocess.run(["grep", "-c", "-E", "OPSX_RETIRED_PATH_ALLOWLIST|frontmatter-description:|literal:|directory:", str(_REPO / "lib/install-common.sh")], capture_output=True, text=True)
        self.assertIn(proc.returncode, (0, 1), proc.stderr)
        self.assertEqual(proc.stdout.strip(), "0")

    def test_attributable_directory_tree_is_removed(self):
        target = self.home / ".local/lib/opsx-controller/lib/pricing"
        target.mkdir(parents=True, exist_ok=True)
        sources = list((_REPO / "lib/pricing").glob("*.py"))
        self.assertTrue(sources, "pricing fixture must contain real source files")
        for src in sources:
            shutil.copy2(src, target / src.name)
        proc = self.run_installer()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertFalse(target.exists(), "all-attributable directory must be removed")

    def test_directory_with_unattributable_file_is_kept_and_verify_is_successful(self):
        target = self.home / ".local/lib/opsx-controller/systemd"
        target.mkdir(parents=True, exist_ok=True)
        (target / "operator.py").write_text("operator-owned\n")
        proc = self.run_installer()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue((target / "operator.py").exists())
        self.assertIn(str(target), proc.stdout + proc.stderr)
        verify = self.run_installer(_OPENCODE_INSTALLER, "--verify")
        self.assertEqual(verify.returncode, 0, verify.stdout + verify.stderr)

    def test_tracked_archive_files_are_not_modified_or_deleted(self):
        result = subprocess.run(
            ["git", "diff", "--diff-filter=MD", "a95e68df93bdbd1e87864c12d721e4443a7cb0ba", "--", "openspec/changes/archive"],
            cwd=_REPO, capture_output=True, text=True,
        )
        if result.returncode != 0:
            self.skipTest(f"git history unavailable: {result.stderr.strip()}")
        self.assertEqual(result.stdout, "", "tracked archive files must not be modified or deleted")

    def test_installer_preserves_preexisting_run_state_byte_identically(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            paths = {
                ".opsx-run/session-a/checkpoint.md": b"checkpoint contents\n",
                ".opsx-run/session-a/events.jsonl": b'{"event":"existing"}\n',
                ".opsx-plan/models.toml": b"[models]\nexisting = true\n",
            }
            for relative, contents in paths.items():
                target = home / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(contents)

            def manifest():
                return {
                    relative: (
                        path.stat().st_size,
                        hashlib.sha256(path.read_bytes()).hexdigest(),
                        path.stat().st_mtime_ns,
                    )
                    for relative in paths
                    for path in [home / relative]
                }

            before = manifest()
            env = {"HOME": str(home), **_model_env()}
            _run_installer(_UNIVERSAL_INSTALLER, home, env)
            self.assertEqual(manifest(), before, "installer must preserve run state path, size, sha256, and mtime")

            verify = _run_installer_verify(_UNIVERSAL_INSTALLER, home, env)
            self.assertEqual(verify.returncode, 0, verify.stdout + verify.stderr)
            self.assertEqual(manifest(), before, "--verify must write nothing to pre-existing run state")

    def test_nested_directories_and_special_entries_share_install_verify_decision(self):
        target = self.home / ".local/lib/opsx-controller/systemd"
        (target / "opsx-autopilot.service.d").mkdir(parents=True)
        (target / "opsx-autopilot.service.d/plan.conf.in").write_text("stale source-absent unit\n")
        proc = self.run_installer()
        self.assertFalse(target.is_symlink())
        self.assertEqual((target / "opsx-autopilot.service.d/plan.conf.in").read_text(), "stale source-absent unit\n")
        self.assertIn(f"Unattributed; keeping: {target}", proc.stdout + proc.stderr)
        target.mkdir(parents=True, exist_ok=True)
        (target / "nested").mkdir()
        os.mkfifo(target / "nested/unsafe")
        (target / "nested/link").symlink_to("unsafe")
        proc = self.run_installer()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue((target / "nested/unsafe").exists())
        self.assertIn(f"Unattributed; keeping: {target}", proc.stdout + proc.stderr)
        verify = self.run_installer(_OPENCODE_INSTALLER, "--verify")
        self.assertEqual(verify.returncode, 0, verify.stdout + verify.stderr)
        self.assertIn(f"Verify: unattributable, kept {target}", verify.stdout + verify.stderr)

    def test_prechange_legacy_home_upgrade_keeps_unattributable_nested_tree(self):
        """Regression guard: upgrade a real legacy install seeded from BASE_COMMIT."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            legacy_tree, home = root / "legacy-tree", root / "home"
            legacy_tree.mkdir(); home.mkdir()
            archive = subprocess.run(
                ["git", "archive", _LEGACY_BASE_COMMIT], cwd=_REPO,
                capture_output=True, check=True,
            ).stdout
            with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as bundle:
                bundle.extractall(legacy_tree)
            env = {**_clean_environ(), **_model_env(), "HOME": str(home)}
            seeded = subprocess.run(
                ["bash", str(legacy_tree / "install.sh"), "--global"],
                cwd=legacy_tree, env=env, capture_output=True, text=True,
            )
            self.assertEqual(seeded.returncode, 0, seeded.stdout + seeded.stderr)
            retired = home / ".local/lib/opsx-controller/systemd"
            self.assertTrue((retired / "opsx-autopilot.service.d/plan.conf.in").is_file())
            upgraded = subprocess.run(
                ["bash", str(_UNIVERSAL_INSTALLER), "--global"], cwd=_REPO,
                env=env, capture_output=True, text=True,
            )
            self.assertEqual(upgraded.returncode, 0, upgraded.stdout + upgraded.stderr)
            self.assertTrue((retired / "opsx-autopilot.service.d/plan.conf.in").is_file())
            self.assertIn(f"Unattributed; keeping: {retired}", upgraded.stdout + upgraded.stderr)
            verified = subprocess.run(
                ["bash", str(_UNIVERSAL_INSTALLER), "--global", "--verify"], cwd=_REPO,
                env=env, capture_output=True, text=True,
            )
            self.assertEqual(verified.returncode, 0, verified.stdout + verified.stderr)
            self.assertIn(f"Verify: unattributable, kept {retired}", verified.stdout + verified.stderr)

    def test_symlink_at_retired_directory_path_is_kept_and_verify_succeeds(self):
        target = self.home / ".local/lib/opsx-controller/lib/models"
        target.parent.mkdir(parents=True, exist_ok=True)
        elsewhere = self.home / "operator-owned-models"
        elsewhere.mkdir()
        (elsewhere / "keep.txt").write_text("operator-owned\n")
        target.symlink_to(elsewhere, target_is_directory=True)
        proc = self.run_installer()
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertTrue(target.is_symlink())
        self.assertIn(f"Unattributed; keeping: {target}", proc.stdout + proc.stderr)
        verify = self.run_installer(_OPENCODE_INSTALLER, "--verify")
        self.assertEqual(verify.returncode, 0, verify.stdout + verify.stderr)
        self.assertTrue(target.is_symlink())

    def test_symlink_and_identical_copy_of_retained_source_are_kept(self):
        target = self.home / ".local/lib/opsx-controller/plan-authoring.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        source = _REPO / "core/plan-authoring.md"
        target.symlink_to(source)
        proc = self.run_installer()
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertTrue(target.is_symlink())
        self.assertIn(f"Unattributed; keeping: {target}", proc.stdout + proc.stderr)
        verify = self.run_installer(_OPENCODE_INSTALLER, "--verify")
        self.assertEqual(verify.returncode, 0, verify.stdout + verify.stderr)
        self.assertIn(f"Verify: unattributable, kept {target}", verify.stdout + verify.stderr)

        target.unlink()
        shutil.copy2(source, target)
        proc = self.run_installer()
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertFalse(target.exists())
        self.assertIn(f"Removed attributed: {target}", proc.stdout + proc.stderr)
        verify = self.run_installer(_OPENCODE_INSTALLER, "--verify")
        self.assertEqual(verify.returncode, 0, verify.stdout + verify.stderr)

    def test_seeded_legacy_project_upgrade_and_verify(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            legacy_tree, project, home = root / "legacy-tree", root / "project", root / "home"
            legacy_tree.mkdir(); project.mkdir(); home.mkdir()
            archive = subprocess.run(["git", "archive", _LEGACY_BASE_COMMIT], cwd=_REPO, capture_output=True, check=True).stdout
            with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as bundle:
                bundle.extractall(legacy_tree)
            env = {**_clean_environ(), **_model_env(), "HOME": str(home)}
            seeded = subprocess.run(["bash", str(legacy_tree / "install.sh"), "--project", str(project)], cwd=legacy_tree, env=env, capture_output=True, text=True)
            self.assertEqual(seeded.returncode, 0, seeded.stdout + seeded.stderr)
            for installer in (_OPENCODE_INSTALLER, _CLAUDE_INSTALLER):
                with self.subTest(adapter=installer.parent.name):
                    upgraded = subprocess.run(["bash", str(installer), "--project", str(project)], cwd=_REPO, env=env, capture_output=True, text=True)
                    self.assertEqual(upgraded.returncode, 0, upgraded.stdout + upgraded.stderr)
                    verified = subprocess.run(["bash", str(installer), "--project", str(project), "--verify"], cwd=_REPO, env=env, capture_output=True, text=True)
                    self.assertEqual(verified.returncode, 0, verified.stdout + verified.stderr)
    def test_modified_and_model_stale_retired_files_are_kept_by_install_and_verify(self):
        copied = self.home / ".local/bin/opsx-plan"; copied.parent.mkdir(parents=True)
        copied.write_text("modified operator content\n")
        retained = self.home / ".local/lib/opsx-controller/plan-authoring.md"
        retained.parent.mkdir(parents=True)
        retained.write_text("modified operator content\n")
        proc = self.run_installer()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        for path in (copied, retained):
            self.assertTrue(path.exists())
            self.assertIn(str(path), proc.stdout + proc.stderr)
        verify = self.run_installer(_OPENCODE_INSTALLER, "--verify")
        self.assertEqual(verify.returncode, 0, verify.stdout + verify.stderr)
        self.assertEqual(verify.returncode, 0, verify.stdout + verify.stderr)
        self.assertIn(str(copied), verify.stdout + verify.stderr)

    def test_inherited_ship_paths_are_unconditionally_removed(self):
        config = self.home / ".config/opencode"
        paths = (config / "agents/opsx-ship.md", config / "commands/opsx-ship.md")
        for path in paths:
            path.parent.mkdir(parents=True, exist_ok=True); path.write_text("stale ship surface\n")
        proc = self.run_installer()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        for path in paths: self.assertFalse(path.exists())

    def test_attributable_retired_artifact_makes_verify_fail(self):
        target = self.home / ".local/lib/opsx-controller/plan-authoring.md"; target.parent.mkdir(parents=True)
        shutil.copy2(_REPO / "core/plan-authoring.md", target)
        verify = self.run_installer(_OPENCODE_INSTALLER, "--verify")
        self.assertNotEqual(verify.returncode, 0)
        self.assertIn(str(target), verify.stdout + verify.stderr)


class AdapterInstallerTests(unittest.TestCase):
    def test_retained_inventory(self):
        adapters = ((_OPENCODE_INSTALLER, (".config/opencode/agents/opsx-review.md", ".config/opencode/commands/opsx-plan.md")), (_CLAUDE_INSTALLER, (".claude/agents/opsx-plan-author.md", ".claude/skills/opsx-plan/SKILL.md")), (_CODEX_INSTALLER, (".agents/skills/opsx-plan/SKILL.md",)), (_DSH_INSTALLER, (".config/opsx-controller/dsh/plan-authoring.md",)))
        for installer, paths in adapters:
            with self.subTest(installer=installer.name), tempfile.TemporaryDirectory() as tmp:
                home=Path(tmp); _run_installer(installer, home, {**_model_env(), "HOME": str(home)})
                for path in paths: self.assertTrue((home/path).is_file(), path)
                if installer != _DSH_INSTALLER: self.assertTrue((home/".local/bin/opsx-validate").is_file())
                else: self.assertFalse((home/".local/bin/opsx-validate").exists())
                self.assertFalse((home/".local/bin/opsx-plan").exists())

    def test_retired_worker_exec_and_supervised_agents_are_not_installed(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            _run_installer(
                _OPENCODE_INSTALLER, home, {**_model_env(), "HOME": str(home)}
            )
            self.assertFalse((home / ".local/bin/opsx-worker-exec").exists())
            agents = home / ".config/opencode/agents"
            for name in (
                "opsx-fixer.md",
                "opsx-verifier.md",
                "opsx-acceptance-reviewer.md",
            ):
                with self.subTest(agent=name):
                    self.assertFalse((agents / name).exists())

    def test_reference_content_and_dsh_readme(self):
        support_paths = (".config/opencode/opsx-controller", ".claude/opsx-controller", ".codex/opsx-controller", ".config/opsx-controller/dsh")
        for installer, rel in zip((_OPENCODE_INSTALLER,_CLAUDE_INSTALLER,_CODEX_INSTALLER,_DSH_INSTALLER), support_paths):
            with self.subTest(adapter=installer.parent.name), tempfile.TemporaryDirectory() as tmp:
                home=Path(tmp); _run_installer(installer,home,{**_model_env(),"HOME":str(home)})
                support=home/rel
                self.assertEqual((support/"plan-authoring.md").read_bytes(), (_REPO/"core/plan-authoring.md").read_bytes())
                if installer == _DSH_INSTALLER:
                    self.assertTrue((support/"README.md").is_file(), "dsh support README must be installed alongside plan-authoring.md")

    def test_retained_agent_variant_defaults(self):
        with tempfile.TemporaryDirectory() as tmp:
            home=Path(tmp); _run_installer(_OPENCODE_INSTALLER,home,{**_model_env(),"HOME":str(home)})
            agents=home/".config/opencode/agents"
            for name in ("opsx-implementer.md","opsx-review.md","opsx-archiver.md","opsx-orchestrator.md"):
                text=(agents/name).read_text()
                self.assertNotIn("{env:",text)
            self.assertFalse((agents/"opsx-reviewer.md").exists())


class ProjectInstallerTests(unittest.TestCase):
    def test_project_validator_pair(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); project=root/"project"; project.mkdir()
            for installer in (_OPENCODE_INSTALLER,_CLAUDE_INSTALLER,_CODEX_INSTALLER):
                p=project/installer.parent.name; p.mkdir()
                proc=_run_installer_project(installer,p,root,{**_model_env(),"HOME":str(root)})
                self.assertEqual(proc.returncode,0,proc.stderr)
                self.assertTrue((p/".opsx-controller/bin/opsx-validate").is_file())
                self.assertTrue((p/".opsx-controller/lib/plan_validator.py").is_file())
                self.assertNotIn("dsh/", (p/".opsx-controller/.gitignore").read_text())

    def test_dsh_project_support_is_authoring_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); project=root/"project"; project.mkdir()
            proc=_run_installer_project(_DSH_INSTALLER,project,root,{**_model_env(),"HOME":str(root)})
            self.assertEqual(proc.returncode,0,proc.stderr)
            support=project/".opsx-controller/dsh"
            self.assertTrue((support/"README.md").is_file())
            self.assertEqual((support/"plan-authoring.md").read_bytes(),(_REPO/"core/plan-authoring.md").read_bytes())


class UniversalInstallerTests(unittest.TestCase):
    def test_install_has_validator_not_runtime(self):
        with tempfile.TemporaryDirectory() as tmp:
            home=Path(tmp); proc=_run_universal(home,{**_model_env(),"HOME":str(home),"OPSX_CONTROLLER_MODEL":"test/controller"},"--global")
            self.assertEqual(proc.returncode,0,proc.stderr)
            self.assertTrue((home/".local/bin/opsx-validate").is_file())
            self.assertFalse((home/".local/bin/opsx-plan").exists())

    def test_only_selection_and_aggregate_verify(self):
        with tempfile.TemporaryDirectory() as tmp:
            home=Path(tmp); env={**_model_env(),"HOME":str(home)}
            proc=_run_universal(home,env,"--global","--only","dsh")
            self.assertEqual(proc.returncode,0,proc.stderr)
            self.assertTrue((home/".config/opsx-controller/dsh/README.md").is_file())
            self.assertFalse((home/".config/opencode/agents/opsx-review.md").exists())
            proc=_run_universal(home,env,"--global","--verify")
            self.assertNotEqual(proc.returncode,0)
            self.assertIn("Verify",proc.stdout+proc.stderr)

    def test_all_adapter_payload_retains_identical_validator(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); digests=[]
            for installer in (_OPENCODE_INSTALLER,_CLAUDE_INSTALLER,_CODEX_INSTALLER):
                home=root/installer.parent.name; home.mkdir()
                _run_installer(installer,home,{**_model_env(),"HOME":str(home)})
                digests.append(hashlib.sha256((home/".local/lib/opsx-controller/plan_validator.py").read_bytes()).hexdigest())
            self.assertEqual(len(set(digests)),1)


class UniversalProjectInstallTests(unittest.TestCase):
    def test_project_install_retains_validator(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); project=root/"project"; project.mkdir()
            proc=_run_universal(root,{**_model_env(),"HOME":str(root)},"--project",str(project))
            self.assertEqual(proc.returncode,0,proc.stderr)
            self.assertTrue((project/".opsx-controller/bin/opsx-validate").is_file())

    def test_only_project_selection_does_not_install_other_adapter(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); project=root/"project"; project.mkdir()
            proc=_run_universal(root,{**_model_env(),"HOME":str(root)},"--only","dsh","--project",str(project))
            self.assertEqual(proc.returncode,0,proc.stderr)
            self.assertTrue((project/".opsx-controller/dsh/README.md").is_file())
            self.assertFalse((project/".opencode").exists())
            self.assertFalse((project/".opsx-controller/bin/opsx-validate").exists())


class HandoffGateAgentInstallerTests(unittest.TestCase):
    """The Phase Transition Gate agents install and carry their conduct.

    The integration auditor and repo hygiene agents are the handoff gate's
    agents; they are asserted here independently of any retired conductor
    surface. Each test uses a temp HOME so the real environment is untouched.
    """

    def setUp(self) -> None:
        self.home = tempfile.TemporaryDirectory()
        self.env = {**_model_env(), "HOME": self.home.name}

    def tearDown(self) -> None:
        self.home.cleanup()

    def test_opencode_global_installs_handoff_gate_agents(self) -> None:
        """The Phase Transition Gate agents must install with resolved models."""
        _run_installer(_OPENCODE_INSTALLER, Path(self.home.name), self.env)
        agents = Path(self.home.name) / ".config" / "opencode" / "agents"

        auditor = agents / "opsx-integration-auditor.md"
        hygiene = agents / "opsx-repo-hygiene.md"
        self.assertTrue(auditor.is_file(), f"auditor agent missing at {auditor}")
        self.assertTrue(hygiene.is_file(), f"hygiene agent missing at {hygiene}")

        auditor_text = auditor.read_text(encoding="utf-8")
        self.assertIn("edit: deny", auditor_text)
        self.assertIn("task: deny", auditor_text)
        self.assertIn("next_action", auditor_text)
        self.assertNotIn("{env:", auditor_text, "unsubstituted placeholder in auditor")

        hygiene_text = hygiene.read_text(encoding="utf-8")
        self.assertIn("edit: allow", hygiene_text)
        self.assertIn("task: deny", hygiene_text)
        self.assertIn("Do not invent scope", hygiene_text)
        self.assertNotIn("{env:", hygiene_text, "unsubstituted placeholder in hygiene")


    def test_opencode_global_installs_no_ship_artifact(self) -> None:
        """A global install deploys no retired ``/opsx-ship`` command or agent."""
        _run_installer(_OPENCODE_INSTALLER, Path(self.home.name), self.env)
        config = Path(self.home.name) / ".config" / "opencode"
        self.assertFalse((config / "commands" / "opsx-ship.md").exists())
        self.assertFalse((config / "agents" / "opsx-ship.md").exists())
        remaining = [
            path
            for path in config.rglob("*opsx-ship*")
            if path.name == "opsx-ship" or path.name.startswith("opsx-ship.")
        ]
        self.assertEqual(remaining, [], "no opsx-ship file may remain under the client config root")

    def test_opencode_reinstall_removes_stale_ship_command_and_agent(self) -> None:
        """A reinstall removes a previously installed ship command and agent."""
        home = Path(self.home.name)
        config = home / ".config" / "opencode"
        for directory in (config / "commands", config / "agents"):
            directory.mkdir(parents=True, exist_ok=True)
            (directory / "opsx-ship.md").write_text("stale ship surface\n", encoding="utf-8")

        _run_installer(_OPENCODE_INSTALLER, home, self.env)

        self.assertFalse((config / "commands" / "opsx-ship.md").exists())
        self.assertFalse((config / "agents" / "opsx-ship.md").exists())
        remaining = [
            path
            for path in config.rglob("*opsx-ship*")
            if path.name == "opsx-ship" or path.name.startswith("opsx-ship.")
        ]
        self.assertEqual(remaining, [], "no opsx-ship file may remain under the client config root")

    def test_claude_reinstall_removes_stale_ship_skill(self) -> None:
        """A reinstall removes a previously installed Claude Code ship skill."""
        home = Path(self.home.name)
        skill_dir = home / ".claude" / "skills" / "opsx-ship"
        skill_dir.mkdir(parents=True)
        (skill_dir / "SKILL.md").write_text("stale ship skill\n", encoding="utf-8")

        _run_installer(_CLAUDE_INSTALLER, home, self.env)

        self.assertFalse(skill_dir.exists(), "stale opsx-ship skill must be removed")
        self.assertTrue(
            (home / ".claude" / "skills" / "opsx-plan" / "SKILL.md").is_file(),
            "supported opsx-plan skill must survive",
        )

    def test_codex_reinstall_removes_stale_ship_skill(self) -> None:
        """A reinstall removes a previously installed Codex CLI ship skill."""
        home = Path(self.home.name)
        skill_dir = home / ".agents" / "skills" / "opsx-ship"
        skill_dir.mkdir(parents=True)
        (skill_dir / "SKILL.md").write_text("stale ship skill\n", encoding="utf-8")

        _run_installer(_CODEX_INSTALLER, home, self.env)

        self.assertFalse(skill_dir.exists(), "stale opsx-ship skill must be removed")

    def test_opencode_project_reinstall_removes_stale_ship_command_and_agent(self) -> None:
        """A project-mode install removes stale ship assets from the project tree.

        The delta spec requires the removal for every supported installer run
        *globally or into a project*. ``install_project`` reaches the cleanup
        through the same ``install_commands`` / ``install_agents`` helpers as
        ``install_global``; this pins that routing so a regression that moved the
        cleanup into ``install_global`` alone cannot pass.
        """
        with tempfile.TemporaryDirectory() as project:
            root = Path(project)
            config = root / ".opencode"
            for directory in (config / "commands", config / "agents"):
                directory.mkdir(parents=True, exist_ok=True)
                (directory / "opsx-ship.md").write_text(
                    "stale ship surface\n", encoding="utf-8"
                )

            _run_installer_project(
                _OPENCODE_INSTALLER, root, Path(self.home.name), self.env
            )

            self.assertFalse(
                (config / "commands" / "opsx-ship.md").exists(),
                "stale opsx-ship command must be removed from the project tree",
            )
            self.assertFalse(
                (config / "agents" / "opsx-ship.md").exists(),
                "stale opsx-ship agent must be removed from the project tree",
            )
            remaining = [
                path
                for path in config.rglob("*opsx-ship*")
                if path.name == "opsx-ship" or path.name.startswith("opsx-ship.")
            ]
            self.assertEqual(
                remaining, [], "no opsx-ship file may remain under the project config root"
            )

            # Removal must not break the supported project surfaces.
            self.assertTrue(
                (config / "commands" / "opsx-plan.md").is_file(),
                "project opsx-plan command must still be installed",
            )
            self.assertTrue(
                (config / "agents" / "opsx-implementer.md").is_file(),
                "project facilitator agent must still be installed",
            )
            self.assertTrue(
                (config / "opsx-controller" / "plan-authoring.md").is_file(),
                "project plan-authoring reference must still be installed",
            )

    def test_claude_project_reinstall_removes_stale_ship_skill(self) -> None:
        """A project-mode Claude Code install removes a stale ship skill."""
        with tempfile.TemporaryDirectory() as project:
            root = Path(project)
            skill_dir = root / ".claude" / "skills" / "opsx-ship"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text("stale ship skill\n", encoding="utf-8")

            _run_installer_project(
                _CLAUDE_INSTALLER, root, Path(self.home.name), self.env
            )

            self.assertFalse(
                skill_dir.exists(),
                "stale opsx-ship skill must be removed from the project tree",
            )
            self.assertTrue(
                (root / ".claude" / "skills" / "opsx-plan" / "SKILL.md").is_file(),
                "supported opsx-plan project skill must survive",
            )
            self.assertTrue(
                (root / ".claude" / "opsx-controller" / "plan-authoring.md").is_file(),
                "project plan-authoring reference must still be installed",
            )

    def test_codex_project_reinstall_removes_stale_ship_skill(self) -> None:
        """A project-mode Codex CLI install removes a stale ship skill.

        No ``--plugin`` variant exists here: ``install_project`` never calls
        ``install_plugin``, so a project install has no bundle regeneration to
        exercise.
        """
        with tempfile.TemporaryDirectory() as project:
            root = Path(project)
            skill_dir = root / ".agents" / "skills" / "opsx-ship"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text("stale ship skill\n", encoding="utf-8")

            _run_installer_project(
                _CODEX_INSTALLER, root, Path(self.home.name), self.env
            )

            self.assertFalse(
                skill_dir.exists(),
                "stale opsx-ship skill must be removed from the project tree",
            )
            self.assertTrue(
                (root / ".agents" / "skills" / "opsx-plan" / "SKILL.md").is_file(),
                "supported opsx-plan project skill must survive",
            )
            self.assertTrue(
                (root / ".codex" / "opsx-controller" / "plan-authoring.md").is_file(),
                "project plan-authoring reference must still be installed",
            )

    def test_codex_plugin_regeneration_removes_stale_ship_skill(self) -> None:
        """A seeded bundle ship skill must not survive ``--plugin`` regeneration.

        The installer is run against a throwaway copy of the adapter tree, so the
        repository's own ``plugin/skills`` is never written by this test.
        """
        real_bundle = _CODEX_INSTALLER.parent / "plugin"
        real_before = _bundle_snapshot(real_bundle)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            adapter = root / "adapters" / "codex-cli"
            shutil.copytree(
                _CODEX_INSTALLER.parent,
                adapter,
                ignore=shutil.ignore_patterns("plugin"),
            )
            (root / "lib").mkdir()
            shutil.copy2(_REPO / "lib" / "install-common.sh", root / "lib" / "install-common.sh")
            shutil.copytree(_REPO / "skills", root / "skills")
            shutil.copytree(_REPO / "core", root / "core", dirs_exist_ok=True)

            (adapter / "plugin" / "skills" / "opsx-ship").mkdir(parents=True)
            (adapter / "plugin" / "skills" / "opsx-ship" / "SKILL.md").write_text(
                "seeded stale bundle skill\n", encoding="utf-8"
            )

            subprocess.run(
                ["bash", str(adapter / "install.sh"), "--plugin"],
                cwd=_REPO,
                env={**_clean_environ(), **self.env},
                check=True,
                capture_output=True,
                text=True,
            )

            self.assertFalse(
                (adapter / "plugin" / "skills" / "opsx-ship").exists(),
                "regeneration must remove a stale bundled ship skill",
            )
            actual = {
                path.name
                for path in (adapter / "plugin" / "skills").iterdir()
                if path.is_dir()
            }
            expected = {"opsx-plan", "opsx-controller"}
            self.assertEqual(actual, expected, "bundle must contain the retained authoring skills")
            self.assertTrue(
                {"opsx-plan-manifest", "opsx-plan-ops", "opsx-supervision"}.isdisjoint(actual),
                "retired skills must not be included in the plugin bundle",
            )

        self.assertFalse(
            (_CODEX_INSTALLER.parent / "plugin" / "skills" / "opsx-ship").exists(),
            "the test must not create a ship skill in the repository bundle",
        )
        self.assertEqual(
            _bundle_snapshot(real_bundle),
            real_before,
            "--plugin must be exercised on the copy, never on the repository bundle",
        )


class ModelConfigurationWiringTests(unittest.TestCase):
    """The installers resolve models through the non-runner entry point.

    These regressions are shaped around the precedence ladder as it really is:
    a configuration file value outranks the ambient ``OPSX_*_MODEL`` /
    ``OPSX_*_VARIANT`` variable for the same role, and a first run with no file
    **seeds** the file from the environment. A file, once seeded, is the
    authority — so changing an installed role after the first run means editing
    ``models.toml``, while a role or variant that no file entry supplies comes
    from the environment.

    Each test uses a temporary ``HOME`` and a temporary working directory, so no
    test reads or writes the real user configuration and a developer's own
    ``.opsx-plan/models.toml`` cannot take precedence over the fixture.
    """

    ROLES = ("controller", "implementer", "reviewer", "archiver")

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.cwd = self.root / "cwd"
        self.cwd.mkdir()

    # -- paths and environment ----------------------------------------------

    def models_path(self) -> Path:
        return self.home / ".config" / "opsx-controller" / "models.toml"

    def agents_dir(self) -> Path:
        return self.home / ".config" / "opencode" / "agents"

    def agent_frontmatter(self, name: str) -> dict[str, str]:
        path = self.agents_dir() / (name + ".md")
        values = {}
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("model:"):
                values["model"] = line.split(":", 1)[1].strip().strip('"')
            elif line.startswith("variant:"):
                values["variant"] = line.split(":", 1)[1].strip().strip('"')
            if len(values) == 2:
                break
        return values

    def env(self, **overrides: str) -> dict[str, str]:
        """A clean installer environment: inherited ``OPSX_*`` removed."""
        base = {
            key: value
            for key, value in os.environ.items()
            if not key.startswith("OPSX_")
        }
        base["HOME"] = str(self.home)
        base.update(overrides)
        return base

    def model_env(self, **overrides: str) -> dict[str, str]:
        seeded = {
            "OPSX_CONTROLLER_MODEL": "test-provider/test-controller",
            "OPSX_IMPLEMENTER_MODEL": "test-provider/test-implementer",
            "OPSX_REVIEWER_MODEL": "test-provider/test-reviewer",
            "OPSX_ARCHIVER_MODEL": "test-provider/test-archiver",
        }
        seeded.update(overrides)
        return self.env(**seeded)

    def install(self, env: dict[str, str]) -> subprocess.CompletedProcess:
        """Run the OpenCode global installer from a neutral working directory."""
        return subprocess.run(
            ["bash", str(_OPENCODE_INSTALLER), "--global"],
            cwd=str(self.cwd),
            env=env,
            capture_output=True,
            text=True,
        )

    def install_ok(self, env: dict[str, str]) -> subprocess.CompletedProcess:
        proc = self.install(env)
        self.assertEqual(
            proc.returncode,
            0,
            "installer failed\nstdout:\n%s\nstderr:\n%s" % (proc.stdout, proc.stderr),
        )
        return proc

    # -- manifests -----------------------------------------------------------

    @staticmethod
    def manifest(root: Path) -> dict[str, tuple]:
        entries = {}
        for path in sorted(root.rglob("*")):
            rel = str(path.relative_to(root))
            if path.is_dir():
                entries[rel] = ("dir",)
            elif path.is_file():
                entries[rel] = (
                    "file",
                    path.stat().st_size,
                    path.stat().st_mtime_ns,
                    hashlib.sha256(path.read_bytes()).hexdigest(),
                )
            else:
                entries[rel] = ("other",)
        return entries

    def write_models(self, text: str) -> Path:
        path = self.models_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    FOUR_ROLE_DEFAULTS = (
        "[defaults]\n"
        'controller = "test-provider/test-controller"\n'
        'implementer = "test-provider/test-implementer"\n'
        'reviewer = "test-provider/test-reviewer"\n'
        'archiver = "test-provider/test-archiver"\n'
    )

    def seeded_roles(self) -> set[str]:
        import tomllib

        data = tomllib.loads(self.models_path().read_text(encoding="utf-8"))
        self.assertEqual(sorted(data), ["defaults"])
        return set(data["defaults"])

    # -- 3.2 -----------------------------------------------------------------

    def test_first_run_with_no_configuration_seeds_and_resolves(self) -> None:
        """A first install with no configuration file seeds the four base roles.

        The follow-up resolution for any later run comes from this seeded file,
        not from the environment: once the file exists it outranks
        ``OPSX_<ROLE>_MODEL`` for every role it defines.
        """
        env = self.model_env(OPSX_REVIEWER_VARIANT="high")
        before = self.manifest(self.home)
        proc = self.install_ok(env)

        self.assertTrue(self.models_path().is_file(), "user-global file was not seeded")
        self.assertEqual(
            self.seeded_roles(),
            {"controller", "implementer", "reviewer", "archiver", "reviewer_variant"},
            "the seed carries exactly the four required roles plus the supplied variant",
        )
        after = self.manifest(self.home)
        added = set(after) - set(before)
        configuration_paths = {
            path
            for path in added
            if "models.toml" in path
        }
        self.assertEqual(
            configuration_paths,
            {".config/opsx-controller/models.toml"},
            "the seeded file is the only new configuration path",
        )
        self.assertFalse(
            (self.home / ".opsx-plan" / "models.toml").exists(),
            "a global install must not create a repository-local configuration",
        )
        reviewer = self.agent_frontmatter("opsx-review")
        self.assertEqual(reviewer["model"], "test-provider/test-reviewer")
        self.assertEqual(reviewer["variant"], "high")
        self.assertIn("seeded %s" % self.models_path(), proc.stderr)

    # -- 3.3 -----------------------------------------------------------------

    def test_configuration_change_flows_through_to_the_rendered_agent(self) -> None:
        """Editing the configuration file changes the rendered agent model and
        variant even while the environment still carries the seeded values.

        Only the configuration-file-outranks-the-environment ladder makes this
        possible, and that is the ladder the entry point reuses.
        """
        env = self.model_env(OPSX_REVIEWER_VARIANT="high")
        self.install_ok(env)

        starting = self.agent_frontmatter("opsx-review")
        self.assertEqual(starting["model"], "test-provider/test-reviewer")
        self.assertEqual(starting["variant"], "high", "the starting point is the seeded value")
        others_before = {
            name: self.agent_frontmatter(name)
            for name in ("opsx-implementer", "opsx-archiver", "opsx-orchestrator")
        }

        self.write_models(
            self.FOUR_ROLE_DEFAULTS
            + '\n[adapters.opencode]\n'
            'reviewer = "test-provider/test-reviewer-edited"\n'
            'reviewer_variant = "minimal"\n'
        )

        self.install_ok(env)

        edited = self.agent_frontmatter("opsx-review")
        self.assertEqual(
            edited["model"],
            "test-provider/test-reviewer-edited",
            "the configuration file must outrank the seeded environment value",
        )
        self.assertEqual(edited["variant"], "minimal")
        for name, before in others_before.items():
            self.assertEqual(
                self.agent_frontmatter(name),
                before,
                "a reviewer-only edit must not change %s" % name,
            )

    def test_unconfigured_reviewer_uses_canonical_high_default(self) -> None:
        """With no variant in the file or environment, the built-in reviewer
        default is the canonical ``high`` label rather than a provider-specific
        label such as ``xhigh``.

        A default outside the selected model's variant vocabulary makes the
        installed reviewer fail at session start (for example a model whose
        variants are only low/high/max). The other roles still default to
        ``high``.
        """
        self.write_models(self.FOUR_ROLE_DEFAULTS)
        proc = self.install_ok(self.model_env())

        reviewer = self.agent_frontmatter("opsx-review")
        self.assertEqual(reviewer["variant"], "high")
        for name in (
            "opsx-implementer",
            "opsx-archiver",
            "opsx-orchestrator",
            "opsx-integration-auditor",
            "opsx-change-writer",
            "opsx-repo-hygiene",
            "opsx-split-materializer",
        ):
            with self.subTest(agent=name):
                self.assertEqual(self.agent_frontmatter(name)["variant"], "high")
        self.assertNotIn("variant '", proc.stderr)

    # -- 3.4 -----------------------------------------------------------------

    def test_environment_supplies_a_variant_when_no_file_entry_exists(self) -> None:
        """With a four-role file carrying no variant keys, the ambient
        ``OPSX_REVIEWER_VARIANT`` wins for the variant while the file still wins
        for the model — and no seeding can occur because a file is present."""
        path = self.write_models(self.FOUR_ROLE_DEFAULTS)
        before_bytes = path.read_bytes()
        before_mtime = path.stat().st_mtime_ns

        env = self.model_env(
            OPSX_REVIEWER_VARIANT="high",
            OPSX_REVIEWER_MODEL="test-provider/test-reviewer-from-env",
        )
        proc = self.install_ok(env)

        reviewer = self.agent_frontmatter("opsx-review")
        self.assertEqual(
            reviewer["model"],
            "test-provider/test-reviewer",
            "a present file outranks the ambient model variable",
        )
        self.assertEqual(
            reviewer["variant"],
            "high",
            "with no file entry for the variant, the ladder reaches the environment",
        )
        self.assertNotIn("seeded", proc.stderr, "a present file means seeding cannot occur")
        self.assertEqual(path.read_bytes(), before_bytes, "an existing file is never rewritten")
        self.assertEqual(path.stat().st_mtime_ns, before_mtime)

    # -- 3.5 -----------------------------------------------------------------

    def test_failed_install_leaves_the_destination_tree_unchanged(self) -> None:
        """An incomplete existing configuration aborts before any install write.

        "Incomplete" is decided after the whole precedence ladder, not by
        inspecting one table, so reaching the fail-closed state requires the
        role to be absent from both the file and the environment. The assertion
        under test is the destination invariant: the manifest covers the whole
        install destination tree — every file and its mtime, not only the agent
        files — because "aborts before the first write" is the guarantee.
        """
        env = self.model_env()
        self.install_ok(env)

        destination = self.home / ".config" / "opencode"
        before = self.manifest(destination)
        path = self.write_models(
            "[defaults]\n"
            'controller = "test-provider/test-controller"\n'
            'implementer = "test-provider/test-implementer"\n'
            'reviewer = "test-provider/test-reviewer"\n'
        )
        bytes_before = path.read_bytes()

        second_env = {
            key: value
            for key, value in env.items()
            if key != "OPSX_ARCHIVER_MODEL"
        }
        proc = self.install(second_env)

        self.assertNotEqual(proc.returncode, 0, "an incomplete configuration must abort")
        self.assertIn("archiver", proc.stderr)
        self.assertIn(str(path), proc.stderr)
        self.assertEqual(path.read_bytes(), bytes_before, "the configuration file is untouched")
        self.assertEqual(
            self.manifest(destination),
            before,
            "every file and mtime in the destination tree must be identical",
        )

    # -- shell-quoting boundary ----------------------------------------------

    def test_resolved_values_are_inert_under_the_installers_eval(self) -> None:
        """The installer ``eval``s the entry point's stdout, so a resolved model
        value must never become shell text.

        This is the control at that boundary: the entry point quotes every value
        it prints, and a value containing command substitution, a command
        separator, or a backtick arrives as a literal string instead of running.
        """
        hostile = {
            "controller": "p/quote'$(touch INJECTED_CTRL)'",
            "implementer": "p/semi;touch INJECTED_IMPL",
            "reviewer": "p/back`touch INJECTED_REV`tick",
            "archiver": "p/plain",
        }
        self.write_models(
            "[defaults]\n"
            + "".join('%s = "%s"\n' % (role, value) for role, value in hostile.items())
        )
        proc = subprocess.run(
            [
                "bash",
                "-c",
                "set -euo pipefail\n"
                "source %s\n" % repr(str(_REPO / "lib" / "install-common.sh"))
                + "cd %s\n" % repr(str(self.cwd))
                + "load_model_env opencode\n"
                'printf "controller=<%s>\\n" "$OPSX_CONTROLLER_MODEL"\n'
                'printf "implementer=<%s>\\n" "$OPSX_IMPLEMENTER_MODEL"\n'
                'printf "reviewer=<%s>\\n" "$OPSX_REVIEWER_MODEL"\n',
            ],
            cwd=str(self.cwd),
            env=self.env(),
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        for role, value in hostile.items():
            if role == "archiver":
                continue
            self.assertIn(
                "%s=<%s>" % (role, value),
                proc.stdout,
                "the resolved value must arrive as an inert literal string",
            )
        for name in ("INJECTED_CTRL", "INJECTED_IMPL", "INJECTED_REV"):
            leftovers = [
                path
                for path in self.root.rglob(name)
                if path.exists()
            ]
            self.assertEqual(leftovers, [], "a resolved value executed shell text: %s" % name)

    # -- 3.6 -----------------------------------------------------------------

    def test_shipped_xhigh_variant_reaches_the_rendered_artifact(self) -> None:
        """An explicitly configured ``xhigh`` — absent from the advisory
        documented set — is baked verbatim and the advisory is non-fatal.

        This is advisory-only: the documented known set stays advisory, the
        built-in reviewer default is canonical ``high``, and no admission
        control is added for an explicitly configured label.
        """
        self.write_models(self.FOUR_ROLE_DEFAULTS)
        env = self.model_env(OPSX_REVIEWER_VARIANT="xhigh")

        proc = self.install_ok(env)

        reviewer = self.agent_frontmatter("opsx-review")
        self.assertEqual(
            reviewer["variant"],
            "xhigh",
            "the resolved label is baked verbatim, not replaced by the built-in default",
        )
        self.assertEqual(reviewer["model"], "test-provider/test-reviewer")
        self.assertIn(
            "reviewer: variant 'xhigh' is not one of the documented variant labels",
            proc.stderr,
        )
        variant_lines = [line for line in proc.stderr.splitlines() if "variant '" in line]
        self.assertEqual(
            variant_lines,
            ["reviewer: variant 'xhigh' is not one of the documented variant labels"],
            "exactly one advisory line, and no other variant diagnostic",
        )
        for marker in ("Could not resolve", "is unresolved", "error:"):
            self.assertNotIn(marker, proc.stderr, "the advisory must not fail the install")

        for name in ("opsx-implementer", "opsx-archiver", "opsx-orchestrator"):
            self.assertEqual(
                self.agent_frontmatter(name)["variant"],
                "high",
                "%s keeps its documented in-set variant" % name,
            )



class DshModeBundleInstallerTests(unittest.TestCase):
    """DSH deploys, renders, verifies, and retires the generated mode bundle."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.project = self.root / "project"
        self.project.mkdir()
        self.dsh_home = self.root / "dsh-home"
        (self.dsh_home / "profiles" / "default").mkdir(parents=True)
        (self.dsh_home / "profiles" / "default" / "package.json").write_text(
            '{"name":"profile-default"}\n', encoding="utf-8"
        )
        (self.dsh_home / "profiles" / "default" / "cordis.patch.yml").write_text(
            "[]\n", encoding="utf-8"
        )
        self.env = {
            **_model_env(),
            "HOME": str(self.home),
            "DSH_HOME": str(self.dsh_home),
        }

    @staticmethod
    def tree_manifest(root: Path):
        if not root.exists():
            return None
        return {
            path.relative_to(root).as_posix(): (
                "dir" if path.is_dir() else path.read_bytes()
            )
            for path in root.rglob("*")
        }

    def run_dsh(self, *args: str, env: dict[str, str | None] | None = None, cwd: Path | None = None):
        if cwd is None:
            cwd = self.root
        merged = {**_clean_environ(), **self.env}
        for key, value in (env or {}).items():
            if value is None:
                merged.pop(key, None)
            else:
                merged[key] = value
        return subprocess.run(
            ["bash", str(_DSH_INSTALLER), *args],
            cwd=cwd,
            env=merged,
            capture_output=True,
            text=True,
        )

    def write_user_models(self, text: str) -> Path:
        path = self.home / ".config" / "opsx-controller" / "models.toml"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def assert_bundle_installed(self, support: Path) -> None:
        self.assertEqual(
            (support / "README.md").read_bytes(),
            (_REPO / "adapters/dsh/support/opsx-controller-state-README.md").read_bytes(),
        )
        self.assertEqual(
            (support / "plan-authoring.md").read_bytes(),
            (_REPO / "core/plan-authoring.md").read_bytes(),
        )
        bundle = support / "opsx-modes"
        for path in (_REPO / "adapters/dsh/opsx-modes").rglob("*"):
            if not path.is_file():
                continue
            relative = path.relative_to(_REPO / "adapters/dsh/opsx-modes")
            target = bundle / relative
            with self.subTest(bundle_file=str(relative)):
                self.assertTrue(target.is_file(), f"missing {target}")
                if relative.as_posix() == "cordis.patch.yml":
                    patch = target.read_text(encoding="utf-8")
                    self.assertNotIn("{env:", patch)
                    # DSH sub-agents carry no baked model definitions.
                    self.assertNotIn("agentOptions", patch)
                else:
                    self.assertEqual(target.read_bytes(), path.read_bytes())

    def test_global_install_deploys_bundle_without_profile_writes(self) -> None:
        before_profiles = self.tree_manifest(self.dsh_home / "profiles")
        proc = self.run_dsh("--global")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        support = self.home / ".config/opsx-controller/dsh"
        self.assert_bundle_installed(support)
        self.assertIn(
            f"dsh plugin --profile <profile> add link:{support / 'opsx-modes'}",
            proc.stdout,
        )
        self.assertEqual(self.tree_manifest(self.dsh_home / "profiles"), before_profiles)
        self.assertFalse((self.home / ".local/bin/opsx-validate").exists())
        self.assertFalse(
            (self.home / ".local/lib/opsx-controller/plan_validator.py").exists()
        )
        for name in ("opsx-controller", "opsx-plan", "opsx-subagent-orchestration"):
            self.assertTrue(
                (self.dsh_home / "skills" / name / "SKILL.md").is_file(), name
            )

    def test_project_install_deploys_bundle_without_profile_writes(self) -> None:
        before_profiles = self.tree_manifest(self.dsh_home / "profiles")
        proc = self.run_dsh("--project", str(self.project))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        support = self.project / ".opsx-controller/dsh"
        self.assert_bundle_installed(support)
        self.assertIn(
            f"dsh plugin --profile <profile> add link:{support / 'opsx-modes'}",
            proc.stdout,
        )
        self.assertEqual(self.tree_manifest(self.dsh_home / "profiles"), before_profiles)
        self.assertFalse((self.project / ".opsx-controller/bin/opsx-validate").exists())
        self.assertFalse(
            (self.project / ".opsx-controller/lib/plan_validator.py").exists()
        )
        for name in ("opsx-controller", "opsx-plan", "opsx-subagent-orchestration"):
            self.assertTrue(
                (self.project / ".dsh" / "skills" / name / "SKILL.md").is_file(),
                name,
            )

    def test_adapters_dsh_models_are_not_baked_into_the_patch(self) -> None:
        # DSH sub-agents carry no model definitions: [adapters.dsh] role
        # models are ignored, and an incomplete table no longer gates the
        # install. Route omission defers to DSH's sub-agent assignment.
        self.write_user_models(
            "\n".join(
                (
                    "[adapters.dsh]",
                    'controller = "dsh-provider/dsh-controller"',
                    'implementer = "deepseek-v4-pro"',
                    "",
                )
            )
        )
        proc = self.run_dsh(
            "--global",
            env={
                "OPSX_CONTROLLER_MODEL": None,
                "OPSX_IMPLEMENTER_MODEL": None,
                "OPSX_REVIEWER_MODEL": None,
                "OPSX_ARCHIVER_MODEL": None,
            },
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        patch = (
            self.home / ".config/opsx-controller/dsh/opsx-modes/cordis.patch.yml"
        ).read_text(encoding="utf-8")
        self.assertNotIn("{env:", patch)
        self.assertNotIn("agentOptions", patch)
        self.assertNotIn("dsh-provider", patch)
        self.assertNotIn("deepseek-v4-pro", patch)

    def test_verify_succeeds_and_detects_missing_diverged_and_unrendered_files(self) -> None:
        self.assertEqual(self.run_dsh("--global").returncode, 0)
        support = self.home / ".config/opsx-controller/dsh"
        bundle = support / "opsx-modes"
        verify = self.run_dsh("--global", "--verify", env={})
        self.assertEqual(verify.returncode, 0, verify.stdout + verify.stderr)

        def assert_verify_fails(relative: str, mutate, expected: str) -> None:
            target = bundle / relative
            original = target.read_bytes()
            mutate(target)
            try:
                proc = self.run_dsh("--global", "--verify", env={})
            finally:
                target.write_bytes(original)
            self.assertNotEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn(expected, proc.stdout + proc.stderr)

        assert_verify_fails(
            "modes/opsx-review.md",
            lambda target: target.write_text(
                target.read_text(encoding="utf-8") + "\ndrift\n", encoding="utf-8"
            ),
            "content differs",
        )
        assert_verify_fails(
            "modes/opsx-explore.md",
            lambda target: target.unlink(),
            "opsx-explore.md",
        )
        assert_verify_fails(
            "package.json",
            lambda target: target.write_text(
                target.read_text(encoding="utf-8") + "\n", encoding="utf-8"
            ),
            "content differs",
        )
        assert_verify_fails(
            "cordis.patch.yml",
            lambda target: target.write_text(
                target.read_text(encoding="utf-8").replace(
                    "id: opsx-archiver", "id: opsx-archiver-missing", 1
                ),
                encoding="utf-8",
            ),
            "missing preset opsx-archiver",
        )
        assert_verify_fails(
            "cordis.patch.yml",
            lambda target: target.write_text(
                target.read_text(encoding="utf-8").replace(
                    "name: '@local/opsx-modes'",
                    'name: "{env:OPSX_REVIEWER_PROVIDER}"',
                    1,
                ),
                encoding="utf-8",
            ),
            "unresolved model placeholder",
        )

    def test_verify_and_dry_run_are_write_free_and_do_not_resolve_models(self) -> None:
        fresh_home = self.root / "fresh-home"
        fresh_home.mkdir()
        env = {
            "HOME": str(fresh_home),
            "DSH_HOME": str(self.dsh_home),
        }
        for args in (("--global", "--dry-run"), ("--global", "--verify")):
            with self.subTest(args=args):
                before = self.tree_manifest(fresh_home)
                proc = self.run_dsh(*args, env=env)
                self.assertEqual(self.tree_manifest(fresh_home), before)
                if "--dry-run" in args:
                    self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                    self.assertIn(
                        str(fresh_home / ".config/opsx-controller/dsh/opsx-modes"),
                        proc.stdout,
                    )
                else:
                    self.assertNotEqual(proc.returncode, 0)
                self.assertFalse(
                    (fresh_home / ".config/opsx-controller/models.toml").exists()
                )

    def test_retired_agents_are_attributed_per_file_and_bundle_is_retained(self) -> None:
        self.assertEqual(self.run_dsh("--global").returncode, 0)
        support = self.home / ".config/opsx-controller/dsh"
        agents = support / "agents"
        agents.mkdir()
        attributed = agents / "opsx-orchestrator.md"
        attributed.write_text(
            "<!-- Generated by scripts/generate-phase-agents.py from "
            "core/phase-agents/orchestrator.md; do not edit by hand. -->\n\n"
            "old role file\n",
            encoding="utf-8",
        )
        shim = agents / "opsx-dsh-worker"
        shim.write_text("legacy shim\n", encoding="utf-8")
        verify = self.run_dsh("--global", "--verify", env={})
        self.assertNotEqual(verify.returncode, 0, verify.stdout + verify.stderr)
        output = verify.stdout + verify.stderr
        self.assertIn(f"Verify: retired artifact present {attributed}", output)
        self.assertIn(f"Verify: unattributable, kept {shim}", output)
        self.assertTrue(shim.exists())
        proc = self.run_dsh("--global")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        output = proc.stdout + proc.stderr
        self.assertFalse(attributed.exists())
        self.assertTrue(shim.exists())
        self.assertIn(f"Removed attributed: {attributed}", output)
        self.assertIn(f"Unattributed; keeping: {shim}", output)
        clean_verify = self.run_dsh("--global", "--verify", env={})
        self.assertEqual(clean_verify.returncode, 0, clean_verify.stdout + clean_verify.stderr)
        self.assertIn(
            f"Verify: unattributable, kept {shim}",
            clean_verify.stdout + clean_verify.stderr,
        )
        for path in (
            "opsx-modes/package.json",
            "opsx-modes/cordis.patch.yml",
            "opsx-modes/index.js",
            "opsx-modes/README.md",
            "opsx-modes/modes/opsx-orchestrator.md",
        ):
            self.assertTrue((support / path).is_file(), path)

    def write_profile(self, name: str) -> Path:
        directory = self.dsh_home / "profiles" / name
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "package.json").write_text(
            json.dumps(
                {
                    "name": f"dsh-profile-{name}",
                    "dependencies": {},
                    "dsh": {"profile": {"bundles": ["@deepseek-ai/dsh-base"]}},
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        return directory

    def fake_dsh(self) -> tuple[Path, Path]:
        bin_dir = self.root / "fake-bin"
        bin_dir.mkdir(exist_ok=True)
        log = self.root / "fake-dsh.log"
        script = bin_dir / "dsh"
        script.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, sys\n"
            "args = sys.argv[1:]\n"
            "with open(os.environ['FAKE_DSH_LOG'], 'a', encoding='utf-8') as handle:\n"
            "    handle.write(' '.join(args) + '\\n')\n"
            "if not args or args[0] != 'plugin':\n"
            "    sys.exit(2)\n"
            "args = args[1:]\n"
            "if len(args) != 4 or args[0] != '--profile' or args[2] != 'add':\n"
            "    sys.exit(3)\n"
            "profile, spec = args[1], args[3]\n"
            "profile_dir = os.path.join(os.environ['DSH_HOME'], 'profiles', profile)\n"
            "manifest_path = os.path.join(profile_dir, 'package.json')\n"
            "with open(manifest_path, encoding='utf-8') as handle:\n"
            "    manifest = json.load(handle)\n"
            "manifest.setdefault('dependencies', {})['@local/opsx-modes'] = spec\n"
            "bundles = manifest.setdefault('dsh', {}).setdefault('profile', {}).setdefault('bundles', [])\n"
            "if '@local/opsx-modes' not in bundles:\n"
            "    bundles.append('@local/opsx-modes')\n"
            "with open(manifest_path, 'w', encoding='utf-8') as handle:\n"
            "    json.dump(manifest, handle, indent=2)\n"
            "    handle.write('\\n')\n"
            "path = spec.split(':', 1)[1] if spec.startswith(('link:', 'file:')) else spec\n"
            "target = os.path.join(profile_dir, 'node_modules', '@local')\n"
            "os.makedirs(target, exist_ok=True)\n"
            "link = os.path.join(target, 'opsx-modes')\n"
            "if os.path.lexists(link):\n"
            "    os.remove(link)\n"
            "os.symlink(path, link)\n",
            encoding="utf-8",
        )
        script.chmod(0o755)
        return bin_dir, log

    @staticmethod
    def fake_env(bin_dir: Path, log: Path) -> dict[str, str]:
        return {
            "PATH": f"{bin_dir}{os.pathsep}{os.environ.get('PATH', '')}",
            "FAKE_DSH_LOG": str(log),
        }

    def test_global_install_auto_activates_single_profile_and_verify_checks_it(self) -> None:
        profile = self.write_profile("work")
        bin_dir, log = self.fake_dsh()
        env = self.fake_env(bin_dir, log)
        proc = self.run_dsh("--global", env=env)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        support = self.home / ".config/opsx-controller/dsh"
        bundle = support / "opsx-modes"
        self.assertTrue(log.exists())
        self.assertIn(
            f"plugin --profile work add link:{bundle}",
            log.read_text(encoding="utf-8"),
        )
        manifest = json.loads((profile / "package.json").read_text(encoding="utf-8"))
        self.assertEqual(
            manifest["dependencies"]["@local/opsx-modes"], f"link:{bundle}"
        )
        self.assertIn("@local/opsx-modes", manifest["dsh"]["profile"]["bundles"])
        self.assertTrue(
            (profile / "node_modules" / "@local" / "opsx-modes" / "package.json").is_file()
        )
        verify = self.run_dsh("--global", "--verify", env=env)
        self.assertEqual(verify.returncode, 0, verify.stdout + verify.stderr)

        manifest["dsh"]["profile"]["bundles"].remove("@local/opsx-modes")
        (profile / "package.json").write_text(json.dumps(manifest), encoding="utf-8")
        verify = self.run_dsh("--global", "--verify", env=env)
        self.assertNotEqual(verify.returncode, 0, verify.stdout + verify.stderr)
        self.assertIn(
            "does not select @local/opsx-modes", verify.stdout + verify.stderr
        )

        manifest["dsh"]["profile"]["bundles"].append("@local/opsx-modes")
        (profile / "package.json").write_text(json.dumps(manifest), encoding="utf-8")
        skill = self.dsh_home / "skills" / "opsx-plan" / "SKILL.md"
        skill.write_text(skill.read_text(encoding="utf-8") + "\ndrift\n", encoding="utf-8")
        verify = self.run_dsh("--global", "--verify", env=env)
        self.assertNotEqual(verify.returncode, 0, verify.stdout + verify.stderr)
        self.assertIn(f"Verify: content differs {skill}", verify.stdout + verify.stderr)

        skill.unlink()
        verify = self.run_dsh("--global", "--verify", env=env)
        self.assertNotEqual(verify.returncode, 0, verify.stdout + verify.stderr)
        self.assertIn(f"Verify: MISSING {skill}", verify.stdout + verify.stderr)

        manifest["dependencies"].pop("@local/opsx-modes")
        (profile / "package.json").write_text(json.dumps(manifest), encoding="utf-8")
        verify = self.run_dsh("--global", "--verify", env=env)
        self.assertNotEqual(verify.returncode, 0, verify.stdout + verify.stderr)
        self.assertIn(
            "not active: missing dependency @local/opsx-modes",
            verify.stdout + verify.stderr,
        )

    def test_multiple_profiles_fail_closed_and_env_selects_one(self) -> None:
        one = self.write_profile("one")
        two = self.write_profile("two")
        bin_dir, log = self.fake_dsh()
        env = self.fake_env(bin_dir, log)
        before = self.tree_manifest(self.dsh_home / "profiles")
        proc = self.run_dsh("--global", env=env)
        self.assertNotEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        output = proc.stdout + proc.stderr
        self.assertIn("multiple initialized DSH profiles", output)
        self.assertIn("one", output)
        self.assertIn("two", output)
        self.assertEqual(self.tree_manifest(self.dsh_home / "profiles"), before)
        self.assertFalse((self.home / ".config/opsx-controller/dsh").exists())
        self.assertFalse(log.exists())

        proc = self.run_dsh("--global", env={**env, "DSH_PROFILE": "two"})
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("--profile two", log.read_text(encoding="utf-8"))
        manifest_one = json.loads((one / "package.json").read_text(encoding="utf-8"))
        manifest_two = json.loads((two / "package.json").read_text(encoding="utf-8"))
        self.assertNotIn("@local/opsx-modes", manifest_one["dependencies"])
        self.assertIn("@local/opsx-modes", manifest_two["dependencies"])

    def test_project_install_defers_activation_and_explicit_profile_activates(self) -> None:
        profile = self.write_profile("work")
        bin_dir, log = self.fake_dsh()
        env = self.fake_env(bin_dir, log)
        proc = self.run_dsh("--project", str(self.project), env=env)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertFalse(log.exists())
        self.assertIn("Activate the mode bundle with", proc.stdout)
        project_bundle = self.project / ".opsx-controller/dsh/opsx-modes"
        verify = self.run_dsh("--project", str(self.project), "--verify", env=env)
        self.assertEqual(verify.returncode, 0, verify.stdout + verify.stderr)

        proc = self.run_dsh("--project", str(self.project), "--profile", "work", env=env)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn(
            f"plugin --profile work add link:{project_bundle}",
            log.read_text(encoding="utf-8"),
        )
        manifest = json.loads((profile / "package.json").read_text(encoding="utf-8"))
        self.assertEqual(
            manifest["dependencies"]["@local/opsx-modes"], f"link:{project_bundle}"
        )
        verify = self.run_dsh(
            "--project", str(self.project), "--profile", "work", "--verify", env=env
        )
        self.assertEqual(verify.returncode, 0, verify.stdout + verify.stderr)

        self.assertEqual(self.run_dsh("--global", "--no-activate", env=env).returncode, 0)
        mismatch = self.run_dsh(
            "--global", "--verify", env={**env, "DSH_PROFILE": "work"}
        )
        self.assertNotEqual(mismatch.returncode, 0, mismatch.stdout + mismatch.stderr)
        self.assertIn("links", mismatch.stdout + mismatch.stderr)

    def test_missing_dsh_or_profile_fails_before_writing_and_no_activate_skips(self) -> None:
        self.write_profile("work")
        path_without_dsh = os.pathsep.join(
            part
            for part in os.environ.get("PATH", "").split(os.pathsep)
            if part and not (Path(part) / "dsh").exists()
        )
        env_without_dsh = {"PATH": path_without_dsh}
        proc = self.run_dsh("--global", env=env_without_dsh)
        self.assertNotEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("was not found on PATH", proc.stdout + proc.stderr)
        support = self.home / ".config/opsx-controller/dsh"
        self.assertFalse(support.exists())
        self.assertFalse((self.dsh_home / "skills").exists())

        proc = self.run_dsh("--global", "--no-activate", env=env_without_dsh)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertTrue((support / "opsx-modes" / "package.json").is_file())
        self.assertTrue((self.dsh_home / "skills" / "opsx-plan" / "SKILL.md").is_file())

        fresh_home = self.root / "fresh-home"
        fresh_home.mkdir()
        bin_dir, log = self.fake_dsh()
        env = {**self.fake_env(bin_dir, log), "HOME": str(fresh_home)}
        proc = self.run_dsh("--global", "--profile", "missing", env=env)
        self.assertNotEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("does not exist", proc.stdout + proc.stderr)
        self.assertFalse((fresh_home / ".config/opsx-controller/dsh").exists())
        self.assertFalse(log.exists())

    def test_dry_run_reports_activation_without_calling_dsh(self) -> None:
        self.write_profile("work")
        bin_dir, log = self.fake_dsh()
        env = self.fake_env(bin_dir, log)
        proc = self.run_dsh("--global", "--dry-run", env=env)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("Would activate DSH profile: work", proc.stdout)
        self.assertFalse(log.exists())
        self.assertFalse((self.home / ".config/opsx-controller/dsh").exists())
        proc = self.run_dsh("--global", "--dry-run", "--no-activate", env=env)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("Would not activate a DSH profile: --no-activate", proc.stdout)

    def _start_sleeping_host(self, profile: str) -> subprocess.Popen:
        fake = self.root / "fake-live-dsh"
        fake.mkdir(exist_ok=True)
        script = fake / "dsh"
        script.write_text("import time\ntime.sleep(120)\n", encoding="utf-8")
        env = {**_clean_environ(), **self.env, "DSH_HOME": str(self.dsh_home)}
        host = subprocess.Popen(
            [sys.executable, str(script), profile],
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        self.addCleanup(self._stop_host, host)
        return host

    @staticmethod
    def _stop_host(host: subprocess.Popen) -> None:
        if host.poll() is None:
            host.kill()
        try:
            host.wait(timeout=5)
        except subprocess.TimeoutExpired:
            pass

    def test_verify_reports_a_running_host_that_predates_the_bundle(self) -> None:
        self.write_profile("work")
        bin_dir, log = self.fake_dsh()
        env = self.fake_env(bin_dir, log)
        installed = self.run_dsh("--global", env=env)
        self.assertEqual(installed.returncode, 0, installed.stdout + installed.stderr)
        bundle = self.home / ".config/opsx-controller/dsh/opsx-modes"
        host = self._start_sleeping_host("work")
        time.sleep(2.1)
        # Simulate the bundle being reinstalled after the host started.
        future = time.time() + 10
        for path in bundle.rglob("*"):
            if path.is_file():
                os.utime(path, (future, future))
        verify = self.run_dsh("--global", "--profile", "work", "--verify", env=env)
        self.assertNotEqual(verify.returncode, 0, verify.stdout + verify.stderr)
        output = verify.stdout + verify.stderr
        self.assertIn("Verify: restart required:", output)
        self.assertIn(f"PID {host.pid}", output)
        self.assertIn("preset rows reload live", output)
        self.assertIn("start a new OPSX Orchestrator session", output)
        # A dry run previews the same condition without writing.
        preview = self.run_dsh("--global", "--profile", "work", "--dry-run", env=env)
        self.assertEqual(preview.returncode, 0, preview.stdout + preview.stderr)
        self.assertIn("Would require restart:", preview.stdout + preview.stderr)
        # A host that started after the bundle's last change is not stale.
        for path in bundle.rglob("*"):
            if path.is_file():
                os.utime(path, (time.time() - 60, time.time() - 60))
        fresh_verify = self.run_dsh("--global", "--profile", "work", "--verify", env=env)
        self.assertEqual(fresh_verify.returncode, 0, fresh_verify.stdout + fresh_verify.stderr)

    def test_install_warns_when_a_running_host_predates_the_bundle(self) -> None:
        self.write_profile("work")
        bin_dir, log = self.fake_dsh()
        env = self.fake_env(bin_dir, log)
        host = self._start_sleeping_host("work")
        time.sleep(2.1)
        proc = self.run_dsh("--global", env=env)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        output = proc.stdout + proc.stderr
        self.assertIn("Restart required:", output)
        self.assertIn(f"PID {host.pid}", output)
        self.assertIn("profile work", output)

    def test_reinstall_identical_bundle_does_not_demand_a_restart(self) -> None:
        self.write_profile("work")
        bin_dir, log = self.fake_dsh()
        env = self.fake_env(bin_dir, log)
        self.assertEqual(self.run_dsh("--global", env=env).returncode, 0)
        bundle = self.home / ".config/opsx-controller/dsh/opsx-modes"
        before = {path: path.stat().st_mtime_ns for path in bundle.rglob("*") if path.is_file()}
        host = self._start_sleeping_host("work")
        time.sleep(1.1)
        proc = self.run_dsh("--global", env=env)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertNotIn("Restart required:", proc.stdout + proc.stderr)
        after = {path: path.stat().st_mtime_ns for path in bundle.rglob("*") if path.is_file()}
        self.assertEqual(before, after, "byte-identical bundle files must keep their mtimes")
        verify = self.run_dsh("--global", "--profile", "work", "--verify", env=env)
        self.assertEqual(verify.returncode, 0, verify.stdout + verify.stderr)
        self.assertNotIn("restart required", verify.stdout + verify.stderr)
        self.assertIsNotNone(host)

    def test_verify_detects_stale_or_duplicate_bundle_links(self) -> None:
        profile = self.write_profile("work")
        bin_dir, log = self.fake_dsh()
        env = self.fake_env(bin_dir, log)
        self.assertEqual(self.run_dsh("--global", env=env).returncode, 0)
        bundle = self.home / ".config/opsx-controller/dsh/opsx-modes"
        old = self.root / "old-opsx-modes"
        old.mkdir()
        (old / "package.json").write_text('{"name":"@local/opsx-modes"}\n', encoding="utf-8")
        stray = self.root / "other-profile"
        (stray / "node_modules" / "@local").mkdir(parents=True)
        (stray / "package.json").write_text(
            json.dumps({"name": "dsh-profile-other", "dependencies": {}}),
            encoding="utf-8",
        )
        link = stray / "node_modules" / "@local" / "opsx-modes"
        link.symlink_to(bundle)
        shadow = self.dsh_home / "profiles" / "other"
        shadow.mkdir()
        (shadow / "package.json").write_text((stray / "package.json").read_text(), encoding="utf-8")
        (shadow / "node_modules").mkdir()
        (shadow / "node_modules" / "@local").mkdir()
        shadow_link = shadow / "node_modules" / "@local" / "opsx-modes"
        shadow_link.symlink_to(old)
        verify = self.run_dsh("--global", "--profile", "work", "--verify", env=env)
        self.assertNotEqual(verify.returncode, 0, verify.stdout + verify.stderr)
        output = verify.stdout + verify.stderr
        self.assertIn("DSH profile other has an unreferenced bundle link", output)

        # Same shape but the profile records a dependency pointing at the copy.
        (shadow / "package.json").write_text(
            json.dumps(
                {
                    "name": "dsh-profile-other",
                    "dependencies": {"@local/opsx-modes": f"link:{old}"},
                    "dsh": {"profile": {"bundles": ["@deepseek-ai/dsh-base"]}},
                }
            ),
            encoding="utf-8",
        )
        verify = self.run_dsh("--global", "--profile", "work", "--verify", env=env)
        self.assertNotEqual(verify.returncode, 0, verify.stdout + verify.stderr)
        output = verify.stdout + verify.stderr
        self.assertIn(f"DSH profile other resolves @local/opsx-modes to {old.resolve()}", output)
        self.assertIn(f"expected {bundle.resolve()}", output)

        # Install warns about the same mismatched profile without failing.
        proc = self.run_dsh("--global", "--profile", "work", env=env)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("Warning: DSH profile other resolves @local/opsx-modes", proc.stdout + proc.stderr)

        # A manifest that links the right bundle but keeps an installed copy at
        # node_modules/@local/opsx-modes is a second stale-module hazard.
        work_link = profile / "node_modules" / "@local" / "opsx-modes"
        work_link.unlink()
        work_copy = profile / "node_modules" / "@local" / "opsx-modes"
        work_copy.mkdir()
        (work_copy / "package.json").write_text('{"name":"@local/opsx-modes"}\n', encoding="utf-8")
        verify = self.run_dsh("--global", "--profile", "work", "--verify", env=env)
        self.assertNotEqual(verify.returncode, 0, verify.stdout + verify.stderr)
        output = verify.stdout + verify.stderr
        self.assertIn(
            f"installed bundle resolves to {work_copy.resolve()} instead of {bundle.resolve()}",
            output,
        )
        # Restore the linked install for the mismatch warning check below.
        (work_copy / "package.json").unlink()
        work_copy.rmdir()
        work_link.symlink_to(bundle)

        # The manifest link correct but the installed entry still points at the
        # old copy: another profile whose running modules could come from a
        # stale location even though its manifest looks right.
        (shadow / "package.json").write_text(
            json.dumps(
                {
                    "name": "dsh-profile-other",
                    "dependencies": {"@local/opsx-modes": f"link:{bundle}"},
                    "dsh": {"profile": {"bundles": ["@deepseek-ai/dsh-base"]}},
                }
            ),
            encoding="utf-8",
        )
        other_link = shadow / "node_modules" / "@local" / "opsx-modes"
        other_link.unlink()
        other_link.symlink_to(old)
        verify = self.run_dsh("--global", "--profile", "work", "--verify", env=env)
        self.assertNotEqual(verify.returncode, 0, verify.stdout + verify.stderr)
        output = verify.stdout + verify.stderr
        self.assertIn(
            f"installed @local/opsx-modes resolves to {other_link.resolve()}, "
            f"expected {bundle.resolve()}",
            output,
        )

    def test_universal_installer_forwards_dsh_profile_and_no_activate(self) -> None:
        profile = self.write_profile("work")
        bin_dir, log = self.fake_dsh()
        env = {
            **_model_env(),
            "HOME": str(self.home),
            "DSH_HOME": str(self.dsh_home),
            **self.fake_env(bin_dir, log),
        }
        proc = _run_universal(
            self.home, env, "--global", "--only", "dsh", "--dsh-profile", "work"
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("--profile work", log.read_text(encoding="utf-8"))
        manifest = json.loads((profile / "package.json").read_text(encoding="utf-8"))
        self.assertIn("@local/opsx-modes", manifest["dependencies"])

        proc = _run_universal(
            self.home, env, "--global", "--only", "opencode", "--dsh-profile", "work"
        )
        self.assertNotEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("require the dsh adapter", proc.stdout + proc.stderr)

        log.unlink()
        proc = _run_universal(
            self.home, env, "--global", "--only", "dsh", "--no-activate"
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertFalse(log.exists())


if __name__ == "__main__":
    unittest.main()
