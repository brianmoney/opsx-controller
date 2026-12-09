"""Behavior tests for the run-mode, stage-set, tier, ledger, and denial rules.

The native orchestrator is a prompt-only surface, so the cases below exercise
the pure decision protocol in ``run_mode_fixture.py``: entry-mode selection
between a named plan and a standalone already-authored change, the
``poc``/``phase`` stage set with the release-only fresh audit, tier precedence
with its recorded source, a node override's single-node scope, the bounded
six-field ledger row, and the permission-denial rule.

They prove the normative protocol, not live model behavior. They do **not**
prove that a dispatched session obeys the prose, and they assert no model
output quality.

Not applicable to this change, and recorded rather than dropped: there is no
API, no page or route, no CLI surface of its own, no tenant or authentication
guard, and no cache. Each absent category therefore has no case here.
"""

from __future__ import annotations

import unittest

from tests.adapters import run_mode_fixture as fx


class ModeSelectionTests(unittest.TestCase):
    """A named plan and a standalone change are distinct entry routes."""

    def test_a_named_plan_authors_its_changes(self) -> None:
        selection = fx.select_mode(
            plan="openspec/plans/plan.md",
            plan_path="openspec/plans/plan.md",
        )
        self.assertTrue(selection.ok, selection.defects)
        self.assertEqual(selection.mode, "named-plan")
        self.assertTrue(selection.authors_change)
        self.assertEqual(selection.defects, ())

    def test_start_change_selects_one_already_authored_change(self) -> None:
        selection = fx.select_mode(
            plan_path="none",
            start_change="add-cache-expiry",
        )
        self.assertTrue(selection.ok, selection.defects)
        self.assertEqual(selection.mode, "standalone")
        self.assertEqual(selection.change, "add-cache-expiry")
        self.assertFalse(selection.authors_change)

    def test_change_with_no_plan_is_the_second_standalone_form(self) -> None:
        selection = fx.select_mode(
            plan_path="none",
            change="add-cache-expiry",
        )
        self.assertTrue(selection.ok, selection.defects)
        self.assertEqual(selection.mode, "standalone")
        self.assertEqual(selection.change, "add-cache-expiry")
        self.assertFalse(selection.authors_change)

    def test_standalone_never_authors(self) -> None:
        for selection in (
            fx.select_mode(plan_path="none", start_change="one-change"),
            fx.select_mode(plan_path="none", change="one-change"),
        ):
            with self.subTest(change=selection.change):
                self.assertFalse(selection.authors_change)

        asking = fx.select_mode(
            plan_path="none",
            start_change="one-change",
            authors_change=True,
        )
        self.assertFalse(asking.ok)
        self.assertIn("standalone-cannot-author", asking.defects)

    def test_plan_none_is_a_rejected_input_not_standalone(self) -> None:
        selection = fx.select_mode(plan="none", plan_path="none")
        self.assertFalse(selection.ok)
        self.assertIn("plan-none-is-not-a-standalone-form", selection.defects)

    def test_an_omitted_plan_path_is_a_missing_input(self) -> None:
        for selection in (
            fx.select_mode(plan="openspec/plans/plan.md"),
            fx.select_mode(start_change="one-change"),
        ):
            with self.subTest(mode=selection.mode):
                self.assertFalse(selection.ok)
                self.assertIn("plan-path-omitted", selection.defects)

    def test_a_named_plan_with_a_standalone_selector_is_refused(self) -> None:
        selection = fx.select_mode(
            plan="openspec/plans/plan.md",
            plan_path="openspec/plans/plan.md",
            start_change="one-change",
        )
        self.assertFalse(selection.ok)
        self.assertIn("plan-with-start-change", selection.defects)

    def test_a_standalone_run_names_exactly_one_change(self) -> None:
        both = fx.select_mode(
            plan_path="none",
            start_change="one-change",
            change="another-change",
        )
        self.assertFalse(both.ok)
        self.assertIn("both-standalone-selectors", both.defects)

        many = fx.select_mode(plan_path="none", change="one,two")
        self.assertFalse(many.ok)
        self.assertIn("standalone-selects-more-than-one-change", many.defects)

        none = fx.select_mode(plan_path="none")
        self.assertFalse(none.ok)
        self.assertIn("standalone-without-slug", none.defects)

    def test_a_standalone_plan_path_is_exactly_none(self) -> None:
        selection = fx.select_mode(
            plan_path="openspec/plans/plan.md",
            start_change="one-change",
        )
        self.assertFalse(selection.ok)
        self.assertIn("standalone-plan-path-not-none", selection.defects)


