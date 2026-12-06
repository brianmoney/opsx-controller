"""Behavior tests for the plan convergence controls.

The runtime is prompt-only, so the cases below exercise the pure decision
protocol in ``convergence_fixture.py``: finding classification and scope,
fix-while-narrowing keyed to stable blocker identity, advisory sizing, the
reviewer's coverage and field-inventory adjudication, honest cost
presentation, and the stale-idle-marker rule. They prove the normative
protocol, not live model behavior.

Two families live here:

* **Behavior tests** over ``convergence_fixture.py`` — the decision protocol.
* **Static contract tests** over the shipped agent and authoring surfaces. A
  prompt surface is the product, so structural contract facts are asserted in
  their section rather than by quoting retired prose.
"""

from __future__ import annotations

import inspect
import re
import unittest
from pathlib import Path

from tests.adapters import convergence_fixture as fx
from tests.adapters import handoff_fixture as handoff_fx
from tests.adapters import run_mode_fixture as run_mode
from tests.adapters import split_fixture as split_fx

_REPO = Path(__file__).resolve().parents[2]

_ORCHESTRATOR = _REPO / "adapters" / "opencode" / "agents" / "opsx-orchestrator.md"
_REVIEW = _REPO / "adapters" / "opencode" / "agents" / "opsx-review.md"
_CHANGE_WRITER = _REPO / "adapters" / "opencode" / "agents" / "opsx-change-writer.md"
_IMPLEMENTER_BODY = _REPO / "core" / "phase-agents" / "implementer.md"
_PLAN_AUTHORING = _REPO / "core" / "plan-authoring.md"
_PLAN_COMMAND = _REPO / "adapters" / "opencode" / "commands" / "opsx-plan.md"


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _flat(text: str) -> str:
    """Collapse markdown wrapping and drop emphasis and code markers."""

    return " ".join(
        text.replace("**", "").replace("`", "").replace("*", "").split()
    )


def _section(text: str, heading: str, level: int = 2) -> str:
    """Return the flattened body of one markdown section."""

    marker = "#" * level + " " + heading
    if marker not in text:
        raise AssertionError(f"missing markdown section: {marker!r}")
    rest = text.split(marker, 1)[1]
    stop = re.search(r"\n#{1,%d} " % level, rest)
    body = rest[: stop.start()] if stop else rest
    return _flat(body)


class ClassificationTests(unittest.TestCase):
    """Classification precedence and the pre-adjudication ``unknown`` state."""

    def test_adjacent_scope_wins_over_introduced_by_diff(self) -> None:
        for introduced in fx.INTRODUCED_BY_DIFF_VALUES:
            with self.subTest(introduced=introduced):
                self.assertEqual(
                    fx.classify_finding(True, introduced),
                    "adjacent_scope",
                )

    def test_introduced_yes_is_the_only_fix_earning_class(self) -> None:
        self.assertEqual(
            fx.classify_finding(False, "yes"),
            "introduced_by_diff",
        )
        self.assertEqual(fx.classify_finding(False, "no"), "pre_existing")

    def test_unknown_is_a_pre_adjudication_state_not_a_class(self) -> None:
        self.assertEqual(fx.classify_finding(False, "unknown"), "unknown")
        self.assertNotIn("unknown", fx.FINDING_CLASSES)
        self.assertEqual(
            set(fx.FINDING_CLASSES),
            {"introduced_by_diff", "adjacent_scope", "pre_existing"},
        )

    def test_an_unrecognized_introduced_value_is_refused(self) -> None:
        with self.assertRaises(ValueError):
            fx.classify_finding(False, "maybe")


class ScopeDisciplineTests(unittest.TestCase):
    """Scope decides between a fix, a follow-up, and a process defect."""

    def test_adjacent_scope_becomes_a_follow_up(self) -> None:
        self.assertEqual(
            fx.scope_action("adjacent", establishable_in_earlier_round=False),
            "follow-up",
        )

    def test_a_late_current_slice_finding_is_a_reviewer_process_defect(self) -> None:
        self.assertEqual(
            fx.scope_action("current-slice", establishable_in_earlier_round=True),
            "reviewer-process-defect",
        )
        self.assertEqual(
            fx.scope_action("current-slice", establishable_in_earlier_round=False),
            "in-scope",
        )

    def test_an_unknown_scope_is_refused(self) -> None:
        with self.assertRaises(ValueError):
            fx.scope_action("future-slice")


