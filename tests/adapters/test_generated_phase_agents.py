"""Deterministic-generation tests for the distributed phase agents and DSH modes.

These exercise ``scripts/generate-phase-agents.py`` directly: they render every
output, byte-compare it against the committed copy, render into a temporary
directory, assert the role templates carry exactly one ``{{phase_body}}``
placeholder, and assert the per-adapter metadata survives generation.

The OpenCode distribution renders eight native roles; the DSH distribution
renders those eight presets plus the DSH-only ``explore`` scout, and its bundle
manifest, patch, guard module, and bundle README.
"""

from __future__ import annotations

import importlib.util
import contextlib
import io
import shutil
import subprocess
import sys
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_GENERATOR = _ROOT / "scripts" / "generate-phase-agents.py"

_PHASES = ("implementer", "archiver")

#: The eight native roles rendered by OpenCode. Must match the generator.
_NATIVE_ROLES = _PHASES + (
    "orchestrator",
    "change-writer",
    "review",
    "integration-auditor",
    "repo-hygiene",
    "split-materializer",
)

#: DSH renders the eight native roles plus its own read-only explore scout.
_DSH_ROLES = _NATIVE_ROLES + ("explore",)

_TEMPLATE_DIRS = (
    "adapters/opencode/agent-templates",
    "adapters/dsh/mode-templates",
)

_DSH_STATIC_OUTPUTS = (
    "adapters/dsh/opsx-modes/cordis.patch.yml",
    "adapters/dsh/opsx-modes/index.js",
    "adapters/dsh/opsx-modes/package.json",
    "adapters/dsh/opsx-modes/README.md",
)

_ROLE_TEMPLATE_COUNT = len(_NATIVE_ROLES) + 1  # OpenCode eight plus the DSH persona template

_MODEL_TOKENS = {
    "implementer": ("{env:OPSX_IMPLEMENTER_MODEL}", "{env:OPSX_IMPLEMENTER_VARIANT}"),
    "archiver": ("{env:OPSX_ARCHIVER_MODEL}", "{env:OPSX_ARCHIVER_VARIANT}"),
}


def _load_generator():
    loader = SourceFileLoader("generate_phase_agents", str(_GENERATOR))
    spec = importlib.util.spec_from_loader("generate_phase_agents", loader)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _declared_output_count(generator) -> int:
    """Derive the expected count from the declared distributions and role sets."""
    count = 0
    for _output, _template, _style, roles in generator._SPECS:
        count += 1 if roles is None else len(roles)
    return count


class RenderParityTests(unittest.TestCase):
    def setUp(self) -> None:
        self.generator = _load_generator()

    def test_every_committed_output_matches_rendered_bytes(self) -> None:
        rendered = self.generator.render_outputs(_ROOT)
        self.assertEqual(
            len(rendered),
            _declared_output_count(self.generator),
            "rendered count must follow the declared distributions and role sets",
        )
        self.assertEqual(
            set(rendered),
            {
                *(f"adapters/opencode/agents/opsx-{role}.md" for role in _NATIVE_ROLES),
                *(
                    f"adapters/dsh/opsx-modes/modes/opsx-{role}.md"
                    for role in _DSH_ROLES
                ),
                *_DSH_STATIC_OUTPUTS,
            },
        )
        for relative, expected in rendered.items():
            with self.subTest(output=relative):
                committed = (_ROOT / relative).read_bytes()
                self.assertEqual(
                    committed,
                    expected.encode("utf-8"),
                    f"{relative} is stale; run scripts/generate-phase-agents.py",
                )

    def test_render_into_temporary_directory_is_byte_identical(self) -> None:
        expected_count = _declared_output_count(self.generator)
        with tempfile.TemporaryDirectory() as tmp:
            written = self.generator.write_outputs(_ROOT, Path(tmp))
            self.assertEqual(len(written), expected_count)
            for destination in written:
                relative = destination.relative_to(tmp)
                self.assertEqual(
                    destination.read_bytes(),
                    (_ROOT / relative).read_bytes(),
                    f"temporary render differs for {relative}",
                )

    def test_generator_check_mode_passes_on_clean_tree(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(_GENERATOR), "--check"],
            cwd=_ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_check_reports_a_hand_edited_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # Build a minimal tree the checker can re-render from.
            shutil.copytree(_ROOT / "core" / "phase-agents", root / "core" / "phase-agents")
            for template_dir in _TEMPLATE_DIRS:
                shutil.copytree(_ROOT / template_dir, root / template_dir)
            rendered = self.generator.render_outputs(_ROOT)
            for relative in rendered:
                destination = root / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes((_ROOT / relative).read_bytes())

            self.assertEqual(self.generator.check_outputs(root), [])

            edits = (
                "adapters/opencode/agents/opsx-implementer.md",
                "adapters/dsh/opsx-modes/modes/opsx-review.md",
                "adapters/dsh/opsx-modes/index.js",
            )
            for relative in edits:
                with self.subTest(edited=relative):
                    edited = root / relative
                    original = edited.read_bytes()
                    edited.write_text(
                        edited.read_text(encoding="utf-8") + "\nhand edit\n",
                        encoding="utf-8",
                    )
                    self.assertEqual(self.generator.check_outputs(root), [relative])
                    edited.write_bytes(original)
                    self.assertEqual(self.generator.check_outputs(root), [])


