"""Tests for the non-runner model-configuration entry point.

``scripts/models_config.py`` is the module and ``scripts/opsx-models`` is its
thin executable shim; together they are the installer-facing replacement for
``opsx-plan models env`` / ``models init``. These tests cover the accepted
contract in ``design.md`` D3-D10:

* the five seeding/resolution states, including that an existing configuration
  is the authority and is never rewritten;
* the exit-code taxonomy — ``0`` resolved, ``1`` fail-closed configuration, ``2``
  usage/IO — so "fix the configuration" is distinguishable from "I could not be
  run as asked";
* identifier-syntax diagnostics per adapter and per violating role, reported and
  never fatal;
* advisory variant labels: ``xhigh`` resolves and is reported, an unknown label is
  reported, a non-string or whitespace-only variant is absent;
* an unreadable file, an unparseable file, and a TOML-valid but structurally
  wrong file, all failing closed through the configuration class;
* the seed write set and containment: exactly one file under a temporary
  ``HOME``, and nothing inside the repository under test;
* parity with ``lib.models.resolve`` and between the two invocation forms, plus a
  static containment scan of the module.

Every test runs the entry point as a subprocess with an explicit environment and
an explicit working directory, so no test reads or writes the real user
configuration and a developer's own ``.opsx-plan/models.toml`` cannot leak in.

The static containment scan in ``test_imports_are_an_allowlist`` reduces rather
than proves the absence of process launches: it reads the module's syntax tree,
so dynamic attribute construction would evade it. The parity test over both
invocation forms and the destination manifests in the installer suite are what
cover the behavioral half.
"""

from __future__ import annotations

import ast
import importlib.util
import os
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

_ROOT = Path(__file__).resolve().parents[2]
_MODULE_PATH = _ROOT / "scripts" / "models_config.py"
_SHIM_PATH = _ROOT / "scripts" / "opsx-models"


def _load_module():
    """Load ``scripts/models_config.py`` without importing it or writing bytecode."""
    spec = importlib.util.spec_from_file_location("models_config_under_test", str(_MODULE_PATH))
    module = importlib.util.module_from_spec(spec)
    loader = spec.loader
    previous = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = previous
    return module


models_config = _load_module()


def _parse_exports(stdout: str) -> dict[str, str]:
    """Parse ``export NAME='value'`` lines into a mapping."""
    exports: dict[str, str] = {}
    for line in stdout.splitlines():
        stripped = line.strip()
        if not stripped.startswith("export "):
            continue
        body = stripped[len("export ") :]
        name, _, value = body.partition("=")
        exports[name.strip()] = " ".join(shlex.split(value))
    return exports


def _manifest(root: Path) -> dict[str, tuple]:
    """Full recursive manifest: relative path -> (kind, size, mtime_ns, hash).

    Directories are recorded without a hash. The manifest is the proof that a
    run added, removed, or modified nothing.
    """
    entries: dict[str, tuple] = {}
    for path in sorted(root.rglob("*")):
        rel = str(path.relative_to(root))
        if path.is_dir():
            entries[rel] = ("dir",)
        elif path.is_file():
            entries[rel] = (
                "file",
                path.stat().st_size,
                path.stat().st_mtime_ns,
                _digest(path),
            )
        else:
            entries[rel] = ("other",)
    return entries


def _digest(path: Path) -> str:
    import hashlib

    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError as exc:
        # An intentionally unreadable fixture still needs a stable manifest
        # entry: the error class is what is being asserted, not the bytes.
        return "unreadable:%s" % type(exc).__name__


def _added(before: dict[str, tuple], after: dict[str, tuple]) -> set[str]:
    return set(after) - set(before)


def _changed(before: dict[str, tuple], after: dict[str, tuple]) -> set[str]:
    return {key for key in before if key in after and before[key] != after[key]}


def _removed(before: dict[str, tuple], after: dict[str, tuple]) -> set[str]:
    return set(before) - set(after)


class EntryPointCase(unittest.TestCase):
    """Base case: a temporary HOME, a temporary repository, an explicit env."""

    MODELS = {
        "OPSX_CONTROLLER_MODEL": "test-provider/controller",
        "OPSX_IMPLEMENTER_MODEL": "test-provider/implementer",
        "OPSX_REVIEWER_MODEL": "test-provider/reviewer",
        "OPSX_ARCHIVER_MODEL": "test-provider/archiver",
    }

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.repo = self.root / "repo"
        self.repo.mkdir()
        # The entry point only honors a repository-local configuration when the
        # working directory is genuinely inside a Git repository (design D10),
        # and it detects that with a plain ``.git`` marker — no subprocess. The
        # fixture is therefore a Git repository in the only sense the walk
        # checks, so the repo-local cases keep testing repository behavior
        # rather than the outside-a-repository fallback.
        (self.repo / ".git").mkdir()

    # -- paths ---------------------------------------------------------------

    def user_config(self) -> Path:
        return self.home / ".config" / "opsx-controller" / "models.toml"

    def repo_config(self) -> Path:
        return self.repo / ".opsx-plan" / "models.toml"

    # -- invocation ----------------------------------------------------------

    def _env(self, extra: dict[str, str] | None = None) -> dict[str, str]:
        """A minimal, explicit environment: no inherited OPSX_* variable."""
        env = {
            "HOME": str(self.home),
            "PATH": os.pathsep.join(["/usr/bin", "/bin"]),
            "LANG": "C.UTF-8",
        }
        env.update(extra or {})
        return env

    def run_module(self, args, extra=None, cwd=None):
        return subprocess.run(
            [sys.executable, str(_MODULE_PATH), *args],
            cwd=str(cwd or self.repo),
            env=self._env(extra),
            capture_output=True,
            text=True,
        )

    def run_shim(self, args, extra=None, cwd=None):
        return subprocess.run(
            [str(_SHIM_PATH), *args],
            cwd=str(cwd or self.repo),
            env=self._env(extra),
            capture_output=True,
            text=True,
        )

    # -- fixtures ------------------------------------------------------------

    def write(self, path: Path, text: str) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def write_user(self, text: str) -> Path:
        return self.write(self.user_config(), text)

    def write_repo(self, text: str) -> Path:
        return self.write(self.repo_config(), text)

    FOUR_ROLE_DEFAULTS = (
        '[defaults]\n'
        'controller = "test-provider/controller"\n'
        'implementer = "test-provider/implementer"\n'
        'reviewer = "test-provider/reviewer"\n'
        'archiver = "test-provider/archiver"\n'
    )

    def assert_exit(self, proc, expected: int, context: str = "") -> None:
        self.assertEqual(
            proc.returncode,
            expected,
            "%s\nexit=%r\nstdout:\n%s\nstderr:\n%s"
            % (context, proc.returncode, proc.stdout, proc.stderr),
        )