class FixWhileNarrowingTests(unittest.TestCase):
    """Stable blocker identity, not a round count, governs convergence."""

    def test_an_empty_blocking_set_archives(self) -> None:
        decision = fx.fix_while_narrowing(("b1", "b2"), ())
        self.assertEqual(decision.kind, "archive")
        self.assertIn("empty-blocking-set", decision.reasons)

    def test_a_proper_subset_with_closure_evidence_fixes(self) -> None:
        decision = fx.fix_while_narrowing(
            ("b1", "b2", "b3"),
            (fx.ReviewFinding("b2"),),
            (
                fx.ClosureClaim("b1", "proved-closed", "test_cache_expiry passes"),
                fx.ClosureClaim("b3", "proved-closed", "git show HEAD:src/x.py"),
            ),
        )
        self.assertEqual(decision.kind, "fix")
        self.assertIn("proper-subset-with-closure-evidence", decision.reasons)

    def test_three_and_more_shrinking_rounds_are_allowed(self) -> None:
        # There is no round budget: every strictly shrinking set with closure
        # evidence earns the next scoped fix, however many rounds deep it is.
        rounds = (
            (("b1", "b2", "b3", "b4"), ("b2", "b3", "b4")),
            (("b2", "b3", "b4"), ("b3", "b4")),
            (("b3", "b4"), ("b4",)),
            (("b4",), ()),
        )
        for index, (previous, current) in enumerate(rounds, start=1):
            closure = tuple(
                fx.ClosureClaim(blocker, "proved-closed", f"closed in round {index}")
                for blocker in previous
                if blocker not in current
            )
            with self.subTest(round=index):
                decision = fx.fix_while_narrowing(
                    previous,
                    tuple(fx.ReviewFinding(blocker) for blocker in current),
                    closure,
                )
                self.assertEqual(
                    decision.kind,
                    "archive" if not current else "fix",
                )

    def test_the_model_has_no_round_or_budget_input(self) -> None:
        parameters = inspect.signature(fx.fix_while_narrowing).parameters
        for retired in ("rounds_used", "budget", "cap", "inherited_rounds"):
            with self.subTest(retired=retired):
                self.assertNotIn(retired, parameters)
        self.assertFalse(hasattr(fx, "CORRECTIVE_BUDGET"))
        self.assertNotIn("budget", " ".join(fx.FIX_DECISIONS))

    def test_a_non_shrinking_set_stops(self) -> None:
        decision = fx.fix_while_narrowing(
            ("b1", "b2"),
            (fx.ReviewFinding("b1"), fx.ReviewFinding("b2")),
        )
        self.assertEqual(decision.kind, "stop")
        self.assertIn("no-shrink", decision.reasons)

    def test_a_new_blocker_stops_even_when_the_set_gets_smaller(self) -> None:
        decision = fx.fix_while_narrowing(
            ("b1", "b2", "b3"),
            (fx.ReviewFinding("b1"), fx.ReviewFinding("b9")),
            (
                fx.ClosureClaim("b2", "proved-closed", "test passes"),
                fx.ClosureClaim("b3", "proved-closed", "test passes"),
            ),
        )
        self.assertEqual(decision.kind, "stop")
        self.assertIn("new-blocker", decision.reasons)

    def test_a_renamed_or_split_blocker_stops(self) -> None:
        for disposition in ("renamed", "split"):
            with self.subTest(disposition=disposition):
                decision = fx.fix_while_narrowing(
                    ("b1", "b2"),
                    (fx.ReviewFinding("b1"), fx.ReviewFinding("b2-split")),
                    (fx.ClosureClaim("b2", disposition, "narrowed naming"),),
                )
                self.assertEqual(decision.kind, "stop")
                self.assertIn(f"{disposition}-blocker", decision.reasons)

    def test_a_downgraded_blocker_stops(self) -> None:
        # A claim that the blocker was downgraded is not closure.
        claimed = fx.fix_while_narrowing(
            ("b1", "b2"),
            (fx.ReviewFinding("b1"), fx.ReviewFinding("b2", "note")),
            (fx.ClosureClaim("b2", "downgraded", "severity reduced to note"),),
        )
        self.assertEqual(claimed.kind, "stop")
        self.assertIn("downgraded-blocker", claimed.reasons)

        # Nor is a silent severity reduction, even with no claim at all.
        silent = fx.fix_while_narrowing(
            ("b1", "b2"),
            (fx.ReviewFinding("b1"), fx.ReviewFinding("b2", "warning")),
        )
        self.assertEqual(silent.kind, "stop")
        self.assertIn("downgraded-blocker", silent.reasons)

    def test_a_blocker_absent_without_closure_evidence_stops(self) -> None:
        decision = fx.fix_while_narrowing(
            ("b1", "b2"),
            (fx.ReviewFinding("b1"),),
            (fx.ClosureClaim("b2", "proved-closed", ""),),
        )
        self.assertEqual(decision.kind, "stop")
        self.assertIn("missing-closure-evidence", decision.reasons)

    def test_work_outside_the_accepted_surface_stops_instead_of_widening(self) -> None:
        decision = fx.fix_while_narrowing(
            ("b1", "b2"),
            (fx.ReviewFinding("b1"),),
            (fx.ClosureClaim("b2", "proved-closed", "designed in"),),
            outside_accepted=True,
        )
        self.assertEqual(decision.kind, "stop")
        self.assertIn("scope-outside-accepted", decision.reasons)

    def test_release_tier_also_blocks_warnings(self) -> None:
        # At poc a warning neither blocks nor matches a prior blocker.
        self.assertEqual(
            fx.fix_while_narrowing((), (fx.ReviewFinding("b1", "warning"),)).kind,
            "archive",
        )
        # At release the same warning is a blocking finding, and a new blocking
        # id with no prior set is a new blocker.
        decision = fx.fix_while_narrowing(
            (),
            (fx.ReviewFinding("b1", "warning"),),
            tier="release",
        )
        self.assertEqual(decision.kind, "stop")
        self.assertIn("new-blocker", decision.reasons)

    def test_an_exact_per_change_authorization_allows_another_fix_round(self) -> None:
        blocked = fx.fix_while_narrowing(
            ("b1", "b2"),
            (fx.ReviewFinding("b1"), fx.ReviewFinding("b2")),
            change="cache-policy",
            authorization=fx.FixAuthorization("cache-policy"),
        )
        self.assertEqual(blocked.kind, "fix")
        self.assertTrue(blocked.authorized)
        self.assertIn("operator-authorized-fix-round", blocked.reasons)

    def test_an_authorization_is_never_inherited_by_another_change(self) -> None:
        decision = fx.fix_while_narrowing(
            ("b1", "b2"),
            (fx.ReviewFinding("b1"), fx.ReviewFinding("b2")),
            change="cache-expiry",
            authorization=fx.FixAuthorization("cache-policy"),
        )
        self.assertEqual(decision.kind, "stop")
        self.assertFalse(decision.authorized)
        self.assertIn("authorization-not-this-change", decision.reasons)


class ReviewDispatchTests(unittest.TestCase):
    """A reviewer is fresh and independent; a moving tree fails the review."""

    def test_a_fresh_independent_dispatch_is_accepted(self) -> None:
        decision = fx.review_dispatch(
            writer_identity="writer-session",
            reviewer_identity="reviewer-session",
            frozen_revision="abc123",
            current_revision="abc123",
        )
        self.assertTrue(decision.acceptable)
        self.assertEqual(decision.defects, ())
        self.assertEqual(decision.verdict, "accepted")

    def test_the_writer_as_reviewer_is_refused(self) -> None:
        decision = fx.review_dispatch(
            writer_identity="writer-session",
            reviewer_identity="writer-session",
        )
        self.assertFalse(decision.acceptable)
        self.assertEqual(decision.verdict, "refused")
        self.assertIn("reviewer-is-the-writer", decision.defects)

    def test_a_writer_spawned_session_is_refused(self) -> None:
        decision = fx.review_dispatch(
            writer_identity="writer-session",
            reviewer_identity="child-of-writer",
            writer_spawned_reviewer=True,
        )
        self.assertFalse(decision.acceptable)
        self.assertEqual(decision.verdict, "refused")
        self.assertIn("reviewer-spawned-by-writer", decision.defects)

    def test_a_session_the_writer_used_is_refused(self) -> None:
        decision = fx.review_dispatch(
            writer_identity="writer-session",
            reviewer_identity="reused-session",
            reviewer_session_was_writer=True,
        )
        self.assertFalse(decision.acceptable)
        self.assertEqual(decision.verdict, "refused")
        self.assertIn("reviewer-session-was-the-writer", decision.defects)

    def test_a_tree_that_moved_fails_the_review_not_passes_as_current(self) -> None:
        decision = fx.review_dispatch(
            writer_identity="writer-session",
            reviewer_identity="reviewer-session",
            frozen_revision="abc123",
            current_revision="def456",
        )
        self.assertFalse(decision.acceptable)
        self.assertEqual(decision.verdict, "failed-review")
        self.assertNotEqual(decision.verdict, "accepted")
        self.assertIn("tree-moved-after-freeze", decision.defects)

    def test_a_fresh_reviewer_is_accepted_on_round_two(self) -> None:
        # Round 2 with the round-1 session in history: a new session is fresh.
        decision = fx.review_dispatch(
            writer_identity="writer-session",
            reviewer_identity="round-2-reviewer",
            prior_reviewer_sessions=("round-1-reviewer",),
            frozen_revision="abc123",
            current_revision="abc123",
        )
        self.assertTrue(decision.acceptable)
        self.assertEqual(decision.defects, ())
        self.assertEqual(decision.verdict, "accepted")

    def test_reusing_the_previous_rounds_reviewer_is_refused(self) -> None:
        decision = fx.review_dispatch(
            writer_identity="writer-session",
            reviewer_identity="round-1-reviewer",
            prior_reviewer_sessions=("round-1-reviewer",),
            frozen_revision="abc123",
            current_revision="abc123",
        )
        self.assertFalse(decision.acceptable)
        self.assertEqual(decision.verdict, "refused")
        self.assertIn("reviewer-reused-from-earlier-round", decision.defects)

    def test_round_one_is_accepted_with_no_prior_identity(self) -> None:
        # A first review has no reviewer history to collide with.
        decision = fx.review_dispatch(
            writer_identity="writer-session",
            reviewer_identity="round-1-reviewer",
            prior_reviewer_sessions=(),
            frozen_revision="abc123",
            current_revision="abc123",
        )
        self.assertTrue(decision.acceptable)
        self.assertEqual(decision.verdict, "accepted")
        self.assertNotIn("reviewer-reused-from-earlier-round", decision.defects)

    def test_any_session_from_any_earlier_round_is_refused(self) -> None:
        # Freshness is against the whole history, not merely the last round.
        for used in ("round-1-reviewer", "round-2-reviewer", "round-3-reviewer"):
            with self.subTest(used=used):
                decision = fx.review_dispatch(
                    writer_identity="writer-session",
                    reviewer_identity=used,
                    prior_reviewer_sessions=(
                        "round-1-reviewer",
                        "round-2-reviewer",
                        "round-3-reviewer",
                    ),
                )
                self.assertFalse(decision.acceptable)
                self.assertIn(
                    "reviewer-reused-from-earlier-round", decision.defects
                )

    def test_every_defect_is_in_the_documented_set(self) -> None:
        cases = (
            {"reviewer_identity": ""},
            {"writer_spawned_reviewer": True},
            {"reviewer_session_was_writer": True},
            {"prior_reviewer_sessions": ("reviewer-session",)},
            {"frozen_revision": "a", "current_revision": "b"},
        )
        for overrides in cases:
            with self.subTest(overrides=overrides):
                arguments = {
                    "writer_identity": "writer-session",
                    "reviewer_identity": "reviewer-session",
                }
                arguments.update(overrides)
                decision = fx.review_dispatch(**arguments)
                self.assertFalse(decision.acceptable)
                for defect in decision.defects:
                    self.assertIn(defect, fx.REVIEW_DISPATCH_DEFECTS)


