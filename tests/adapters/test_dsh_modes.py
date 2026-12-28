"""Artifact and behavior tests for the generated DSH OPSX mode bundle.

The patch is parsed with a small reader for the YAML subset the generator
emits (mappings, sequences, quoted scalars, numbers, booleans, and ``!!js``
tagged scalars), so the suite keeps the repository's stdlib-only test policy.
The generated guard module is exercised by the Node test beside this module.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_BUNDLE = _ROOT / "adapters" / "dsh" / "opsx-modes"
_PATCH = _BUNDLE / "cordis.patch.yml"
_CANONICAL = _ROOT / "core" / "phase-agents"
_NODE_TEST = Path(__file__).with_name("dsh_mode_guard.test.mjs")

_ORCHESTRATOR = "opsx-orchestrator"
_READ_ONLY = {"opsx-review", "opsx-integration-auditor", "opsx-explore"}
_WRITERS = {
    "opsx-change-writer",
    "opsx-implementer",
    "opsx-split-materializer",
    "opsx-repo-hygiene",
    "opsx-archiver",
}
_DELEGATION = {
    "delegate_change_writer": ("opsx-change-writer", "IMPLEMENTER"),
    "delegate_implementer": ("opsx-implementer", "IMPLEMENTER"),
    "delegate_review": ("opsx-review", "REVIEWER"),
    "delegate_archiver": ("opsx-archiver", "ARCHIVER"),
    "delegate_integration_auditor": ("opsx-integration-auditor", "CONTROLLER"),
    "delegate_repo_hygiene": ("opsx-repo-hygiene", "CONTROLLER"),
    "delegate_split_materializer": ("opsx-split-materializer", "IMPLEMENTER"),
    "delegate_explore": ("opsx-explore", "CONTROLLER"),
}
_DISPLAY_NAMES = {
    "opsx-orchestrator": "OPSX Orchestrator",
    "opsx-change-writer": "OPSX Change Writer",
    "opsx-review": "OPSX Review",
    "opsx-integration-auditor": "OPSX Integration Auditor",
    "opsx-repo-hygiene": "OPSX Repo Hygiene",
    "opsx-split-materializer": "OPSX Split Materializer",
    "opsx-implementer": "OPSX Implementer",
    "opsx-archiver": "OPSX Archiver",
    "opsx-explore": "OPSX Explore",
}


def _scalar(value: str):
    value = value.strip()
    if value.startswith("!!js "):
        return value[len("!!js ") :]
    if value.startswith('"') and value.endswith('"'):
        return json.loads(value)
    if value.startswith("'") and value.endswith("'"):
        return value[1:-1].replace("''", "'")
    if value == "true":
        return True
    if value == "false":
        return False
    if re.fullmatch(r"-?\d+", value):
        return int(value)
    return value


def _split_key(line: str):
    key, separator, rest = line.partition(":")
    if not separator:
        return None, None, None
    return key.strip(), separator, rest.strip()


def _parse_yaml(text: str):
    entries = []
    for raw in text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        entries.append((len(raw) - len(raw.lstrip(" ")), raw.strip()))
    value, index = _parse_node(entries, 0, entries[0][0])
    assert index == len(entries), "unconsumed YAML lines"
    return value


def _parse_node(entries, index, indent):
    if entries[index][1].startswith("-"):
        return _parse_sequence(entries, index, indent)
    return _parse_mapping(entries, index, indent)


def _parse_mapping(entries, index, indent):
    mapping = {}
    while index < len(entries) and entries[index][0] == indent:
        line = entries[index][1]
        if line.startswith("-"):
            break
        key, separator, rest = _split_key(line)
        assert separator is not None, f"expected a mapping entry: {line!r}"
        index += 1
        if rest:
            mapping[key] = _scalar(rest)
        elif index < len(entries) and entries[index][0] > indent:
            child, index = _parse_node(entries, index, entries[index][0])
            mapping[key] = child
        else:
            mapping[key] = None
    return mapping, index


def _parse_sequence(entries, index, indent):
    items = []
    while (
        index < len(entries)
        and entries[index][0] == indent
        and entries[index][1].startswith("-")
    ):
        content = entries[index][1][1:].strip()
        index += 1
        if not content:
            child, index = _parse_node(entries, index, entries[index][0])
            items.append(child)
            continue
        key, separator, rest = _split_key(content)
        if separator is not None:
            mapping = {}
            if rest:
                mapping[key] = _scalar(rest)
            elif index < len(entries) and entries[index][0] > indent:
                child, index = _parse_node(entries, index, entries[index][0])
                mapping[key] = child
            else:
                mapping[key] = None
            while index < len(entries) and entries[index][0] > indent:
                extra, index = _parse_mapping(entries, index, entries[index][0])
                mapping.update(extra)
            items.append(mapping)
        else:
            items.append(_scalar(content))
    return items, index


def _plugins(preset: dict) -> list[dict]:
    return preset["plugins"]


def _plugin_map(preset: dict) -> dict[str, dict]:
    return {row["id"]: row for row in _plugins(preset) if isinstance(row, dict)}


class DshModeBundleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.patch = _parse_yaml(_PATCH.read_text(encoding="utf-8"))
        cls.rows = cls.patch[0]["insert"]
        cls.presets = {
            row["config"]["id"]: row["config"]
            for row in cls.rows
            if row.get("name") == "@deepseek-ai/dsh-agent-preset"
        }

    def test_bundle_files_and_markers_exist(self) -> None:
        expected = {
            "package.json",
            "cordis.patch.yml",
            "index.js",
            "README.md",
            "modes/opsx-orchestrator.md",
            "modes/opsx-change-writer.md",
            "modes/opsx-review.md",
            "modes/opsx-integration-auditor.md",
            "modes/opsx-repo-hygiene.md",
            "modes/opsx-split-materializer.md",
            "modes/opsx-implementer.md",
            "modes/opsx-archiver.md",
            "modes/opsx-explore.md",
        }
        actual = {
            path.relative_to(_BUNDLE).as_posix()
            for path in _BUNDLE.rglob("*")
            if path.is_file()
        }
        self.assertEqual(actual, expected)
        for relative in expected - {"package.json"}:
            text = (_BUNDLE / relative).read_text(encoding="utf-8")
            self.assertIn("generate-phase-agents.py", text.splitlines()[0], relative)
        manifest = json.loads((_BUNDLE / "package.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["dsh"]["bundle"]["patch"], "./cordis.patch.yml")
        self.assertEqual(manifest["type"], "module")
        self.assertEqual(manifest["exports"]["."], "./index.js")
        self.assertIn("modes/*.md", manifest["files"])

    def test_patch_declares_nine_presets_with_expected_ids_and_names(self) -> None:
        self.assertEqual(len(self.rows), 9)
        self.assertEqual(set(self.presets), set(_DISPLAY_NAMES))
        for preset_id, config in self.presets.items():
            with self.subTest(preset=preset_id):
                self.assertEqual(config["id"], preset_id)
                self.assertEqual(config["name"], _DISPLAY_NAMES[preset_id])
                self.assertTrue(config["description"])
                self.assertIsInstance(config["order"], int)
                persona = _plugin_map(config)["persona"]
                self.assertEqual(persona["name"], "@deepseek-ai/dsh-persona")
                prefix = persona["config"]["prefix"]
                self.assertIsInstance(prefix, str)
                self.assertIn(f"modes/opsx-{preset_id.removeprefix('opsx-')}.md", prefix)
                self.assertNotIn("{{", prefix)
                guard_row = _plugin_map(config)["mode-guard"]
                # The guard must resolve through the bundle package: a
                # relative ./index.js name resolves against the profile
                # directory at preset mount, and a !!js name fails the
                # registry's string-name validation. The package main
                # (exports "." -> ./index.js) is the string form that works.
                self.assertEqual(guard_row["name"], "@local/opsx-modes")
                self.assertEqual(guard_row["config"]["mode"], preset_id)

    def test_orchestrator_tool_boundary_and_delegation(self) -> None:
        plugins = _plugin_map(self.presets[_ORCHESTRATOR])
        self.assertIn("tool-fs", plugins)
        self.assertIn("tool-fs-search", plugins)
        self.assertIn("tool-ask-user", plugins)
        self.assertIn("skill-filesystem", plugins)
        self.assertIn("tool-skill", plugins)
        self.assertIn("delegation", plugins)
        self.assertIn("compaction", plugins)
        self.assertEqual(
            plugins["skill-filesystem"]["name"], "@deepseek-ai/dsh-skill-filesystem"
        )
        self.assertEqual(plugins["tool-skill"]["name"], "@deepseek-ai/dsh-tool-skill")
        for absent in (
            "tool-bash",
            "tool-pwsh",
            "tool-workflow",
            "workflow-ptc",
            "tool-plugin-manager",
            "tool-todo",
            "tool-executor-ptc",
            "tool-executor-native",
            "present",
        ):
            self.assertNotIn(absent, plugins)
        fs = plugins["tool-fs"]["config"]
        self.assertTrue(fs["read"])
        self.assertTrue(fs["readImage"])
        self.assertFalse(fs["write"])
        self.assertFalse(fs["edit"])
        self.assertFalse(fs["applyPatch"])
        delegation_rows = plugins["delegation"]["config"]
        self.assertEqual(len(delegation_rows), 8)
        tools = {row["config"]["toolName"]: row["config"] for row in delegation_rows}
        self.assertEqual(set(tools), set(_DELEGATION))
        for tool_name, (child, _role) in _DELEGATION.items():
            with self.subTest(tool=tool_name):
                config = tools[tool_name]
                self.assertEqual(config["provider"], "spawn")
                self.assertEqual(config["agentPreset"], child)
                self.assertNotEqual(config["agentPreset"], _ORCHESTRATOR)
                self.assertNotIn("allowedAgentPresets", config)
                self.assertTrue(config["modelSelection"])
                if tool_name == "delegate_implementer":
                    self.assertTrue(config["modelDiscovery"])
                else:
                    self.assertNotIn("modelDiscovery", config)

    def test_worker_tool_boundaries_and_no_delegation(self) -> None:
        for preset_id in _WRITERS | _READ_ONLY:
            with self.subTest(preset=preset_id):
                plugins = _plugin_map(self.presets[preset_id])
                self.assertIn("tool-bash", plugins)
                self.assertNotIn("delegation", plugins)
                self.assertNotIn("tool-ask-user", plugins)
                self.assertNotIn("tool-subagent", plugins)
                self.assertNotIn("tool-skill", plugins)
                self.assertNotIn("skill-filesystem", plugins)
                for row in _plugins(self.presets[preset_id]):
                    if isinstance(row, dict) and row.get("name") == "@deepseek-ai/dsh-tool-subagent":
                        self.fail(f"{preset_id} mounts a delegation row: {row}")
                fs = plugins["tool-fs"]["config"]
                self.assertTrue(fs["read"])
                self.assertTrue(fs["readImage"])
                if preset_id in _WRITERS:
                    self.assertTrue(fs["write"])
                    self.assertTrue(fs["edit"])
                    self.assertIn("tool-executor-ptc", plugins)
                    self.assertEqual(
                        plugins["tool-executor-ptc"]["name"],
                        "@deepseek-ai/dsh-tool-executor-ptc",
                    )
                    self.assertNotIn("config", plugins["tool-executor-ptc"])
                    self.assertNotIn("ptc-runtime", plugins)
                    self.assertNotIn("tool-executor-native", plugins)
                else:
                    self.assertFalse(fs["write"])
                    self.assertFalse(fs["edit"])
                    self.assertNotIn("tool-executor-ptc", plugins)
                self.assertFalse(fs["applyPatch"])

    def test_delegation_rows_fix_child_presets_without_baked_models(self) -> None:
        delegation_rows = _plugin_map(self.presets[_ORCHESTRATOR])["delegation"]["config"]
        for row in delegation_rows:
            config = row["config"]
            tool_name = config["toolName"]
            child, _role = _DELEGATION[tool_name]
            with self.subTest(tool=tool_name):
                self.assertEqual(config["agentPreset"], child)
                # No baked sub-agent model definitions: omitting route
                # fields defers to DSH's own sub-agent model assignment.
                self.assertNotIn("agentOptions", config)
                self.assertTrue(config["modelSelection"])
        self.assertNotIn(_ORCHESTRATOR, {c["agentPreset"] for c in
                                       (r["config"] for r in delegation_rows)})

    def test_personas_are_generated_from_canonical_bodies(self) -> None:
        for preset_id in self.presets:
            role = preset_id.removeprefix("opsx-")
            canonical = (_CANONICAL / f"{role}.md").read_text(encoding="utf-8").strip("\n")
            preset = (_BUNDLE / "modes" / f"opsx-{role}.md").read_text(encoding="utf-8")
            with self.subTest(role=role):
                self.assertTrue(
                    preset.startswith(
                        f"<!-- Generated by scripts/generate-phase-agents.py from core/phase-agents/{role}.md; do not edit by hand. -->"
                    )
                )
                self.assertIn(canonical, preset)
        self.assertFalse((_ROOT / "adapters/opencode/agents/opsx-explore.md").exists())
        self.assertTrue((_CANONICAL / "explore.md").is_file())
        explore = (_BUNDLE / "modes/opsx-explore.md").read_text(encoding="utf-8")
        self.assertIn("preflight packet", explore.lower())
        self.assertIn("status packet", explore.lower())
        self.assertIn("no edit", explore.lower())
        self.assertIn("delegation", explore.lower())
        # The scout prompt must teach the read-only classifier's real shape:
        # one simple command per call, a safe branch alternative, and no
        # retry through a wrapper or another shell form.
        self.assertIn("Run one command per call", explore)
        self.assertIn("git rev-parse --abbrev-ref HEAD", explore)
        self.assertIn("git status --porcelain=v2 --branch", explore)
        self.assertIn("git status --porcelain --untracked-files=all", explore)
        self.assertIn("git check-ignore -v .opsx-run", explore)
        self.assertNotIn("git branch", explore)

    def test_preset_tool_rows_align_with_the_guard_and_host_mask(self) -> None:
        """A preset may mount only what its mode guard allows, and vice versa.

        PTC presets must be PTC writers; non-PTC presets must not mount the PTC
        executor. The guard's allowlist must admit every tool row the preset
        registers, so a host/tool drift fails here instead of at a live call.
        """
        module = _BUNDLE / "index.js"
        script = (
            "import { MODE_ALLOWLISTS, PTC_WRITER_MODES, RUN_CODE_TOOL } from "
            + repr(module.as_uri())
            + ";"
            "const out = {allows: MODE_ALLOWLISTS, ptcWriters: [...PTC_WRITER_MODES], runCode: RUN_CODE_TOOL};"
            "process.stdout.write(JSON.stringify(out));"
        )
        proc = subprocess.run(
            ["node", "--input-type=module", "-e", script],
            cwd=_ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        state = json.loads(proc.stdout)
        allows = {mode: set(names) for mode, names in state["allows"].items()}
        ptc_writers = set(state["ptcWriters"])
        self.assertEqual(
            set(allows),
            set(self.presets),
            "guard modes and preset ids must be the same nine",
        )
        for preset_id, config in self.presets.items():
            with self.subTest(preset=preset_id):
                plugins = _plugin_map(config)
                mounts_ptc = "tool-executor-ptc" in plugins
                self.assertEqual(
                    mounts_ptc,
                    preset_id in ptc_writers,
                    "PTC executor mismatch: a PTC preset denied or a native preset allowed run_code",
                )
                self.assertEqual(state["runCode"] in allows[preset_id], preset_id in ptc_writers)
                # Every preset-local tool row needs a guard allowlist entry.
                fs = plugins["tool-fs"]["config"]
                local_tools = {"read", "read_image"}
                if fs["write"]:
                    local_tools.add("write")
                if fs["edit"]:
                    local_tools.add("edit")
                if "tool-fs-search" in plugins:
                    local_tools |= {"glob", "grep"}
                if "tool-bash" in plugins:
                    local_tools |= {"bash", "pwsh"}
                self.assertLessEqual(local_tools, allows[preset_id], preset_id)
                # Host-tool hiding: delegation and meta tools mounted by the
                # preset stay local; every other allowlisted capability is not
                # a host row mounted here.
                if "delegation" in plugins:
                    for row in plugins["delegation"]["config"]:
                        self.assertIn(row["config"]["toolName"], allows[preset_id])
                if "tool-ask-user" in plugins:
                    self.assertIn("ask_user_question", allows[preset_id])
                if "tool-skill" in plugins:
                    self.assertIn("skill", allows[preset_id])
                if "delegation" in plugins and any(
                    row["config"].get("modelDiscovery")
                    for row in plugins["delegation"]["config"]
                ):
                    self.assertIn("list_subagent_models", allows[preset_id])
                self.assertEqual(
                    sum(
                        1
                        for row in plugins["delegation"]["config"]
                        if row["config"].get("modelDiscovery")
                    )
                    if "delegation" in plugins
                    else 0,
                    1 if preset_id == _ORCHESTRATOR else 0,
                    f"{preset_id}: modelDiscovery must have exactly one owner",
                )

    def test_host_tool_mask_hides_every_non_allowlisted_host_registration(self) -> None:
        """The preset mask hides global host tools but never preset-local rows."""
        module = _BUNDLE / "index.js"
        script = (
            "import { hostToolDenyList, MODE_ALLOWLISTS } from "
            + repr(module.as_uri())
            + ";"
            "const host = ['browser_click','engram_search','nb_run','studio_make',"
            "'team_task_list','pwsh','read','bash','run_code','list_subagent_models'];"
            "const out = {};"
            "for (const mode of Object.keys(MODE_ALLOWLISTS)) out[mode] = hostToolDenyList(mode, host);"
            "process.stdout.write(JSON.stringify(out));"
        )
        proc = subprocess.run(
            ["node", "--input-type=module", "-e", script],
            cwd=_ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        masks = json.loads(proc.stdout)
        host = [
            "browser_click",
            "engram_search",
            "nb_run",
            "studio_make",
            "team_task_list",
            "pwsh",
            "read",
            "bash",
            "run_code",
            "list_subagent_models",
        ]
        for mode, denied in masks.items():
            with self.subTest(mode=mode):
                self.assertNotIn("run_code", denied, "reserved PTC name must never be denied")
                for name in host:
                    if name == "run_code":
                        continue
                    self.assertEqual(
                        name in denied,
                        name not in set(self._allowed(mode)),
                        f"{mode}: host {name} mask must match the mode allowlist",
                    )
                for name in (
                    "browser_click",
                    "engram_search",
                    "nb_run",
                    "studio_make",
                    "team_task_list",
                ):
                    self.assertIn(name, denied, f"{mode} must hide {name}")
        # The Windows shell counterpart stays visible to modes that allow it;
        # a preset row may still shadow a same-named allowed host capability.
        self.assertIn("pwsh", self._allowed("opsx-review"))
        self.assertIn("pwsh", masks["opsx-orchestrator"])
        self.assertNotIn("pwsh", masks["opsx-review"])

    def test_read_only_prompt_commands_pass_the_dsh_guard(self) -> None:
        """Every command a read-only canonical prompt actually names is allowed.

        Fenced bash examples are executable instructions. Placeholders become a
        benign literal so the test exercises the same lexical classifier the
        live guard uses; prose that deliberately names a refused form (for
        example "never substitute a piped `git grep`") is not a command block
        and is not executed.
        """
        import re

        module = _BUNDLE / "index.js"
        commands: list[tuple[str, str]] = []
        # The explore scout's prose command examples are its own instructions:
        # every inline backticked single command it names must also pass.
        explore_prompt = (_CANONICAL / "explore.md").read_text(encoding="utf-8")
        for line in explore_prompt.splitlines():
            for span in re.findall(r"`([^`]+)`", line):
                if span.startswith(("git ", "openspec ", "grep ", "rg ", "ls ", "find ", "cat ", "head ", "tail ", "wc ", "stat ", "file ", "pwd")):
                    span = re.sub(r"<[^<>]+>", "path", span)
                    commands.append(("opsx-explore", span))
        for role in ("review", "integration-auditor", "explore"):
            text = (_CANONICAL / f"{role}.md").read_text(encoding="utf-8")
            for block in re.findall(r"```bash\n(.*?)```", text, re.S):
                for raw in block.splitlines():
                    line = re.sub(r"\s+#.*$", "", raw.strip())
                    if not line:
                        continue
                    line = re.sub(r"<[^<>]+>", "path", line)
                    line = line.replace("'@{u}'", "'path'")
                    self.assertNotRegex(
                        line,
                        r"\bgit\s+(?:hash-object|rev-list|grep)\b",
                        f"{role} prompt names a read-only-refused git command: {line}",
                    )
                    self.assertNotIn("2>/dev/null", line, f"{role} prompt uses redirection")
                    commands.append((f"opsx-{role}", line))
        script = (
            "import { checkReadOnlyShell } from "
            + repr(module.as_uri())
            + ";"
            "const input = JSON.parse(process.argv[1]);"
            "const out = input.map(([mode, command]) => "
            "[mode, command, Boolean(checkReadOnlyShell(mode, 'bash', command))]);"
            "process.stdout.write(JSON.stringify(out));"
        )
        proc = subprocess.run(
            ["node", "--input-type=module", "-e", script, json.dumps(commands)],
            cwd=_ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        for mode, command, denied in json.loads(proc.stdout):
            with self.subTest(mode=mode, command=command):
                self.assertFalse(denied, f"{mode} prompt names a refused command: {command}")

    @staticmethod
    def _allowed(mode: str) -> list[str]:
        module = _BUNDLE / "index.js"
        script = (
            "import { MODE_ALLOWLISTS } from "
            + repr(module.as_uri())
            + ";"
            "process.stdout.write(JSON.stringify(MODE_ALLOWLISTS));"
        )
        proc = subprocess.run(
            ["node", "--input-type=module", "-e", script],
            cwd=_ROOT,
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            raise AssertionError(proc.stderr)
        return json.loads(proc.stdout).get(mode, [])

    def test_guard_behavior_runs_under_node(self) -> None:
        self.assertIsNotNone(
            shutil.which("node"), "node is required to run the generated guard tests"
        )
        proc = subprocess.run(
            ["node", "--test", str(_NODE_TEST)],
            cwd=_ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("pass 14", proc.stdout)


class DshDocumentationTests(unittest.TestCase):
    """Live operator docs describe DSH execution instead of the retired claim."""

    _LIVE_DOCS = (
        "README.md",
        "AGENTS.md",
        "core/README.md",
        "core/plan-authoring.md",
        "docs/adapters.md",
        "docs/org-chart.html",
        "skills/opsx-controller/SKILL.md",
        "skills/opsx-controller/references/adapters.md",
        "adapters/dsh/support/opsx-controller-state-README.md",
        "adapters/dsh/templates/project/AGENTS.snippet.md",
    )
    _RETIRED_DSH_CLAIMS = (
        "authoring only",
        "authoring-only",
        "documentation only",
        "documentation pair",
        "unsupported for execution",
        "no agent-selection flag",
        "no executable and no validator",
    )

    def test_no_live_document_calls_dsh_authoring_only(self) -> None:
        for relative in self._LIVE_DOCS:
            text = (_ROOT / relative).read_text(encoding="utf-8")
            for line_number, line in enumerate(text.splitlines(), 1):
                lowered = line.lower()
                if "dsh" not in lowered and "dsh" not in relative.lower():
                    continue
                for claim in self._RETIRED_DSH_CLAIMS:
                    with self.subTest(path=relative, line=line_number, claim=claim):
                        self.assertNotIn(
                            claim,
                            lowered,
                            f"{relative}:{line_number} still calls DSH {claim!r}: {line}",
                        )

    def test_adapter_docs_name_modes_invocations_activation_models_and_version(self) -> None:
        text = (_ROOT / "docs/adapters.md").read_text(encoding="utf-8")
        for token in (
            "OPSX Orchestrator",
            "opsx-orchestrator",
            "opsx-explore",
            "dsh plugin --profile <profile> add",
            "Plugins > Add plugin",
            "PLAN: <path>",
            "START_CHANGE: <slug>",
            "CHANGE: <slug>",
            "[adapters.dsh]",
            "0.2.2-rc.5",
            "no validator",
            "opsx-plan",
            "opsx-controller",
            "opsx-subagent-orchestration",
            "list_subagent_models",
            "DSH skill root",
            "$DSH_HOME/skills",
            "--dsh-profile",
            "--no-activate",
            "DSH_PROFILE",
        ):
            with self.subTest(token=token):
                self.assertIn(token, text)
        for role in (
            "change-writer",
            "implementer",
            "split-materializer",
            "review",
            "integration-auditor",
            "repo-hygiene",
            "archiver",
        ):
            with self.subTest(role=role):
                self.assertIn(role, text)


class DshSkillTests(unittest.TestCase):
    """DSH installs the repository skills in a shape DSH itself discovers."""

    _PLAN_SKILL = _ROOT / "adapters" / "dsh" / "skills" / "opsx-plan" / "SKILL.md"
    _CONTROLLER_SKILL = _ROOT / "skills" / "opsx-controller" / "SKILL.md"
    _BUNDLE_README = _BUNDLE / "README.md"

    @staticmethod
    def _frontmatter(path: Path) -> tuple[dict[str, str], str]:
        text = path.read_text(encoding="utf-8")
        if not text.startswith("---\n"):
            raise AssertionError(f"{path} has no YAML frontmatter")
        block, _sep, _body = text[4:].partition("\n---\n")
        fields: dict[str, str] = {}
        for line in block.splitlines():
            if not line.strip() or line.startswith((" ", "\t")):
                continue
            key, separator, value = line.partition(":")
            if not separator:
                raise AssertionError(f"unexpected frontmatter line: {line!r}")
            fields[key.strip()] = value.strip().strip('"').strip("'")
        return fields, text

    def test_dsh_plan_skill_has_valid_dsh_frontmatter_and_dsh_paths(self) -> None:
        self.assertTrue(self._PLAN_SKILL.is_file(), "missing DSH opsx-plan skill")
        fields, text = self._frontmatter(self._PLAN_SKILL)
        self.assertEqual(fields.get("name"), "opsx-plan")
        self.assertTrue(fields.get("description"))
        self.assertEqual(fields.get("disable-model-invocation"), "true")
        for token in (
            ".opsx-controller/dsh/plan-authoring.md",
            "~/.config/opsx-controller/dsh/plan-authoring.md",
            "scripts/opsx-validate",
            ".opsx-controller/bin/opsx-validate",
            "~/.local/bin/opsx-validate",
            "opsx-validate",
            "/opsx-plan",
        ):
            with self.subTest(token=token):
                self.assertIn(token, text)
        for retired in ("$0", "$ARGUMENTS", "opsx-plan-author", "OpenCode"):
            with self.subTest(retired=retired):
                self.assertNotIn(retired, text)

    def test_dsh_controller_skill_has_the_required_dsh_frontmatter(self) -> None:
        fields, text = self._frontmatter(self._CONTROLLER_SKILL)
        self.assertEqual(fields.get("name"), "opsx-controller")
        self.assertTrue(fields.get("description"))
        self.assertIn("opsx-orchestrator", text)

    def test_generated_bundle_readme_describes_automatic_activation(self) -> None:
        text = self._BUNDLE_README.read_text(encoding="utf-8")
        for token in (
            "installer normally activates",
            "dsh plugin --profile <profile> add link:<bundle-dir>",
            "--no-activate",
            "new DSH session",
            "opsx-subagent-orchestration",
            "list_subagent_models",
        ):
            with self.subTest(token=token):
                self.assertIn(token, text)

    def test_subagent_orchestration_skill_is_model_and_user_invocable(self) -> None:
        path = (
            _ROOT
            / "adapters"
            / "dsh"
            / "skills"
            / "opsx-subagent-orchestration"
            / "SKILL.md"
        )
        self.assertTrue(path.is_file(), "missing DSH orchestration skill")
        fields, text = self._frontmatter(path)
        self.assertEqual(fields.get("name"), "opsx-subagent-orchestration")
        self.assertTrue(fields.get("description"))
        self.assertNotEqual(fields.get("disable-model-invocation"), "true")
        for token in (
            "list_subagent_models",
            "provider",
            "model",
            "reasoning_effort",
            "not reported",
            "Outcome record",
            "failure cause",
            "never run two writers against the same worktree",
            "workers must not spawn their own sub-agents",
            "only one route is authorized",
            "human gates",
            # Explicit-route mandate: omission forbidden, discovery required,
            # policy file named. The guard denies route-less calls.
            "MUST always pass an explicit authorized",
            "never omit them",
            "sub-agent-models.md",
            "mode guard denies a route-less",
        ):
            with self.subTest(token=token):
                self.assertIn(token, text)
        for token in (
            "$0",
            "$ARGUMENTS",
            "opsx-plan-author",
            "Quality (1–5)",
            "workload distribution",
            "Adaptive workload allocation",
            "rolling assessment",
            # Retired omit-by-default policy: omission must never be the
            # documented default again.
            "Default: omit route fields",
            "use the configured role model",
            "omitting them uses DSH's default sub-agent",
        ):
            with self.subTest(retired=token):
                self.assertNotIn(token, text)


if __name__ == "__main__":
    unittest.main()
