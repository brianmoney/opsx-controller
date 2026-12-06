"""Contract tests for the plan-level OpenCode orchestrator surface.

These are static contract checks: the orchestrator must stay delegation-only,
the plan-authoring reference must declare the acceptance tier and the optional
`human_gates` stop list, and the plan-authoring command must require both.
"""

from __future__ import annotations

import unittest
from pathlib import Path

_REPO = Path(__file__).resolve().parents[2]

_ORCHESTRATOR = _REPO / "adapters" / "opencode" / "agents" / "opsx-orchestrator.md"
_PLAN_AUTHORING = _REPO / "core" / "plan-authoring.md"
_PLAN_COMMAND = _REPO / "adapters" / "opencode" / "commands" / "opsx-plan.md"


def _flat(text: str) -> str:
    """Collapse markdown line wrapping so multi-line phrases stay assertable."""
    return " ".join(text.split())


def _table_row(text: str, dimension: str) -> str:
    """Return one markdown table row as ``dimension | value``."""
    for line in text.splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells and cells[0] == dimension:
            return " | ".join(cells)
    raise AssertionError(f"missing table row for {dimension!r}")


class PlanOrchestratorContractTests(unittest.TestCase):
    def test_orchestrator_is_delegation_only(self) -> None:
        text = _ORCHESTRATOR.read_text(encoding="utf-8")
        self.assertIn("edit: deny", text)
        self.assertIn("bash: deny", text)
        self.assertIn("task: allow", text)
        self.assertIn("question: allow", text)
        self.assertIn('"opsx-supervision": allow', text)
        self.assertNotIn("bash: allow", text)
        self.assertNotIn("edit: allow", text)

    def test_orchestrator_resolves_acceptance_tier_with_precedence(self) -> None:
        text = _ORCHESTRATOR.read_text(encoding="utf-8")
        self.assertIn("explicit invocation value", text)
        self.assertIn("plan frontmatter", text)
        self.assertIn("default `poc`", text)
        # The tier must be recorded with its source, not guessed from the title.
        self.assertIn("its source", text)
        self.assertIn("Do not infer the tier from the plan title", text)

    def test_budget_is_a_wall_clock_guard_not_a_dispatch_cap(self) -> None:
        text = _ORCHESTRATOR.read_text(encoding="utf-8")
        flat = _flat(text)
        self.assertIn("## Runaway guard and budget", text)
        self.assertIn(
            "The only runaway guard is a genuine wall-clock limit",
            flat,
        )
        self.assertIn("When that limit is exceeded", flat)
        self.assertIn("never invent or reset a budget", flat)
        self.assertIn("optional `BUDGET` value, or a plan budget", flat)
        # The retired per-tier dispatch cap must not come back.
        for retired in (
            "MAX_DISPATCHES",
            "tier default",
            "always in force",
            "Check the budget before every dispatch",
        ):
            with self.subTest(retired=retired):
                self.assertNotIn(retired, text)

    def test_the_tier_selects_the_pipeline_not_just_the_threshold(self) -> None:
        text = _ORCHESTRATOR.read_text(encoding="utf-8")
        flat = _flat(text)
        # Resolution order is node override, then invocation, then plan, then poc.
        self.assertIn(
            "Resolve it as the selected node's `**Acceptance:**` override, then "
            "the explicit invocation value, then the plan frontmatter, then "
            "`poc`",
            flat,
        )
        self.assertIn(
            "Neither a node override nor an explicit invocation value lowers a "
            "mandatory gate or a human gate.",
            flat,
        )
        # poc and phase run one stage set; phase gates add no stage.
        self.assertIn("### `poc` and `phase`: one stage set", text)
        self.assertIn(
            "Both tiers run the same stages and the same archive handoff",
            flat,
        )
        self.assertIn(
            "A named phase gate or phase threshold may block at `phase`; it "
            "does not add a stage.",
            flat,
        )
        # The old per-tier pipeline split and cheap-tier exclusions are retired.
        for retired in (
            "The tier selects the pipeline, not only what may block.",
            "**`poc`** — stages 1, 2",
            "the evidence packet, and the coverage matrix are not required",
        ):
            with self.subTest(retired=retired):
                self.assertNotIn(retired, text)

    def test_release_keeps_the_full_ceremony(self) -> None:
        text = _ORCHESTRATOR.read_text(encoding="utf-8")
        flat = _flat(text)
        self.assertIn(
            "`release` runs the same stages, plus:", flat
        )
        self.assertIn("Fresh integration audit", flat)
        for check in (
            "tracked-tree-clean",
            "source-manifest-at-head",
            "plan-at-head",
            "archive-commit-implementation-paths",
            "run-state-ignored",
            "evidence-at-head",
            "next-change-readiness",
            "local-only-delivery",
            "fresh-checkout-checks",
        ):
            with self.subTest(check=check):
                self.assertIn(check, text)
        # An audit is release-only; the other tiers keep the archiver record.
        self.assertIn(
            "There is no phase audit exception and no separate record-only "
            "audit dispatch. An audit is release-only",
            flat,
        )

    def test_plan_authoring_declares_acceptance(self) -> None:
        text = _PLAN_AUTHORING.read_text(encoding="utf-8")
        self.assertIn("acceptance: poc", text)
        self.assertIn("`poc`", text)
        self.assertIn("`phase`", text)
        self.assertIn("`release`", text)
        self.assertIn("explicit invocation value", text)

    def test_plan_command_requires_acceptance(self) -> None:
        text = _PLAN_COMMAND.read_text(encoding="utf-8")
        self.assertIn("acceptance: poc | phase | release", text)
        self.assertIn("Confirm the frontmatter declares `acceptance`", text)

    def test_plan_authoring_declares_human_gates(self) -> None:
        text = _PLAN_AUTHORING.read_text(encoding="utf-8")
        flat = _flat(text)
        # The frontmatter example carries the field and marks it optional.
        self.assertIn("human_gates:", text)
        self.assertIn("optional", text)
        self.assertIn(
            "`human_gates` is an optional list of exact change slugs "
            "declared in the same plan",
            flat,
        )
        # A listed change is operator-gated and never started.
        self.assertIn("operator-gated for a model-level plan run", flat)
        self.assertIn("the `opsx-orchestrator` stops before it", flat)
        self.assertIn(
            "does not author, implement, review, or archive it", flat
        )
        self.assertIn("reports the resume instruction", flat)
        self.assertIn(
            "A later change whose dependency is a gated change is not "
            "started either",
            flat,
        )

    def test_plan_authoring_distinguishes_human_gates_from_pause_before(self) -> None:
        text = _PLAN_AUTHORING.read_text(encoding="utf-8")
        flat = _flat(text)
        self.assertIn(
            "distinct from `pause_before`, and neither substitutes for the "
            "other",
            flat,
        )
        self.assertIn("a run-level stop before the change", flat)
        self.assertIn("compiled TOML manifest", flat)
        self.assertIn("an approval step in the compiled DAG", flat)

    def test_plan_authoring_human_gates_absence_and_unknown_slug(self) -> None:
        text = _PLAN_AUTHORING.read_text(encoding="utf-8")
        flat = _flat(text)
        self.assertIn(
            "An absent or empty `human_gates` field means no human gates",
            flat,
        )
        self.assertIn(
            "every planned change is treated as orchestrator-owned", flat
        )
        self.assertIn("authoring defect", flat)
        self.assertIn("fails closed at preflight", flat)
        # The field stays out of the manifest and out of the compiled path.
        self.assertIn("adds no manifest key", flat)

    def test_plan_command_requires_human_gates(self) -> None:
        text = _PLAN_COMMAND.read_text(encoding="utf-8")
        flat = _flat(text)
        self.assertIn(
            "Declare `human_gates` in the frontmatter when the plan contains "
            "an operator-gated change",
            flat,
        )
        self.assertIn(
            "every listed slug must also appear as a `### Change:` heading",
            flat,
        )
        self.assertIn("not a compiled-manifest `pause_before` gate", flat)
        # Authoring defects are fixed before the plan is reported complete.
        self.assertIn("authoring defect", flat)
        self.assertIn("preflight", flat)
        # The final response must report the declared gates.
        self.assertIn("the declared `human_gates`", flat)

    def test_plan_command_documents_human_gates_override(self) -> None:
        text = _PLAN_COMMAND.read_text(encoding="utf-8")
        flat = _flat(text)
        self.assertIn(
            "`HUMAN_GATES` value passed to a model-level run replaces the "
            "frontmatter list for that run",
            flat,
        )
        self.assertIn("runtime input, not an authoring edit", flat)

    def test_delegated_shell_instructions_match_the_delegate_denies(self) -> None:
        text = _ORCHESTRATOR.read_text(encoding="utf-8")
        flat = _flat(text)
        self.assertIn("## Delegated shell instructions", text)
        # Commands run under the child's rules, checked before dispatch.
        self.assertIn(
            "every command runs inside a child under **that child's own** "
            "configured permission rules",
            flat,
        )
        self.assertIn(
            "Compare each command form you intend to name with the target "
            "child's configured deny rules",
            flat,
        )
        # Absolute interpreter path, never a `source` activation preamble.
        self.assertIn("`<repo>/.venv/bin/python -m pytest`", flat)
        self.assertIn(
            "Never instruct a child to `source` an activation script",
            flat,
        )
        # No laundering a denied form through a shell or env wrapper.
        self.assertIn(
            "Do not reach the same command through `bash -c`, `sh -c`, `eval`, "
            "or `env`",
            flat,
        )
        # One read-only command per dispatch, not a batched script.
        self.assertIn(
            "Dispatch separate commands rather than a batched or compound "
            "script",
            flat,
        )
        # No permission change and no edit of a child's configuration.
        self.assertIn(
            "Never request, propose, or perform a permission change, and never "
            "edit a child's configuration",
            flat,
        )
        self.assertIn(
            "which denies `source *`, `bash *`, `sh *`, `eval *`, and `env *`",
            flat,
        )

    def test_a_delegate_denial_is_a_dispatch_defect(self) -> None:
        text = _ORCHESTRATOR.read_text(encoding="utf-8")
        flat = _flat(text)
        self.assertIn(
            "A permission denial returned by a delegate is your own dispatch "
            "defect",
            flat,
        )
        self.assertIn("never a failed gate and never a check result", flat)
        # Record the denial, then exactly one permitted re-dispatch.
        self.assertIn(
            "Record the delegate and the denied command text, then re-dispatch "
            "the same work **once**",
            flat,
        )
        self.assertIn(
            "A denial on that single re-dispatch is terminal",
            flat,
        )
        self.assertIn("do not attempt a third form", flat)
        self.assertIn(
            "record the gate as **unqualified** naming what would qualify it",
            flat,
        )
        self.assertIn(
            "Never report an unqualified gate as a pass — name the gate, the "
            "delegate, and the denied command",
            flat,
        )
        # With no permitted delegate form at all, the conductor escalates the
        # command or substitutes a permitted read-only equivalent; it never
        # widens permissions to proceed.
        self.assertIn(
            "**No permitted delegate form.** When the only command form that "
            "reaches the result is one the delegate's configuration denies, "
            "record the denial (the delegate and the denied command text), "
            "name the command to the operator as an operator command or "
            "replace it with a permitted read-only equivalent, and never widen "
            "a permission, edit a configuration, or substitute a "
            "wider-permission delegate to proceed.",
            flat,
        )

    def test_no_wider_permission_substitute_clears_a_gate(self) -> None:
        text = _ORCHESTRATOR.read_text(encoding="utf-8")
        flat = _flat(text)
        self.assertIn(
            "A gate that requires a specific read-only worker is cleared only "
            "by a fresh dispatch of that worker",
            flat,
        )
        self.assertIn(
            "supplies supporting context only and cannot clear the gate, "
            "however review-shaped its output",
            flat,
        )

    def test_a_denied_gate_is_not_obtained(self) -> None:
        text = _ORCHESTRATOR.read_text(encoding="utf-8")
        flat = _flat(text)
        # Not obtained is distinguished from a check that ran and failed.
        self.assertIn(
            "A check a delegate denied is **not obtained**: distinguish it "
            "from a check that ran and failed",
            flat,
        )
        self.assertIn(
            "was **not obtained** because the contracted delegate denied the "
            "command",
            flat,
        )
        self.assertIn(
            "recorded as not-obtained and distinct from a check that ran and "
            "failed, never as a pass",
            flat,
        )