# ---------------------------------------------------------------------------
# 2.1 Seeding and resolution
# ---------------------------------------------------------------------------


class SeedAndResolveTests(EntryPointCase):
    def test_seed_and_resolve_creates_the_four_roles(self) -> None:
        """No file at either location plus a complete environment seeds the
        user-global file with exactly the four required roles and the supplied
        variant, and the emitted exports equal the seeded values."""
        import tomllib

        env = {**self.MODELS, "OPSX_REVIEWER_VARIANT": "max"}
        proc = self.run_shim(["--adapter", "opencode"], extra=env)
        self.assert_exit(proc, 0)
        self.assertTrue(self.user_config().is_file(), "user-global file not seeded")
        self.assertFalse(self.repo_config().exists(), "seed must not touch the repository")
        self.assertIn("seeded %s" % self.user_config(), proc.stderr)

        data = tomllib.loads(self.user_config().read_text(encoding="utf-8"))
        self.assertEqual(sorted(data), ["defaults"])
        self.assertEqual(
            sorted(data["defaults"]),
            ["archiver", "controller", "implementer", "reviewer", "reviewer_variant"],
            "the seeded file must carry exactly the four required roles plus the variant",
        )
        self.assertEqual(data["defaults"]["reviewer_variant"], "max")

        exports = _parse_exports(proc.stdout)
        for role in ("CONTROLLER", "IMPLEMENTER", "REVIEWER", "ARCHIVER"):
            self.assertEqual(
                exports["OPSX_%s_MODEL" % role],
                self.MODELS["OPSX_%s_MODEL" % role],
                "emitted export must equal the value seeded for %s" % role,
            )
        self.assertEqual(exports["OPSX_REVIEWER_VARIANT"], "max")

    def test_seed_writes_no_optional_role_even_when_the_environment_sets_one(self) -> None:
        """First-run seeding writes the four base roles only; an ambient
        optional-role variable is exported (so existing supervised installs keep
        rendering) but never seeded."""
        import tomllib

        env = {
            **self.MODELS,
            "OPSX_IMPLEMENTER_ESCALATION_MODEL": "test-provider/escalation",
            "OPSX_SUPERVISOR_MODEL": "test-provider/supervisor",
        }
        proc = self.run_shim(["--adapter", "opencode"], extra=env)
        self.assert_exit(proc, 0)
        data = tomllib.loads(self.user_config().read_text(encoding="utf-8"))
        self.assertNotIn("implementer_escalation", data["defaults"])
        self.assertNotIn("supervisor", data["defaults"])
        exports = _parse_exports(proc.stdout)
        self.assertEqual(
            exports["OPSX_IMPLEMENTER_ESCALATION_MODEL"], "test-provider/escalation"
        )
        self.assertEqual(exports["OPSX_SUPERVISOR_MODEL"], "test-provider/supervisor")


# ---------------------------------------------------------------------------
# 2.2 Fail-closed missing environment
# ---------------------------------------------------------------------------


class MissingEnvironmentTests(EntryPointCase):
    def test_all_four_absent_fails_closed_writes_nothing(self) -> None:
        proc = self.run_shim(["--adapter", "opencode"])
        self.assert_exit(proc, 1)
        self.assertFalse(self.user_config().exists())
        self.assertFalse(self.repo_config().exists())
        for role in ("CONTROLLER", "IMPLEMENTER", "REVIEWER", "ARCHIVER"):
            self.assertIn(
                "OPSX_%s_MODEL" % role,
                proc.stderr,
                "the diagnostic must name every missing OPSX_<ROLE>_MODEL variable",
            )
        self.assertIn(str(self.user_config()), proc.stderr, "the would-have-seeded path")
        self.assertEqual(proc.stdout.strip(), "", "no exports may be printed")

    def test_one_absent_names_only_that_variable(self) -> None:
        env = {key: value for key, value in self.MODELS.items()
               if key != "OPSX_ARCHIVER_MODEL"}
        env["OPSX_ARCHIVER_MODEL"] = "   "
        proc = self.run_shim(["--adapter", "opencode"], extra=env)
        self.assert_exit(proc, 1)
        self.assertFalse(self.user_config().exists())
        self.assertIn("OPSX_ARCHIVER_MODEL", proc.stderr)
        for present in ("OPSX_CONTROLLER_MODEL", "OPSX_IMPLEMENTER_MODEL", "OPSX_REVIEWER_MODEL"):
            self.assertNotIn(present, proc.stderr, "only the missing variable is named")


# ---------------------------------------------------------------------------
# 2.3 Existing complete file
# ---------------------------------------------------------------------------


class ExistingCompleteFileTests(EntryPointCase):
    def test_existing_complete_file_resolves_without_rewriting(self) -> None:
        path = self.write_user(self.FOUR_ROLE_DEFAULTS)
        before = _manifest(self.home)
        proc = self.run_shim(["--adapter", "opencode"])
        self.assert_exit(proc, 0)

        from lib.models import resolver

        with mock.patch.object(resolver, "USER_CONFIG_PATH", path):
            expected = resolver.resolve("opencode", repo=self.repo, environ={})
        exports = _parse_exports(proc.stdout)
        for role in ("CONTROLLER", "IMPLEMENTER", "REVIEWER", "ARCHIVER"):
            key = "OPSX_%s_MODEL" % role
            self.assertEqual(
                exports[key],
                expected[role.lower()].model,
                "the entry point must emit what lib.models.resolve returns",
            )

        after = _manifest(self.home)
        self.assertEqual(before, after, "an existing configuration must not be rewritten")
        stat_before = path.stat().st_mtime_ns
        self.run_shim(["--adapter", "opencode"])
        self.assertEqual(path.stat().st_mtime_ns, stat_before)
        self.assertEqual(_manifest(self.home), after, "a second run must also write nothing")


