"""Contract and behavior tests for the plan-level Phase Transition Gate.

Two families live here:

* **Static contracts** read the shipped agent surfaces and assert the structural
  gate: tier-specific handoff, the nine-check release audit, the four-key
  report, no-write permissions, scoped repair, human stops, and local-only
  delivery.
* **Behavior tests** drive :mod:`tests.adapters.handoff_fixture` against a real
  temporary git repository: an archive-only commit blocks the handoff, the
  audit is read-only, a scoped repair commits only the accepted pathspecs, the
  user-owned file stays dirty, next-change readiness covers the slug and the
  dependencies, local-only delivery passes without an upstream, evidence
  retention gaps are repaired or carried forward, release qualification is
  bound through the committed manifest, accepted source and the named plan are
  proved per path on mode/type/blob, and the next change is selected only after
  ``status: ready``.
"""

from __future__ import annotations

import copy
import inspect
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.adapters import handoff_fixture as fixture

_REPO = Path(__file__).resolve().parents[2]

_ORCHESTRATOR = _REPO / "adapters" / "opencode" / "agents" / "opsx-orchestrator.md"
_AUDITOR = _REPO / "adapters" / "opencode" / "agents" / "opsx-integration-auditor.md"
_HYGIENE = _REPO / "adapters" / "opencode" / "agents" / "opsx-repo-hygiene.md"
_REVIEW = _REPO / "adapters" / "opencode" / "agents" / "opsx-review.md"
_ARCHIVER_BODY = _REPO / "core" / "phase-agents" / "archiver.md"

_GENERATED_ARCHIVERS = (
    "adapters/opencode/agents/opsx-archiver.md",
    "adapters/dsh/opsx-modes/modes/opsx-archiver.md",
)

_DSH_REVIEW = _REPO / "adapters" / "dsh" / "opsx-modes" / "modes" / "opsx-review.md"
_REVIEW_BODY = _REPO / "core" / "phase-agents" / "review.md"

#: The exact release-audit check set. The perf/evidence-script check is retired,
#: and slug plus dependency readiness are one merged item.
_NINE_CHECKS = (
    "tracked-tree-clean",
    "source-manifest-at-head",
    "plan-at-head",
    "archive-commit-implementation-paths",
    "run-state-ignored",
    "evidence-at-head",
    "next-change-readiness",
    "local-only-delivery",
    "fresh-checkout-checks",
)

_RETIRED_CHECKS = (
    "next-change-intake",
    "branch-upstream",
    "perf-script-from-head",
    "next-change-slug",
    "next-change-dependencies",
)

_REPAIR_ACTIONS = (
    "commit-pathspecs",
    "ignore-run-state",
    "repair-evidence",
    "resolve-slug-collision",
    "operator-decision",
    "none",
)


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _body(path: Path) -> str:
    """Return a markdown agent's text after its YAML frontmatter."""
    text = _text(path)
    if not text.startswith("---"):
        return text
    parts = text.split("---", 2)
    return parts[2] if len(parts) == 3 else text


def _frontmatter(path: Path) -> str:
    text = _text(path)
    if not text.startswith("---"):
        return ""
    parts = text.split("---", 2)
    return parts[1] if len(parts) == 3 else ""


def _flat(text: str) -> str:
    return " ".join(text.split())


def _section(text: str, heading: str) -> str:
    """Return the flattened body of one markdown section."""

    marker = f"## {heading}"
    if marker not in text:
        raise AssertionError(f"missing markdown section: {marker!r}")
    rest = text.split(marker, 1)[1]
    stop = re.search(r"\n## ", rest)
    body = rest[: stop.start()] if stop else rest
    return _flat(body)


def _check_ids(text: str) -> set[str]:
    """Return the ``### N. `<check-id>` `` headings of an audit checklist."""

    return set(re.findall(r"^###\s+\d+\.\s+`([a-z0-9-]+)`", text, re.MULTILINE))


class OrchestratorGateContractTests(unittest.TestCase):
    """`opsx-orchestrator` must own a mandatory, tier-specific handoff gate."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = _text(_ORCHESTRATOR)
        cls.front = _frontmatter(_ORCHESTRATOR)
        cls.flat = _flat(cls.text)

    def test_frontmatter_holds_no_write_or_shell_capability(self) -> None:
        self.assertIn("edit: deny", self.front)
        self.assertIn("bash: deny", self.front)
        self.assertNotIn("edit: allow", self.front)
        self.assertNotIn("bash: allow", self.front)
        self.assertIn("task: allow", self.front)

    def test_handoff_record_is_mandatory_and_runs_before_the_next_change(
        self,
    ) -> None:
        self.assertIn("## Handoff record (mandatory)", self.text)
        section = _section(self.text, "Handoff record (mandatory)")
        self.assertIn("after archive", section)
        self.assertIn("before you select the next change", section)

    def test_poc_and_phase_use_the_archiver_clean_head_record(self) -> None:
        self.assertIn(
            "### `poc` and `phase`: archiver clean-HEAD record", self.text
        )
        section = self.text.split(
            "### `poc` and `phase`: archiver clean-HEAD record", 1
        )[1].split("### `release`", 1)[0]
        flat = _flat(section)
        self.assertIn("no audit dispatch", flat)
        self.assertIn("clean-`HEAD` record", flat)
        self.assertIn("implementation_paths", flat)
        self.assertIn("mode, type, and blob", flat)

    def test_release_uses_a_fresh_independent_audit(self) -> None:
        self.assertIn("### `release`: fresh independent audit", self.text)
        section = self.text.split("### `release`: fresh independent audit", 1)[1]
        flat = _flat(section)
        self.assertIn("opsx-integration-auditor", flat)
        self.assertIn("fresh", flat)
        for role in ("writer", "implementer", "reviewer", "archiver"):
            with self.subTest(role=role):
                self.assertIn(role, flat)

    def test_release_qualification_is_bound_through_the_manifest(self) -> None:
        self.assertIn("### `release`: qualification plus independent audit", self.text)
        section = _section(self.text, "Stage selection")
        self.assertIn("Qualification", section)
        self.assertIn("manifest", section)
        self.assertIn("evidence-at-head", section)
        self.assertIn("unqualified, never passed", section)

    def test_the_nine_checks_are_named_and_the_perf_check_is_gone(self) -> None:
        for check in _NINE_CHECKS:
            with self.subTest(check=check):
                self.assertIn(check, self.text)
        self.assertNotIn("perf-script-from-head", self.text)
        self.assertNotIn("branch-upstream", self.text)
        self.assertNotIn("next-change-intake", self.text)

    def test_report_is_four_keys_and_has_no_shadow_verdict(self) -> None:
        self.assertIn(
            "exactly `status`, `checks`, `blockers`, and `next_action`",
            self.flat,
        )
        self.assertIn("no separate verdict field", self.flat)
        self.assertIn("derived from the checks", self.flat)
        self.assertNotIn("handoff_ready", self.text)
        self.assertNotIn("HANDOFF_RESERVE", self.text)

    def test_every_check_is_bound_to_the_verified_head(self) -> None:
        self.assertIn("bound to the verified `HEAD`", self.flat)
        self.assertIn("in its own evidence", self.flat)

    def test_no_cap_override_and_no_numeric_round_cap(self) -> None:
        self.assertIn("no `cap_override`", self.flat)
        self.assertIn("no numeric review or dispatch cap", self.flat)
        self.assertIn("BUDGET", self.text)
        self.assertIn("fix while narrowing", self.flat.lower())

    def test_no_attestation_schema_or_array(self) -> None:
        self.assertIn("There is no attestation schema", self.flat)
        self.assertNotIn("## Operator attestation", self.text)
        for field in ("`subject`", "`recorded_at`"):
            with self.subTest(field=field):
                self.assertNotIn(field, self.text)

    def test_reviewer_coverage_is_referenced_never_copied(self) -> None:
        section = _section(self.text, "Review: independence and coverage")
        self.assertIn("single coverage record", section)
        self.assertIn("never copy", section)
        self.assertIn("never keep a second matrix", section)
        self.assertNotIn("COVERAGE_MATRIX", self.text)

    def test_human_gates_stop_before_the_gated_change(self) -> None:
        section = _section(self.text, "Stopping conditions (canonical stop list)")
        self.assertIn("human-gate set", section)
        self.assertIn("stop before it", section)
        self.assertIn("resume instruction", self.flat)

    def test_local_only_delivery_is_stated(self) -> None:
        section = _section(self.text, "Local delivery contract")
        self.assertIn("local", section.lower())
        self.assertIn("never `git push`", section)
        self.assertIn("upstream", section.lower())

    def test_plan_path_is_explicit_and_omission_blocks(self) -> None:
        self.assertIn("`PLAN_PATH`", self.text)
        self.assertIn("exactly `none`", self.flat)
        self.assertIn("omitted", self.flat)
        self.assertIn("ACCEPTED_PLAN", self.text)

    def test_archive_only_waiver_is_a_stop_not_completion(self) -> None:
        self.assertIn("archive-only waiver", self.flat.lower())
        self.assertIn("verbatim", self.flat.lower())
        section = self.text.split("### Archive-only is a stop, not a handoff", 1)[1]
        flat = _flat(section)
        self.assertIn("stop", flat.lower())
        self.assertIn("not handoff-ready", flat.lower())

    def test_definition_of_done_section_lists_the_handoff_criteria(self) -> None:
        self.assertIn("## Definition of done", self.text)
        section = _section(self.text, "Definition of done")
        for token in (
            "implementation",
            "plan",
            "run state",
            "evidence",
            "clean handoff",
        ):
            with self.subTest(token=token):
                self.assertIn(token, section.lower())

    def test_orchestrator_passes_the_plan_and_implementation_scope(self) -> None:
        section = _section(self.text, "Worker invocation fields")
        self.assertIn("`opsx-archiver`: `CHANGE`", section)
        for token in (
            "PLAN_PATH",
            "ACCEPTED_PLAN",
            "IMPLEMENTATION_PATHS",
            "ACCEPTED_SOURCE",
            "ACCEPTED_REVISION",
        ):
            with self.subTest(token=token):
                self.assertIn(token, section)


class AuditorContractTests(unittest.TestCase):
    """`opsx-integration-auditor` must be read-only and machine-readable."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = _text(_AUDITOR)
        cls.front = _frontmatter(_AUDITOR)
        cls.body = _body(_AUDITOR)
        cls.flat = _flat(cls.text)

    def test_frontmatter_is_usable_and_read_only(self) -> None:
        self.assertIn("mode: all", self.front)
        self.assertIn("edit: deny", self.front)
        self.assertNotIn("edit: allow", self.front)
        for capability in ("read: allow", "glob: allow", "grep: allow"):
            with self.subTest(capability=capability):
                self.assertIn(capability, self.front)
        self.assertIn("task: deny", self.front)
        self.assertIn("question: deny", self.front)

    def test_shell_is_inspection_only(self) -> None:
        self.assertIn("bash", self.front)
        self.assertIn("inspection", self.flat.lower())
        for mutation in ("git commit", "git add", "git push"):
            with self.subTest(mutation=mutation):
                self.assertIn(mutation, self.text)
        self.assertIn("SHALL NOT edit", self.body)

    def test_audit_checklist_is_exactly_the_nine_check_ids(self) -> None:
        ids = _check_ids(self.text)
        self.assertEqual(ids, set(_NINE_CHECKS))
        for retired in _RETIRED_CHECKS:
            with self.subTest(retired=retired):
                self.assertNotIn(retired, ids)

    def test_output_contract_is_exactly_four_keys(self) -> None:
        for key in ('"status"', '"checks"', '"blockers"', '"next_action"'):
            with self.subTest(key=key):
                self.assertIn(key, self.text)
        self.assertNotIn('"handoff_ready"', self.text)
        self.assertIn("exactly four keys", self.flat)
        self.assertIn("status` is derived from the checks", self.flat)

    def test_repair_action_enum_is_exact(self) -> None:
        self.assertIn(
            "`repair.action` is exactly one of `commit-pathspecs`, "
            "`ignore-run-state`, `repair-evidence`, `resolve-slug-collision`, "
            "`operator-decision`, `none`",
            self.flat,
        )
        self.assertNotIn("retarget-script", self.text)

    def test_every_check_reports_an_explicit_result(self) -> None:
        for result in ("passed", "failed", "waived", "unqualified"):
            with self.subTest(result=result):
                self.assertIn(f"`{result}`", self.text)
        self.assertIn("exactly nine checks", self.flat)
        self.assertIn("never omitted", self.flat)

    def test_source_proof_is_per_path_by_content(self) -> None:
        for token in (
            "mode, type, and blob",
            "intentional deletion",
            "ancestry alone is never proof",
            "content change",
        ):
            with self.subTest(token=token):
                self.assertIn(token, self.flat)

    def test_content_mismatch_is_a_freeze_violation_not_a_commit(self) -> None:
        self.assertIn("the review freeze, not a handoff repair", self.flat)
        self.assertIn("never ask a writer to commit", self.flat)
        self.assertIn("operator-decision", self.text)
        # A mismatch is never routed to the hygiene writer as a commit.
        self.assertIn("Never accept", self.flat)
        self.assertIn("never ask a writer to commit", self.flat)

    def test_plan_path_none_is_the_only_standalone_form(self) -> None:
        self.assertIn("`PLAN_PATH` is `none`", self.flat)
        self.assertIn("not applicable", self.flat)
        self.assertIn("omitted `PLAN_PATH` is a missing input", self.flat)
        self.assertIn("never fall back to a different plan", self.flat)
        self.assertIn("both entries", self.flat)

    def test_next_change_readiness_does_not_require_the_next_artifacts(
        self,
    ) -> None:
        section = self.text.split("### 7. `next-change-readiness`", 1)[1].split(
            "### 8.", 1
        )[0]
        flat = _flat(section)
        self.assertIn("SHALL NOT require `proposal.md`", flat)
        self.assertIn("never a blocker", flat)
        self.assertIn("Plan-reachable", flat)
        self.assertIn("out-of-plan", flat)
        self.assertIn("dependency", flat.lower())

    def test_dead_evidence_is_unqualified_with_a_nested_carry_forward(
        self,
    ) -> None:
        self.assertIn("unqualified", self.flat)
        self.assertIn("carry_forward", self.text)
        self.assertIn('"carry_forward": null', self.text)
        self.assertNotIn("carry_forwards", self.text)
        self.assertIn("severity: warning", self.flat)

    def test_evidence_manifest_is_read_from_head(self) -> None:
        self.assertIn("Read the manifest itself from `HEAD`", self.flat)
        self.assertIn("worktree copy is never the source of truth", self.flat)
        self.assertIn("never pass from the worktree copy", self.flat)
        self.assertIn("malformed manifest", self.flat)
        self.assertIn("cannot be read, parsed, or structurally used", self.flat)

    def test_local_only_delivery_needs_no_waiver(self) -> None:
        section = self.text.split("### 8. `local-only-delivery`", 1)[1].split(
            "### 9.", 1
        )[0]
        flat = _flat(section)
        self.assertIn("There is no no-push waiver", flat)
        self.assertIn("never `failed`", flat)
        self.assertIn("informational", flat)

    def test_stop_is_reserved_for_a_human_only_boundary(self) -> None:
        section = self.text.split(
            "### `next_action: stop` is reserved for human-only boundaries", 1
        )[1]
        flat = _flat(section)
        self.assertIn("human-gate", flat)
        self.assertIn("archive-only waiver", flat)
        self.assertIn("out-of-plan", flat)
        self.assertIn("SHALL NOT return `stop` for an unauthored next change", flat)

    def test_slug_collision_ownership_is_explicit(self) -> None:
        self.assertIn("repair.action: resolve-slug-collision", self.flat)
        self.assertIn("repair.owner:", self.flat)
        self.assertIn("No worker may", self.flat)
        self.assertIn("archive, rename, move, or rewrite", self.flat)
        # An archived same-slug directory stays informational.
        self.assertIn("informational context, not a", self.flat)

    def test_recorded_ledger_evidence_is_reused_without_a_top_level_array(
        self,
    ) -> None:
        self.assertIn("Reuse recorded ledger evidence", self.flat)
        self.assertIn("Do not collect a duplicate transcript", self.flat)
        self.assertIn("there is no separate top-level array", self.flat)
        self.assertNotIn('"evidence_reused"', self.text)