class GenerationErrorTests(unittest.TestCase):
    """The generator fails closed on a broken canonical body or template.

    Each test builds a throwaway root holding the generator's whole input —
    ``core/phase-agents/`` plus the adapter templates — breaks exactly one
    input, and asserts both the in-process ``GenerateError`` message and the
    ``main()`` exit code with the message captured from stderr.
    """

    def setUp(self) -> None:
        self.generator = _load_generator()
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name).resolve()
        shutil.copytree(
            _ROOT / "core" / "phase-agents", self.root / "core" / "phase-agents"
        )
        for template_dir in _TEMPLATE_DIRS:
            shutil.copytree(_ROOT / template_dir, self.root / template_dir)

    def _run_main(self) -> tuple[int, str]:
        out_dir = self.root / "_out"
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            code = self.generator.main(
                ["--root", str(self.root), "--output-root", str(out_dir)]
            )
        return code, stderr.getvalue()

    def _assert_fails_closed(
        self, expected_message: str, *, assert_no_partial_write: bool = False
    ) -> None:
        with self.assertRaises(self.generator.GenerateError) as caught:
            self.generator.render_outputs(self.root)
        self.assertEqual(str(caught.exception), expected_message)

        code, stderr = self._run_main()
        self.assertEqual(code, 1)
        self.assertEqual(stderr, f"error: {expected_message}\n")

        if assert_no_partial_write:
            # main() renders the whole set before writing any file, so a failed
            # run leaves no rendered output behind.
            out_dir = self.root / "_out"
            self.assertEqual(
                [p for p in out_dir.rglob("*") if p.is_file()] if out_dir.exists() else [],
                [],
            )

    def test_missing_canonical_body_fails_closed(self) -> None:
        missing = self.root / "core" / "phase-agents" / "archiver.md"
        missing.unlink()
        self._assert_fails_closed(f"missing canonical body: {missing}")

    def test_missing_template_fails_closed(self) -> None:
        missing = (
            self.root / "adapters" / "opencode" / "agent-templates" / "opsx-archiver.md.tmpl"
        )
        missing.unlink()
        self._assert_fails_closed(f"missing template: {missing}")

    def test_placeholder_count_mismatch_fails_closed(self) -> None:
        template = (
            self.root
            / "adapters"
            / "opencode"
            / "agent-templates"
            / "opsx-implementer.md.tmpl"
        )
        body = template.read_text(encoding="utf-8").replace("{{phase_body}}", "")

        for count, text in ((0, body), (2, body + "\n{{phase_body}}\n{{phase_body}}\n")):
            with self.subTest(placeholder_count=count):
                template.write_text(text, encoding="utf-8")
                self._assert_fails_closed(
                    f"{template} must contain exactly one {{{{phase_body}}}} "
                    f"placeholder, found {count}"
                )

    def test_empty_canonical_body_fails_closed(self) -> None:
        """E2: a body file that exists but carries no text."""
        empty = self.root / "core" / "phase-agents" / "archiver.md"
        empty.write_text("\n", encoding="utf-8")
        self._assert_fails_closed(
            f"empty canonical body: {empty}", assert_no_partial_write=True
        )

    def test_double_brace_in_dsh_persona_fails_closed(self) -> None:
        body = self.root / "core" / "phase-agents" / "review.md"
        body.write_text(
            body.read_text(encoding="utf-8") + "\nExample token: {{model}}\n",
            encoding="utf-8",
        )
        self._assert_fails_closed(
            "rendered persona adapters/dsh/opsx-modes/modes/opsx-review.md "
            "contains a '{{' sequence; DSH persona interpolation would fail",
            assert_no_partial_write=True,
        )

    def test_missing_dsh_orchestrator_preamble_fails_closed(self) -> None:
        missing = (
            self.root
            / "adapters"
            / "dsh"
            / "mode-templates"
            / "orchestrator-preamble.md"
        )
        missing.unlink()
        self._assert_fails_closed(f"missing DSH orchestrator preamble: {missing}")

    def test_unknown_header_style_fails_closed(self) -> None:
        """E5: a ``_SPECS`` entry names a style ``_insert_header`` does not know."""
        original = self.generator._SPECS
        self.generator._SPECS = tuple(
            (output, template, "bogus", roles) for output, template, _style, roles in original
        )
        self.addCleanup(setattr, self.generator, "_SPECS", original)
        self._assert_fails_closed(
            "unknown header style: bogus", assert_no_partial_write=True
        )