# ---------------------------------------------------------------------------
# 2.4 Existing incomplete file
# ---------------------------------------------------------------------------


class ExistingIncompleteFileTests(EntryPointCase):
    def test_user_global_variant_names_the_role_and_the_consulted_file(self) -> None:
        path = self.write_user(
            '[defaults]\n'
            'controller = "test-provider/controller"\n'
            'implementer = "test-provider/implementer"\n'
            'reviewer = "test-provider/reviewer"\n'
        )
        before = path.read_bytes()
        proc = self.run_shim(["--adapter", "opencode"])
        self.assert_exit(proc, 1)
        self.assertIn("archiver is unresolved", proc.stderr)
        self.assertIn(str(path), proc.stderr)
        self.assertEqual(path.read_bytes(), before, "bytes must be unchanged")
        self.assertFalse(self.repo_config().exists(), "must not create the other configuration path")
        self.assertEqual(proc.stdout.strip(), "")

    def test_repo_local_variant_names_the_repo_local_file(self) -> None:
        path = self.write_repo(
            '[defaults]\n'
            'controller = "test-provider/controller"\n'
            'implementer = "test-provider/implementer"\n'
            'reviewer = "test-provider/reviewer"\n'
        )
        before = path.read_bytes()
        proc = self.run_shim(["--adapter", "opencode"])
        self.assert_exit(proc, 1)
        self.assertIn("archiver is unresolved", proc.stderr)
        self.assertIn(str(path), proc.stderr, "the consulted file is the repo-local one")
        self.assertEqual(path.read_bytes(), before)
        self.assertFalse(self.user_config().exists(), "must not create the other configuration path")


# ---------------------------------------------------------------------------
# 2.5 Unsupported keys
# ---------------------------------------------------------------------------


class UnsupportedKeysTests(EntryPointCase):
    def test_escalation_supervised_and_allowlist_keys_do_not_reject_the_file(self) -> None:
        self.write_user(
            self.FOUR_ROLE_DEFAULTS
            + '\n[adapters.opencode]\n'
            'implementer_escalation = "test-provider/escalation"\n'
            'acceptance_reviewer = "test-provider/acceptance"\n'
            '\n[allowlist]\n'
            'models = ["test-provider/cheap"]\n'
        )
        proc = self.run_shim(["--adapter", "opencode"])
        self.assert_exit(proc, 0)
        exports = _parse_exports(proc.stdout)
        for role, value in (
            ("CONTROLLER", "test-provider/controller"),
            ("IMPLEMENTER", "test-provider/implementer"),
            ("REVIEWER", "test-provider/reviewer"),
            ("ARCHIVER", "test-provider/archiver"),
        ):
            self.assertEqual(exports["OPSX_%s_MODEL" % role], value)
        for line in proc.stderr.splitlines():
            lowered = line.lower()
            for forbidden in ("unsupported", "reject", "invalid", "unknown key"):
                self.assertNotIn(
                    forbidden,
                    lowered,
                    "no diagnostic may reject the file for extra keys: %r" % line,
                )


# ---------------------------------------------------------------------------
# 2.6 Taxonomy, parity, containment
# ---------------------------------------------------------------------------