class HygieneContractTests(unittest.TestCase):
    """`opsx-repo-hygiene` writes, but only inside an explicit blocker scope."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = _text(_HYGIENE)
        cls.front = _frontmatter(_HYGIENE)
        cls.flat = _flat(cls.text)

    def test_frontmatter_allows_edit_and_shell_but_not_dispatch(self) -> None:
        self.assertIn("mode: all", self.front)
        self.assertIn("edit: allow", self.front)
        self.assertIn("bash: allow", self.front)
        self.assertIn("task: deny", self.front)
        self.assertIn("question: deny", self.front)

    def test_do_not_invent_scope_contract(self) -> None:
        self.assertIn("Do not invent scope", self.text)
        self.assertIn("no explicit implementation scope", self.flat)
        self.assertIn("Never stage the whole worktree", self.flat)

    def test_commit_uses_explicit_pathspecs(self) -> None:
        self.assertIn("git add -- <path>", self.flat)
        self.assertIn("Re-inspect the staged set", self.flat)

    def test_forbidden_staging_is_enumerated(self) -> None:
        for token in ("user-owned", "secret", "generated state", "unrelated"):
            with self.subTest(token=token):
                self.assertIn(token, self.flat.lower())

    def test_product_behavior_and_freeze_are_untouchable(self) -> None:
        self.assertIn("Never change product behavior", self.flat)
        self.assertIn("post-archive freeze violation", self.flat)
        self.assertIn("A content mismatch is a freeze violation and a stop", self.flat)
        self.assertIn("Never commit new or changed content", self.flat)

    def test_repair_is_two_phases_and_baseline_is_not_hostage(self) -> None:
        self.assertIn("### Phase A — safe baseline", self.text)
        self.assertIn("### Phase B — evidence", self.text)
        self.assertIn("A repairable evidence", self.flat)
        self.assertIn("SHALL NOT prevent the baseline commit", self.flat)

    def test_post_commit_report_requires_commit_staged_and_phases(self) -> None:
        for token in (
            '"status": "repaired|blocked"',
            '"commit"',
            '"staged_paths"',
            '"phases"',
            '"actions"',
        ):
            with self.subTest(token=token):
                self.assertIn(token, self.text)
        self.assertNotIn("retarget-script", self.text)

    def test_repairs_are_limited_to_the_named_blockers(self) -> None:
        self.assertIn("Only these, and only for a blocker that names them", self.flat)
        self.assertIn("If the blocker list is empty", self.flat)

    def test_resolve_slug_collision_is_not_a_hygiene_action(self) -> None:
        section = self.text.split(
            "### `resolve-slug-collision` is not a hygiene action", 1
        )[1].split("## Never do", 1)[0]
        flat = _flat(section)
        self.assertIn("orchestrator-owned", flat)
        self.assertIn("no repository mutation", flat)
        self.assertIn("never appears in your report", flat)

    def test_delivery_is_local(self) -> None:
        self.assertIn("Delivery is local to the run", self.flat)
        self.assertIn("never push", self.flat.lower())

    def test_recorded_ledger_evidence_is_reused_by_identity(self) -> None:
        self.assertIn("Reuse recorded ledger evidence", self.flat)
        self.assertIn(
            "reference that recorded identity instead of re-collecting a duplicate",
            self.flat,
        )
        self.assertIn(
            "read the artifact before writing any identity", self.flat
        )

    def test_amendment_authority_is_bounded(self) -> None:
        self.assertIn("## Amendment authority", self.text)
        section = _section(self.text, "Amendment authority")
        self.assertIn("created it during the current repair round", section)
        self.assertIn("still `HEAD`", section)
        self.assertIn("operator statement", section)


class ArchiverScopeContractTests(unittest.TestCase):
    """The canonical archiver body must refuse an archive-only commit."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.body = _text(_ARCHIVER_BODY)
        cls.flat = _flat(cls.body)

    def test_implementation_scope_is_required_when_source_differs(self) -> None:
        self.assertIn("IMPLEMENTATION_PATHS", self.body)
        self.assertIn("archive-only", self.flat.lower())
        self.assertIn("differs from the archive parent", self.flat.lower())

    def test_archive_only_scope_is_rejected_with_pending_paths(self) -> None:
        self.assertIn("ambiguous archive commit scope", self.flat)
        self.assertIn("pending", self.flat.lower())
        self.assertIn("implementation scope", self.flat.lower())

    def test_plan_path_is_required_and_omission_blocks(self) -> None:
        self.assertIn("PLAN_PATH", self.body)
        self.assertIn("Omission is not `none`", self.flat)
        self.assertIn("PLAN_PATH: none", self.flat)
        self.assertIn("ACCEPTED_PLAN", self.body)
        self.assertIn("never fall back to a different plan", self.flat)

    def test_clean_head_record_has_per_path_and_plan_proof(self) -> None:
        for token in (
            "clean-`HEAD` record",
            "content_proof",
            "plan_entry",
            "mode, type, and blob",
            "intentional deletion",
            "tracked_worktree_status",
        ):
            with self.subTest(token=token):
                self.assertIn(token, self.body)

    def test_blocked_json_names_the_missing_scope(self) -> None:
        blocked_shape = self.body.split("Blocked:", 1)[1]
        self.assertIn('"status":"blocked"', blocked_shape)
        self.assertIn("implementation", blocked_shape.lower())

    def test_never_reports_archived_for_an_archive_only_scope(self) -> None:
        self.assertIn(
            "Never report `status=archived` after refusing an archive-only scope",
            self.body,
        )

    def test_generated_archiver_outputs_carry_the_new_contract(self) -> None:
        for relative in _GENERATED_ARCHIVERS:
            with self.subTest(output=relative):
                text = _text(_REPO / relative)
                self.assertIn("implementation_paths", text)
                self.assertIn("plan_entry", text)
                self.assertIn("content_proof", text)
                self.assertIn("archive-only", text.lower())