class BlockerIdentityTests(unittest.TestCase):
    """Identity is the stable blocker id, never its wording or position."""

    def test_the_same_blocker_id_with_reworded_text_keeps_identity(self) -> None:
        # Identity is the blocker_id alone. Two findings carry the same id and
        # materially different prose, and identity is preserved: the reworded
        # block is still present and the set still has not shrunk.
        earlier = fx.ReviewFinding(
            "stale-read",
            "critical",
            "the cache returns a value past its TTL after invalidation",
        )
        reworded = fx.ReviewFinding(
            "stale-read",
            "critical",
            "GET /prices can serve an entry the invalidation already cleared",
        )
        self.assertNotEqual(earlier.text, reworded.text)
        self.assertEqual(fx.finding_identity(earlier), fx.finding_identity(reworded))
        self.assertTrue(fx.same_blocker(earlier, reworded))
        self.assertEqual(earlier.identity, earlier.blocker_id)

        reworded_round = fx.fix_while_narrowing(
            ("cache-collision", "stale-read"),
            (fx.ReviewFinding("cache-collision"), reworded),
        )
        self.assertEqual(reworded_round.kind, "stop")
        self.assertIn("no-shrink", reworded_round.reasons)
        self.assertNotIn("new-blocker", reworded_round.reasons)

        # The same reworded block counted against the prior set is the previous
        # identity, so the prior set is a subset of it and nothing new appears.
        current = fx.blocking_ids((fx.ReviewFinding("cache-collision"), reworded))
        self.assertEqual(current, frozenset({"cache-collision", "stale-read"}))

    def test_a_different_id_with_identical_text_is_a_different_blocker(self) -> None:
        # Wording is display only: identical text under a new id is a new
        # blocker, which is exactly the rename the contract refuses to treat as
        # closure.
        text = "the cache returns a value past its TTL after invalidation"
        original = fx.ReviewFinding("stale-read", "critical", text)
        renamed = fx.ReviewFinding("stale-read-v2", "critical", text)
        self.assertEqual(original.text, renamed.text)
        self.assertNotEqual(fx.finding_identity(original), fx.finding_identity(renamed))
        self.assertFalse(fx.same_blocker(original, renamed))

        decision = fx.fix_while_narrowing(
            ("stale-read",),
            (renamed,),
            (fx.ClosureClaim("stale-read", "renamed", "same text, new id"),),
        )
        self.assertEqual(decision.kind, "stop")
        self.assertIn("renamed-blocker", decision.reasons)

    def test_identity_is_not_positional(self) -> None:
        # A set that shrinks in a different order is still a proper subset: the
        # decision never compares index positions.
        reordered = fx.fix_while_narrowing(
            ("b1", "b2", "b3"),
            (fx.ReviewFinding("b3"), fx.ReviewFinding("b1")),
            (fx.ClosureClaim("b2", "proved-closed", "git show HEAD:src/x.py"),),
        )
        self.assertEqual(reordered.kind, "fix")
        self.assertIn("proper-subset-with-closure-evidence", reordered.reasons)

        # A positional match would treat b3->b1 as a rename; identity does not.
        self.assertNotIn("renamed-blocker", reordered.reasons)

    def test_a_proper_subset_requires_closure_evidence_naming_each_close(self) -> None:
        # No closure at all for the two closed ids.
        missing = fx.fix_while_narrowing(
            ("b1", "b2", "b3"),
            (fx.ReviewFinding("b3"),),
        )
        self.assertEqual(missing.kind, "stop")
        self.assertIn("missing-closure-evidence", missing.reasons)

        # One of the two closed ids has no basis, so the closure is incomplete.
        partial = fx.fix_while_narrowing(
            ("b1", "b2", "b3"),
            (fx.ReviewFinding("b3"),),
            (
                fx.ClosureClaim("b1", "proved-closed", "test_cache_expiry passes"),
                fx.ClosureClaim("b2", "proved-closed", "   "),
            ),
        )
        self.assertEqual(partial.kind, "stop")
        self.assertIn("missing-closure-evidence", partial.reasons)

        # Complete closure evidence for every closed id continues the fix.
        proved = fx.fix_while_narrowing(
            ("b1", "b2", "b3"),
            (fx.ReviewFinding("b3"),),
            (
                fx.ClosureClaim("b1", "proved-closed", "test_cache_expiry passes"),
                fx.ClosureClaim("b2", "proved-closed", "git show HEAD:src/x.py"),
            ),
        )
        self.assertEqual(proved.kind, "fix")
        self.assertIn("proper-subset-with-closure-evidence", proved.reasons)

    def test_every_no_shrink_new_renamed_split_downgraded_case_stops(self) -> None:
        cases = (
            (
                "no-shrink",
                ("b1", "b2"),
                (fx.ReviewFinding("b1"), fx.ReviewFinding("b2")),
                (),
            ),
            (
                "new-blocker",
                ("b1",),
                (fx.ReviewFinding("b1"), fx.ReviewFinding("b9")),
                (),
            ),
            (
                "renamed-blocker",
                ("b1", "b2"),
                (fx.ReviewFinding("b1"), fx.ReviewFinding("b2-renamed")),
                (fx.ClosureClaim("b2", "renamed", "same defect, new name"),),
            ),
            (
                "split-blocker",
                ("b1", "b2"),
                (
                    fx.ReviewFinding("b1"),
                    fx.ReviewFinding("b2-a"),
                    fx.ReviewFinding("b2-b"),
                ),
                (fx.ClosureClaim("b2", "split", "split into two"),),
            ),
            (
                "downgraded-blocker",
                ("b1", "b2"),
                (fx.ReviewFinding("b1"), fx.ReviewFinding("b2", "warning")),
                (fx.ClosureClaim("b2", "downgraded", "severity lowered"),),
            ),
        )
        for reason, previous, findings, closure in cases:
            with self.subTest(reason=reason):
                decision = fx.fix_while_narrowing(previous, findings, closure)
                self.assertEqual(decision.kind, "stop", decision.reasons)
                self.assertIn(reason, decision.reasons)
                self.assertIn(reason, fx.STOP_REASONS)