class TaxonomyTests(EntryPointCase):
    def test_usage_errors_exit_two_and_print_no_exports(self) -> None:
        cases = {
            "no selector": [],
            "unknown option": ["--bogus"],
            "positional argument": ["opencode"],
            "missing value": ["--adapter"],
        }
        for label, args in cases.items():
            proc = self.run_shim(args)
            self.assertEqual(
                proc.returncode, 2, "%s must exit 2, got %r: %s" % (label, proc.returncode, proc.stderr)
            )
            self.assertNotIn("export ", proc.stdout, "%s must print no exports" % label)

    def test_usage_status_is_distinct_from_configuration_failure(self) -> None:
        self.write_user('[defaults]\ncontroller = "test-provider/controller"\n')
        configuration = self.run_shim(["--adapter", "opencode"])
        usage = self.run_shim([])
        self.assertEqual(configuration.returncode, 1)
        self.assertEqual(usage.returncode, 2)

    def test_both_invocation_forms_emit_identical_exports(self) -> None:
        self.write_user(self.FOUR_ROLE_DEFAULTS)
        module = self.run_module(["--adapter", "opencode"])
        shim = self.run_shim(["--adapter", "opencode"])
        self.assert_exit(module, 0)
        self.assert_exit(shim, 0)
        self.assertEqual(module.stdout, shim.stdout)
        self.assertEqual(
            len([line for line in shim.stdout.splitlines() if line.startswith("export ")]),
            4,
            "the four required model exports are always emitted on success",
        )

    def test_shim_reports_searched_paths_when_no_module_resolves(self) -> None:
        lonely = self.root / "lonely"
        lonely.mkdir()
        target = lonely / "opsx-models"
        shutil.copy2(_SHIM_PATH, target)
        os.chmod(target, 0o755)
        proc = subprocess.run(
            [str(target), "--adapter", "opencode"],
            cwd=str(self.repo),
            env=self._env(),
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn("models_config.py", proc.stderr)
        for candidate in ("models_config.py", "opsx-controller"):
            self.assertIn(candidate, proc.stderr)
        self.assertEqual(proc.stdout.strip(), "")


class ContainmentTests(EntryPointCase):
    ATMOST_STDLIB = {"__future__", "json", "os", "sys", "pathlib", "hashlib", "typing"}
    ALLOWED_ROOTS = ATMOST_STDLIB | {"lib"}

    def test_imports_are_an_allowlist(self) -> None:
        """The module's imports are standard library plus ``lib.models`` only.

        The static scan reduces rather than proves the absence of process
        launches: it reads the syntax tree, so a dynamically constructed call
        would evade it. It is paired with the destination manifests in the
        installer suite, which observe the behavior.
        """
        tree = ast.parse(_MODULE_PATH.read_text(encoding="utf-8"))
        roots = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    roots.add(alias.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom):
                if node.level:
                    self.fail("relative imports are not part of the dependency contract")
                if node.module:
                    roots.add(node.module.split(".")[0])
        self.assertTrue(roots, "expected the module to import something")
        unexpected = roots - self.ALLOWED_ROOTS
        self.assertFalse(unexpected, "unexpected import root(s): %s" % sorted(unexpected))
        self.assertNotIn("orchestrator", roots)
        self.assertNotIn("subprocess", roots)

    def test_no_process_launch_and_no_write_mode_open(self) -> None:
        tree = ast.parse(_MODULE_PATH.read_text(encoding="utf-8"))
        launch_attributes = {
            "system",
            "popen",
            "fork",
            "execv",
            "execvp",
            "execl",
            "spawnv",
            "spawnl",
        }
        for node in ast.walk(tree):
            if isinstance(node, ast.Name):
                self.assertNotEqual(
                    node.id, "subprocess", "the module must not reference subprocess"
                )
            if isinstance(node, ast.Attribute):
                self.assertNotIn(
                    node.attr,
                    launch_attributes,
                    "the module must not call a process-launch API: %s" % node.attr,
                )
            if isinstance(node, ast.Call) and self._call_name(node.func) in (
                "open",
                "open_text",
            ):
                mode = self._open_mode(node)
                if mode:
                    self.assertFalse(
                        set(mode) & set("wax+"),
                        "an existing path must never be opened for writing: mode %r" % mode,
                    )

    @staticmethod
    def _call_name(func):
        if isinstance(func, ast.Name):
            return func.id
        if isinstance(func, ast.Attribute):
            return func.attr
        return ""

    @staticmethod
    def _open_mode(node):
        if len(node.args) >= 2 and isinstance(node.args[1], ast.Constant):
            value = node.args[1].value
            return value if isinstance(value, str) else ""
        for keyword in node.keywords:
            if keyword.arg == "mode" and isinstance(keyword.value, ast.Constant):
                value = keyword.value.value
                return value if isinstance(value, str) else ""
        return ""

    def test_the_only_path_write_is_the_guarded_seed(self) -> None:
        """The module contains exactly one path-writing call, inside ``_seed``.

        Seeding is the one write the entry point performs, and it happens only
        when no configuration file exists (asserted behaviorally by the seed
        write-set and containment cases). This static assertion pins the shape:
        one writer, in one function, so a second write cannot appear unnoticed.

        ``str.replace`` and ``Path.replace`` share a name, so a bare ``replace``
        is only counted as a path write when it takes exactly one argument —
        ``Path.replace(target)`` — which is the shape a path rename has. The
        scan reduces rather than proves; the behavioral manifests are the proof.
        """
        tree = ast.parse(_MODULE_PATH.read_text(encoding="utf-8"))
        writers = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            name = self._call_name(node.func)
            if name in {"write_text", "write_bytes", "mkdir", "unlink", "rmdir", "symlink_to"}:
                writers.append((name, node.lineno))
            elif name in {"replace", "rename"} and len(node.args) == 1:
                writers.append((name, node.lineno))
            elif name == "open" and set(self._open_mode(node)) & set("wax+"):
                writers.append(("open(mode=w)", node.lineno))
        seeds = [
            node
            for node in ast.walk(tree)
            if isinstance(node, ast.FunctionDef) and node.name == "_seed"
        ]
        self.assertEqual(len(seeds), 1, "expected exactly one _seed function")
        seed_start, seed_end = seeds[0].lineno, seeds[0].end_lineno
        for name, lineno in writers:
            self.assertTrue(
                seed_start <= lineno <= seed_end,
                "a path write (%s at line %d) appears outside _seed" % (name, lineno),
            )
        self.assertTrue(writers, "expected _seed to contain the path write")
        source = _MODULE_PATH.read_text(encoding="utf-8")
        self.assertIn(
            "if path.exists():",
            source,
            "the seed must refuse an existing path before writing it",
        )

    def test_module_never_imports_the_runtime_at_run_time(self) -> None:
        """A successful run must work with the runtime packages absent.

        The module and its shim are copied into an isolated tree that carries a
        ``lib`` package containing only ``lib/models`` — no ``orchestrator``, no
        ``lib/orchestrator``, no ``lib/supervisor``. Resolution must still
        succeed, which is what "the model-configuration entry point does not
        depend on the deterministic runtime" actually means.
        """
        isolated = self.root / "isolated"
        lib = isolated / "lib"
        shutil.copytree(_ROOT / "lib" / "models", lib / "models")
        (lib / "__init__.py").write_text("", encoding="utf-8")
        shim = isolated / "opsx-models"
        shutil.copy2(_SHIM_PATH, shim)
        module = isolated / "models_config.py"
        shutil.copy2(_MODULE_PATH, module)
        for absent in (
            lib / "orchestrator",
            lib / "supervisor",
            isolated / "orchestrator",
        ):
            self.assertFalse(absent.exists(), "the isolated tree must not carry %s" % absent)

        self.write_user(self.FOUR_ROLE_DEFAULTS)
        for command in ([sys.executable, str(module)], [str(shim)]):
            proc = subprocess.run(
                [*command, "--adapter", "opencode"],
                cwd=str(self.repo),
                env=self._env(),
                capture_output=True,
                text=True,
            )
            self.assert_exit(proc, 0, "isolated tree run: %s" % command)
            self.assertEqual(
                _parse_exports(proc.stdout)["OPSX_REVIEWER_MODEL"],
                "test-provider/reviewer",
            )


# ---------------------------------------------------------------------------
# 2.7 Identifier diagnostics
# ---------------------------------------------------------------------------


class IdentifierDiagnosticTests(EntryPointCase):
    def test_opencode_missing_provider_prefix_is_reported_not_fatal(self) -> None:
        self.write_user(
            '[defaults]\n'
            'controller = "test-provider/controller"\n'
            'implementer = "test-provider/implementer"\n'
            'archiver = "test-provider/archiver"\n'
            '\n[adapters.opencode]\n'
            'reviewer = "gpt-5.4"\n'
        )
        proc = self.run_shim(["--adapter", "opencode"])
        self.assert_exit(proc, 0)
        self.assertIn(
            "reviewer: 'gpt-5.4' is missing the required 'provider/' prefix "
            "that the opencode adapter requires",
            proc.stderr,
        )
        exports = _parse_exports(proc.stdout)
        for role in ("CONTROLLER", "IMPLEMENTER", "REVIEWER", "ARCHIVER"):
            self.assertIn("OPSX_%s_MODEL" % role, exports)

    def test_claude_code_provider_prefix_is_reported_not_fatal(self) -> None:
        self.write_user(
            '[defaults]\n'
            'controller = "claude-sonnet-5"\n'
            'reviewer = "claude-opus-5"\n'
            'archiver = "claude-sonnet-5"\n'
            '\n[adapters.claude-code]\n'
            'implementer = "deepseek/deepseek-v4-pro"\n'
        )
        proc = self.run_shim(["--adapter", "claude-code"])
        self.assert_exit(proc, 0)
        self.assertIn(
            "implementer: 'deepseek/deepseek-v4-pro' is a provider-prefixed "
            "identifier, which the claude-code adapter does not accept",
            proc.stderr,
        )

    def test_every_violating_role_is_reported(self) -> None:
        self.write_user(
            '[defaults]\n'
            'controller = "test-provider/controller"\n'
            'implementer = "test-provider/implementer"\n'
            '\n[adapters.opencode]\n'
            'reviewer = "gpt-5.4"\n'
            'archiver = "gpt-5.4"\n'
        )
        proc = self.run_shim(["--adapter", "opencode"])
        self.assert_exit(proc, 0)
        violations = [
            line
            for line in proc.stderr.splitlines()
            if "is missing the required 'provider/' prefix" in line
        ]
        self.assertEqual(len(violations), 2, "one diagnostic line per violating role")
        self.assertTrue(any(line.startswith("reviewer:") for line in violations))
        self.assertTrue(any(line.startswith("archiver:") for line in violations))

    def test_the_only_fatal_path_is_the_missing_role(self) -> None:
        self.write_user(
            '[defaults]\n'
            'controller = "test-provider/controller"\n'
            'implementer = "test-provider/implementer"\n'
            '\n[adapters.opencode]\n'
            'reviewer = "gpt-5.4"\n'
        )
        proc = self.run_shim(["--adapter", "opencode"])
        self.assert_exit(proc, 1)
        self.assertIn("archiver is unresolved", proc.stderr)
        self.assertIn(str(self.user_config()), proc.stderr)


# ---------------------------------------------------------------------------
# 2.8 Variant labels
# ---------------------------------------------------------------------------


class VariantLabelTests(EntryPointCase):
    BASE = (
        '[defaults]\n'
        'controller = "test-provider/controller"\n'
        'implementer = "test-provider/implementer"\n'
        'archiver = "test-provider/archiver"\n'
        '\n[adapters.opencode]\n'
        'reviewer = "test-provider/reviewer"\n'
    )

    def _run_with_variant(self, rendered: str):
        self.write_user(self.BASE + rendered + "\n")
        return self.run_shim(["--adapter", "opencode"])

    def assert_models_unaffected(self, proc) -> None:
        exports = _parse_exports(proc.stdout)
        for role, value in (
            ("CONTROLLER", "test-provider/controller"),
            ("IMPLEMENTER", "test-provider/implementer"),
            ("REVIEWER", "test-provider/reviewer"),
            ("ARCHIVER", "test-provider/archiver"),
        ):
            self.assertEqual(exports["OPSX_%s_MODEL" % role], value)

    def assert_single_variant_advisory(self, proc, expected_line: str) -> None:
        matching = [
            line for line in proc.stderr.splitlines() if "variant '" in line
        ]
        self.assertEqual(
            matching, [expected_line],
            "exactly one variant advisory is permitted, and it must fire for the "
            "out-of-set label",
        )

    def test_shipped_xhigh_is_reported_and_still_resolves(self) -> None:
        proc = self._run_with_variant('reviewer_variant = "xhigh"')
        self.assert_exit(proc, 0)
        exports = _parse_exports(proc.stdout)
        self.assertEqual(exports["OPSX_REVIEWER_VARIANT"], "xhigh")
        self.assert_models_unaffected(proc)
        self.assert_single_variant_advisory(
            proc,
            "reviewer: variant 'xhigh' is not one of the documented variant labels",
        )

    def test_unknown_label_is_reported_and_still_resolves(self) -> None:
        proc = self._run_with_variant('reviewer_variant = "ultra"')
        self.assert_exit(proc, 0)
        exports = _parse_exports(proc.stdout)
        self.assertEqual(exports["OPSX_REVIEWER_VARIANT"], "ultra")
        self.assert_models_unaffected(proc)
        self.assert_single_variant_advisory(
            proc,
            "reviewer: variant 'ultra' is not one of the documented variant labels",
        )

    def test_non_string_and_whitespace_variants_are_absent(self) -> None:
        for rendered in ('reviewer_variant = 5', 'reviewer_variant = "   "'):
            with self.subTest(rendered=rendered):
                proc = self._run_with_variant(rendered)
                self.assert_exit(proc, 0)
                exports = _parse_exports(proc.stdout)
                self.assertNotIn(
                    "OPSX_REVIEWER_VARIANT",
                    exports,
                    "an absent variant must not be exported: %r" % rendered,
                )
                self.assert_models_unaffected(proc)
                self.assertFalse(
                    [line for line in proc.stderr.splitlines() if "variant '" in line],
                    "an absent variant produces no diagnostic",
                )

    def test_in_set_label_is_the_negative_control(self) -> None:
        proc = self._run_with_variant('reviewer_variant = "high"')
        self.assert_exit(proc, 0)
        exports = _parse_exports(proc.stdout)
        self.assertEqual(exports["OPSX_REVIEWER_VARIANT"], "high")
        self.assertFalse(
            [line for line in proc.stderr.splitlines() if "variant '" in line],
            "the advisory fires only for a label outside the documented set",
        )


# ---------------------------------------------------------------------------
# 2.9 Unreadable configuration
# ---------------------------------------------------------------------------


@unittest.skipIf(
    hasattr(os, "geteuid") and os.geteuid() == 0,
    "root can read a mode 000 file, so the unreadable case cannot be exercised",
)
class UnreadableConfigurationTests(EntryPointCase):
    def test_unreadable_file_fails_closed_and_keeps_home_identical(self) -> None:
        path = self.write_user(self.FOUR_ROLE_DEFAULTS)
        bytes_before = path.read_bytes()
        before = _manifest(self.home)
        os.chmod(path, 0o000)
        self.addCleanup(os.chmod, path, 0o600)
        try:
            proc = self.run_shim(["--adapter", "opencode"])
            self.assert_exit(proc, 1)
            self.assertIn("cannot read model configuration file %s" % path, proc.stderr)
            self.assertEqual(len(_parse_exports(proc.stdout)), 0, "no export set on failure")
            self.assertFalse(self.repo_config().exists())
            os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)
            self.assertEqual(path.read_bytes(), bytes_before)
            self.assertEqual(
                _manifest(self.home), before, "a fail-closed run writes nothing under HOME"
            )
        finally:
            os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)


