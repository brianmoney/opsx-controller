"""Contract and transition tests for adaptive plan splitting.

The runtime is prompt-only, so two kinds of test appear here:

* static contract checks over ``core/plan-authoring.md``, the OpenCode
  ``/opsx-plan`` command, ``opsx-orchestrator``, and
  ``opsx-split-materializer``. A missing paragraph is a missing feature.
* pure positive/negative transition cases over ``split_fixture.py``. These
  prove the normative eligibility, remap, freeze, binding, ledger, and optional
  split-decision rules; they do **not** prove live model behavior, which remains
  a contract regression until a real orchestrator run exercises it.

Split machinery is optional and precise when used. The cases below therefore
assert the exactness invariants and the two authority paths, never a split
triggered by a size count or a corrective-round budget.
"""

from __future__ import annotations

import inspect
import re
import unittest
from dataclasses import replace
from pathlib import Path

from tests.adapters import split_fixture as fx

_REPO = Path(__file__).resolve().parents[2]

_PLAN_AUTHORING = _REPO / "core" / "plan-authoring.md"
_PLAN_COMMAND = _REPO / "adapters" / "opencode" / "commands" / "opsx-plan.md"
_ORCHESTRATOR = _REPO / "adapters" / "opencode" / "agents" / "opsx-orchestrator.md"
_MATERIALIZER = (
    _REPO / "adapters" / "opencode" / "agents" / "opsx-split-materializer.md"
)
_AGENTS = _REPO / "AGENTS.md"
_README = _REPO / "README.md"
_ADAPTERS_DOC = _REPO / "docs" / "adapters.md"


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _flat(text: str) -> str:
    return " ".join(
        text.replace("**", "").replace("`", "").replace("*", "").split()
    )


def _section(text: str, heading: str, level: int = 2) -> str:
    marker = "#" * level + " " + heading
    if marker not in text:
        raise AssertionError(f"missing markdown section: {marker!r}")
    rest = text.split(marker, 1)[1]
    stop = re.search(r"\n#{1,%d} " % level, rest)
    body = rest[: stop.start()] if stop else rest
    return _flat(body)