class SizingAdvisoryTests(unittest.TestCase):
    """The ~1000-line count is advisory; only cohesion decides a split."""

    def test_a_large_cohesive_change_stays_one_node(self) -> None:
        advice, reasons = fx.sizing_advice(
            fx.SizingObservation(
                named_surfaces=2,
                pages=2,
                scenarios=4,
                tasks=9,
                production_diff_lines=1_400,
            )
        )
        self.assertEqual(advice, "keep-one-node")
        self.assertIn("production_diff_lines", reasons)
        self.assertIn("cohesive", reasons)

    def test_the_advisory_threshold_never_forces_a_split(self) -> None:
        observation = fx.SizingObservation(
            named_surfaces=9,
            pages=9,
            scenarios=9,
            tasks=99,
            production_diff_lines=5_000,
        )
        self.assertEqual(fx.sizing_advice(observation)[0], "keep-one-node")

    def test_orthogonality_or_independent_delivery_is_the_split_trigger(self) -> None:
        orthogonal = fx.sizing_advice(
            fx.SizingObservation(orthogonal_capabilities=True)
        )
        independent = fx.sizing_advice(
            fx.SizingObservation(independent_delivery=True)
        )
        self.assertEqual(orthogonal[0], "split")
        self.assertIn("orthogonal-capabilities", orthogonal[1])
        self.assertEqual(independent[0], "split")
        self.assertIn("independent-delivery", independent[1])


class CoverageAndFieldInventoryTests(unittest.TestCase):
    """Coverage is reviewer-owned and the inventory is adjudicated row by row."""

    def test_a_covered_current_slice_case_has_no_gap(self) -> None:
        self.assertEqual(
            fx.coverage_gaps(
                (fx.CoverageEntry("cache-collision", "covered", "current-slice"),)
            ),
            (),
        )

    def test_a_coverage_entry_without_scope_is_incomplete(self) -> None:
        self.assertEqual(
            fx.coverage_gaps((fx.CoverageEntry("cache-collision", "covered"),)),
            ("missing-scope:cache-collision",),
        )

    def test_a_not_covered_current_slice_case_blocks(self) -> None:
        self.assertEqual(
            fx.coverage_gaps(
                (fx.CoverageEntry("max-size", "not-covered", "current-slice"),)
            ),
            ("blocking-gap:max-size",),
        )

    def test_a_not_covered_adjacent_case_is_a_recorded_follow_up(self) -> None:
        self.assertEqual(
            fx.coverage_gaps(
                (fx.CoverageEntry("next-phase", "not-covered", "adjacent"),)
            ),
            (),
        )

    def _row(self, field: str, status: str = "validated") -> fx.FieldInventoryRow:
        return fx.FieldInventoryRow(
            field=field,
            source="src/cache/policy.py",
            trust_class="internal",
            boundary="never leaves the process",
            control="validated on write",
            regression="tests/test_cache.py",
            status=status,
        )

    def test_a_complete_accepted_surface_has_no_gap(self) -> None:
        self.assertEqual(
            fx.inventory_gaps(
                (self._row("policy"), self._row("expiry", "corrected")),
                ("policy", "expiry"),
            ),
            (),
        )

    def test_an_omitted_accepted_field_is_missing(self) -> None:
        self.assertEqual(
            fx.inventory_gaps((self._row("policy"),), ("policy", "expiry")),
            ("missing:expiry",),
        )

    def test_a_missing_or_unverified_row_on_the_accepted_surface_is_gate_producing(
        self,
    ) -> None:
        gaps = fx.inventory_gaps(
            (self._row("policy", "missing"), self._row("expiry", "unverified")),
            ("policy", "expiry"),
        )
        self.assertEqual(set(gaps), {"missing:policy", "unverified:expiry"})

    def test_a_missing_field_outside_the_accepted_surface_does_not_gap(self) -> None:
        self.assertEqual(
            fx.inventory_gaps((self._row("unused", "missing"),), ("policy",)),
            ("missing:policy",),
        )

    def test_the_inventory_never_carries_a_value(self) -> None:
        record = self._row("policy").as_record()
        self.assertEqual(tuple(record), fx.INVENTORY_KEYS)
        self.assertNotIn("value", record)
        self.assertFalse(fx.exposes_secret(" ".join(record.values())))

    def test_a_credential_shaped_value_is_detected_not_reported(self) -> None:
        self.assertFalse(fx.exposes_secret("redacted: src/cache/policy.py:42"))
        self.assertTrue(fx.exposes_secret("api_key=sk-not-a-real-credential"))
        self.assertTrue(fx.exposes_secret("token: abcdef0123456789"))