# ---------------------------------------------------------------------------
# 2.10 Malformed configuration
# ---------------------------------------------------------------------------


class MalformedConfigurationTests(EntryPointCase):
    def test_invalid_toml_fails_closed(self) -> None:
        path = self.write_user("[defaults\nreviewer = \n")
        bytes_before = path.read_bytes()
        before = _manifest(self.home)
        proc = self.run_shim(["--adapter", "opencode"])
        self.assert_exit(proc, 1)
        self.assertIn("invalid TOML in model configuration file %s" % path, proc.stderr)
        self.assertEqual(len(_parse_exports(proc.stdout)), 0)
        self.assertEqual(path.read_bytes(), bytes_before)
        self.assertFalse(self.repo_config().exists())
        self.assertEqual(_manifest(self.home), before)

    def test_non_utf8_body_fails_closed_as_invalid_toml(self) -> None:
        path = self.user_config()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b'\xff\xfe[defaults]\nreviewer = "\x80"\n')
        bytes_before = path.read_bytes()
        before = _manifest(self.home)
        proc = self.run_shim(["--adapter", "opencode"])
        self.assert_exit(proc, 1)
        self.assertIn("invalid TOML in model configuration file %s" % path, proc.stderr)
        self.assertEqual(len(_parse_exports(proc.stdout)), 0)
        self.assertEqual(path.read_bytes(), bytes_before)
        self.assertFalse(self.repo_config().exists())
        self.assertEqual(_manifest(self.home), before)