class StageSetTests(unittest.TestCase):
    """poc and phase share one stage set; release adds only its own."""

    def test_poc_and_phase_run_the_same_stage_set(self) -> None:
        poc = fx.stages_for("poc")
        phase = fx.stages_for("phase")
        self.assertEqual(poc, phase)
        self.assertEqual(poc, fx.STAGE_IDS)

    def test_the_stage_set_is_the_contract_list_in_order(self) -> None:
        self.assertEqual(
            fx.stages_for("phase"),
            (
                "resolve",
                "author",
                "validate",
                "implement",
                "review",
                "fix-while-narrowing",
                "archive",
                "handoff-record",
                "record",
            ),
        )

    def test_author_is_present_only_on_a_named_plan(self) -> None:
        self.assertIn("author", fx.stages_for("poc", "named-plan"))
        self.assertNotIn("author", fx.stages_for("poc", "standalone"))
        self.assertNotIn("author", fx.stages_for("release", "standalone"))

    def test_release_adds_exactly_one_fresh_auditor(self) -> None:
        for mode in fx.MODES:
            with self.subTest(mode=mode):
                self.assertEqual(fx.audit_dispatches("release", mode), ("opsx-integration-auditor",))
                self.assertEqual(fx.audit_dispatches("poc", mode), ())
                self.assertEqual(fx.audit_dispatches("phase", mode), ())

    def test_release_adds_only_its_own_two_stages(self) -> None:
        release = fx.stages_for("release")
        self.assertEqual(
            set(release) - set(fx.stages_for("phase")),
            set(fx.RELEASE_ONLY_STAGES),
        )
        for retired in fx.RETIRED_STAGE_IDS:
            with self.subTest(retired=retired):
                self.assertNotIn(retired, release)

    def test_a_dropped_or_reordered_stage_changes_the_result(self) -> None:
        # Sentinels so a later edit that drops, adds, or reorders a stage fails.
        stages = fx.stages_for("phase")
        self.assertEqual(len(stages), len(fx.STAGE_IDS))
        self.assertEqual(stages[:3], ("resolve", "author", "validate"))
        self.assertEqual(
            stages[-2:], ("handoff-record", "record"), "record must end the list"
        )
        self.assertEqual(
            stages[3:6], ("implement", "review", "fix-while-narrowing")
        )

    def test_an_unknown_tier_or_mode_is_refused(self) -> None:
        with self.assertRaises(ValueError):
            fx.stages_for("final")
        with self.assertRaises(ValueError):
            fx.stages_for("poc", "plan")


class TierResolutionTests(unittest.TestCase):
    """Tier precedence is node, invocation, plan, then poc, with its source."""

    def test_the_precedence_order_and_recorded_source(self) -> None:
        cases = (
            (("phase", "release", "poc"), ("phase", "node")),
            ((None, "release", "poc"), ("release", "invocation")),
            ((None, None, "release"), ("release", "plan")),
            ((None, None, None), ("poc", "default")),
        )
        for arguments, (tier, source) in cases:
            with self.subTest(arguments=arguments):
                resolution = fx.resolve_tier(*arguments)
                self.assertEqual(resolution.tier, tier)
                self.assertEqual(resolution.source, source)
                self.assertIn(resolution.source, fx.TIER_SOURCES)

    def test_a_node_override_beats_the_invocation_value(self) -> None:
        resolution = fx.resolve_tier("poc", "release")
        self.assertEqual((resolution.tier, resolution.source), ("poc", "node"))

    def test_an_invalid_value_is_refused(self) -> None:
        for arguments in (
            ("final", None, None),
            (None, "final", None),
            (None, None, "final"),
        ):
            with self.subTest(arguments=arguments):
                with self.assertRaises(ValueError):
                    fx.resolve_tier(*arguments)

    def test_an_empty_string_is_an_absent_field(self) -> None:
        resolution = fx.resolve_tier("", "", "")
        self.assertEqual((resolution.tier, resolution.source), ("poc", "default"))