class CostSummaryTests(unittest.TestCase):
    """Unpriced, genuine zero, and missing usage stay distinguishable."""

    def test_unresolved_cost_is_unpriced_not_zero(self) -> None:
        summary = fx.cost_summary(
            (
                fx.StageUsage(
                    tokens_in=1_200_000,
                    tokens_out=5_000,
                    cache_read_tokens=900_000,
                    cost_status="unresolved",
                ),
                fx.StageUsage(
                    tokens_in=1_000,
                    tokens_out=100,
                    cache_read_tokens=0,
                    cost_status="estimated",
                    estimated_cost=0.25,
                ),
            )
        )
        self.assertEqual(summary.tokens_in, 1_201_000)
        self.assertEqual(summary.tokens_out, 5_100)
        self.assertEqual(summary.cache_read_tokens, 900_000)
        self.assertEqual(summary.unpriced_stage_count, 1)
        self.assertEqual(summary.not_reported_stage_count, 0)
        self.assertAlmostEqual(summary.priced_subtotal, 0.25)
        self.assertFalse(summary.present_as_zero)

    def test_unavailable_cost_is_also_unpriced(self) -> None:
        summary = fx.cost_summary(
            (fx.StageUsage(tokens_in=10, cost_status="unavailable"),)
        )
        self.assertEqual(summary.unpriced_stage_count, 1)
        self.assertFalse(summary.present_as_zero)

    def test_genuine_zero_usage_presents_as_zero(self) -> None:
        summary = fx.cost_summary(
            (
                fx.StageUsage(
                    tokens_in=0,
                    tokens_out=0,
                    cache_read_tokens=0,
                    cost_status="estimated",
                    estimated_cost=0.0,
                ),
                fx.StageUsage(
                    tokens_in=0,
                    tokens_out=0,
                    cache_read_tokens=0,
                    cost_status="estimated",
                ),
            )
        )
        self.assertEqual(summary.tokens_in, 0)
        self.assertEqual(summary.unpriced_stage_count, 0)
        self.assertEqual(summary.not_reported_stage_count, 0)
        self.assertEqual(summary.priced_subtotal, 0)
        self.assertTrue(summary.present_as_zero)

    def test_an_empty_run_is_not_a_genuine_zero(self) -> None:
        summary = fx.cost_summary([])
        self.assertEqual(summary.tokens_in, 0)
        self.assertEqual(summary.tokens_out, 0)
        self.assertEqual(summary.cache_read_tokens, 0)
        self.assertEqual(summary.priced_subtotal, 0)
        self.assertAlmostEqual(summary.priced_subtotal, 0.0)
        self.assertEqual(summary.unpriced_stage_count, 0)
        self.assertEqual(summary.not_reported_stage_count, 0)
        self.assertFalse(summary.present_as_zero)

    def test_missing_usage_is_not_reported_and_forbids_the_zero(self) -> None:
        summary = fx.cost_summary(
            (
                fx.StageUsage(),
                fx.StageUsage(
                    tokens_in=0,
                    tokens_out=0,
                    cache_read_tokens=0,
                    cost_status="estimated",
                    estimated_cost=0.0,
                ),
            )
        )
        self.assertEqual(summary.not_reported_stage_count, 1)
        self.assertEqual(summary.unpriced_stage_count, 0)
        self.assertFalse(summary.present_as_zero)
        self.assertEqual(summary.tokens_in, 0)

    def test_incomplete_usage_is_not_a_genuine_zero(self) -> None:
        partial = fx.StageUsage(tokens_in=0, cost_status="estimated")
        summary = fx.cost_summary((partial,))
        self.assertEqual(summary.tokens_in, 0)
        self.assertEqual(summary.unpriced_stage_count, 0)
        self.assertEqual(summary.not_reported_stage_count, 1)
        self.assertFalse(summary.present_as_zero)

        observed = fx.cost_summary(
            (
                fx.StageUsage(
                    tokens_in=500,
                    cost_status="estimated",
                    estimated_cost=0.1,
                ),
            )
        )
        self.assertEqual(observed.tokens_in, 500)
        self.assertAlmostEqual(observed.priced_subtotal, 0.1)
        self.assertEqual(observed.not_reported_stage_count, 1)
        self.assertFalse(observed.present_as_zero)

        mixed = fx.cost_summary(
            (
                fx.StageUsage(
                    tokens_in=0,
                    tokens_out=0,
                    cache_read_tokens=0,
                    cost_status="estimated",
                    estimated_cost=0.0,
                ),
                partial,
            )
        )
        self.assertEqual(mixed.priced_subtotal, 0)
        self.assertEqual(mixed.unpriced_stage_count, 0)
        self.assertEqual(mixed.not_reported_stage_count, 1)
        self.assertFalse(mixed.present_as_zero)

    def test_an_estimated_stage_without_a_figure_is_unpriced(self) -> None:
        summary = fx.cost_summary(
            (fx.StageUsage(tokens_in=42, cost_status="estimated"),)
        )
        self.assertEqual(summary.unpriced_stage_count, 1)
        self.assertEqual(summary.priced_subtotal, 0)
        self.assertFalse(summary.present_as_zero)


class StaleStatusTests(unittest.TestCase):
    """An idle marker interrupts nothing while the ledger is in flight."""

    def test_a_stale_marker_with_a_live_child_waits(self) -> None:
        for progress in (True, False):
            with self.subTest(progress_after_marker=progress):
                self.assertEqual(
                    fx.stale_status_decision(
                        ledger_in_flight=True,
                        live_child=True,
                        progress_after_marker=progress,
                        terminal_result=False,
                    ),
                    "wait",
                )

    def test_a_missing_child_reconciles_once(self) -> None:
        self.assertEqual(
            fx.stale_status_decision(
                ledger_in_flight=True,
                live_child=False,
                progress_after_marker=False,
                terminal_result=False,
            ),
            "reconcile-once",
        )

    def test_a_terminal_result_is_processed(self) -> None:
        for live_child in (True, False):
            with self.subTest(live_child=live_child):
                self.assertEqual(
                    fx.stale_status_decision(
                        ledger_in_flight=True,
                        live_child=live_child,
                        progress_after_marker=True,
                        terminal_result=True,
                    ),
                    "process-result",
                )

    def test_every_result_is_in_the_documented_set(self) -> None:
        for in_flight in (True, False):
            for live_child in (True, False):
                for progress in (True, False):
                    for terminal in (True, False):
                        with self.subTest(
                            in_flight=in_flight,
                            live_child=live_child,
                            progress=progress,
                            terminal=terminal,
                        ):
                            self.assertIn(
                                fx.stale_status_decision(
                                    in_flight, live_child, progress, terminal
                                ),
                                fx.STALE_STATUS_DECISIONS,
                            )