# ---------------------------------------------------------------------------
# 2.11 TOML-valid but structurally wrong
# ---------------------------------------------------------------------------


class StructurallyWrongConfigurationTests(EntryPointCase):
    def test_adapter_table_that_is_not_a_table_fails_closed_as_unresolved(self) -> None:
        path = self.write_user('[adapters]\nopencode = "not-a-table"\n')
        bytes_before = path.read_bytes()
        proc = self.run_shim(["--adapter", "opencode"])
        self.assert_exit(proc, 1)
        self.assertIn("controller is unresolved; define it in %s" % path, proc.stderr)
        self.assertNotIn("invalid TOML", proc.stderr)
        self.assertEqual(path.read_bytes(), bytes_before)

    def test_role_mapped_to_a_non_string_fails_closed_as_unresolved(self) -> None:
        path = self.write_user(
            '[defaults]\n'
            'controller = "test-provider/controller"\n'
            'implementer = "test-provider/implementer"\n'
            'archiver = "test-provider/archiver"\n'
            '\n[adapters.opencode]\n'
            'reviewer = 42\n'
        )
        bytes_before = path.read_bytes()
        proc = self.run_shim(["--adapter", "opencode"])
        self.assert_exit(proc, 1)
        self.assertIn("reviewer is unresolved; define it in %s" % path, proc.stderr)
        self.assertNotIn("invalid TOML", proc.stderr)
        self.assertEqual(path.read_bytes(), bytes_before)


# ---------------------------------------------------------------------------
# 2.12 Seeding write set
# ---------------------------------------------------------------------------