class AuthoringGuidanceContractTests(unittest.TestCase):
    """The shared reference and `/opsx-plan` surface teach exact replacement."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.reference = _text(_PLAN_AUTHORING)
        cls.flat_reference = _flat(cls.reference)
        cls.command = _text(_PLAN_COMMAND)
        cls.flat_command = _flat(cls.command)

    def test_reference_requires_advisory_sizing_before_implementation(self) -> None:
        section = _section(self.reference, "Size Before Implementation", level=3)
        self.assertIn(
            "Record an advisory sizing observation before implementation",
            section,
        )
        self.assertIn(
            "it is an observation, not a numeric score and not a split trigger.",
            section,
        )
        self.assertIn(
            "Never rely on repeated cap_override entries: there is no cap "
            "override in this contract.",
            section,
        )

    def test_reference_documents_the_exact_frontmatter_shape(self) -> None:
        self.assertIn("split_authorizations:", self.reference)
        for field in (
            "parent:",
            "children:",
            "child_dependencies:",
            "obligation_map:",
            "aggregate_exit:",
            "rehome:",
        ):
            with self.subTest(field=field):
                self.assertIn(field, self.reference)

    def test_reference_defines_exact_and_model_level_semantics(self) -> None:
        section = _section(self.reference, "Split Authorizations", level=3)
        self.assertIn("exact preauthorized named replacements", section)
        self.assertIn("adds no compiled-manifest key", section)
        self.assertIn(
            "tracked plan is revised to contain only the chosen nodes",
            section,
        )
        self.assertIn(
            "the parent and every unchosen node are absent",
            section,
        )
        self.assertIn(
            "General autonomy, a reviewer verdict, a passing audit, and a "
            "supervisor role are not split authority",
            section,
        )
        self.assertIn("conditional prose authorizes nothing", section)

    def test_reference_preserves_obligations_and_dependencies(self) -> None:
        section = _section(self.reference, "Split Authorizations", level=3)
        self.assertIn(
            "every parent obligation (requirement, finding, success parameter, "
            "or deferral) is named in exactly one child's obligation_map",
            section,
        )
        self.assertIn(
            "no child depends on the parent, and every existing successor "
            "depends on all children",
            section,
        )
        self.assertIn(
            "aggregate_exit proves the parent's original success parameters",
            section,
        )
        self.assertIn(
            "Completeness of the obligation map is a review judgment, not a "
            "validator proof",
            section,
        )

    def test_reference_forbids_tier_gate_human_and_archive_changes(self) -> None:
        section = _section(self.reference, "Split Authorizations", level=3)
        self.assertIn(
            "SHALL NOT list a parent or child that is in human_gates, change "
            "acceptance, add or remove a phase or approval gate, change the "
            "trust/privacy posture, or touch an archived change",
            section,
        )
        self.assertIn(
            "parent SHALL NOT be archived or spec-synced as part of the "
            "replacement",
            section,
        )
        self.assertIn(
            "checked tasks are never reused as child acceptance",
            section,
        )

    def test_reference_documents_fix_while_narrowing(self) -> None:
        section = _section(self.reference, "Fix While Narrowing", level=3)
        for phrase in (
            "A review that finds a blocking introduced_by_diff defect earns a "
            "scoped corrective fix.",
            "The initial review is not a fix round.",
            "using stable blocker identities",
            "Proper subset with closure evidence",
            "No shrink, a new blocker, a renamed blocker, a split blocker, or a "
            "downgraded blocker",
            "The authorization is per change, recorded once, and never "
            "inherited by a different change.",
            "There is no cap_override, no numeric review or dispatch cap, and "
            "no corrective-budget inheritance.",
            "Controller specs set the floor and a plan may tighten but never "
            "loosen them.",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, section)

    def test_reference_keeps_sizing_advisory(self) -> None:
        section = _section(self.reference, "One Feature, One Node", level=3)
        self.assertIn("genuinely orthogonal capabilities", section)
        self.assertIn(
            "never a blocking gate",
            section,
        )
        self.assertIn(
            "When it is outside the range but the work is cohesive, keep one "
            "node",
            section,
        )

    def test_command_requires_advisory_sizing_and_exact_authorizations(self) -> None:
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
            "Declare split_authorizations only when the plan preauthorizes an "
            "exact named replacement for genuinely orthogonal work",
            self.flat_command,
        )
        for phrase in (
            "one exact parent",
            "two or more exact child slugs",
            "obligation map assigning every parent obligation to exactly one child",
            "aggregate exit proving the parent's original success parameters",
            "Omit the field when no exact replacement is authorized",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.flat_command)

    def test_command_states_no_manifest_or_conditional_surface(self) -> None:
        self.assertIn("adds no compiled-manifest key", self.flat_command)
        self.assertIn(
            "must not be expressed as conditional prose or a conditional DAG",
            self.flat_command,
        )
        self.assertIn(
            "the tracked plan contains only the chosen nodes",
            self.flat_command,
        )
        self.assertIn(
            "checked by the read-only structural validator", self.flat_command
        )

    def test_command_validates_and_reports_declarations(self) -> None:
        self.assertIn(
            "Verify every split_authorizations entry",
            self.flat_command,
        )
        self.assertIn(
            "the declared split_authorizations (or that the plan declares none)",
            self.flat_command,
        )


class OrchestratorSplitContractTests(unittest.TestCase):
    """The conductor sizes, decides, and delegates the single authorized write."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = _text(_ORCHESTRATOR)
        cls.flat = _flat(cls.text)

    def test_sizing_precedes_implementation(self) -> None:
        sizing = _section(self.text, "One feature, one node", level=3)
        self.assertIn(
            "record an advisory sizing observation for every change before the "
            "implement dispatch",
            sizing,
        )
        self.assertIn(
            "Numeric sizing counts are advisory observations, not gates",
            sizing,
        )
        warranted = _section(self.text, "When a split is warranted", level=3)
        self.assertIn(
            "select the plan's exact split_authorizations entry when one exists",
            warranted,
        )
        self.assertIn(
            "otherwise narrow the change to its accepted surface and carry the "
            "remainder forward.",
            warranted,
        )

    def test_no_round_budget_and_split_stays_optional(self) -> None:
        section = _section(self.text, "No convergence round budget", level=3)
        self.assertIn("There is no two-round corrective budget", section)
        self.assertIn(
            "no split-or-re-scope decision keyed to a round count", section
        )
        self.assertIn("no numeric review or dispatch cap", section)
        self.assertIn(
            "Review convergence is governed by Fix while narrowing", section
        )
        self.assertIn(
            "The only runaway guard is the optional wall-clock BUDGET", section
        )

    def test_general_autonomy_is_not_split_authority(self) -> None:
        section = _section(self.text, "When a split is warranted", level=3)
        self.assertIn(
            "A reviewer verdict, general autonomy, or a passing audit is not "
            "split authority.",
            section,
        )
        self.assertIn(
            "Do not stop the run for an unauthorized split, and do not ask the "
            "operator to authorize one.",
            section,
        )
        section = _section(self.text, "Optional split replacement")
        self.assertIn(
            "A vague instruction such as \"split this if it gets hard\" "
            "authorizes nothing.",
            section,
        )

    def test_exact_authorization_and_no_conditional_dag(self) -> None:
        section = _section(self.text, "Optional split replacement")
        self.assertIn(
            "model-level plan revision, not a conditional manifest node",
            section,
        )
        self.assertIn(
            "tracked plan is revised to contain only the chosen nodes",
            section,
        )
        self.assertIn("An unlisted child slug", section)
        self.assertIn("a missing or duplicated obligation", section)
        self.assertIn(
            "An authorization-free split is never available when the plan is "
            "silent.",
            section,
        )

    def test_eligibility_protects_tier_gates_human_boundary_and_history(self) -> None:
        section = _section(self.text, "Optional split replacement")
        for phrase in (
            "the parent is in the plan and is not in the resolved human-gate set",
            "the parent is unaccepted: it is not archived",
            "not human-gated, not active as a different change, not archived",
            "every child stays in the parent's phase and inherits the same "
            "effective acceptance tier",
            "the split adds, removes, or moves no gate",
            "no archived change, archived delta, or synced specification is edited",
            "Never archive the original parent, never sync its delta spec, and "
            "never reuse its checkmarks as child acceptance",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, section)

    def test_dependencies_and_aggregate_exit_are_preserved(self) -> None:
        section = _section(self.text, "Optional split replacement")
        self.assertIn("dependency remap", section)
        self.assertIn("the aggregate exit", section)
        materializer = _flat(_text(_MATERIALIZER))
        self.assertIn(
            "every parent predecessor remains a prerequisite of each child that "
            "needs it, no child depends on the parent, every existing successor "
            "depends on all children",
            materializer,
        )
        self.assertIn(
            "aggregate_exit proves the parent's original success parameters",
            _flat(_text(_PLAN_AUTHORING)),
        )

    def test_freeze_and_named_materialization_are_required(self) -> None:
        section = _section(self.text, "Optional split replacement")
        self.assertIn(
            "A dirty candidate is never moved before it can be restored",
            section,
        )
        self.assertIn(
            "record a restorable donor freeze before any rehome",
            section,
        )
        self.assertIn("opsx-split-materializer", section)
        self.assertIn(
            "you never run it concurrently with another writer",
            section,
        )
        self.assertIn(
            "If the materializer is unavailable, record "
            "split-blocked-no-authorized-materializer",
            section,
        )

    def test_no_child_starts_before_a_clean_bound_revision(self) -> None:
        section = _section(self.text, "Optional split replacement")
        self.assertIn(
            "Do not dispatch any child until the selected plan revision is "
            "clean, committed at HEAD, contains only the chosen nodes, and its "
            "validated node/edge set and plan hash are verified",
            section,
        )

    def test_ledger_idempotence_and_drift_fail_closed(self) -> None:
        materializer = _flat(_text(_MATERIALIZER))
        self.assertIn(
            "Re-dispatching the same SPLIT_ID is the same selection, not a new "
            "one",
            materializer,
        )
        self.assertIn("resume from the recorded state", materializer)
        self.assertIn(
            "Never create a second parent replacement, a duplicate child, a "
            "duplicate freeze manifest, or a second commit for one SPLIT_ID.",
            materializer,
        )
        self.assertIn(
            "a plan-hash drift is a rejection", materializer
        )
        self.assertIn("ledger-idempotence", materializer)

    def test_split_failure_records_a_proposed_decision_not_a_stop(self) -> None:
        section = _section(self.text, "When the split cannot proceed", level=3)
        self.assertIn(
            "record a concrete proposed re-scope/authority decision in the "
            "ledger",
            section,
        )
        self.assertIn(
            "Do not stop, do not edit the plan yourself, and do not dispatch "
            "child work from an unbound revision.",
            section,
        )
        self.assertIn(
            "Narrow or carry forward and let independent authorized work "
            "continue.",
            section,
        )

    def test_worker_fields_include_the_materializer(self) -> None:
        self.assertIn("`opsx-split-materializer`", self.text)
        self.assertIn("SPLIT_ID", self.flat)
        self.assertIn("AUTHORIZATION_HASH", self.flat)
        self.assertIn("FREEZE_DIR", self.flat)