class OrchestratorConvergenceContractTests(unittest.TestCase):
    """The conductor classifies, narrows, and owns no round budget."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = _text(_ORCHESTRATOR)
        cls.flat = _flat(cls.text)

    def test_findings_are_classified_before_another_fix(self) -> None:
        section = _section(
            self.text, "Review convergence and finding classification"
        )
        self.assertIn(
            "Before dispatching another correction, classify every finding as "
            "exactly one of:",
            section,
        )
        for cls_name in ("introduced_by_diff", "adjacent_scope", "pre_existing"):
            with self.subTest(cls_name=cls_name):
                self.assertIn(cls_name, section)
        self.assertIn("Only this class earns a scoped fix.", section)
        self.assertIn("adjacent_scope: true → adjacent_scope;", section)
        self.assertIn("else introduced_by_diff: yes → introduced_by_diff;", section)
        self.assertIn("else pre_existing.", section)
        self.assertIn(
            "unknown is not a fourth class and never earns a fix", section
        )
        self.assertIn(
            "Adjudicate a disputed classification yourself from the evidence "
            "packet; never send it back for another reviewer round.",
            section,
        )

    def test_fix_while_narrowing_is_keyed_to_stable_identity(self) -> None:
        section = _section(self.text, "Fix while narrowing", level=3)
        self.assertIn(
            "compare the new blocking set with the previous one by stable "
            "blocker identity",
            section,
        )
        for label in (
            "Empty accepted set",
            "Proper subset with closure evidence",
            "No shrink, a new blocker, a renamed blocker, a split blocker, or a "
            "downgraded blocker",
            "No longer acceptable",
        ):
            with self.subTest(label=label):
                self.assertIn(label, section)
        self.assertIn(
            "every current blocker identity was in the previous set",
            section,
        )
        self.assertIn(
            "the evidence names how each closed identity was proved closed",
            section,
        )
        self.assertIn(
            "Renaming, splitting, adding, or downgrading a blocker does not "
            "count as closure.",
            section,
        )
        self.assertIn(
            "recorded once, and never inherited by another change.",
            section,
        )
        self.assertIn(
            "There is no cap_override, no numeric review or dispatch cap, and no "
            "round-budget inheritance.",
            section,
        )

    def test_there_is_no_round_budget_or_count_keyed_decision(self) -> None:
        section = _section(self.text, "No convergence round budget", level=3)
        self.assertIn("There is no two-round corrective budget", section)
        self.assertIn(
            "no split-or-re-scope decision keyed to a round count",
            section,
        )
        self.assertIn("no numeric review or dispatch cap", section)
        self.assertIn(
            "Review convergence is governed by Fix while narrowing", section
        )
        self.assertIn(
            "The only runaway guard is the optional wall-clock BUDGET", section
        )

    def test_sizing_is_an_advisory_observation_not_a_gate(self) -> None:
        section = _section(self.text, "One feature, one node", level=3)
        self.assertIn("One cohesive feature is one node by default.", section)
        self.assertIn(
            "Numeric sizing counts are advisory observations, not gates",
            section,
        )
        self.assertIn(
            "record an advisory sizing observation for every change before the "
            "implement dispatch",
            section,
        )

    def test_general_autonomy_is_not_split_authority(self) -> None:
        section = _section(self.text, "When a split is warranted", level=3)
        self.assertIn(
            "A reviewer verdict, general autonomy, or a passing audit is not "
            "split authority.",
            section,
        )
        self.assertIn(
            "When a split is indicated but unauthorized, record the proposed "
            "decision in the ledger, narrow or carry forward, and continue.",
            section,
        )


class OrchestratorCoverageContractTests(unittest.TestCase):
    """The reviewer owns coverage and the inventory handoff is one-way."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = _text(_ORCHESTRATOR)

    def test_the_reviewer_owns_the_single_coverage_record(self) -> None:
        section = _section(self.text, "Review: independence and coverage")
        self.assertIn("The reviewer owns coverage.", section)
        self.assertIn(
            "The reviewer's report is the single coverage record.", section
        )
        self.assertIn(
            "never copy, re-derive, or re-state the coverage[] array", section
        )
        self.assertIn(
            "A fresh independent reviewer is dispatched every review round.",
            section,
        )

    def test_the_field_inventory_handoff_is_adjudicated_and_forwarded(self) -> None:
        section = _section(self.text, "Evidence")
        self.assertIn(
            "the implementer returns an inventory row: field, source, trust "
            "class, boundary, control, and regression.",
            section,
        )
        self.assertIn("Pass that FIELD_INVENTORY to the fresh reviewer.", section)
        self.assertIn(
            "adjudicates each as validated, corrected, missing, or unverified",
            section,
        )
        self.assertIn(
            "a missing row on the accepted surface is a blocking finding",
            section,
        )
        self.assertIn("The reviewer never echoes a secret value", section)
        self.assertIn(
            "Pass the reviewer's returned field_inventory[] forward as the next "
            "round's FIELD_INVENTORY; never regenerate it.",
            section,
        )


class ReviewerConvergenceContractTests(unittest.TestCase):
    """`opsx-review` is full-scope, classifies, and owns coverage."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = _text(_REVIEW)
        cls.flat = _flat(cls.text)

    def test_frontmatter_uses_the_current_permission_schema(self) -> None:
        """The reviewer's read-only guard must actually bind."""

        frontmatter = self.text.split("---\n", 2)[1]
        self.assertIn("\npermission:\n", frontmatter)
        self.assertNotIn("\npermissions:", frontmatter)
        self.assertNotIn("- action:", frontmatter)
        self.assertNotIn("resource:", frontmatter)
        self.assertNotIn("effect:", frontmatter)

        for line in ("  read: allow", "  edit: deny", "  task: deny", "  bash:"):
            self.assertIn(line, frontmatter)
        for deny in ('"git commit*": deny', '"git push*": deny', '"rm *": deny'):
            self.assertIn(deny, frontmatter)

    def test_first_review_is_full_scope_and_rereviews_are_delta_scoped(self) -> None:
        section = _section(self.text, "Review scope discipline")
        self.assertIn("The first review is full-scope.", section)
        self.assertIn("is delta-scoped", section)
        self.assertIn(
            "enumerate every current-slice blocking (critical) finding you can "
            "establish",
            section,
        )
        self.assertIn(
            "report each prior finding in PRIOR_FINDINGS as closed, still open, "
            "or superseded, and say which;",
            section,
        )
        self.assertIn(
            "A current-slice blocking finding that could have been established "
            "in round 1",
            section,
        )
        self.assertIn(
            "Record it as a reviewer process defect and do not present it as a "
            "reason for another corrective round",
            section,
        )

    def test_findings_carry_the_two_classification_fields(self) -> None:
        section = _section(self.text, "Findings")
        for field in (
            "introduced_by_diff — yes, no, or unknown;",
            "adjacent_scope — true or false;",
        ):
            with self.subTest(field=field):
                self.assertIn(field, section)
        self.assertIn("adjacent_scope: true → adjacent_scope;", section)
        self.assertIn("else introduced_by_diff: yes → introduced_by_diff;", section)
        self.assertIn("else pre_existing.", section)
        self.assertIn(
            "Only introduced_by_diff findings enter the prose FINDINGS section",
            section,
        )
        self.assertIn(
            "introduced_by_diff: unknown is not a fourth class and does not "
            "earn a round",
            section,
        )

    def test_coverage_is_scoped_and_out_of_scope_is_recorded(self) -> None:
        reporting = _section(self.text, "Reporting coverage")
        for result in ("covered", "not-applicable", "not-covered"):
            with self.subTest(result=result):
                self.assertIn(f"{result} —", reporting)
        self.assertIn("current-slice — the case exercises behavior", reporting)
        self.assertIn("adjacent — the case concerns a next slice or hardening", reporting)
        self.assertIn(
            "A coverage entry without scope is incomplete", reporting
        )
        self.assertIn(
            "A review that only re-runs the writer's existing tests does not "
            "satisfy this requirement.",
            reporting,
        )
        out_of_scope = _section(self.text, "Out-of-scope records")
        self.assertIn(
            "Return every adjacent_scope and pre_existing finding in the "
            "machine-readable out_of_scope[] array",
            out_of_scope,
        )
        self.assertIn(
            "A pass MAY carry out_of_scope[] entries", out_of_scope
        )
        self.assertIn("adjacent_scope — true or false.", out_of_scope)

    def test_field_inventory_is_adjudicated_and_never_echoes_a_secret(self) -> None:
        section = _section(self.text, "Accepted content proof and field inventory")
        self.assertIn(
            "validate it row by row: field, source, trust class, boundary, "
            "control, and regression.",
            section,
        )
        self.assertIn(
            "adjudicate every row as validated, corrected, missing, or "
            "unverified, with the evidence you checked.",
            section,
        )
        self.assertIn("A missing row is gate-producing, not advisory.", section)
        self.assertIn(
            "Never echo a secret value, token, or credential; redact it and "
            "report the field and locus only.",
            section,
        )