class TemplateShapeTests(unittest.TestCase):
    def test_every_role_template_has_exactly_one_placeholder(self) -> None:
        templates = []
        for template_dir in _TEMPLATE_DIRS:
            templates.extend(sorted((_ROOT / template_dir).glob("*.tmpl")))
        role_templates = [
            template
            for template in templates
            if template.name not in {
                "cordis.patch.yml.tmpl",
                "index.js.tmpl",
                "package.json.tmpl",
                "bundle-README.md.tmpl",
            }
        ]
        self.assertEqual(
            len(role_templates),
            _ROLE_TEMPLATE_COUNT,
            "expected the eight OpenCode templates plus the DSH persona template",
        )
        for template in role_templates:
            with self.subTest(template=str(template.relative_to(_ROOT))):
                text = template.read_text(encoding="utf-8")
                self.assertEqual(
                    text.count("{{phase_body}}"),
                    1,
                    "role template must expose exactly one {{phase_body}} placeholder",
                )

    def test_static_dsh_templates_have_no_phase_body_placeholder(self) -> None:
        for name in (
            "cordis.patch.yml.tmpl",
            "index.js.tmpl",
            "package.json.tmpl",
            "bundle-README.md.tmpl",
        ):
            path = _ROOT / "adapters" / "dsh" / "mode-templates" / name
            with self.subTest(template=name):
                self.assertTrue(path.is_file(), f"missing {path}")
                self.assertNotIn("{{phase_body}}", path.read_text(encoding="utf-8"))

    def test_canonical_bodies_avoid_client_specific_steps(self) -> None:
        forbidden = (
            "CLAUDE.md",
            "DeepSeek Harness",
            "dsh-worker",
            "opencode",
            "OpenCode",
            "Codex",
        )
        for role in _DSH_ROLES:
            text = (_ROOT / "core" / "phase-agents" / f"{role}.md").read_text(
                encoding="utf-8"
            )
            for token in forbidden:
                with self.subTest(role=role, token=token):
                    self.assertNotIn(
                        token,
                        text,
                        f"client-specific {token!r} leaked into {role} canonical body",
                    )

    def test_canonical_bodies_are_exactly_the_rendered_set(self) -> None:
        bodies = {
            path.stem
            for path in (_ROOT / "core" / "phase-agents").glob("*.md")
        }
        self.assertEqual(bodies, set(_DSH_ROLES))


class MetadataPreservationTests(unittest.TestCase):
    """The client metadata survives generation, keyed to the roles each renders."""

    def setUp(self) -> None:
        self.generator = _load_generator()

    def test_generated_header_present_in_first_lines(self) -> None:
        # Driven by the generator's rendered key set, covering every output.
        for relative in self.generator.render_outputs(_ROOT):
            with self.subTest(output=relative):
                head = (_ROOT / relative).read_text(encoding="utf-8").splitlines()[:3]
                joined = "\n".join(head)
                self.assertIn("generate-phase-agents.py", joined)
                name = Path(relative).name
                if name.startswith("opsx-") and name.endswith(".md"):
                    role = name[len("opsx-") : -len(".md")]
                    self.assertIn(f"core/phase-agents/{role}.md", joined)

    def test_opencode_env_tokens_survive(self) -> None:
        for phase, tokens in _MODEL_TOKENS.items():
            text = (
                _ROOT / "adapters/opencode/agents" / f"opsx-{phase}.md"
            ).read_text(encoding="utf-8")
            for token in tokens:
                with self.subTest(phase=phase, token=token):
                    self.assertIn(token, text)

    def test_dsh_persona_marker_is_an_html_comment(self) -> None:
        for role in _DSH_ROLES:
            path = _ROOT / "adapters/dsh/opsx-modes/modes" / f"opsx-{role}.md"
            with self.subTest(role=role):
                first = path.read_text(encoding="utf-8").splitlines()[0]
                self.assertTrue(first.startswith("<!-- Generated by scripts/generate-phase-agents.py"))
                self.assertTrue(first.endswith("-->"))
                self.assertIn(f"core/phase-agents/{role}.md", first)


if __name__ == "__main__":
    unittest.main()