class MaterializerContractTests(unittest.TestCase):
    """The one authorized writer is narrow, frozen, and archive-free."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = _text(_MATERIALIZER)
        cls.flat = _flat(cls.text)

    def test_permissions_are_writer_only(self) -> None:
        self.assertIn("edit: allow", self.text)
        self.assertIn("bash: allow", self.text)
        self.assertIn("task: deny", self.text)
        self.assertIn("question: deny", self.text)
        self.assertNotIn("{env:OPSX_SPLIT", self.text)

    def test_input_contract_names_the_exact_authorization(self) -> None:
        for field_name in (
            "SPLIT_ID",
            "RUN_ID",
            "PLAN_PATH",
            "PARENT",
            "CHILDREN",
            "CHILD_DEPENDENCIES",
            "OBLIGATION_MAP",
            "AGGREGATE_EXIT",
            "REHOME",
            "AUTHORIZATION_HASH",
            "BASE_REV",
            "PLAN_REVISION_SHA",
            "ACCEPTANCE",
            "FREEZE_DIR",
        ):
            with self.subTest(field=field_name):
                self.assertIn(field_name, self.text)

    def test_input_contract_names_both_authority_paths(self) -> None:
        for phrase in (
            "SPLIT_AUTHORITY — exact or plan-permitted (required)",
            "AUTHORITY_CITATION — the verbatim plan rule or plan text that "
            "permits an unpreauthorized split",
            "Two authority paths exist, and you execute either one under the "
            "same discipline",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.flat)
        orchestrator = _flat(_text(_ORCHESTRATOR))
        for phrase in (
            "SPLIT_AUTHORITY, AUTHORITY_CITATION",
            "A plan-permitted unpreauthorized split carries no exact "
            "authorization entry",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, orchestrator)

    def test_freeze_precedes_rehome_and_requires_hashes_and_lineage(self) -> None:
        self.assertIn(
            "Before rehoming any dirty candidate, write a freeze manifest",
            self.flat,
        )
        for phrase in (
            "the sha256 of the exact bytes you read",
            "the source revision or blob identity when tracked",
            "the child owner from REHOME",
            "the restore instruction and lineage to the parent and selected plan",
            "A dirty candidate with no authorized rehome path is left in place",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.flat)

    def test_it_never_archives_or_changes_authority(self) -> None:
        for phrase in (
            "Never archive, spec-sync, or mark accepted the original parent",
            "Never edit an archived change, archived delta, or synced spec",
            "Never change acceptance, phase tier, human_gates, pause_before "
            "intent, trust/privacy posture, or acceptance policy",
            "Never reuse the parent's checked tasks as child acceptance",
            "Never push, create a remote branch, open a pull request, or merge",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.flat)

    def test_selected_plan_is_unconditional_and_verified(self) -> None:
        self.assertIn(
            "The revised plan must contain only the chosen nodes: no parent, no "
            "unchosen child, no conditional prose, no conditional DAG",
            self.flat,
        )
        self.assertIn(
            "verifying the validated node set is exactly the chosen nodes, the "
            "parent is absent, and every edge matches the approved map",
            self.flat,
        )
        self.assertIn("opsx-validate", self.flat)
        self.assertIn(
            "does not replace your own judgment on obligation completeness",
            self.flat,
        )


class RepositoryDocumentationTests(unittest.TestCase):
    def test_agents_names_the_materializer_and_explicit_authority(self) -> None:
        text = _text(_AGENTS)
        flat = _flat(text)
        self.assertIn("opsx-split-materializer", text)
        self.assertIn("split_authorizations", flat)
        self.assertIn("exact", flat)
        self.assertIn("Split authority is not implicit", flat)

    def test_readme_and_adapter_docs_describe_the_split_path(self) -> None:
        # These operator references link to the plan authoring contract rather
        # than duplicating split authorization mechanics.
        for path in (_README, _ADAPTERS_DOC):
            with self.subTest(path=path.name):
                self.assertIn("core/plan-authoring.md", _text(path))
        self.assertIn("opsx-split-materializer", _text(_AGENTS))
        self.assertIn("split_authorizations", _flat(_text(_AGENTS)))


class SplitEligibilityTransitionTests(unittest.TestCase):
    """Positive and negative normative transition cases."""

    def assertFails(self, spec: fx.SplitSpec, reason: str) -> None:
        decision = fx.validate_split(spec)
        self.assertFalse(decision.ok)
        self.assertTrue(
            any(reason in item for item in decision.reasons),
            decision.reasons,
        )
        self.assertIsNotNone(decision.proposed)
        self.assertEqual(decision.proposed.parent, spec.parent)

    def test_valid_exact_replacement_binds(self) -> None:
        decision = fx.validate_split(fx.SplitSpec())
        self.assertTrue(decision.ok, decision.reasons)
        self.assertEqual(decision.state, "bound")
        self.assertFalse(decision.idempotent)

    def test_general_autonomy_and_roles_are_not_authority(self) -> None:
        for authority in ("general-autonomy", "supervisor-role", "cap-override", "none"):
            with self.subTest(authority=authority):
                self.assertFails(
                    replace(fx.SplitSpec(), authority=authority),
                    "not-authorized",
                )

    def test_missing_or_unlisted_authorization_is_refused(self) -> None:
        no_auth = replace(
            fx.valid_plan(),
            authorizations=(),
        )
        self.assertFails(
            replace(fx.SplitSpec(), plan=no_auth),
            "no-exact-authorization",
        )
        self.assertFails(
            replace(fx.SplitSpec(), children=(fx.CHILD_A, fx.CHILD_B, "third-child")),
            "unlisted-child-slug",
        )

    def test_human_gated_parent_or_child_is_refused(self) -> None:
        gated_parent = replace(
            fx.valid_plan(),
            human_gates=(fx.PARENT,),
        )
        self.assertFails(
            replace(fx.SplitSpec(), plan=gated_parent),
            "human-gated-parent",
        )
        gated_child = replace(
            fx.valid_plan(),
            human_gates=(fx.CHILD_B,),
        )
        self.assertFails(
            replace(fx.SplitSpec(), plan=gated_child),
            "human-gated-child",
        )

    def test_archived_or_accepted_parent_is_refused(self) -> None:
        for spec, reason in (
            (replace(fx.SplitSpec(), parent_archived=True), "archived-parent"),
            (replace(fx.SplitSpec(), parent_accepted=True), "accepted-parent"),
            (
                replace(fx.SplitSpec(), parent_spec_synced=True),
                "parent-spec-synced",
            ),
            (
                replace(fx.SplitSpec(), archived_touched=(fx.PARENT,)),
                "archived-work-touched",
            ),
        ):
            with self.subTest(reason=reason):
                self.assertFails(spec, reason)

    def test_child_collisions_archived_and_planned_children_are_refused(self) -> None:
        cases = (
            (
                replace(
                    fx.valid_plan(),
                    archived=frozenset({fx.CHILD_A}),
                ),
                "child-archived",
            ),
            (
                replace(
                    fx.valid_plan(),
                    active={fx.CHILD_A: "legacy-occupant"},
                ),
                "child-slug-collision",
            ),
            (
                replace(
                    fx.valid_plan(),
                    changes={
                        **fx.valid_plan().changes,
                        fx.CHILD_A: fx.ChangeNode(fx.CHILD_A, 1, ()),
                    },
                ),
                "child-already-planned",
            ),
        )
        for plan, reason in cases:
            with self.subTest(reason=reason):
                self.assertFails(replace(fx.SplitSpec(), plan=plan), reason)

    def test_tier_gate_human_trust_and_acceptance_changes_are_refused(self) -> None:
        for flag in (
            "tier_changed",
            "phase_changed",
            "human_gates_changed",
            "gates_changed",
            "trust_changed",
            "acceptance_policy_changed",
        ):
            with self.subTest(flag=flag):
                self.assertFails(
                    replace(fx.SplitSpec(), **{flag: True}),
                    "authority-boundary-change",
                )

    def test_selected_plan_must_contain_only_chosen_nodes(self) -> None:
        self.assertFails(
            replace(
                fx.SplitSpec(),
                selected_plan_nodes=(
                    fx.PARENT,
                    fx.PREREQ,
                    fx.CHILD_A,
                    fx.CHILD_B,
                    fx.SUCCESSOR,
                    fx.UNRELATED,
                ),
            ),
            "selected-plan-node-set",
        )

    def test_orphaned_and_duplicated_obligations_are_refused(self) -> None:
        auth = fx.valid_plan().authorizations[0]
        orphaned = {
            fx.CHILD_A: ("req-cache-policy", "sp-cache"),
            fx.CHILD_B: ("req-cache-expiry",),
        }
        self.assertEqual(auth.obligation_map.keys(), {fx.CHILD_A, fx.CHILD_B})
        self.assertFails(
            replace(fx.SplitSpec(), obligation_map=orphaned),
            "orphaned-obligation",
        )
        duplicated = {
            fx.CHILD_A: ("req-cache-policy", "sp-cache", "finding-race"),
            fx.CHILD_B: ("req-cache-expiry", "finding-race"),
        }
        self.assertFails(
            replace(fx.SplitSpec(), obligation_map=duplicated),
            "duplicated-obligation",
        )

    def test_unparented_obligation_is_refused(self) -> None:
        extra = {
            fx.CHILD_A: ("req-cache-policy", "sp-cache"),
            fx.CHILD_B: ("req-cache-expiry", "finding-race", "invented-obligation"),
        }
        self.assertFails(
            replace(fx.SplitSpec(), obligation_map=extra),
            "unparented-obligation",
        )

    def test_dependency_remap_protects_predecessors_successors_and_slugs(self) -> None:
        # Dropping the parent's predecessor from the entry child.
        auth = fx.valid_plan().authorizations[0]
        bad_auth = replace(
            auth,
            child_dependencies={
                **auth.child_dependencies,
                fx.CHILD_A: (),
            },
        )
        plan = replace(fx.valid_plan(), authorizations=(bad_auth,))
        self.assertFails(
            replace(fx.SplitSpec(), plan=plan),
            "dropped-predecessor",
        )

        # A successor that still points only at one child drops the other edge.
        self.assertFails(
            replace(
                fx.SplitSpec(),
                result_dependencies={
                    **fx.valid_dependencies(),
                    fx.SUCCESSOR: (fx.CHILD_A,),
                },
            ),
            "dependency-remap",
        )

        # An unknown dependency slug is not a real plan edge.
        bad_unknown = replace(
            auth,
            child_dependencies={
                **auth.child_dependencies,
                fx.CHILD_A: ("not-a-plan-change",),
            },
        )
        self.assertFails(
            replace(
                fx.SplitSpec(),
                plan=replace(fx.valid_plan(), authorizations=(bad_unknown,)),
                result_dependencies={
                    **fx.valid_dependencies(),
                    fx.CHILD_A: ("not-a-plan-change",),
                },
            ),
            "unknown-child-dependency",
        )

    def test_unmet_prerequisite_is_refused(self) -> None:
        self.assertFails(
            replace(fx.SplitSpec(), completed_changes=frozenset()),
            "unmet-prerequisite-change",
        )

    def test_child_depending_on_parent_is_refused(self) -> None:
        auth = fx.valid_plan().authorizations[0]
        bad = replace(
            auth,
            child_dependencies={**auth.child_dependencies, fx.CHILD_A: (fx.PARENT,)},
        )
        self.assertFails(
            replace(
                fx.SplitSpec(),
                plan=replace(fx.valid_plan(), authorizations=(bad,)),
                result_dependencies={
                    **fx.valid_dependencies(),
                    fx.CHILD_A: (fx.PARENT,),
                },
            ),
            "child-depends-on-parent",
        )

    def test_missing_aggregate_exit_is_refused(self) -> None:
        auth = fx.valid_plan().authorizations[0]
        self.assertFails(
            replace(
                fx.SplitSpec(),
                plan=replace(
                    fx.valid_plan(),
                    authorizations=(replace(auth, aggregate_exit=""),),
                ),
            ),
            "missing-aggregate-exit",
        )
        self.assertFails(
            replace(fx.SplitSpec(), aggregate_exit="a different exit"),
            "aggregate-exit-mismatch",
        )

    def test_old_checkmarks_are_not_acceptance(self) -> None:
        self.assertFails(
            replace(
                fx.SplitSpec(),
                reused_checkmarks=("tasks.md:1.1", "tasks.md:1.2"),
            ),
            "old-checkmarks-used-as-acceptance",
        )

    def test_dirty_candidate_requires_a_complete_restorable_freeze(self) -> None:
        self.assertFails(
            replace(fx.SplitSpec(), dirty_candidate=True),
            "dirty-candidate-without-freeze",
        )
        self.assertFails(
            replace(
                fx.SplitSpec(),
                dirty_candidate=True,
                freeze=fx.FreezeRecord(
                    donor="openspec/changes/split-parent",
                    path_hashes={},
                    lineage=(),
                    restorable=True,
                ),
            ),
            "freeze-missing-hash",
        )
        self.assertFails(
            replace(
                fx.SplitSpec(),
                dirty_candidate=True,
                freeze=fx.FreezeRecord(
                    donor="openspec/changes/split-parent",
                    path_hashes={"src/cache/policy.py": "sha"},
                    lineage=("parent",),
                    restorable=False,
                ),
            ),
            "freeze-not-restorable",
        )

    def test_frozen_rehome_path_binds(self) -> None:
        spec = fx.with_freeze(
            fx.SplitSpec(),
            {"src/cache/policy.py": "sha-policy"},
        )
        decision = fx.validate_split(spec)
        self.assertTrue(decision.ok, decision.reasons)

    def test_materializer_is_required_unless_named_supervision_declares_it(self) -> None:
        self.assertFails(
            replace(fx.SplitSpec(), materializer_available=False),
            "no-authorized-materializer",
        )
        allowed = replace(
            fx.SplitSpec(),
            materializer_available=False,
            named_supervision_declared=True,
        )
        self.assertTrue(fx.validate_split(allowed).ok)

    def test_no_child_dispatch_before_bound(self) -> None:
        self.assertFails(
            replace(fx.SplitSpec(), child_dispatched_before_bound=True),
            "child-dispatched-before-bound",
        )

    def test_plan_drift_is_refused(self) -> None:
        self.assertFails(
            replace(fx.SplitSpec(), plan_hash="plan-h2"),
            "plan-drift",
        )

    def test_second_pending_selection_is_refused(self) -> None:
        self.assertFails(
            replace(
                fx.SplitSpec(),
                ledger=(
                    fx.SplitRecord(
                        parent=fx.PARENT,
                        state="frozen",
                        plan_hash="plan-h1",
                    ),
                ),
            ),
            "second-pending-selection",
        )

    def test_resume_is_idempotent_after_binding(self) -> None:
        decision = fx.validate_split(
            replace(
                fx.SplitSpec(),
                ledger=(
                    fx.SplitRecord(
                        parent=fx.PARENT,
                        state="bound",
                        plan_hash="plan-h1",
                    ),
                ),
            )
        )
        self.assertTrue(decision.ok, decision.reasons)
        self.assertTrue(decision.idempotent)
        self.assertEqual(decision.state, "bound")

    def test_resume_reconciles_a_partial_record(self) -> None:
        decision = fx.validate_split(
            replace(
                fx.SplitSpec(),
                ledger=(
                    fx.SplitRecord(
                        parent=fx.PARENT,
                        state="materialized",
                        plan_hash="plan-h1",
                    ),
                ),
                new_selection=False,
            )
        )
        self.assertTrue(decision.ok, decision.reasons)
        self.assertEqual(decision.resume_from, "materialized")

    def test_authorization_hash_mismatch_is_refused(self) -> None:
        for state in ("frozen", "materialized", "bound"):
            with self.subTest(state=state):
                self.assertFails(
                    replace(
                        fx.SplitSpec(),
                        authorization_hash="auth-2",
                        ledger=(
                            fx.SplitRecord(
                                parent=fx.PARENT,
                                state=state,
                                plan_hash="plan-h1",
                                authorization_hash="auth-1",
                            ),
                        ),
                        new_selection=False,
                    ),
                    "authorization-hash-mismatch",
                )

    def test_resume_accepts_a_matching_authorization_hash(self) -> None:
        decision = fx.validate_split(
            replace(
                fx.SplitSpec(),
                authorization_hash="auth-7",
                ledger=(
                    fx.SplitRecord(
                        parent=fx.PARENT,
                        state="frozen",
                        plan_hash="plan-h1",
                        authorization_hash="auth-7",
                    ),
                ),
                new_selection=False,
            )
        )
        self.assertTrue(decision.ok, decision.reasons)
        self.assertEqual(decision.resume_from, "frozen")

    def test_invalid_ledger_state_is_refused(self) -> None:
        self.assertFails(
            replace(
                fx.SplitSpec(),
                ledger=(
                    fx.SplitRecord(
                        parent=fx.PARENT,
                        state="archived",
                        plan_hash="plan-h1",
                    ),
                ),
                new_selection=False,
            ),
            "invalid-ledger-state",
        )


class SplitExactnessAndOrderingTests(unittest.TestCase):
    """Exactness and freeze-before-dispatch ordering, using existing fields.

    These cases add explicit ordering statements to the transition cases above;
    they introduce no new fixture field and no second plan representation.
    """

    def assertFails(self, spec: fx.SplitSpec, reason: str) -> None:
        decision = fx.validate_split(spec)
        self.assertFalse(decision.ok)
        self.assertTrue(
            any(reason in item for item in decision.reasons),
            decision.reasons,
        )

    def test_one_obligation_in_two_children_is_refused(self) -> None:
        self.assertFails(
            replace(
                fx.SplitSpec(),
                obligation_map={
                    fx.CHILD_A: ("req-cache-policy", "sp-cache", "finding-race"),
                    fx.CHILD_B: ("req-cache-expiry", "finding-race"),
                },
            ),
            "duplicated-obligation",
        )

    def test_an_orphaned_obligation_is_refused(self) -> None:
        self.assertFails(
            replace(
                fx.SplitSpec(),
                obligation_map={
                    fx.CHILD_A: ("req-cache-policy", "sp-cache"),
                    fx.CHILD_B: ("req-cache-expiry",),
                },
            ),
            "orphaned-obligation",
        )

    def test_a_dropped_predecessor_and_a_wrong_child_dependency_are_refused(
        self,
    ) -> None:
        auth = fx.valid_plan().authorizations[0]
        no_predecessor = replace(
            auth, child_dependencies={**auth.child_dependencies, fx.CHILD_A: ()}
        )
        self.assertFails(
            replace(
                fx.SplitSpec(),
                plan=replace(fx.valid_plan(), authorizations=(no_predecessor,)),
            ),
            "dropped-predecessor",
        )

        # A child dependency set that is not the authorized map is a remap
        # defect even when every slug is a real plan change.
        wrong_set = replace(
            fx.SplitSpec(),
            result_dependencies={
                **fx.valid_dependencies(),
                fx.CHILD_B: (fx.PREREQ,),
            },
        )
        self.assertFails(wrong_set, "dependency-remap")

    def test_an_empty_aggregate_exit_is_refused(self) -> None:
        auth = fx.valid_plan().authorizations[0]
        self.assertFails(
            replace(
                fx.SplitSpec(),
                plan=replace(
                    fx.valid_plan(),
                    authorizations=(replace(auth, aggregate_exit="   "),),
                ),
            ),
            "missing-aggregate-exit",
        )

    def test_a_dirty_candidate_without_a_freeze_is_refused(self) -> None:
        self.assertFails(
            replace(fx.SplitSpec(), dirty_candidate=True, freeze=None),
            "dirty-candidate-without-freeze",
        )

    def test_a_freeze_without_a_rehome_path_hash_is_refused(self) -> None:
        self.assertFails(
            replace(
                fx.SplitSpec(),
                dirty_candidate=True,
                freeze=fx.FreezeRecord(
                    donor="openspec/changes/split-parent",
                    path_hashes={"src/cache/other.py": "sha-other"},
                    lineage=("parent",),
                    restorable=True,
                ),
            ),
            "freeze-missing-hash",
        )

    def test_a_rehome_of_an_unhashed_path_is_refused(self) -> None:
        self.assertFails(
            replace(
                fx.SplitSpec(),
                dirty_candidate=True,
                freeze=fx.FreezeRecord(
                    donor="openspec/changes/split-parent",
                    path_hashes={"src/cache/policy.py": "sha-policy"},
                    lineage=("parent",),
                    restorable=True,
                ),
                rehome={fx.CHILD_A: ("src/cache/policy.py", "src/cache/extra.py")},
            ),
            "freeze-missing-hash",
        )

    def test_a_freeze_without_lineage_is_refused(self) -> None:
        self.assertFails(
            replace(
                fx.SplitSpec(),
                dirty_candidate=True,
                freeze=fx.FreezeRecord(
                    donor="openspec/changes/split-parent",
                    path_hashes={"src/cache/policy.py": "sha-policy"},
                    lineage=(),
                    restorable=True,
                ),
            ),
            "freeze-missing-lineage",
        )

    def test_a_child_dispatched_before_the_bound_revision_is_refused(self) -> None:
        self.assertFails(
            replace(fx.SplitSpec(), child_dispatched_before_bound=True),
            "child-dispatched-before-bound",
        )

    def test_a_bound_revision_with_the_verified_graph_is_accepted(self) -> None:
        spec = fx.with_freeze(
            fx.SplitSpec(),
            {"src/cache/policy.py": "sha-policy"},
        )
        decision = fx.validate_split(spec)
        self.assertTrue(decision.ok, decision.reasons)
        self.assertEqual(decision.state, "bound")
        # The accepted nodes and edges are exactly the selected child set.
        self.assertEqual(
            set(spec.selected_plan_nodes),
            set(fx.valid_selected_nodes()),
        )
        self.assertEqual(spec.result_dependencies, fx.valid_dependencies())
        for reason in ("already-bound",):
            self.assertNotIn(reason, decision.reasons)

    def test_the_order_of_the_checks_puts_freeze_before_rehome(self) -> None:
        # A spec that is dirty and rehomes a path is refused for the freeze, not
        # for the rehome: the freeze is the earlier gate.
        spec = replace(
            fx.SplitSpec(),
            dirty_candidate=True,
            freeze=None,
            rehome={fx.CHILD_A: ("src/cache/policy.py",)},
        )
        decision = fx.validate_split(spec)
        self.assertFalse(decision.ok)
        reasons = " ".join(decision.reasons)
        self.assertIn("dirty-candidate-without-freeze", reasons)
        self.assertNotIn("freeze-missing-hash", reasons)

    def test_an_unbound_revision_never_dispatches_a_child(self) -> None:
        # A failed validation always returns a proposed decision and never a
        # bound state, so no child work can be dispatched from it.
        blocked = fx.validate_split(
            replace(fx.SplitSpec(), child_dispatched_before_bound=True)
        )
        self.assertFalse(blocked.ok)
        self.assertNotEqual(blocked.state, "bound")
        self.assertIsNotNone(blocked.proposed)


class OptionalSplitDecisionTests(unittest.TestCase):
    """A split is never a numeric fallback and never an inherited budget."""

    def test_a_cohesive_change_keeps_one_node(self) -> None:
        decision = fx.decide_split(fx.SplitDemand())
        self.assertEqual(decision.kind, "keep-one-node")
        self.assertIn("cohesive-one-node", decision.reasons)

    def test_only_orthogonality_or_independent_delivery_indicates_a_split(self) -> None:
        self.assertTrue(
            fx.decide_split(fx.SplitDemand(orthogonal_capabilities=True)).kind
            != "keep-one-node"
        )
        self.assertTrue(
            fx.decide_split(fx.SplitDemand(independent_delivery=True)).kind
            != "keep-one-node"
        )

    def test_exact_authorization_splits(self) -> None:
        decision = fx.decide_split(
            fx.SplitDemand(
                orthogonal_capabilities=True,
                exact_authorization=True,
            )
        )
        self.assertEqual(decision.kind, "split")
        self.assertIn("exact-authorization-selected", decision.reasons)

    def test_plan_permitted_split_requires_a_verbatim_citation(self) -> None:
        missing = fx.decide_split(
            fx.SplitDemand(
                orthogonal_capabilities=True,
                plan_permits_unpreauthorized_split=True,
            )
        )
        self.assertEqual(missing.kind, "carry-forward")
        self.assertIn("missing-authority-citation", missing.reasons)

        cited = fx.decide_split(
            fx.SplitDemand(
                orthogonal_capabilities=True,
                plan_permits_unpreauthorized_split=True,
                authority_citation="Split unrelated capabilities when needed.",
            )
        )
        self.assertEqual(cited.kind, "split")
        self.assertIn("plan-permitted-split", cited.reasons)
        self.assertIn("change-writer-authors-child-set", cited.reasons)
        self.assertIn("materializer-executes-split", cited.reasons)

    def test_a_plan_reserved_checkpoint_is_honored(self) -> None:
        decision = fx.decide_split(
            fx.SplitDemand(
                orthogonal_capabilities=True,
                exact_authorization=True,
                plan_reserves_split_approval=True,
            )
        )
        self.assertEqual(decision.kind, "carry-forward")
        self.assertIn("plan-reserves-split-approval", decision.reasons)

    def test_an_unavailable_materializer_is_a_proposal_not_a_split(self) -> None:
        decision = fx.decide_split(
            fx.SplitDemand(
                independent_delivery=True,
                exact_authorization=True,
                materializer_available=False,
            )
        )
        self.assertEqual(decision.kind, "carry-forward")
        self.assertIn("no-authorized-materializer", decision.reasons)
        self.assertIsNotNone(decision.proposal_reason)

        allowed = fx.decide_split(
            fx.SplitDemand(
                independent_delivery=True,
                exact_authorization=True,
                materializer_available=False,
                named_supervision_declared=True,
            )
        )
        self.assertEqual(allowed.kind, "split")

    def test_an_unauthorized_indicated_split_is_recorded_and_continues(self) -> None:
        decision = fx.decide_split(fx.SplitDemand(orthogonal_capabilities=True))
        self.assertEqual(decision.kind, "carry-forward")
        self.assertIn("proposed-decision-recorded", decision.reasons)
        self.assertIsNotNone(decision.proposal_reason)
        self.assertIn(
            "exact split_authorizations entry", decision.proposal_reason or ""
        )
        self.assertTrue(decision.independent_work_may_continue)

    def test_the_model_has_no_round_budget_or_inheritance(self) -> None:
        parameters = inspect.signature(fx.decide_split).parameters
        for retired in ("rounds", "budget", "cap", "inherited_rounds"):
            with self.subTest(retired=retired):
                self.assertNotIn(retired, parameters)
        for retired_attr in (
            "CORRECTIVE_ROUND_BUDGET",
            "ConvergenceFacts",
            "remaining_allowance",
            "decide_convergence",
        ):
            with self.subTest(retired_attr=retired_attr):
                self.assertFalse(hasattr(fx, retired_attr))
        self.assertEqual(
            set(fx.SPLIT_DECISIONS),
            {"keep-one-node", "split", "carry-forward"},
        )
        for retired in fx.RETIRED_SPLIT_KINDS:
            with self.subTest(retired=retired):
                self.assertNotIn(retired, fx.SPLIT_DECISIONS)

    def test_there_are_exactly_two_authority_paths(self) -> None:
        self.assertEqual(set(fx.SPLIT_AUTHORITY_PATHS), {"exact", "plan-permitted"})


if __name__ == "__main__":
    unittest.main()