class SeedWriteSetTests(EntryPointCase):
    def test_seeding_creates_exactly_one_file(self) -> None:
        before = _manifest(self.home)
        proc = self.run_shim(["--adapter", "opencode"], extra=self.MODELS)
        self.assert_exit(proc, 0)
        after = _manifest(self.home)

        added = _added(before, after)
        new_files = {path for path in added if after[path][0] == "file"}
        new_dirs = {path for path in added if after[path][0] == "dir"}
        self.assertEqual(
            new_files,
            {".config/opsx-controller/models.toml"},
            "a seeding run creates exactly one regular file",
        )
        self.assertEqual(
            new_dirs,
            {".config", ".config/opsx-controller"},
            "only the seeded file's parent directories may appear",
        )
        self.assertEqual(_changed(before, after), set(), "nothing else may be modified")
        self.assertEqual(_removed(before, after), set(), "nothing may be removed")

    def test_seeding_writes_nothing_inside_the_repository(self) -> None:
        """A seeding run writes nothing into the controller source tree.

        Two assertions, because "nothing was written" has two forms:

        * the controller checkout — a working tree that may already carry this
          change's own untracked artifacts while it is being implemented — must
          have a byte-identical ``git status --porcelain --untracked-files=all``
          before and after. When the checkout is already clean this degenerates
          to the stronger "both empty" form, asserted explicitly;
        * a throwaway, freshly committed repository stays clean across the same
          run, which is the strong form with no caveat.
        """
        status_before = self._git_status(_ROOT)
        self.run_shim(["--adapter", "opencode"], extra=self.MODELS)
        status_after = self._git_status(_ROOT)
        self.assertEqual(
            status_after,
            status_before,
            "the seeding run must not create or modify a path in the repository",
        )
        if not status_before.strip():
            self.assertEqual(
                status_after.strip(),
                "",
                "a seeding run leaves an already-clean repository clean",
            )

        clean = self.root / "clean-repo"
        clean.mkdir()
        (clean / "README.md").write_text("fixture\n", encoding="utf-8")
        self._git(clean, "init")
        self._git(clean, "add", "README.md")
        self._git(
            clean,
            "-c", "user.email=test@example.invalid",
            "-c", "user.name=Test",
            "commit", "-m", "fixture",
        )
        self.assertEqual(self._git_status(clean), "")
        self.run_shim(["--adapter", "opencode"], extra=self.MODELS, cwd=clean)
        self.assertEqual(
            self._git_status(clean),
            "",
            "a seeding run leaves a clean repository clean",
        )

    @staticmethod
    def _git(repo: Path, *args: str) -> str:
        proc = subprocess.run(
            ["git", *args], cwd=str(repo), capture_output=True, text=True
        )
        if proc.returncode != 0:
            raise AssertionError("git %s failed: %s" % (" ".join(args), proc.stderr))
        return proc.stdout

    @classmethod
    def _git_status(cls, repo: Path) -> str:
        return cls._git(repo, "status", "--porcelain", "--untracked-files=all")


# ---------------------------------------------------------------------------
# 6.3 Parity with lib.models.resolve
# ---------------------------------------------------------------------------


class ResolverParityTests(EntryPointCase):
    def test_entry_point_and_resolver_agree_on_models_variants_and_sources(self) -> None:
        from lib.models import resolver

        path = self.write_user(
            '[defaults]\n'
            'controller = "test-provider/controller"\n'
            'implementer = "test-provider/implementer"\n'
            'reviewer = "test-provider/reviewer"\n'
            'reviewer_variant = "max"\n'
            'archiver = "test-provider/archiver"\n'
        )
        before = _manifest(self.home)
        first = self.run_shim(["--adapter", "opencode"])
        self.assert_exit(first, 0)
        second = self.run_shim(["--adapter", "opencode"])
        self.assert_exit(second, 0)
        self.assertEqual(first.stdout, second.stdout, "output is deterministic")

        with mock.patch.object(resolver, "USER_CONFIG_PATH", path):
            expected = resolver.resolve("opencode", repo=self.repo, environ={})
        exports = _parse_exports(first.stdout)
        for role in ("controller", "implementer", "reviewer", "archiver"):
            self.assertEqual(
                exports["OPSX_%s_MODEL" % role.upper()],
                expected[role].model,
                "entry point and resolver must agree on %s" % role,
            )
            self.assertIn(
                str(path),
                expected[role].source,
                "the resolver must attribute %s to the file the entry point read" % role,
            )
        self.assertEqual(expected["reviewer"].variant, "max")
        self.assertEqual(exports["OPSX_REVIEWER_VARIANT"], "max")
        self.assertEqual(
            _manifest(self.home), before, "two runs must leave the file unchanged"
        )


# ---------------------------------------------------------------------------
# Required-role-only validation surface (D5)
# ---------------------------------------------------------------------------


class OptionalRoleValidationTests(EntryPointCase):
    """Only the four required roles are validated; optional roles are not.

    The shared validator iterates every role it is given, so the entry point
    must hand it the required subset. These cases pin both halves: an invalid
    identifier on an optional role produces no diagnostic and still exports,
    while the same violation on a required role still reports.
    """

    ESCALATION_CONFIG = (
        '[defaults]\n'
        'controller = "test-provider/controller"\n'
        'implementer = "test-provider/implementer"\n'
        'reviewer = "test-provider/reviewer"\n'
        'archiver = "test-provider/archiver"\n'
        '\n[adapters.opencode]\n'
        'implementer_escalation = "bare-escalation-model"\n'
        'supervisor = "bare-supervisor-model"\n'
        'acceptance_reviewer = "bare-acceptance-model"\n'
    )

    def test_optional_role_identifier_violation_is_not_reported(self) -> None:
        self.write_user(self.ESCALATION_CONFIG)
        proc = self.run_shim(["--adapter", "opencode"])
        self.assert_exit(proc, 0)
        self.assertFalse(
            [line for line in proc.stderr.splitlines() if "provider/" in line],
            "an optional role is out of the validated surface, so its identifier "
            "violation must not be reported: %r" % proc.stderr,
        )
        for role in ("IMPLEMENTER_ESCALATION", "SUPERVISOR", "ACCEPTANCE_REVIEWER"):
            self.assertFalse(
                [
                    line
                    for line in proc.stderr.splitlines()
                    if line.startswith(role.lower() + ":")
                ],
                "no diagnostic may name the optional role %s" % role,
            )

    def test_optional_roles_still_resolve_and_export(self) -> None:
        self.write_user(self.ESCALATION_CONFIG)
        proc = self.run_shim(["--adapter", "opencode"])
        self.assert_exit(proc, 0)
        exports = _parse_exports(proc.stdout)
        self.assertEqual(
            exports["OPSX_IMPLEMENTER_ESCALATION_MODEL"], "bare-escalation-model"
        )
        self.assertEqual(exports["OPSX_SUPERVISOR_MODEL"], "bare-supervisor-model")
        self.assertEqual(
            exports["OPSX_ACCEPTANCE_REVIEWER_MODEL"], "bare-acceptance-model"
        )

    def test_the_same_violation_on_a_required_role_is_still_reported(self) -> None:
        self.write_user(
            self.ESCALATION_CONFIG + 'reviewer = "bare-required-model"\n'
        )
        proc = self.run_shim(["--adapter", "opencode"])
        self.assert_exit(proc, 0)
        violations = [
            line
            for line in proc.stderr.splitlines()
            if "is missing the required 'provider/' prefix" in line
        ]
        self.assertEqual(
            violations,
            [
                "reviewer: 'bare-required-model' is missing the required "
                "'provider/' prefix that the opencode adapter requires"
            ],
            "the required-role violation is reported, and only that one",
        )