class AdvisorySizingObservationTests(unittest.TestCase):
    """Plan authoring records advisory sizing and splits only orthogonal work."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.reference = _PLAN_AUTHORING.read_text(encoding="utf-8")
        cls.flat_reference = _flat(cls.reference)
        cls.command = _PLAN_COMMAND.read_text(encoding="utf-8")
        cls.flat_command = _flat(cls.command)

    def test_reference_publishes_the_advisory_sizing_range(self) -> None:
        self.assertIn("### One Feature, One Node", self.reference)
        expected = {
            "Named surfaces": "~3",
            "Pages / endpoints / routes": "~3",
            "Acceptance scenarios": "~5",
            "Tasks": "~12",
            "Expected production diff": (
                "~1000 changed lines (additions + deletions), excluding tests, "
                "fixtures, and docs"
            ),
        }
        for dimension, maximum in expected.items():
            with self.subTest(dimension=dimension):
                self.assertEqual(
                    _table_row(self.reference, dimension),
                    f"{dimension} | {maximum}",
                )
        self.assertIn("| Observation | Advisory only |", self.reference)
        self.assertIn(
            "They are observations recorded with the change, never a blocking "
            "gate:",
            self.flat_reference,
        )

    def test_reference_defines_a_named_surface(self) -> None:
        self.assertIn(
            "is a distinct externally observable contract:",
            self.flat_reference,
        )
        self.assertIn(
            "an API endpoint group, a CLI command group, a page/UI route, a "
            "freshness or persistence contract, an error taxonomy, or a cache layer.",
            self.flat_reference,
        )
        self.assertIn(
            "A page that adds an API endpoint counts as both.",
            self.flat_reference,
        )

    def test_reference_splits_only_genuinely_orthogonal_work(self) -> None:
        self.assertIn(
            "Decompose only where a change would combine genuinely orthogonal "
            "capabilities, or where the pieces must be independent "
            "deploy/rollback units.",
            self.flat_reference,
        )
        self.assertIn(
            "do not split because the diff is large: review the actual cohesion.",
            self.flat_reference,
        )
        self.assertIn(
            "The advisory counts below exist to start a conversation about "
            "cohesion, not to authorize a mechanical split.",
            self.flat_reference,
        )
        # The retired mandatory cross-surface split must not return.
        self.assertNotIn("The mandatory split rule", self.flat_reference)
        self.assertNotIn("SHALL be split", self.flat_reference)

    def test_command_records_the_advisory_observation_not_a_gate(self) -> None:
        self.assertIn(
            "Record an **advisory** sizing observation for each change before "
            "writing it: an approximate named-surface count, "
            "pages/endpoints/routes, acceptance scenarios, tasks, and expected "
            "production diff.",
            self.flat_command,
        )
        self.assertIn("These counts are observations, never gates.", self.flat_command)
        self.assertIn(
            "Apply the advisory surface heuristic to every change before writing "
            "it: around 3 named surfaces (one primary plus at most two "
            "supporting), 3 pages/endpoints/routes, 5 acceptance scenarios, 12 "
            "tasks, and around 1000 expected production changed lines "
            "(additions + deletions), excluding tests, fixtures, and docs.",
            self.flat_command,
        )

    def test_command_treats_exceeding_a_capacity_as_a_cohesion_signal(self) -> None:
        self.assertIn(
            "One cohesive feature is one node by default; split only when the "
            "work is genuinely orthogonal (two unrelated capabilities) or must "
            "be delivered as independent deploy/rollback units.",
            self.flat_command,
        )
        self.assertIn(
            "A large cohesive change does not split merely because it crosses a "
            "numeric threshold.",
            self.flat_command,
        )
        self.assertIn(
            "Exceeding one is a signal to examine cohesion, not an automatic "
            "split.",
            self.flat_command,
        )
        self.assertNotIn(
            "Split a change before writing it when it spans",
            self.flat_command,
        )

    def test_command_self_verifies_and_reports_the_observation(self) -> None:
        self.assertIn(
            "Verify each change's advisory sizing observation is recorded "
            "(named surfaces, pages/endpoints/routes, acceptance scenarios, "
            "tasks, and expected production diff)",
            self.flat_command,
        )
        self.assertIn(
            "A large cohesive change stays one node; propose a split only when "
            "the work is genuinely orthogonal or must roll back independently.",
            self.flat_command,
        )
        self.assertIn(
            "Report the recorded advisory sizing observation for each change, "
            "and any change it proposed for a split",
            self.flat_command,
        )


if __name__ == "__main__":
    unittest.main()