class ChangeWriterSizingContractTests(unittest.TestCase):
    """`opsx-change-writer` observes sizing and only proposes splits."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = _text(_CHANGE_WRITER)
        cls.flat = _flat(cls.text)

    def test_sizing_is_advisory_and_cohesion_decides(self) -> None:
        section = _section(self.text, "Pre-writing surface observation")
        self.assertIn(
            "Record an advisory sizing observation for CHANGE before writing "
            "any artifact",
            section,
        )
        self.assertIn("it is an observation, not a gate.", section)
        self.assertIn(
            "Propose a split — split_proposal.required: true — only when the "
            "change is genuinely orthogonal",
            section,
        )
        self.assertIn(
            "A large cohesive change does not split merely because it crosses a "
            "numeric threshold.",
            section,
        )

    def test_the_acceptance_surface_is_enumerated_before_writing(self) -> None:
        section = _section(self.text, "Acceptance-surface enumeration")
        for item in (
            "error taxonomy — every error class, envelope, and terminal state",
            "scope and registry cases — the missing, invalid, valid, disabled, "
            "aliased, duplicate, and unauthorized cases that apply;",
            "cache invariants — key composition, collision behavior, "
            "invalidation, single-flight, stale-while-revalidate, and no-write "
            "or no-subprocess rules;",
            "parity checks — each pair of surfaces that must agree",
            "guards — authentication, authorization, tenant, and limit checks.",
        ):
            with self.subTest(item=item):
                self.assertIn(item, section)
        self.assertIn(
            "It SHALL appear in design.md, in the spec deltas, and in tasks.md "
            "before implementation starts",
            section,
        )
        self.assertIn(
            "A case that does not apply is recorded as not applicable rather "
            "than dropped silently.",
            section,
        )

    def test_the_writer_proposes_a_split_and_never_executes_it(self) -> None:
        section = _section(self.text, "Split proposals are proposals only")
        self.assertIn(
            "opsx-split-materializer is the sole executor of every structural "
            "split; a change writer never performs one.",
            section,
        )
        self.assertIn(
            "do not create the proposed child changes, their directories, or "
            "their artifacts;",
            section,
        )
        for field in (
            '"surface_assessment"',
            '"named_surfaces"',
            '"pages_endpoints"',
            '"scenarios"',
            '"tasks"',
            '"expected_diff_lines"',
            '"split_proposal"',
        ):
            with self.subTest(field=field):
                self.assertIn(field, self.text)


class ImplementerRiskOrderContractTests(unittest.TestCase):
    """`opsx-implementer` plan mode leads with risk and returns the inventory."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = _text(_IMPLEMENTER_BODY)
        cls.flat = _flat(cls.text)

    def test_work_is_ordered_by_correctness_risk(self) -> None:
        section = _section(self.text, "Plan-orchestrator mode")
        self.assertIn(
            "Order the work by correctness risk, not by page order or visible "
            "progress:",
            section,
        )
        for step in (
            "1. scope and registry validation, including authorization;",
            "2. error taxonomy and envelope behavior;",
            "3. cache invariants and concurrency;",
            "4. freshness and persistence semantics;",
            "5. page/UI wiring;",
            "6. presentation and polish.",
        ):
            with self.subTest(step=step):
                self.assertIn(step, section)

    def test_verification_is_the_changes_exact_focused_tests(self) -> None:
        section = _section(self.text, "Plan-orchestrator mode")
        self.assertIn(
            "Run the exact focused tests the change defines for each step; those "
            "tests are the evidence for that step",
            section,
        )
        self.assertIn(
            "Return blocked only for a real contract conflict", section
        )
        self.assertIn("A stylistic question is not a contract conflict", section)

    def test_the_field_inventory_is_part_of_the_output_contract(self) -> None:
        section = _section(self.text, "Plan-orchestrator mode")
        self.assertIn(
            "Return the field inventory for every persisted field that flows "
            "into a rendered, templated, or wire surface",
            section,
        )
        for key in (
            '"field": "<persisted field>"',
            '"source": "<where it is written>"',
            '"trust_class":',
            '"boundary":',
            '"control":',
            '"regression":',
        ):
            with self.subTest(key=key):
                self.assertIn(key, self.text)
        self.assertIn(
            "field_inventory SHALL be [] only when the change persists no field",
            section,
        )

    def test_there_is_no_round_budget_permission_in_plan_mode(self) -> None:
        section = _section(self.text, "Plan-orchestrator mode")
        self.assertNotIn("CONVERGENCE_BUDGET", section)
        self.assertNotIn("CONVERGENCE_CYCLE", section)
        self.assertNotIn("two-round", section)


class OperatorStatementsContractTests(unittest.TestCase):
    """An operator statement is quoted once and never widens or proves scope."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = _text(_ORCHESTRATOR)

    def test_no_attestation_schema_and_no_widening(self) -> None:
        section = _section(self.text, "Operator statements")
        self.assertIn(
            "When it affects a decision, quote it once and use it for the "
            "subject it names.",
            section,
        )
        self.assertIn(
            "There is no attestation schema and no mandatory record shape.",
            section,
        )
        self.assertIn(
            "cannot make a false repository claim true", section
        )
        self.assertIn(
            "cannot substitute for a hard content check the auditor can read "
            "from HEAD",
            section,
        )
        self.assertIn(
            "cannot widen the change's accepted scope.", section
        )


class BookkeepingAndLivenessContractTests(unittest.TestCase):
    """Bookkeeping is one stage row and liveness never interrupts a live child."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = _text(_ORCHESTRATOR)

    def test_a_stale_idle_marker_does_not_interrupt_a_live_child(self) -> None:
        section = _section(self.text, "Liveness", level=3)
        self.assertIn(
            "An idle session marker is an observation, not an interruption.",
            section,
        )
        self.assertIn(
            "do not log a stale-idle marker and continue waiting.", section
        )
        self.assertIn(
            "Do not re-dispatch the stage, cancel the child, open a duplicate "
            "session, or start the next stage.",
            section,
        )
        self.assertIn(
            "reconcile once from the ledger before re-dispatching", section
        )

    def test_bookkeeping_is_one_stage_row_with_no_record_only_dispatch(self) -> None:
        section = _section(self.text, "Run ledger")
        self.assertIn("Record one six-field row in the stage reply", section)
        self.assertIn(
            "Never dispatch a writer for a record-only update", section
        )
        self.assertIn(
            "do not batch record-only events into a separate write.", section
        )