# ---------------------------------------------------------------------------
# Repository scoping (D10: outside a repository, user-global only)
# ---------------------------------------------------------------------------


class RepositoryScopeTests(EntryPointCase):
    """A repository-local override applies only inside a real repository."""

    def test_file_outside_any_repository_is_ignored(self) -> None:
        outside = self.root / "not-a-repository"
        outside.mkdir()
        self.assertIsNone(
            models_config._repository_root(outside),
            "the fixture must not sit inside a Git repository",
        )
        # A stray override that would win from inside a repository.
        self.write(
            outside / ".opsx-plan" / "models.toml",
            '[adapters.opencode]\n'
            'reviewer = "stray/stray-reviewer"\n',
        )
        self.write_user(self.FOUR_ROLE_DEFAULTS)

        proc = self.run_shim(["--adapter", "opencode"], cwd=outside)
        self.assert_exit(proc, 0)
        exports = _parse_exports(proc.stdout)
        self.assertEqual(
            exports["OPSX_REVIEWER_MODEL"],
            "test-provider/reviewer",
            "outside a repository the user-global file must win, so the stray "
            "cwd file was not consulted",
        )
        for role in ("CONTROLLER", "IMPLEMENTER", "REVIEWER", "ARCHIVER"):
            self.assertIn("OPSX_%s_MODEL" % role, exports)
        self.assertEqual(len(exports), 4, "no stray value may be exported")

    def test_repository_local_file_is_honored_inside_a_repository(self) -> None:
        # The base case's temporary repository is the in-repository fixture.
        self.write_repo(
            '[adapters.opencode]\n'
            'reviewer = "repo/repo-reviewer"\n'
        )
        self.write_user(self.FOUR_ROLE_DEFAULTS)
        proc = self.run_shim(["--adapter", "opencode"])
        self.assert_exit(proc, 0)
        exports = _parse_exports(proc.stdout)
        self.assertEqual(
            exports["OPSX_REVIEWER_MODEL"],
            "repo/repo-reviewer",
            "inside a repository the repository-local file still wins",
        )
        self.assertEqual(
            exports["OPSX_ARCHIVER_MODEL"],
            "test-provider/archiver",
            "roles the local file omits still come from the user-global file",
        )

    def test_no_file_and_no_environment_still_fails_closed(self) -> None:
        outside = self.root / "empty"
        outside.mkdir()
        proc = self.run_shim(["--adapter", "opencode"], cwd=outside)
        self.assert_exit(proc, 1)
        self.assertFalse(self.user_config().exists())
        self.assertFalse((outside / ".opsx-plan" / "models.toml").exists())
        self.assertEqual(proc.stdout.strip(), "")


# ---------------------------------------------------------------------------
# Sample configuration parity
# ---------------------------------------------------------------------------


class SampleConfigurationTests(unittest.TestCase):
    """``models.example.toml`` and the entry point agree on the role set.

    This is the parity check that keeps the documented sample and the
    supported surface from drifting apart: the sample's role keys are exactly
    the four required roles (plus their variant keys), it documents no
    escalation, supervised, or allowlist surface, and copying it produces a
    configuration every adapter resolves.
    """

    SAMPLE = _ROOT / "models.example.toml"
    VARIANT_KEYS = {"%s_variant" % role for role in models_config.REQUIRED_ROLES}
    ALLOWED_KEYS = set(models_config.REQUIRED_ROLES) | VARIANT_KEYS

    def test_role_keys_are_exactly_the_required_roles(self) -> None:
        import tomllib

        data = tomllib.loads(self.SAMPLE.read_text(encoding="utf-8"))
        self.assertEqual(sorted(data), ["adapters", "defaults"])
        self.assertLessEqual(set(data["defaults"]), self.ALLOWED_KEYS)
        observed = set()
        for adapter, table in data["adapters"].items():
            self.assertLessEqual(
                set(table),
                self.ALLOWED_KEYS,
                "adapter table %r carries a key outside the supported surface" % adapter,
            )
            observed |= {key for key in table if not key.endswith("_variant")}
        observed |= {
            key for key in data["defaults"] if not key.endswith("_variant")
        }
        self.assertEqual(
            observed,
            set(models_config.REQUIRED_ROLES),
            "the sample's role keys and the entry point's required-role set must match",
        )

    def test_sample_documents_no_unsupported_surface(self) -> None:
        text = self.SAMPLE.read_text(encoding="utf-8")
        for marker in ("escalation", "supervisor", "allowlist"):
            self.assertNotIn(marker, text, "the sample must not document %r" % marker)
        # The supported opsx-plan authoring command is no longer a retired
        # deterministic-runner surface; the configuration sample stays neutral.
        self.assertNotIn("opsx-plan compile", text)
        self.assertNotIn("opsx-plan run", text)

    def test_copying_the_sample_resolves_for_every_adapter(self) -> None:
        with tempfile.TemporaryDirectory() as root:
            home = Path(root) / "home"
            target = home / ".config" / "opsx-controller" / "models.toml"
            target.parent.mkdir(parents=True)
            target.write_bytes(self.SAMPLE.read_bytes())
            repo = Path(root) / "repo"
            repo.mkdir()
            for adapter in ("opencode", "claude-code", "codex-cli", "dsh"):
                proc = subprocess.run(
                    [str(_SHIM_PATH), "--adapter", adapter],
                    cwd=str(repo),
                    env={
                        "HOME": str(home),
                        "PATH": os.pathsep.join(["/usr/bin", "/bin"]),
                        "LANG": "C.UTF-8",
                    },
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(
                    proc.returncode,
                    0,
                    "copying the sample must resolve for %s: %s" % (adapter, proc.stderr),
                )
                exports = _parse_exports(proc.stdout)
                for role in models_config.REQUIRED_ROLES:
                    self.assertIn("OPSX_%s_MODEL" % role.upper(), exports)


if __name__ == "__main__":
    unittest.main()