class NodeTierScopeTests(unittest.TestCase):
    """A node override applies to one node and never lowers a gate."""

    def test_a_node_override_applies_to_that_node_only(self) -> None:
        overridden = fx.tier_for_node(
            "poc-child", "poc", "release", plan_tier="release"
        )
        sibling = fx.tier_for_node("phase-sibling", None, "release", plan_tier="release")
        self.assertEqual(overridden.tier, "poc")
        self.assertEqual(overridden.source, "node")
        self.assertEqual(sibling.tier, "release")
        self.assertEqual(sibling.source, "resolved")

    def test_the_plan_tier_keeps_its_mandatory_gates(self) -> None:
        node = fx.tier_for_node(
            "poc-child", "poc", "release", plan_tier="release"
        )
        self.assertEqual(node.plan_tier, "release")
        # The plan's release gates stay in force for the phase as a whole.
        self.assertEqual(node.mandatory_gates, fx.gates_for("release"))
        self.assertIn("release-qualification", node.mandatory_gates)

    def test_a_node_override_never_narrows_the_gate_set(self) -> None:
        for plan_tier in fx.TIERS:
            with self.subTest(plan_tier=plan_tier):
                node = fx.tier_for_node(
                    "child", "poc", "poc", plan_tier=plan_tier
                )
                self.assertEqual(node.mandatory_gates, fx.gates_for(plan_tier))
                self.assertLessEqual(
                    fx.gates_for("poc"), node.mandatory_gates | fx.gates_for("poc")
                )

    def test_a_human_gate_survives_any_tier(self) -> None:
        for tier in fx.TIERS:
            with self.subTest(tier=tier):
                node = fx.tier_for_node(
                    "gated", "poc", tier, plan_tier=tier, human_gated=True
                )
                self.assertTrue(node.human_gate_preserved)

    def test_an_invalid_override_is_refused(self) -> None:
        with self.assertRaises(ValueError):
            fx.tier_for_node("child", "final", "poc")


class LedgerRowTests(unittest.TestCase):
    """The ledger row is bounded to six fields with no record-only dispatch."""

    def _row(self, **extra: str) -> dict[str, str]:
        values = {
            "change": "add-cache-expiry",
            "stage": "implement",
            "dispatch": "opsx-implementer",
            "gate result": "pending",
            "evidence path": ".opsx-run/run-1/events.jsonl",
            "next action": "review",
        }
        values.update(extra)
        return values

    def test_the_row_is_exactly_the_six_contract_fields(self) -> None:
        self.assertEqual(
            fx.LEDGER_FIELDS,
            (
                "change",
                "stage",
                "dispatch",
                "gate result",
                "evidence path",
                "next action",
            ),
        )
        row = fx.ledger_row(self._row())
        self.assertEqual(tuple(row), fx.LEDGER_FIELDS)

    def test_a_seventh_field_is_refused(self) -> None:
        with self.assertRaises(ValueError) as caught:
            fx.ledger_row(self._row(**{"round": "2"}))
        self.assertIn("round", str(caught.exception))

    def test_a_missing_field_is_refused(self) -> None:
        values = self._row()
        del values["evidence path"]
        with self.assertRaises(ValueError) as caught:
            fx.ledger_row(values)
        self.assertIn("evidence path", str(caught.exception))

    def test_a_record_only_dispatch_is_never_allowed(self) -> None:
        self.assertFalse(fx.record_only_dispatch_allowed())
        self.assertFalse(fx.RECORD_ONLY_DISPATCH_ALLOWED)


class DenialDecisionTests(unittest.TestCase):
    """One reformulation, then an unqualified stage, then refusal."""

    def test_the_denial_sequence(self) -> None:
        self.assertEqual(fx.denial_decision(1), "redispatch-once")
        self.assertEqual(fx.denial_decision(2), "unqualified")
        for attempt in (3, 4, 99):
            with self.subTest(attempt=attempt):
                self.assertEqual(fx.denial_decision(attempt), "refused")
        self.assertEqual(
            set(fx.DENIAL_DECISIONS), {"redispatch-once", "unqualified", "refused"}
        )

    def test_a_denial_is_not_a_failed_check(self) -> None:
        self.assertFalse(fx.DENIAL_IS_A_FAILED_CHECK)

    def test_an_invalid_attempt_is_refused(self) -> None:
        for attempt in (0, -1):
            with self.subTest(attempt=attempt):
                with self.assertRaises(ValueError):
                    fx.denial_decision(attempt)


if __name__ == "__main__":
    unittest.main()
