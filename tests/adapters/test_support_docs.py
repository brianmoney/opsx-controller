"""Shipped adapter support docs describe the native route, not the retired runtime.

Each executing or authoring adapter installs its
``support/opsx-controller-state-README.md`` at the client's support path. Those
files were written for the retired deterministic ``opsx-plan`` controller, so a
regression that reintroduces its state contract would send operators looking for
files the current tooling never writes.
"""

from __future__ import annotations

import unittest
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]

#: The adapter support docs that are installed at the client's support path.
SUPPORT_DOCS = (
    _ROOT / "adapters/opencode/support/opsx-controller-state-README.md",
    _ROOT / "adapters/claude-code/support/opsx-controller-state-README.md",
    _ROOT / "adapters/codex-cli/support/opsx-controller-state-README.md",
    _ROOT / "adapters/dsh/support/opsx-controller-state-README.md",
)

#: Strings that only make sense for the retired per-change controller state.
RETIRED_STATE_TOKENS = (
    "state.json",
    "max_rounds",
    "no_progress_streak",
    "opsx-reviewer",
    ".opsx-plan/workers",
    "Expected JSON fields",
)


class SupportDocTests(unittest.TestCase):
    """The installed support docs match the native execution contract."""

    def test_dsh_support_doc_describes_modes_and_activation(self) -> None:
        text = (
            _ROOT / "adapters/dsh/support/opsx-controller-state-README.md"
        ).read_text(encoding="utf-8")
        self.assertIn("opsx-orchestrator", text)
        self.assertIn(".opsx-run/", text)
        self.assertIn("plan-authoring.md", text)
        self.assertIn("dsh plugin --profile", text)
        self.assertIn("OPSX Orchestrator", text)
        self.assertIn("DSH_PROFILE", text)
        self.assertIn("--no-activate", text)
        self.assertIn("$DSH_HOME/skills", text)
        self.assertIn(".dsh/skills", text)
        self.assertIn("opsx-plan", text)
        self.assertIn("opsx-subagent-orchestration", text)
        self.assertIn("list_subagent_models", text)

    def test_support_docs_exist(self) -> None:
        for path in SUPPORT_DOCS:
            with self.subTest(path=path.name):
                self.assertTrue(path.is_file(), f"missing {path}")

    def test_support_docs_do_not_document_retired_state(self) -> None:
        for path in SUPPORT_DOCS:
            text = path.read_text(encoding="utf-8")
            for token in RETIRED_STATE_TOKENS:
                with self.subTest(path=path.relative_to(_ROOT).as_posix(), token=token):
                    self.assertNotIn(token, text)

    def test_support_docs_name_the_native_authority_and_run_state(self) -> None:
        for path in SUPPORT_DOCS:
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=path.relative_to(_ROOT).as_posix()):
                self.assertIn("opsx-orchestrator", text)
                self.assertIn(".opsx-run/", text)
                self.assertIn("plan-authoring.md", text)


if __name__ == "__main__":
    unittest.main()