class ReviewerCoverageContractTests(unittest.TestCase):
    """The plan-level reviewer owns coverage and reports the accepted proof."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = _text(_REVIEW)
        cls.flat = _flat(cls.text)

    def test_reviewer_owns_coverage_and_no_matrix_is_supplied(self) -> None:
        self.assertIn("You **own the coverage matrix**", self.text)
        self.assertIn("No coverage matrix comes from the orchestrator", self.flat)
        self.assertIn("single coverage record", self.flat)
        self.assertNotIn("COVERAGE_MATRIX", self.text)

    def test_required_case_classes_are_present(self) -> None:
        for case in (
            "Expected read errors",
            "cache-key collisions",
            "Maximum size",
            "Permission and malformed state",
            "Next-phase compatibility",
        ):
            with self.subTest(case=case):
                self.assertIn(case, self.text)

    def test_coverage_vocabulary_and_evidence(self) -> None:
        for result in ("covered", "not-applicable", "not-covered"):
            with self.subTest(result=result):
                self.assertIn(result, self.text)
        self.assertIn("evidence must be something you ran or read", self.flat)

    def test_writer_test_only_review_does_not_satisfy_the_requirement(self) -> None:
        self.assertIn(
            "A review that only re-runs the writer's existing tests does not "
            "satisfy this requirement",
            self.flat,
        )

    def test_uncovered_current_slice_case_is_blocking(self) -> None:
        self.assertIn("not-covered", self.text)
        self.assertIn("blocking finding", self.flat)

    def test_accepted_source_proof_is_per_path(self) -> None:
        for token in ("`path`", "`mode`", "`type`", "`blob`", "deleted: true"):
            with self.subTest(token=token):
                self.assertIn(token, self.text)


class HandoffFixtureBehaviorTests(unittest.TestCase):
    """End-to-end behavior of the gate protocol against a real git repo."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.fixture = fixture.build(Path(self._tmp.name))

    def _repaired(self) -> dict:
        """Run the scoped repair and return the fresh, ready report."""

        report = fixture.audit(self.fixture)
        repair = fixture.apply_blockers(self.fixture, report["blockers"])
        self.assertEqual(repair["status"], "repaired", repair.get("reason"))
        fresh = fixture.audit(self.fixture)
        self.assertEqual(fresh["status"], "ready", fresh["blockers"])
        return fresh

    def _commit_all(self, message: str) -> str:
        fixture._git(self.fixture.root, "add", "-A")
        fixture._git(self.fixture.root, "commit", "-q", "-m", message)
        return fixture.head_sha(self.fixture.root)

    def _checks(self, report: dict) -> dict[str, dict]:
        return {entry["id"]: entry for entry in report["checks"]}

    def _assert_sole_basis_blocker(self, report: dict) -> dict:
        """Assert the report stops because the claim's only support is missing."""

        self.assertEqual(report["status"], "blocked", report["blockers"])
        self.assertEqual(report["next_action"], "stop")
        self.assertEqual(fixture.gate_decision(report), "stop")
        blocker = next(
            b for b in report["blockers"] if b["id"] == "evidence-sole-claim-basis"
        )
        self.assertEqual(blocker["severity"], "blocking")
        self.assertEqual(blocker["repair"]["action"], "operator-decision")
        self.assertEqual(blocker["location"], fixture.GONE_CLAIM_ID)
        self.assertIn(
            fixture.GONE_CLAIM_STATEMENT, blocker["repair"]["operator_decision"]
        )
        self.assertIn(fixture.GONE_EVIDENCE_PATH, blocker["evidence"])
        return blocker

    # --- baseline failure and repair ------------------------------------

    def test_fixture_reproduces_the_archive_only_failure(self) -> None:
        report = fixture.audit(self.fixture)
        self.assertEqual(report["status"], "blocked")
        self.assertFalse(fixture.handoff_ready(report))
        self.assertEqual(report["next_action"], "repair")
        blocker_ids = {blocker["id"] for blocker in report["blockers"]}
        for expected in (
            "implementation-uncommitted",
            "plan-uncommitted",
            "archive-commit-implementation-paths",
            "run-state-not-ignored",
        ):
            with self.subTest(blocker=expected):
                self.assertIn(expected, blocker_ids)
        self.assertNotIn("perf-script-recreates-archived-change", blocker_ids)
        # Nothing internal is escalated to an operator decision.
        for blocker in report["blockers"]:
            with self.subTest(blocker=blocker["id"]):
                self.assertNotEqual(
                    blocker["repair"]["action"], "operator-decision"
                )

    def test_archive_only_commit_really_carries_zero_implementation_paths(self) -> None:
        self.assertEqual(self.fixture.archive_implementation_paths, ())

    def test_blocked_audit_names_the_exact_pathspec_commit(self) -> None:
        report = fixture.audit(self.fixture)
        blocker = next(
            b for b in report["blockers"] if b["id"] == "implementation-uncommitted"
        )
        self.assertEqual(
            sorted(blocker["repair"]["pathspecs"]),
            sorted(fixture.IMPLEMENTATION_PATHS),
        )
        for path in fixture.IMPLEMENTATION_PATHS:
            with self.subTest(path=path):
                self.assertIn(path, blocker["location"])

    def test_audit_is_read_only(self) -> None:
        before_head = fixture.head_sha(self.fixture.root)
        before_status = fixture.status_lines(self.fixture.root)
        before_manifest = (self.fixture.root / fixture.MANIFEST_PATH).read_bytes()

        fixture.audit(self.fixture)

        self.assertEqual(fixture.head_sha(self.fixture.root), before_head)
        self.assertEqual(fixture.status_lines(self.fixture.root), before_status)
        self.assertEqual(
            (self.fixture.root / fixture.MANIFEST_PATH).read_bytes(),
            before_manifest,
        )

    def test_gate_blocks_next_change_until_status_is_ready(self) -> None:
        report = fixture.audit(self.fixture)
        self.assertEqual(fixture.gate_decision(report), "repair")
        self.assertIsNone(
            fixture.next_change(
                report,
                (fixture.CHANGE, fixture.NEXT_CHANGE),
                fixture.CHANGE,
            )
        )

    def test_hygiene_commits_only_the_accepted_pathspecs(self) -> None:
        report = fixture.audit(self.fixture)
        repair = fixture.apply_blockers(self.fixture, report["blockers"])
        self.assertEqual(repair["status"], "repaired")

        committed = set(repair["staged_paths"])
        for path in fixture.IMPLEMENTATION_PATHS:
            with self.subTest(path=path):
                self.assertIn(path, committed)
        self.assertIn(fixture.PLAN_PATH, committed)
        self.assertIn(".gitignore", committed)
        self.assertNotIn(fixture.USER_OWNED_PATH, committed)

        # The user-owned file stays dirty and its content is untouched.
        remaining = fixture.status_lines(self.fixture.root)
        self.assertTrue(
            any(fixture.USER_OWNED_PATH in line for line in remaining),
            f"user-owned file must remain dirty, status was {remaining}",
        )
        self.assertEqual(
            (self.fixture.root / fixture.USER_OWNED_PATH).read_text(encoding="utf-8"),
            "local notes, edited by the operator\n",
        )

    def test_hygiene_report_names_commit_staged_unstaged_and_next_input(self) -> None:
        report = fixture.audit(self.fixture)
        repair = fixture.apply_blockers(self.fixture, report["blockers"])
        self.assertTrue(repair["commit"])
        self.assertEqual(fixture.head_sha(self.fixture.root), repair["commit"])
        self.assertTrue(repair["staged_paths"])
        self.assertIn("next_audit_input", repair)
        self.assertEqual(
            [entry["path"] for entry in repair["unstaged"]],
            [fixture.USER_OWNED_PATH],
        )

    def test_fresh_audit_passes_after_the_scoped_repair(self) -> None:
        first = fixture.audit(self.fixture)
        fixture.apply_blockers(self.fixture, first["blockers"])
        second = fixture.audit(self.fixture)
        self.assertEqual(second["status"], "ready", second["blockers"])
        self.assertTrue(fixture.handoff_ready(second))
        self.assertEqual(second["next_action"], "continue")
        self.assertEqual(second["blockers"], [])
        self.assertEqual(fixture.gate_decision(second), "continue")
        self.assertEqual(
            fixture.next_change(
                second,
                (fixture.CHANGE, fixture.NEXT_CHANGE),
                fixture.CHANGE,
            ),
            fixture.NEXT_CHANGE,
        )

    def test_hygiene_stops_on_an_operator_authority_restriction(self) -> None:
        waiver = fixture.apply_operator_waiver(self.fixture)
        report = fixture.audit(self.fixture)

        # The operator waiver is the true human-only boundary here, and it is
        # reported verbatim rather than as an internal repair.
        self.assertEqual(report["next_action"], "stop")
        self.assertEqual(fixture.gate_decision(report), "stop")
        blocker = next(
            b for b in report["blockers"] if b["id"] == "archive-only-waiver"
        )
        self.assertEqual(blocker["repair"]["action"], "operator-decision")
        self.assertEqual(blocker["repair"]["operator_decision"], waiver)

        head = fixture.head_sha(self.fixture.root)
        repair = fixture.apply_blockers(self.fixture, report["blockers"])
        self.assertEqual(repair["status"], "blocked")
        self.assertEqual(repair["operator_decision"], waiver)
        self.assertEqual(repair["commit"], "")
        self.assertEqual(repair["phases"], [])
        self.assertEqual(repair["staged_paths"], [])
        self.assertEqual(fixture.head_sha(self.fixture.root), head)

    def test_hygiene_refuses_when_no_scope_is_named(self) -> None:
        blockers = [
            {
                "id": "unknown",
                "severity": "blocking",
                "location": "n/a",
                "evidence": "n/a",
                "repair": {"action": "commit-pathspecs", "pathspecs": []},
            }
        ]
        repair = fixture.apply_blockers(self.fixture, blockers)
        self.assertEqual(repair["status"], "blocked")
        self.assertEqual(repair["reason"], "no explicit implementation scope")
        self.assertEqual(repair["staged_paths"], [])

    def test_report_has_exactly_four_keys(self) -> None:
        report = fixture.audit(self.fixture)
        self.assertEqual(
            set(report),
            {"status", "checks", "blockers", "next_action"},
        )
        self.assertNotIn("handoff_ready", report)
        self.assertNotIn("carry_forwards", report)
        self.assertNotIn("informational", report)

    def test_report_has_the_nine_checks_in_order(self) -> None:
        report = fixture.audit(self.fixture)
        self.assertEqual([check["id"] for check in report["checks"]], list(_NINE_CHECKS))
        for check in report["checks"]:
            with self.subTest(check=check["id"]):
                self.assertIn(
                    check["result"],
                    {"passed", "failed", "waived", "unqualified"},
                )
                self.assertTrue(check["command"])

    def test_every_check_is_bound_to_the_verified_head(self) -> None:
        report = fixture.audit(self.fixture)
        head = fixture.head_sha(self.fixture.root)
        for check in report["checks"]:
            with self.subTest(check=check["id"]):
                self.assertIn(f"HEAD {head}", check["evidence"])

    def test_carry_forward_is_nested_in_the_blocker(self) -> None:
        self._repaired()
        fixture.inject_missing_evidence_artifact(
            self.fixture, sole_claim_basis=False
        )
        report = fixture.audit(self.fixture)
        record = next(
            b for b in report["blockers"] if b.get("carry_forward")
        )
        self.assertEqual(record["severity"], "warning")
        self.assertEqual(record["repair"]["action"], "none")
        self.assertEqual(record["check"], "evidence-at-head")
        self.assertFalse(record["carry_forward"]["verified"])
        self.assertTrue(record["carry_forward"]["missing"])

    # --- next-change readiness: slug and dependency --------------------

    def test_unauthored_next_change_passes_the_handoff(self) -> None:
        fresh = self._repaired()
        self.assertFalse(
            (self.fixture.root / fixture.NEXT_CHANGE_REL).exists(),
            "the fixture must not pre-author the next change",
        )
        state = fixture.next_change_slug_state(self.fixture)
        self.assertEqual(state["state"], "unauthored")
        self.assertFalse(state["collision"])

        check = self._checks(fresh)["next-change-readiness"]
        self.assertEqual(check["result"], "passed")
        self.assertIn("not required", check["evidence"])
        blocker_ids = {b["id"] for b in fresh["blockers"]}
        self.assertNotIn("next-change-intake-missing", blocker_ids)
        self.assertNotIn("next-change-slug-collision", blocker_ids)
        self.assertTrue(fixture.handoff_ready(fresh))

    def test_slug_collision_fails_the_handoff(self) -> None:
        self._repaired()
        colliding = fixture.inject_slug_collision(self.fixture)

        state = fixture.next_change_slug_state(self.fixture)
        self.assertEqual(state["state"], "active-collision")
        self.assertTrue(state["collision"])
        self.assertTrue(state["authored"])
        self.assertEqual(state["collision_directory"], colliding)

        report = fixture.audit(self.fixture)
        self.assertFalse(fixture.handoff_ready(report))
        self.assertEqual(self._checks(report)["next-change-readiness"]["result"], "failed")
        blocker = next(
            b for b in report["blockers"] if b["id"] == "next-change-slug-collision"
        )
        self.assertIn(colliding, blocker["location"])
        self.assertIn(fixture.NEXT_CHANGE, blocker["evidence"])

        # The default occupant is out-of-plan: no worker may archive, rename,
        # or rewrite it, so the collision is a human-only operator decision.
        self.assertTrue(state["external_collision"])
        self.assertFalse(state["plan_reachable"])
        self.assertEqual(blocker["repair"]["action"], "operator-decision")
        self.assertIn(fixture.OCCUPYING_CHANGE, blocker["repair"]["operator_decision"])
        self.assertIn("out-of-plan", blocker["repair"]["operator_decision"])
        self.assertEqual(report["next_action"], "stop")
        self.assertEqual(fixture.gate_decision(report), "stop")
        self.assertIsNone(
            fixture.next_change(report, fixture.PLAN_CHANGES, fixture.CHANGE)
        )

        # The hygiene writer performs no repository mutation for it either.
        head = fixture.head_sha(self.fixture.root)
        repair = fixture.apply_blockers(self.fixture, report["blockers"])
        self.assertEqual(repair["status"], "blocked")
        self.assertEqual(repair["blocker"], "next-change-slug-collision")
        self.assertIn("operator decision", repair["reason"])
        self.assertIn(fixture.OCCUPYING_CHANGE, repair["operator_decision"])
        self.assertEqual(repair["staged_paths"], [])
        self.assertEqual(fixture.head_sha(self.fixture.root), head)

    def test_the_planned_change_already_active_is_not_a_collision(self) -> None:
        self._repaired()
        active = fixture.inject_active_planned_change(self.fixture)

        state = fixture.next_change_slug_state(self.fixture)
        self.assertEqual(state["state"], "active-planned")
        self.assertTrue(state["same_planned_change"])
        self.assertFalse(state["collision"])
        self.assertEqual(state["active_directory"], active)

        head = fixture.head_sha(self.fixture.root)
        report = fixture.audit(self.fixture)

        self.assertEqual(fixture.head_sha(self.fixture.root), head)
        self.assertTrue(fixture.handoff_ready(report), report["blockers"])
        check = self._checks(report)["next-change-readiness"]
        self.assertEqual(check["result"], "passed")
        self.assertIn("not a collision", check["evidence"])
        self.assertEqual(report["next_action"], "continue")

    def test_an_out_of_plan_collision_stops_without_mutating_the_repository(
        self,
    ) -> None:
        self._repaired()
        fixture.inject_slug_collision(self.fixture)

        blocked = fixture.audit(self.fixture)
        self.assertFalse(fixture.handoff_ready(blocked))
        self.assertEqual(blocked["next_action"], "stop")
        blocker = next(
            b
            for b in blocked["blockers"]
            if b["id"] == "next-change-slug-collision"
        )
        self.assertEqual(blocker["repair"]["action"], "operator-decision")
        self.assertFalse(blocker["plan_reachable"])
        self.assertTrue(blocker["external_collision"])

        head = fixture.head_sha(self.fixture.root)
        resolve = fixture.apply_blockers(self.fixture, blocked["blockers"])
        self.assertEqual(resolve["status"], "blocked")
        self.assertEqual(fixture.head_sha(self.fixture.root), head)
        self.assertTrue(
            (self.fixture.root / fixture.NEXT_CHANGE_REL / "proposal.md").is_file(),
            "an out-of-plan change's directory must not be moved or archived",
        )

    def test_a_plan_reachable_collision_is_an_orchestrator_repair(self) -> None:
        self._repaired()
        self.fixture.plan_changes = fixture.GATED_PLAN_CHANGES
        fixture.inject_slug_collision(
            self.fixture, occupying_change=fixture.GATED_CHANGE
        )

        blocked = fixture.audit(self.fixture)
        self.assertFalse(fixture.handoff_ready(blocked))
        self.assertEqual(blocked["next_action"], "repair")
        blocker = next(
            b
            for b in blocked["blockers"]
            if b["id"] == "next-change-slug-collision"
        )
        self.assertEqual(blocker["repair"]["action"], "resolve-slug-collision")
        self.assertEqual(blocker["repair"]["owner"], "orchestrator")
        self.assertTrue(blocker["plan_reachable"])

        # The orchestrator-owned resolution performs no repository mutation.
        head = fixture.head_sha(self.fixture.root)
        resolve = fixture.apply_blockers(self.fixture, blocked["blockers"])
        self.assertEqual(resolve["status"], "blocked")
        self.assertEqual(fixture.head_sha(self.fixture.root), head)

    def test_an_archived_same_slug_directory_is_informational(self) -> None:
        self._repaired()
        archived = fixture.inject_archived_next_change(self.fixture)

        report = fixture.audit(self.fixture)
        self.assertTrue(fixture.handoff_ready(report), report["blockers"])
        check = self._checks(report)["next-change-readiness"]
        self.assertEqual(check["result"], "passed")
        self.assertIn(archived, check["evidence"])
        self.assertIn("informational", check["evidence"])
        self.assertEqual(report["next_action"], "continue")

    def test_dependency_readiness_is_still_checked(self) -> None:
        self._repaired()
        self.fixture.dependencies = {fixture.NEXT_CHANGE: ("after-gate",)}

        state = fixture.dependencies_state(self.fixture)
        self.assertFalse(state["ready"])
        self.assertEqual(state["unmet"], ("after-gate",))

        report = fixture.audit(self.fixture)
        self.assertFalse(fixture.handoff_ready(report))
        self.assertEqual(self._checks(report)["next-change-readiness"]["result"], "failed")
        blocker = next(
            b for b in report["blockers"] if b["id"] == "next-change-dependency-unmet"
        )
        self.assertIn("after-gate", blocker["evidence"])

        # An accepted deferral clears the same dependency.
        self.fixture.deferred = ("after-gate",)
        self.assertTrue(fixture.dependencies_state(self.fixture)["ready"])
        self.assertTrue(fixture.audit(self.fixture)["status"] == "ready")

    # --- local-only delivery -------------------------------------------

    def test_local_branch_without_upstream_passes(self) -> None:
        fresh = self._repaired()
        delivery = fixture.delivery_state(self.fixture)
        self.assertTrue(delivery["local_only"])
        self.assertEqual(delivery["upstream"], "")

        check = self._checks(fresh)["local-only-delivery"]
        self.assertEqual(check["result"], "passed")
        self.assertIn("local", check["evidence"])
        self.assertIn("no push", check["evidence"])
        self.assertNotIn("no_push_waiver", fixture.load_manifest(self.fixture))

    def test_a_configured_upstream_is_informational(self) -> None:
        self._repaired()
        upstream = fixture.add_remote_upstream(self.fixture)
        report = fixture.audit(self.fixture)

        delivery = fixture.delivery_state(self.fixture)
        self.assertEqual(delivery["upstream"], upstream)
        self.assertFalse(delivery["local_only"])
        self.assertTrue(delivery["informational"])

        check = self._checks(report)["local-only-delivery"]
        self.assertEqual(check["result"], "passed")
        self.assertIn(upstream, check["evidence"])
        self.assertIn("informational", check["evidence"])
        self.assertTrue(fixture.handoff_ready(report))

    def test_local_only_delivery_is_unchanged_by_the_delivery_evidence(self) -> None:
        # With no remote at all, the result and every check agree on local
        # delivery; the delivery record never asks for a waiver.
        fresh = self._repaired()
        self.assertEqual(fixture.delivery_state(self.fixture)["local_only"], True)
        self.assertEqual(self._checks(fresh)["local-only-delivery"]["result"], "passed")

        # An existing upstream changes no check on any of the nine ids.
        before = {entry["id"]: entry["result"] for entry in fresh["checks"]}
        fixture.add_remote_upstream(self.fixture)
        after_report = fixture.audit(self.fixture)
        after = {entry["id"]: entry["result"] for entry in after_report["checks"]}
        self.assertEqual(before, after)
        self.assertTrue(fixture.handoff_ready(after_report))

    def test_no_delivery_step_exposes_push_remote_branch_pr_or_merge(self) -> None:
        # The delivery record is local-only: it reads the upstream and never
        # names a push, remote branch, pull request, or merge as a step.
        delivery = fixture.delivery_state(self.fixture)
        self.assertEqual(delivery["local_only"], True)
        self.assertIn("local", delivery["evidence"])
        for retired in ("git push", "pull request", "remote branch"):
            with self.subTest(retired=retired):
                self.assertNotIn(f"run {retired}", delivery["evidence"].lower())

        # The docstring and body of the delivery helper describe local delivery
        # only; a push/PR/merge step there would be a contract change.
        helper_source = _flat(fixture.delivery_state.__doc__ or "")
        self.assertIn("local-only", helper_source.lower())
        self.assertIn("never changes the result", helper_source.lower())
        for retired in ("git push", "pull request", "remote branch"):
            with self.subTest(retired=retired):
                self.assertNotIn(retired, helper_source)

        # No fixture helper performs a push, PR, or merge: the only git verbs it
        # records are local.
        for name in (
            "apply_blockers",
            "_stage_and_commit",
            "audit",
            "delivery_state",
        ):
            with self.subTest(name=name):
                source = inspect.getsource(getattr(fixture, name))
                for retired in (
                    '"push"',
                    "'push'",
                    '"pull"',
                    '"merge"',
                    '"request-pull"',
                ):
                    self.assertNotIn(retired, source)

    # --- evidence retention and phased repair --------------------------

    def test_baseline_commits_before_evidence(self) -> None:
        fixture.inject_stale_evidence_checksum(self.fixture)
        original = (self.fixture.root / fixture.EVIDENCE_PATH).read_bytes()
        original_sha = fixture.sha256_bytes(original)

        report = fixture.audit(self.fixture)
        blocker_ids = {b["id"] for b in report["blockers"]}
        self.assertIn("implementation-uncommitted", blocker_ids)
        self.assertIn("evidence-retention-gap", blocker_ids)

        repair = fixture.apply_blockers(self.fixture, report["blockers"])
        self.assertEqual(repair["status"], "repaired", repair.get("reason"))
        self.assertEqual(
            [phase["phase"] for phase in repair["phases"]],
            ["baseline", "evidence"],
        )
        baseline, evidence = repair["phases"]
        self.assertNotEqual(baseline["commit"], evidence["commit"])
        self.assertTrue(
            fixture.is_ancestor(self.fixture, baseline["commit"], evidence["commit"]),
            "the evidence commit must land on top of the baseline commit",
        )
        self.assertIn(fixture.IMPLEMENTATION_PATHS[0], baseline["staged_paths"])
        self.assertIn(fixture.PLAN_PATH, baseline["staged_paths"])
        self.assertNotIn(fixture.EVIDENCE_SUPERSEDE_PATH, baseline["staged_paths"])
        self.assertEqual(
            evidence["staged_paths"],
            [fixture.MANIFEST_PATH, fixture.EVIDENCE_SUPERSEDE_PATH],
        )

        # The retained original is preserved byte-for-byte; the new version
        # carries the updated checksum.
        self.assertEqual(
            (self.fixture.root / fixture.EVIDENCE_PATH).read_bytes(), original
        )
        manifest = fixture.load_manifest(self.fixture)
        superseding = next(
            entry
            for entry in manifest["evidence"]
            if entry["path"] == fixture.EVIDENCE_SUPERSEDE_PATH
        )
        self.assertEqual(superseding["supersedes"], fixture.EVIDENCE_PATH)
        self.assertEqual(
            superseding["sha256"],
            fixture.sha256_path(
                self.fixture.root / fixture.EVIDENCE_SUPERSEDE_PATH
            ),
        )
        pointer = next(
            entry
            for entry in manifest["evidence"]
            if entry.get("path") == fixture.EVIDENCE_PATH
        )
        self.assertEqual(pointer["superseded_by"], fixture.EVIDENCE_SUPERSEDE_PATH)
        self.assertEqual(pointer["superseded_sha256"], superseding["sha256"])
        self.assertNotEqual(superseding["sha256"], original_sha)

        self.assertEqual(fixture.audit(self.fixture)["status"], "ready")

    def test_a_repairable_evidence_gap_returns_a_repair_action(self) -> None:
        self._repaired()
        fixture.inject_stale_evidence_checksum(self.fixture)

        report = fixture.audit(self.fixture)
        self.assertFalse(fixture.handoff_ready(report))
        self.assertEqual(report["next_action"], "repair")
        blocker = next(
            b for b in report["blockers"] if b["id"] == "evidence-retention-gap"
        )
        self.assertEqual(blocker["repair"]["action"], "repair-evidence")
        self.assertEqual(blocker["repair"]["operator_decision"], "none")
        self.assertEqual(
            blocker["repair"]["retained_artifact"], fixture.EVIDENCE_PATH
        )
        self.assertFalse(any(b.get("carry_forward") for b in report["blockers"]))

    def test_missing_artifact_stays_unqualified(self) -> None:
        self._repaired()
        fixture.inject_missing_evidence_artifact(
            self.fixture, sole_claim_basis=False
        )

        # The claim keeps independent committed support whose content actually
        # substantiates it (it names the claim id), so the gap is recordable
        # rather than adjudicable.
        claims = fixture.claim_support_state(self.fixture)
        self.assertFalse(claims["sole_claim_basis"])
        self.assertEqual(
            claims["claims"][0]["committed_support"], [fixture.SUPPORT_PATH]
        )

        report = fixture.audit(self.fixture)
        check = self._checks(report)["evidence-at-head"]
        self.assertEqual(check["result"], "unqualified")
        self.assertIn(fixture.GONE_EVIDENCE_PATH, check["evidence"])

        # Not an operator decision, not a blocking repair, and not a pass.
        self.assertFalse(
            [
                b
                for b in report["blockers"]
                if b.get("severity") == "blocking"
            ],
            report["blockers"],
        )
        self.assertNotEqual(report["next_action"], "stop")
        record = next(b for b in report["blockers"] if b.get("carry_forward"))
        self.assertEqual(record["check"], "evidence-at-head")
        self.assertEqual(record["carry_forward"]["evidence"], fixture.GONE_EVIDENCE_PATH)
        self.assertEqual(record["carry_forward"]["manifest"], fixture.MANIFEST_PATH)
        self.assertFalse(record["carry_forward"]["verified"])
        self.assertTrue(record["carry_forward"]["missing"])
        self.assertEqual(record["carry_forward"]["disposition"], "unqualified")
        self.assertTrue(fixture.handoff_ready(report))

    def test_a_missing_artifact_that_is_the_sole_claim_basis_stops(self) -> None:
        self._repaired()
        fixture.inject_missing_evidence_artifact(
            self.fixture, sole_claim_basis=True
        )

        claims = fixture.claim_support_state(self.fixture)
        self.assertTrue(claims["sole_claim_basis"])
        self.assertEqual(claims["adjudicated"][0]["committed_support"], [])

        report = fixture.audit(self.fixture)
        check = self._checks(report)["evidence-at-head"]
        self.assertEqual(check["result"], "unqualified")
        self._assert_sole_basis_blocker(report)

        repair = fixture.apply_blockers(self.fixture, report["blockers"])
        self.assertEqual(repair["status"], "blocked")
        self.assertEqual(repair["commit"], "")
        self.assertIn("operator decision", repair["reason"])

    def test_declared_support_that_is_not_committed_at_head_is_not_proof(self) -> None:
        self._repaired()

        worktree_only = self.fixture.root / fixture.WORKTREE_ONLY_SUPPORT_PATH
        worktree_only.parent.mkdir(parents=True, exist_ok=True)
        worktree_only.write_text("a rendering kept in run state\n", encoding="utf-8")

        variants = (
            (
                "absent-at-head",
                fixture.UNCOMMITTED_SUPPORT_PATH,
                fixture.sha256_bytes(b"declared but never written\n"),
            ),
            (
                "worktree-only",
                fixture.WORKTREE_ONLY_SUPPORT_PATH,
                fixture.sha256_path(worktree_only),
            ),
        )
        for label, path, recorded in variants:
            with self.subTest(label=label):
                fixture.inject_missing_evidence_artifact(
                    self.fixture,
                    independent_support=[{"path": path, "sha256": recorded}],
                )

                claims = fixture.claim_support_state(self.fixture)
                claim = claims["claims"][0]
                self.assertEqual(claim["committed_support"], [], claim)
                self.assertEqual(claim["resolved_evidence"], [], claim)
                self.assertTrue(claims["sole_claim_basis"], claim)

                report = fixture.audit(self.fixture)
                self._assert_sole_basis_blocker(report)

    def test_declared_support_with_a_mismatched_hash_is_not_proof(self) -> None:
        self._repaired()

        recorded = fixture.sha256_bytes(b"a different rendering of the bench\n")
        actual = fixture.sha256_path(self.fixture.root / fixture.EVIDENCE_PATH)
        self.assertNotEqual(recorded, actual)

        fixture.inject_missing_evidence_artifact(
            self.fixture,
            independent_support=[
                {"path": fixture.EVIDENCE_PATH, "sha256": recorded}
            ],
        )

        claims = fixture.claim_support_state(self.fixture)
        claim = claims["claims"][0]
        self.assertEqual(claim["committed_support"], [], claim)
        self.assertEqual(claim["resolved_evidence"], [], claim)
        self.assertTrue(claims["sole_claim_basis"], claim)

        self._assert_sole_basis_blocker(fixture.audit(self.fixture))

    def test_a_structurally_malformed_manifest_fails_the_handoff(self) -> None:
        self._repaired()
        fixture.inject_malformed_manifest(self.fixture, '{"accepted": [')

        report = fixture.audit(self.fixture)
        self.assertFalse(fixture.handoff_ready(report))
        self.assertEqual(report["next_action"], "repair")
        self.assertEqual(fixture.gate_decision(report), "repair")

        blocker = next(
            b for b in report["blockers"] if b["id"] == "evidence-manifest-unreadable"
        )
        self.assertEqual(blocker["severity"], "blocking")
        self.assertEqual(blocker["repair"]["action"], "repair-evidence")
        self.assertIn("invalid JSON", blocker["evidence"])

        evidence_check = self._checks(report)["evidence-at-head"]
        self.assertEqual(evidence_check["result"], "failed")
        # The accepted source and plan are dispatch inputs, not manifest data.
        self.assertEqual(
            self._checks(report)["source-manifest-at-head"]["result"], "passed"
        )
        self.assertEqual(self._checks(report)["plan-at-head"]["result"], "passed")

    def test_a_wrong_shaped_manifest_fails_the_handoff(self) -> None:
        self._repaired()
        fixture.inject_malformed_manifest(
            self.fixture, '{"accepted": "src/api/cache.py", "plan": []}'
        )

        report = fixture.audit(self.fixture)
        self.assertFalse(fixture.handoff_ready(report))
        self.assertEqual(report["next_action"], "repair")
        blocker = next(
            b for b in report["blockers"] if b["id"] == "evidence-manifest-unreadable"
        )
        self.assertIn("malformed manifest shape", blocker["evidence"])
        self.assertEqual(blocker["repair"]["action"], "repair-evidence")

    def test_an_unreadable_manifest_fails_the_handoff_without_raising(self) -> None:
        self._repaired()
        fixture.make_manifest_unreadable(self.fixture)

        report = fixture.audit(self.fixture)
        self.assertFalse(fixture.handoff_ready(report))
        self.assertEqual(report["next_action"], "repair")
        blocker = next(
            b for b in report["blockers"] if b["id"] == "evidence-manifest-unreadable"
        )
        self.assertEqual(blocker["severity"], "blocking")
        self.assertEqual(blocker["repair"]["action"], "repair-evidence")
        self.assertIn("unreadable bytes", blocker["evidence"])
        self.assertEqual(blocker["location"], fixture.MANIFEST_PATH)
        check = self._checks(report)["evidence-at-head"]
        self.assertEqual(check["result"], "failed")

    def test_a_permission_denied_manifest_fails_the_handoff_without_raising(
        self,
    ) -> None:
        """Drive the PermissionError branch deterministically.

        Patch target: ``tests.adapters.handoff_fixture._read_manifest_text`` —
        the single callable ``read_manifest`` uses — so the rest of the fixture
        keeps reading real files. A real ``chmod 000`` is unreliable and useless
        as root.
        """

        self._repaired()
        with mock.patch.object(
            fixture,
            "_read_manifest_text",
            side_effect=PermissionError(13, "permission denied"),
        ):
            report = fixture.audit(self.fixture)

        self.assertFalse(fixture.handoff_ready(report))
        self.assertEqual(report["next_action"], "repair")
        blocker = next(
            b for b in report["blockers"] if b["id"] == "evidence-manifest-unreadable"
        )
        self.assertEqual(blocker["repair"]["action"], "repair-evidence")
        self.assertEqual(
            blocker["evidence"], f"permission denied: {fixture.MANIFEST_PATH}"
        )
        self.assertNotIn("unreadable bytes", blocker["evidence"])

    def test_a_malformed_manifest_member_fails_without_raising(self) -> None:
        self._repaired()
        plan_entry = (
            '{"path": "docs/plans/sample-plan.md", "sha256": "recorded-plan-hash"}'
        )
        variants = (
            ("missing-member", f'{{"accepted": [{{}}], "plan": {plan_entry}}}'),
            (
                "missing-sha256",
                '{"accepted": [{"path": "src/api/cache.py"}], "plan": '
                f"{plan_entry}}}",
            ),
            (
                "empty-path-and-sha256",
                '{"accepted": [{"path": "", "sha256": ""}], "plan": '
                f"{plan_entry}}}",
            ),
            (
                "null-path-and-sha256",
                '{"accepted": [{"path": null, "sha256": null}], "plan": '
                f"{plan_entry}}}",
            ),
            (
                "wrong-typed-member",
                '{"accepted": [{"path": 5, "sha256": []}], "plan": '
                f"{plan_entry}}}",
            ),
            (
                "evidence-member-not-an-object",
                '{"accepted": [{"path": "src/api/cache.py", "sha256": "x"}], '
                f'"plan": {plan_entry}, "evidence": ["docs/evidence/bench.txt"]}}',
            ),
            (
                "evidence-empty-path-and-sha256",
                '{"accepted": [{"path": "src/api/cache.py", "sha256": "x"}], '
                f'"plan": {plan_entry}, "evidence": [{{"path": "", "sha256": ""}}]}}',
            ),
            (
                "evidence-missing-sha256",
                '{"accepted": [{"path": "src/api/cache.py", "sha256": "x"}], '
                f'"plan": {plan_entry}, "evidence": [{{"path": "docs/evidence/bench.txt"}}]}}',
            ),
            (
                "evidence-null-path-and-sha256",
                '{"accepted": [{"path": "src/api/cache.py", "sha256": "x"}], '
                f'"plan": {plan_entry}, "evidence": [{{"path": null, "sha256": null}}]}}',
            ),
        )
        for label, text in variants:
            with self.subTest(label=label):
                fixture.inject_malformed_manifest(self.fixture, text)

                report = fixture.audit(self.fixture)
                self.assertFalse(fixture.handoff_ready(report))
                self.assertEqual(report["next_action"], "repair")
                blocker = next(
                    b
                    for b in report["blockers"]
                    if b["id"] == "evidence-manifest-unreadable"
                )
                self.assertEqual(blocker["repair"]["action"], "repair-evidence")
                self.assertIn("malformed manifest shape", blocker["evidence"])
                self.assertEqual(
                    self._checks(report)["evidence-at-head"]["result"], "failed"
                )

    def test_a_non_string_supersession_pointer_fails_without_raising(self) -> None:
        self._repaired()
        base_manifest = copy.deepcopy(fixture.load_manifest(self.fixture))
        variants = (
            ("superseded_by-not-a-string", {"superseded_by": 5}),
            ("superseded_sha256-not-a-string", {"superseded_sha256": 5}),
        )
        for label, extra in variants:
            with self.subTest(label=label):
                manifest = copy.deepcopy(base_manifest)
                manifest["evidence"] = [
                    {
                        "path": fixture.EVIDENCE_PATH,
                        "sha256": fixture.sha256_path(
                            self.fixture.root / fixture.EVIDENCE_PATH
                        ),
                        **extra,
                    }
                ]
                fixture.write_manifest(self.fixture, manifest)

                report = fixture.audit(self.fixture)
                self.assertFalse(fixture.handoff_ready(report))
                self.assertEqual(report["next_action"], "repair")
                blocker = next(
                    b
                    for b in report["blockers"]
                    if b["id"] == "evidence-manifest-unreadable"
                )
                self.assertIn("malformed manifest shape", blocker["evidence"])
                self.assertIn("is not a string", blocker["evidence"])
                self.assertEqual(
                    self._checks(report)["evidence-at-head"]["result"], "failed"
                )

    def test_no_committed_manifest_at_all_passes_the_evidence_check(self) -> None:
        fresh = self._repaired()
        self.assertTrue(fixture.handoff_ready(fresh))
        fixture.remove_manifest(self.fixture)

        report = fixture.audit(self.fixture)
        self.assertNotIn(
            "evidence-manifest-missing",
            {blocker["id"] for blocker in report["blockers"]},
        )
        check = self._checks(report)["evidence-at-head"]
        self.assertEqual(check["result"], "passed")
        self.assertIn("no committed evidence manifest", check["evidence"])
        self.assertEqual(report["blockers"], [])
        self.assertTrue(fixture.handoff_ready(report))

    def test_a_manifest_present_only_in_the_worktree_never_passes(self) -> None:
        self._repaired()
        fixture.uncommit_manifest(self.fixture)

        manifest_state = fixture.read_manifest(self.fixture)
        self.assertEqual(manifest_state["state"], "uncommitted")
        self.assertTrue(manifest_state["worktree_present"])
        self.assertIn("only in the worktree", manifest_state["reason"])

        report = fixture.audit(self.fixture)
        self.assertFalse(fixture.handoff_ready(report))
        self.assertEqual(report["next_action"], "repair")
        blocker = next(
            b
            for b in report["blockers"]
            if b["id"] == "evidence-manifest-uncommitted"
        )
        self.assertEqual(blocker["repair"]["action"], "commit-pathspecs")
        self.assertEqual(blocker["repair"]["pathspecs"], [fixture.MANIFEST_PATH])
        self.assertEqual(self._checks(report)["evidence-at-head"]["result"], "failed")

    def test_a_committed_manifest_missing_from_the_worktree_reads_from_head(
        self,
    ) -> None:
        self._repaired()
        fixture.remove_worktree_manifest(self.fixture)

        manifest_state = fixture.read_manifest(self.fixture)
        self.assertEqual(manifest_state["state"], "ok")
        self.assertFalse(manifest_state["worktree_present"])
        self.assertIsNotNone(manifest_state["manifest"])

        report = fixture.audit(self.fixture)
        self.assertEqual(self._checks(report)["evidence-at-head"]["result"], "passed")
        self.assertNotIn(
            "evidence-manifest-unreadable",
            {blocker["id"] for blocker in report["blockers"]},
        )

    def test_unrelated_committed_support_is_not_claim_support(self) -> None:
        self._repaired()
        unrelated = self.fixture.root / fixture.UNRELATED_SUPPORT_PATH
        self.assertNotIn(fixture.GONE_CLAIM_ID.encode(), unrelated.read_bytes())

        variants = (
            (
                "declared-supports-claim",
                {
                    "path": fixture.UNRELATED_SUPPORT_PATH,
                    "sha256": fixture.sha256_path(unrelated),
                    "supports_claim": fixture.GONE_CLAIM_ID,
                },
            ),
            (
                "no-declaration",
                {
                    "path": fixture.UNRELATED_SUPPORT_PATH,
                    "sha256": fixture.sha256_path(unrelated),
                },
            ),
        )
        for label, reference in variants:
            with self.subTest(label=label):
                fixture.inject_missing_evidence_artifact(
                    self.fixture, independent_support=[reference]
                )
                claims = fixture.claim_support_state(self.fixture)
                self.assertEqual(claims["claims"][0]["committed_support"], [])
                self.assertTrue(claims["sole_claim_basis"])
                self._assert_sole_basis_blocker(fixture.audit(self.fixture))

    def test_a_support_declaration_for_a_different_claim_does_not_count(self) -> None:
        self._repaired()
        support = self.fixture.root / fixture.SUPPORT_PATH
        self.assertIn(fixture.GONE_CLAIM_ID.encode(), support.read_bytes())

        fixture.inject_missing_evidence_artifact(
            self.fixture,
            independent_support=[
                {
                    "path": fixture.SUPPORT_PATH,
                    "sha256": fixture.sha256_path(support),
                    "supports_claim": "some-other-claim",
                }
            ],
        )

        claims = fixture.claim_support_state(self.fixture)
        self.assertEqual(claims["claims"][0]["committed_support"], [])
        self.assertTrue(claims["sole_claim_basis"])
        self._assert_sole_basis_blocker(fixture.audit(self.fixture))

    def test_a_gone_artifact_is_recorded_unqualified_not_claimed_repaired(self) -> None:
        self._repaired()
        blocker = {
            "id": "evidence-retention-gap",
            "severity": "blocking",
            "location": fixture.GONE_EVIDENCE_PATH,
            "evidence": "artifact gone",
            "repair": {
                "action": "repair-evidence",
                "manifest_reference": fixture.MANIFEST_PATH,
                "retained_artifact": fixture.GONE_EVIDENCE_PATH,
                "supersede_path": fixture.EVIDENCE_SUPERSEDE_PATH,
                "pathspecs": [fixture.EVIDENCE_SUPERSEDE_PATH],
                "operator_decision": "none",
            },
        }
        repair = fixture.apply_blockers(self.fixture, [blocker])
        self.assertEqual(repair["status"], "partial")
        self.assertEqual(repair["remaining"], ["evidence-retention-gap"])
        self.assertEqual(repair["unqualified"][0]["disposition"], "unqualified")
        self.assertFalse(repair["unqualified"][0]["verified"])
        self.assertFalse(
            (self.fixture.root / fixture.EVIDENCE_SUPERSEDE_PATH).exists(),
            "the writer must not fabricate evidence for a missing artifact",
        )

    # --- release qualification evidence -------------------------------

    def test_release_qualification_is_bound_through_evidence_at_head(self) -> None:
        self._repaired()

        artifact = self.fixture.root / fixture.QUALIFICATION_PATH
        artifact.parent.mkdir(parents=True, exist_ok=True)
        artifact.write_text(fixture.QUALIFICATION_BODY, encoding="utf-8")
        manifest = fixture.load_manifest(self.fixture)
        manifest["evidence"] = list(manifest.get("evidence", [])) + [
            {
                "path": fixture.QUALIFICATION_PATH,
                "sha256": fixture.sha256_bytes(artifact.read_bytes()),
            }
        ]
        manifest["release_qualification"] = [
            {
                "claim": fixture.QUALIFICATION_CLAIM_ID,
                "evidence": [fixture.QUALIFICATION_PATH],
            }
        ]
        fixture.write_manifest(self.fixture, manifest, commit=False)
        self._commit_all("test: bind release qualification evidence")

        report = fixture.audit(self.fixture)
        check = self._checks(report)["evidence-at-head"]
        self.assertEqual(check["result"], "passed")
        self.assertIn("release qualification", check["evidence"])
        self.assertTrue(fixture.handoff_ready(report), report["blockers"])

    def test_unbound_release_qualification_is_unqualified_not_passed(self) -> None:
        self._repaired()

        artifact = self.fixture.root / fixture.QUALIFICATION_PATH
        artifact.parent.mkdir(parents=True, exist_ok=True)
        artifact.write_text(fixture.QUALIFICATION_BODY, encoding="utf-8")
        manifest = fixture.load_manifest(self.fixture)
        # The artifact is committed, but no manifest evidence entry binds it.
        manifest["release_qualification"] = [
            {
                "claim": fixture.QUALIFICATION_CLAIM_ID,
                "evidence": [fixture.QUALIFICATION_PATH],
            }
        ]
        fixture.write_manifest(self.fixture, manifest, commit=False)
        self._commit_all("test: add unbound release qualification")

        report = fixture.audit(self.fixture)
        check = self._checks(report)["evidence-at-head"]
        self.assertEqual(check["result"], "unqualified")
        self.assertNotEqual(check["result"], "passed")
        self.assertIn(fixture.QUALIFICATION_PATH, check["evidence"])
        blocker = next(
            b
            for b in report["blockers"]
            if b["id"] == "evidence-qualification-unbound"
        )
        self.assertEqual(blocker["repair"]["action"], "repair-evidence")
        self.assertFalse(fixture.handoff_ready(report))

    # --- release source/plan proof regressions ------------------------

    def test_missing_explicit_implementation_set_blocks(self) -> None:
        self._repaired()
        self.fixture.accepted_source = ()

        report = fixture.audit(self.fixture)
        self.assertFalse(fixture.handoff_ready(report))
        self.assertIn(
            "implementation-scope-missing",
            {blocker["id"] for blocker in report["blockers"]},
        )
        self.assertIn(
            "archive-commit-implementation-paths",
            {blocker["id"] for blocker in report["blockers"]},
        )
        self.assertEqual(self._checks(report)["source-manifest-at-head"]["result"], "failed")

    def test_an_omitted_or_empty_implementation_set_fails_while_source_differs(
        self,
    ) -> None:
        # The baseline fixture leaves accepted source uncommitted, so the source
        # really differs from the archive parent: an empty record cannot pass.
        self.assertFalse(self.fixture.artifacts_only)
        self.assertTrue(
            fixture.status_lines(self.fixture.root),
            "the fixture must leave accepted source uncommitted",
        )

        for accepted in ((), None):
            with self.subTest(accepted=accepted):
                self.fixture.accepted_source = accepted or ()
                blocked = fixture.audit(self.fixture)
                self.assertFalse(fixture.handoff_ready(blocked))
                ids = {blocker["id"] for blocker in blocked["blockers"]}
                self.assertIn("implementation-scope-missing", ids)
                self.assertIn("archive-commit-implementation-paths", ids)
                self.assertEqual(
                    self._checks(blocked)["archive-commit-implementation-paths"][
                        "result"
                    ],
                    "failed",
                )

    def test_a_mode_or_type_mismatch_fails_though_the_path_exists(self) -> None:
        self._repaired()
        path = fixture.IMPLEMENTATION_PATHS[0]
        accepted = fixture.accepted_source_from_head(
            self.fixture.root, fixture.IMPLEMENTATION_PATHS
        )
        self.assertIsNotNone(fixture.head_entry(self.fixture.root, path))

        variants = (
            ("mode", {**accepted[0], "mode": "100755"}),
            ("type", {**accepted[0], "type": "tree"}),
            ("blob", {**accepted[0], "blob": "0" * 40}),
        )
        for label, mutated in variants:
            with self.subTest(field=label):
                self.fixture.accepted_source = (mutated,) + tuple(accepted[1:])
                report = fixture.audit(self.fixture)
                self.assertFalse(fixture.handoff_ready(report))
                # The path still exists at HEAD; only its entry differs.
                self.assertIsNotNone(fixture.head_entry(self.fixture.root, path))
                check = self._checks(report)["source-manifest-at-head"]
                self.assertEqual(check["result"], "failed")
                self.assertIn(path, check["evidence"])
                blocker = next(
                    b
                    for b in report["blockers"]
                    if b["id"] == "source-freeze-violation"
                )
                self.assertEqual(blocker["repair"]["action"], "operator-decision")
                self.assertNotEqual(blocker["repair"]["action"], "commit-pathspecs")

                # A freeze violation is a stop; no writer repairs it.
                head = fixture.head_sha(self.fixture.root)
                repair = fixture.apply_blockers(self.fixture, report["blockers"])
                self.assertEqual(repair["status"], "blocked")
                self.assertEqual(repair["staged_paths"], [])
                self.assertEqual(fixture.head_sha(self.fixture.root), head)

    def test_an_archive_only_commit_is_a_stop_not_completion(self) -> None:
        # The baseline is an archive-only commit with the accepted source still
        # uncommitted: archived, but not delivered.
        self.assertEqual(self.fixture.archive_implementation_paths, ())
        report = fixture.audit(self.fixture)

        self.assertFalse(fixture.handoff_ready(report))
        self.assertEqual(report["status"], "blocked")
        self.assertEqual(fixture.gate_decision(report), "repair")
        self.assertIsNone(
            fixture.next_change(report, fixture.PLAN_CHANGES, fixture.CHANGE)
        )
        check = self._checks(report)["archive-commit-implementation-paths"]
        self.assertEqual(check["result"], "failed")
        ids = {blocker["id"] for blocker in report["blockers"]}
        self.assertIn("implementation-uncommitted", ids)
        self.assertIn("archive-commit-implementation-paths", ids)

    def test_an_accepted_source_in_ancestor_with_matching_entries_passes(self) -> None:
        self._repaired()
        head = fixture.head_sha(self.fixture.root)
        self.fixture.accepted_source = fixture.accepted_source_from_head(
            self.fixture.root, fixture.IMPLEMENTATION_PATHS
        )
        self.fixture.accepted_revision = head

        report = fixture.audit(self.fixture)
        self.assertTrue(fixture.handoff_ready(report), report["blockers"])
        self.assertEqual(
            self._checks(report)["source-manifest-at-head"]["result"], "passed"
        )
        self.assertEqual(
            self._checks(report)["archive-commit-implementation-paths"]["result"],
            "passed",
        )

    def test_changed_accepted_content_is_an_operator_decision_not_a_commit(
        self,
    ) -> None:
        self._repaired()
        reviewed = file_bytes = (
            self.fixture.root / fixture.IMPLEMENTATION_PATHS[0]
        ).read_bytes()

        (self.fixture.root / fixture.IMPLEMENTATION_PATHS[0]).write_text(
            "CACHE = {'changed': True}\n", encoding="utf-8"
        )
        self._commit_all("test: change accepted content after the freeze")

        report = fixture.audit(self.fixture)
        self.assertFalse(fixture.handoff_ready(report))
        self.assertEqual(report["next_action"], "stop")
        self.assertEqual(fixture.gate_decision(report), "stop")
        blocker = next(
            b for b in report["blockers"] if b["id"] == "source-freeze-violation"
        )
        self.assertEqual(blocker["repair"]["action"], "operator-decision")
        self.assertIn("freeze violation", blocker["repair"]["operator_decision"])
        self.assertNotEqual(
            blocker["repair"]["action"], "commit-pathspecs"
        )
        self.assertNotEqual(file_bytes, b"")

        head = fixture.head_sha(self.fixture.root)
        repair = fixture.apply_blockers(self.fixture, report["blockers"])
        self.assertEqual(repair["status"], "blocked")
        self.assertEqual(repair["staged_paths"], [])
        self.assertEqual(fixture.head_sha(self.fixture.root), head)
        self.assertGreater(len(reviewed), 0)

    def test_recorded_intentional_deletion_is_accepted(self) -> None:
        self._repaired()
        removed = fixture.IMPLEMENTATION_PATHS[0]
        fixture._git(self.fixture.root, "rm", "-q", "--", removed)
        self._commit_all("test: record an intentional deletion")

        rows = [
            row
            for row in fixture.accepted_source_from_head(
                self.fixture.root, fixture.IMPLEMENTATION_PATHS[1:]
            )
        ]
        rows.append({"path": removed, "change": "deleted", "deleted": True})
        self.fixture.accepted_source = tuple(rows)

        report = fixture.audit(self.fixture)
        self.assertEqual(
            self._checks(report)["source-manifest-at-head"]["result"], "passed"
        )
        self.assertTrue(fixture.handoff_ready(report), report["blockers"])

    def test_plan_path_omitted_blocks_and_never_falls_back(self) -> None:
        self._repaired()
        self.fixture.plan_path = ""

        report = fixture.audit(self.fixture)
        self.assertFalse(fixture.handoff_ready(report))
        self.assertEqual(report["next_action"], "stop")
        check = self._checks(report)["plan-at-head"]
        self.assertEqual(check["result"], "failed")
        self.assertIn("omitted", check["evidence"])
        blocker = next(
            b for b in report["blockers"] if b["id"] == "plan-input-missing"
        )
        self.assertIn("PLAN_PATH", blocker["evidence"])
        self.assertEqual(blocker["repair"]["action"], "operator-decision")

    def test_explicit_plan_none_is_not_applicable(self) -> None:
        self._repaired()
        self.fixture.plan_path = "none"
        self.fixture.accepted_plan = None

        report = fixture.audit(self.fixture)
        check = self._checks(report)["plan-at-head"]
        self.assertEqual(check["result"], "passed")
        self.assertIn("not applicable", check["evidence"])
        self.assertTrue(fixture.handoff_ready(report), report["blockers"])

    def test_named_plan_missing_at_head_blocks_without_fallback(self) -> None:
        self._repaired()
        fixture._git(self.fixture.root, "rm", "-q", "--", fixture.PLAN_PATH)
        self._commit_all("test: remove the named plan")

        report = fixture.audit(self.fixture)
        self.assertFalse(fixture.handoff_ready(report))
        self.assertEqual(report["next_action"], "repair")
        blocker = next(
            b for b in report["blockers"] if b["id"] == "plan-uncommitted"
        )
        self.assertEqual(blocker["location"], fixture.PLAN_PATH)
        self.assertEqual(blocker["repair"]["action"], "commit-pathspecs")
        self.assertIn(
            "no fallback", self._checks(report)["plan-at-head"]["evidence"]
        )

    def test_named_plan_content_mismatch_blocks_as_operator_decision(self) -> None:
        self._repaired()
        plan = self.fixture.root / fixture.PLAN_PATH
        plan.write_text(plan.read_text(encoding="utf-8") + "\n5. extra\n", encoding="utf-8")
        self._commit_all("test: change the named plan after the freeze")

        report = fixture.audit(self.fixture)
        self.assertFalse(fixture.handoff_ready(report))
        self.assertEqual(report["next_action"], "stop")
        blocker = next(
            b for b in report["blockers"] if b["id"] == "plan-freeze-violation"
        )
        self.assertEqual(blocker["repair"]["action"], "operator-decision")
        self.assertIn(fixture.PLAN_PATH, blocker["evidence"])
        self.assertIn("accepted", blocker["evidence"])
        self.assertIn("HEAD", blocker["evidence"])

    # --- human gates ----------------------------------------------------

    def test_human_gates_resolve_from_frontmatter_then_explicit_input(self) -> None:
        plan = fixture.plan_text(self.fixture)
        plan_changes = fixture.GATED_PLAN_CHANGES

        from_plan = fixture.resolve_human_gates(plan_changes, plan=plan)
        self.assertTrue(from_plan["ok"])
        self.assertEqual(from_plan["gates"], (fixture.GATED_CHANGE,))
        self.assertEqual(from_plan["source"], "plan")

        explicit = fixture.resolve_human_gates(
            plan_changes, explicit=(fixture.NEXT_CHANGE,), plan=plan
        )
        self.assertEqual(explicit["gates"], (fixture.NEXT_CHANGE,))
        self.assertEqual(explicit["source"], "invocation")
        self.assertNotIn(fixture.GATED_CHANGE, explicit["gates"])

        cleared = fixture.resolve_human_gates(
            plan_changes, explicit="none", plan=plan
        )
        self.assertEqual(cleared["gates"], ())
        self.assertEqual(cleared["recorded"], "none")

        empty = fixture.resolve_human_gates(plan_changes, plan="")
        self.assertEqual(empty["gates"], ())
        self.assertEqual(empty["source"], "default")

    def test_unknown_human_gate_slug_fails_preflight(self) -> None:
        resolution = fixture.resolve_human_gates(
            fixture.GATED_PLAN_CHANGES,
            explicit="not-in-the-plan",
            plan=fixture.plan_text(self.fixture),
        )
        self.assertFalse(resolution["ok"])
        self.assertEqual(resolution["gates"], ())
        self.assertIn("not-in-the-plan", resolution["error"])

        stop = fixture.human_gate_stop(
            resolution, fixture.GATED_PLAN_CHANGES, fixture.CHANGE
        )
        self.assertTrue(stop["stop"])
        self.assertEqual(stop["kind"], "preflight-error")

    def test_a_gated_change_is_not_started(self) -> None:
        fresh = self._repaired()
        plan_changes = fixture.GATED_PLAN_CHANGES
        resolution = fixture.resolve_human_gates(
            plan_changes, plan=fixture.plan_text(self.fixture)
        )

        stop = fixture.human_gate_stop(resolution, plan_changes, fixture.NEXT_CHANGE)
        self.assertTrue(stop["stop"])
        self.assertEqual(stop["kind"], "human-gate")
        self.assertEqual(stop["gated_change"], fixture.GATED_CHANGE)
        self.assertEqual(stop["runnable"], ())
        self.assertIn(fixture.GATED_CHANGE, stop["reason"])

        self.assertIsNone(
            fixture.next_change(
                fresh,
                plan_changes,
                fixture.NEXT_CHANGE,
                human_gates=resolution["gates"],
            ),
            "a gated change is never started",
        )
        self.assertEqual(
            fixture.next_change(fresh, plan_changes, fixture.NEXT_CHANGE),
            fixture.GATED_CHANGE,
        )

    def test_the_changes_before_the_gate_are_still_runnable(self) -> None:
        fresh = self._repaired()
        resolution = fixture.resolve_human_gates(
            fixture.GATED_PLAN_CHANGES, plan=fixture.plan_text(self.fixture)
        )
        stop = fixture.human_gate_stop(
            resolution, fixture.GATED_PLAN_CHANGES, fixture.CHANGE
        )
        self.assertTrue(stop["stop"])
        self.assertEqual(stop["gated_change"], fixture.GATED_CHANGE)
        self.assertEqual(stop["runnable"], (fixture.NEXT_CHANGE,))
        self.assertEqual(
            fixture.next_change(
                fresh,
                fixture.GATED_PLAN_CHANGES,
                fixture.CHANGE,
                human_gates=resolution["gates"],
            ),
            fixture.NEXT_CHANGE,
        )

    def test_human_gates_resolution_replaces_rather_than_merges(self) -> None:
        plan_changes = fixture.GATED_PLAN_CHANGES
        plan = fixture.plan_text(self.fixture)

        from_plan = fixture.resolve_human_gates(plan_changes, plan=plan)
        self.assertTrue(from_plan["ok"])
        self.assertEqual(from_plan["gates"], (fixture.GATED_CHANGE,))
        self.assertEqual(from_plan["source"], "plan")

        # An explicit value replaces the frontmatter list; it is never merged.
        replaced = fixture.resolve_human_gates(
            plan_changes, explicit=fixture.NEXT_CHANGE, plan=plan
        )
        self.assertTrue(replaced["ok"])
        self.assertEqual(replaced["gates"], (fixture.NEXT_CHANGE,))
        self.assertNotIn(fixture.GATED_CHANGE, replaced["gates"])
        self.assertEqual(replaced["source"], "invocation")
        self.assertEqual(replaced["recorded"], fixture.NEXT_CHANGE)

        # A comma-separated explicit value is the same invocation-list form.
        listed = fixture.resolve_human_gates(
            plan_changes, explicit=f"{fixture.NEXT_CHANGE},{fixture.GATED_CHANGE}", plan=plan
        )
        self.assertEqual(
            listed["gates"], (fixture.NEXT_CHANGE, fixture.GATED_CHANGE)
        )
        self.assertEqual(listed["source"], "invocation")

    def test_an_explicit_none_clears_the_gates_and_is_recorded_verbatim(self) -> None:
        plan = fixture.plan_text(self.fixture)
        cleared = fixture.resolve_human_gates(
            fixture.GATED_PLAN_CHANGES, explicit="none", plan=plan
        )
        self.assertTrue(cleared["ok"])
        self.assertEqual(cleared["gates"], ())
        self.assertEqual(cleared["source"], "invocation")
        # The operator override is quoted exactly, not normalized or dropped.
        self.assertEqual(cleared["recorded"], "none")

        # With the list cleared, the change the frontmatter gated is runnable.
        stop = fixture.human_gate_stop(
            cleared, fixture.GATED_PLAN_CHANGES, fixture.CHANGE
        )
        self.assertFalse(stop["stop"])
        self.assertIn(fixture.GATED_CHANGE, stop["runnable"])

    def test_an_unknown_slug_fails_closed_with_no_gate_set_and_no_dispatch(
        self,
    ) -> None:
        for explicit in ("not-in-the-plan", "one-change,not-in-the-plan"):
            with self.subTest(explicit=explicit):
                resolution = fixture.resolve_human_gates(
                    fixture.GATED_PLAN_CHANGES,
                    explicit=explicit,
                    plan=fixture.plan_text(self.fixture),
                )
                self.assertFalse(resolution["ok"])
                self.assertEqual(resolution["gates"], ())
                self.assertTrue(resolution["unknown"])
                self.assertIn("not-in-the-plan", resolution["error"])

                stop = fixture.human_gate_stop(
                    resolution, fixture.GATED_PLAN_CHANGES, fixture.CHANGE
                )
                self.assertTrue(stop["stop"])
                self.assertEqual(stop["kind"], "preflight-error")
                self.assertEqual(stop["runnable"], ())
                self.assertIsNone(stop["gated_change"])

                dependency_stop = fixture.dependency_gated_stop(
                    resolution,
                    fixture.GATED_CHAIN_PLAN_CHANGES,
                    fixture.GATED_CHAIN_DEPENDENCIES,
                    fixture.CHANGE,
                )
                self.assertTrue(dependency_stop["stop"])
                self.assertEqual(dependency_stop["kind"], "preflight-error")
                self.assertEqual(dependency_stop["dispatch"], ())

    # --- dependency-gated stop -------------------------------------------

    def _gated_chain_resolution(self) -> dict:
        resolution = fixture.resolve_human_gates(
            fixture.GATED_CHAIN_PLAN_CHANGES,
            explicit=fixture.GATED_CHANGE,
            plan="",
        )
        self.assertTrue(resolution["ok"], resolution["error"])
        self.assertEqual(resolution["gates"], (fixture.GATED_CHANGE,))
        return resolution

    def test_a_later_change_with_a_gated_immediate_dependency_is_not_runnable(
        self,
    ) -> None:
        resolution = self._gated_chain_resolution()

        # Advancing in plan order, the gate itself is hit first and the record
        # stops with nothing dispatched.
        before_gate = fixture.dependency_gated_stop(
            resolution,
            fixture.GATED_CHAIN_PLAN_CHANGES,
            fixture.GATED_CHAIN_DEPENDENCIES,
            fixture.NEXT_CHANGE,
        )
        self.assertTrue(before_gate["stop"])
        self.assertEqual(before_gate["kind"], "human-gate")
        self.assertEqual(before_gate["gated_change"], fixture.GATED_CHANGE)
        self.assertEqual(before_gate["dispatch"], ())

        # The change whose immediate dependency is the gated one is not
        # runnable either: the stop names it, the gate, and the edge walked.
        stop = fixture.dependency_gated_stop(
            resolution,
            fixture.GATED_CHAIN_PLAN_CHANGES,
            fixture.GATED_CHAIN_DEPENDENCIES,
            fixture.GATED_CHANGE,
        )
        self.assertTrue(stop["stop"])
        self.assertEqual(stop["kind"], "dependency-gated")
        self.assertEqual(stop["gated_change"], fixture.GATED_CHANGE)
        self.assertEqual(stop["blocked_change"], fixture.AFTER_GATE)
        self.assertEqual(
            stop["dependency_chain"], (fixture.AFTER_GATE, fixture.GATED_CHANGE)
        )
        self.assertEqual(stop["dispatch"], ())
        self.assertIn(fixture.GATED_CHANGE, stop["reason"])
        self.assertIn(fixture.AFTER_GATE, stop["reason"])
        # The record names the resume instruction for the gated change.
        self.assertIn(fixture.GATED_CHANGE, stop["resume"])
        self.assertIn(fixture.AFTER_GATE, stop["resume"])

    def test_a_transitive_gated_dependency_also_blocks_the_advance(self) -> None:
        resolution = self._gated_chain_resolution()

        # ``deep-after`` reaches the gate only through ``after-gate``, so the
        # gated change is not its immediate predecessor.
        stop = fixture.dependency_gated_stop(
            resolution,
            fixture.GATED_CHAIN_PLAN_CHANGES,
            fixture.GATED_CHAIN_DEPENDENCIES,
            fixture.AFTER_GATE,
        )
        self.assertTrue(stop["stop"])
        self.assertEqual(stop["kind"], "dependency-gated")
        self.assertEqual(stop["gated_change"], fixture.GATED_CHANGE)
        self.assertEqual(stop["blocked_change"], fixture.DEEP_AFTER)
        self.assertEqual(
            stop["dependency_chain"],
            (fixture.DEEP_AFTER, fixture.AFTER_GATE, fixture.GATED_CHANGE),
        )
        self.assertEqual(stop["dispatch"], ())

        # The walked path is bounded to the plan's own edges.
        self.assertEqual(
            fixture._gated_dependency_chain(
                fixture.DEEP_AFTER,
                (fixture.GATED_CHANGE,),
                fixture.GATED_CHAIN_DEPENDENCIES,
                fixture.GATED_CHAIN_PLAN_CHANGES,
            ),
            (fixture.DEEP_AFTER, fixture.AFTER_GATE, fixture.GATED_CHANGE),
        )
        self.assertEqual(
            fixture._gated_dependency_chain(
                fixture.DEEP_AFTER,
                (),
                fixture.GATED_CHAIN_DEPENDENCIES,
                fixture.GATED_CHAIN_PLAN_CHANGES,
            ),
            (),
        )

    def test_no_stop_when_every_dependency_is_ungated(self) -> None:
        resolution = fixture.resolve_human_gates(
            fixture.GATED_CHAIN_PLAN_CHANGES, explicit="none", plan=""
        )
        stop = fixture.dependency_gated_stop(
            resolution,
            fixture.GATED_CHAIN_PLAN_CHANGES,
            fixture.GATED_CHAIN_DEPENDENCIES,
            fixture.NEXT_CHANGE,
        )
        self.assertFalse(stop["stop"])
        self.assertEqual(stop["gated_change"], None)
        self.assertEqual(stop["dispatch"], ())
        # Nor is an out-of-plan dependency treated as a plan edge.
        self.assertEqual(
            fixture._gated_dependency_chain(
                fixture.DEEP_AFTER,
                ("not-a-plan-change",),
                {fixture.DEEP_AFTER: ("not-a-plan-change",)},
                fixture.GATED_CHAIN_PLAN_CHANGES,
            ),
            (),
        )

    # --- end-to-end -----------------------------------------------------

    def test_fixture_runs_end_to_end_from_blocked_to_ready(self) -> None:
        plan_changes = (fixture.CHANGE, fixture.NEXT_CHANGE)

        first = fixture.audit(self.fixture)
        self.assertEqual(first["status"], "blocked")
        self.assertEqual(fixture.gate_decision(first), "repair")
        self.assertIsNone(
            fixture.next_change(first, plan_changes, fixture.CHANGE),
            "the next change must not be selectable from a blocked audit",
        )

        repair = fixture.apply_blockers(self.fixture, first["blockers"])
        self.assertEqual(repair["status"], "repaired")

        second = fixture.audit(self.fixture)
        self.assertTrue(fixture.handoff_ready(second))
        self.assertEqual(fixture.gate_decision(second), "continue")
        self.assertEqual(
            fixture.next_change(second, plan_changes, fixture.CHANGE),
            fixture.NEXT_CHANGE,
            "the next change is selected only after status: ready",
        )

    def test_audit_report_is_machine_readable(self) -> None:
        report = fixture.audit(self.fixture)
        decoded = json.loads(json.dumps(report))
        self.assertEqual(
            set(decoded),
            {"status", "checks", "blockers", "next_action"},
        )
        for check in decoded["checks"]:
            with self.subTest(check=check["id"]):
                self.assertIn(
                    check["result"],
                    {"passed", "failed", "waived", "unqualified"},
                )
                self.assertTrue(check["command"])
                self.assertTrue(check["evidence"])
        for blocker in decoded["blockers"]:
            with self.subTest(blocker=blocker["id"]):
                for key in (
                    "id",
                    "severity",
                    "location",
                    "evidence",
                    "repair",
                ):
                    self.assertIn(key, blocker)


class DshPresetBodySourceTests(unittest.TestCase):
    """The DSH archiver and reviewer presets come from the same canonical bodies."""

    def test_dsh_archiver_and_reviewer_presets_embed_the_canonical_bodies(self) -> None:
        for preset, canonical in (
            (_REPO / "adapters/dsh/opsx-modes/modes/opsx-archiver.md", _ARCHIVER_BODY),
            (_DSH_REVIEW, _REVIEW_BODY),
        ):
            with self.subTest(preset=preset.name):
                body = _text(canonical).strip("\n")
                self.assertIn(body, _text(preset))


if __name__ == "__main__":
    unittest.main()