class PlanAuthoringSizingContractTests(unittest.TestCase):
    """The reference and `/opsx-plan` size advisory, never as a gate."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.reference = _text(_PLAN_AUTHORING)
        cls.flat_reference = _flat(cls.reference)
        cls.command = _text(_PLAN_COMMAND)
        cls.flat_command = _flat(cls.command)

    def test_the_reference_publishes_advisory_counts(self) -> None:
        section = _section(self.reference, "One Feature, One Node", level=3)
        self.assertIn("genuinely orthogonal capabilities", section)
        self.assertIn(
            "freshness or persistence contract",
            section,
        )
        self.assertIn(
            "~1000 changed lines (additions + deletions), excluding tests, "
            "fixtures, and docs",
            section,
        )
        self.assertIn("never a blocking gate", section)
        self.assertIn(
            "When it is outside the range but the work is cohesive, keep one "
            "node",
            section,
        )

    def test_the_reference_records_fix_while_narrowing(self) -> None:
        section = _section(self.reference, "Fix While Narrowing", level=3)
        for phrase in (
            "A review that finds a blocking introduced_by_diff defect earns a "
            "scoped corrective fix.",
            "The initial review is not a fix round.",
            "using stable blocker identities",
            "Proper subset with closure evidence",
            "No shrink, a new blocker, a renamed blocker, a split blocker, or a "
            "downgraded blocker",
            "The authorization is per change, recorded once, and never inherited "
            "by a different change.",
            "There is no cap_override, no numeric review or dispatch cap, and no "
            "corrective-budget inheritance.",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, section)

    def test_the_command_records_advisory_sizing_and_exact_splits(self) -> None:
        self.assertIn(
            "Record an advisory sizing observation for each change before "
            "writing it",
            self.flat_command,
        )
        self.assertIn(
            "These counts are observations, never gates.",
            self.flat_command,
        )
        self.assertIn(
            "split only when the work is genuinely orthogonal (two unrelated "
            "capabilities) or must be delivered as independent deploy/rollback "
            "units.",
            self.flat_command,
        )
        self.assertIn(
            "Declare split_authorizations only when the plan preauthorizes an "
            "exact named replacement for genuinely orthogonal work.",
            self.flat_command,
        )
        self.assertIn(
            "Report the recorded advisory sizing observation for each change",
            _flat(
                self.command.split("Final response requirements:", 1)[1]
            ),
        )


class NoNumericCapTests(unittest.TestCase):
    """No pinned decision exposes a round, dispatch, or corrective cap input."""

    #: Parameter names that would reintroduce a numeric allowance.
    RETIRED_PARAMETERS = (
        "cap",
        "budget",
        "rounds",
        "round",
        "rounds_used",
        "round_count",
        "max_rounds",
        "corrective_rounds",
        "retry_budget",
        "retries",
        "retry_count",
        "max_dispatches",
        "dispatch_count",
        "inherited_rounds",
        "remaining_allowance",
        "allowance",
    )

    #: Module-level names that would reintroduce a stored allowance.
    RETIRED_MODULE_ATTRIBUTES = (
        "CORRECTIVE_BUDGET",
        "CORRECTIVE_ROUND_BUDGET",
        "CONVERGENCE_BUDGET",
        "CONVERGENCE_CYCLE",
        "MAX_DISPATCHES",
        "REVIEW_CAP",
        "ROUND_CAP",
    )

    #: The pinned decision entry points across the four fixtures.
    DECISION_ENTRY_POINTS = (
        (fx, "fix_while_narrowing"),
        (fx, "classify_finding"),
        (fx, "scope_action"),
        (fx, "blocking_ids"),
        (fx, "finding_identity"),
        (fx, "same_blocker"),
        (fx, "review_dispatch"),
        (fx, "sizing_advice"),
        (fx, "coverage_gaps"),
        (fx, "inventory_gaps"),
        (fx, "cost_summary"),
        (fx, "stale_status_decision"),
    )

    def test_fix_while_narrowing_has_no_cap_round_or_retry_parameter(self) -> None:
        parameters = inspect.signature(fx.fix_while_narrowing).parameters
        self.assertEqual(
            tuple(parameters),
            (
                "previous_blocking",
                "findings",
                "closure",
                "tier",
                "change",
                "authorization",
                "outside_accepted",
            ),
            "the pinned policy arguments must not change",
        )
        for retired in self.RETIRED_PARAMETERS:
            with self.subTest(retired=retired):
                self.assertNotIn(retired, parameters)

    def test_every_pinned_decision_has_no_cap_parameter(self) -> None:
        for module, name in self.DECISION_ENTRY_POINTS:
            with self.subTest(entry_point=name):
                function = getattr(module, name)
                parameters = inspect.signature(function).parameters
                for retired in self.RETIRED_PARAMETERS:
                    self.assertNotIn(
                        retired,
                        parameters,
                        f"{name} must not accept a {retired!r} parameter",
                    )

    def test_no_fixture_declares_a_stored_allowance(self) -> None:
        modules = (
            fx,
            run_mode,
            split_fx,
            handoff_fx,
        )
        for module in modules:
            for retired in self.RETIRED_MODULE_ATTRIBUTES:
                with self.subTest(module=module.__name__, retired=retired):
                    self.assertFalse(hasattr(module, retired))

    def test_the_wall_clock_budget_is_the_only_runaway_guard_the_contract_names(
        self,
    ) -> None:
        # The fixture's decision set carries no budget-shaped outcome.
        self.assertNotIn("budget", " ".join(fx.FIX_DECISIONS))
        self.assertNotIn("budget", " ".join(fx.STOP_REASONS))
        for decision in ("fix", "archive", "stop"):
            self.assertIn(decision, fx.FIX_DECISIONS)

        # The reference names the wall-clock BUDGET as the only runaway guard and
        # explicitly rejects a numeric cap in its place.
        reference = _flat(_PLAN_AUTHORING.read_text(encoding="utf-8"))
        self.assertIn(
            "The only runaway guard is a genuine elapsed wall-clock deadline",
            reference,
        )
        self.assertIn(
            "The optional BUDGET invocation value is that deadline", reference
        )
        self.assertIn("It is never a review or dispatch cap.", reference)
        self.assertIn("no numeric review or dispatch cap", reference)

    def test_the_no_cap_rule_survives_an_explicit_operator_authorization(self) -> None:
        # Authorization is per change and still not a numeric allowance.
        authorized = fx.fix_while_narrowing(
            ("b1",),
            (fx.ReviewFinding("b1"),),
            change="cache-policy",
            authorization=fx.FixAuthorization("cache-policy"),
        )
        self.assertEqual(authorized.kind, "fix")
        self.assertEqual(
            set(inspect.signature(fx.fix_while_narrowing).parameters),
            {
                "previous_blocking",
                "findings",
                "closure",
                "tier",
                "change",
                "authorization",
                "outside_accepted",
            },
        )


if __name__ == "__main__":
    unittest.main()
