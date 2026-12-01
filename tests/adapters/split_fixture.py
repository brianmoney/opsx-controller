"""Pure transition fixture for model-level adaptive plan splitting.

The runtime for adaptive splitting is a prompt contract: a unit test cannot
dispatch ``opsx-orchestrator`` or ``opsx-split-materializer`` and cannot prove
that a live model obeys the prose. This module models the *normative* decisions
the contract requires, so positive and negative cases are deterministic and
stdlib-only:

* exact authorization selection, with general autonomy and role names rejected
  as authority;
* parent eligibility (orchestrator-owned, unaccepted, unarchived, ungated);
* child eligibility (exact, unique, collision-free, unarchived, ungated);
* obligation preservation with no orphan or duplicate;
* dependency remap and aggregate exit;
* freeze-before-rehome, named materializer availability, and no child dispatch
  before a clean bound revision;
* ledger selection/resume/idempotence and fail-closed plan or authorization
  drift;
* the optional model-level split decision: a cohesive change keeps one node, an
  exact or plan-permitted authority splits, and an indicated but unauthorized or
  unavailable split records a proposed decision and carries forward — with no
  round count and no inherited budget.

The tests that use this fixture prove the rules above. They do **not** prove
live model behaviour; that remains a contract regression until a real
orchestrator run exercises it.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace

PARENT = "split-parent"
CHILD_A = "child-alpha"
CHILD_B = "child-beta"
PREREQ = "prereq-change"
SUCCESSOR = "successor-change"
UNRELATED = "unrelated-change"

PARENT_OBLIGATIONS = ("req-cache-policy", "req-cache-expiry", "finding-race", "sp-cache")
AGGREGATE_EXIT = "pytest tests/cache plus the parent's original smoke command"

VALID_STATES = ("selected", "frozen", "materialized", "bound")


@dataclass(frozen=True)
class ChangeNode:
    slug: str
    phase: int
    depends_on: tuple[str, ...]
    obligations: tuple[str, ...] = ()
    acceptance: str = "poc"


@dataclass(frozen=True)
class SplitAuthorization:
    parent: str
    children: tuple[str, ...]
    child_dependencies: dict[str, tuple[str, ...]]
    obligation_map: dict[str, tuple[str, ...]]
    aggregate_exit: str
    rehome: dict[str, tuple[str, ...]] = field(default_factory=dict)


@dataclass(frozen=True)
class PlanState:
    acceptance: str
    human_gates: tuple[str, ...]
    changes: dict[str, ChangeNode]
    authorizations: tuple[SplitAuthorization, ...]
    archived: frozenset[str] = frozenset()
    active: dict[str, str] = field(default_factory=dict)
    external_dependencies: frozenset[str] = frozenset()


@dataclass(frozen=True)
class FreezeRecord:
    donor: str
    path_hashes: dict[str, str]
    lineage: tuple[str, ...]
    restorable: bool = True


@dataclass(frozen=True)
class SplitRecord:
    parent: str
    state: str
    plan_hash: str
    authorization_hash: str = "auth-1"


@dataclass(frozen=True)
class ProposedDecision:
    parent: str
    children: tuple[str, ...]
    scope: str
    aggregate_exit: str
    authority_needed: str
    defect: str = ""


@dataclass(frozen=True)
class SplitDecision:
    ok: bool
    reasons: tuple[str, ...]
    state: str | None = None
    resume_from: str | None = None
    idempotent: bool = False
    proposed: ProposedDecision | None = None


def _default_authorization() -> SplitAuthorization:
    return SplitAuthorization(
        parent=PARENT,
        children=(CHILD_A, CHILD_B),
        child_dependencies={CHILD_A: (PREREQ,), CHILD_B: (CHILD_A,)},
        obligation_map={
            CHILD_A: ("req-cache-policy", "sp-cache"),
            CHILD_B: ("req-cache-expiry", "finding-race"),
        },
        aggregate_exit=AGGREGATE_EXIT,
        rehome={CHILD_A: ("src/cache/policy.py",)},
    )


def valid_plan() -> PlanState:
    return PlanState(
        acceptance="poc",
        human_gates=(),
        changes={
            PREREQ: ChangeNode(PREREQ, 1, (), ("req-prereq",)),
            PARENT: ChangeNode(
                PARENT,
                1,
                (PREREQ,),
                PARENT_OBLIGATIONS,
                acceptance="poc",
            ),
            SUCCESSOR: ChangeNode(SUCCESSOR, 2, (PARENT,), ("req-successor",)),
            UNRELATED: ChangeNode(UNRELATED, 2, (), ("req-unrelated",)),
        },
        authorizations=(_default_authorization(),),
    )


def valid_dependencies() -> dict[str, tuple[str, ...]]:
    return {
        PREREQ: (),
        CHILD_A: (PREREQ,),
        CHILD_B: (CHILD_A,),
        SUCCESSOR: (CHILD_A, CHILD_B),
        UNRELATED: (),
    }


def valid_selected_nodes() -> tuple[str, ...]:
    return (PREREQ, CHILD_A, CHILD_B, SUCCESSOR, UNRELATED)


@dataclass(frozen=True)
class SplitSpec:
    plan: PlanState = field(default_factory=valid_plan)
    parent: str = PARENT
    children: tuple[str, ...] = (CHILD_A, CHILD_B)
    authority: str = "plan"
    plan_hash: str = "plan-h1"
    bound_plan_hash: str = "plan-h1"
    authorization_hash: str = "auth-1"
    parent_accepted: bool = False
    parent_archived: bool = False
    parent_spec_synced: bool = False
    archived_touched: tuple[str, ...] = ()
    tier_changed: bool = False
    phase_changed: bool = False
    human_gates_changed: bool = False
    gates_changed: bool = False
    trust_changed: bool = False
    acceptance_policy_changed: bool = False
    selected_plan_nodes: tuple[str, ...] = field(default_factory=valid_selected_nodes)
    result_dependencies: dict[str, tuple[str, ...]] = field(
        default_factory=valid_dependencies
    )
    obligation_map: dict[str, tuple[str, ...]] | None = None
    aggregate_exit: str | None = None
    dirty_candidate: bool = False
    freeze: FreezeRecord | None = None
    rehome: dict[str, tuple[str, ...]] = field(
        default_factory=lambda: {CHILD_A: ("src/cache/policy.py",)}
    )
    reused_checkmarks: tuple[str, ...] = ()
    completed_changes: frozenset[str] = field(default_factory=lambda: frozenset({PREREQ}))
    materializer_available: bool = True
    named_supervision_declared: bool = False
    child_dispatched_before_bound: bool = False
    ledger: tuple[SplitRecord, ...] = ()
    new_selection: bool = True


def _proposed(defect: str, spec: SplitSpec) -> ProposedDecision:
    return ProposedDecision(
        parent=spec.parent,
        children=spec.children,
        scope="split the parent's obligations across the proposed children",
        aggregate_exit=spec.aggregate_exit
        or (spec.plan.authorizations[0].aggregate_exit if spec.plan.authorizations else ""),
        authority_needed=(
            "an exact split_authorizations entry, a cited plan permission, or an "
            "authorized materializer"
        ),
        defect=defect,
    )


def _fail(spec: SplitSpec, *reasons: str) -> SplitDecision:
    return SplitDecision(
        ok=False,
        reasons=tuple(reasons),
        proposed=_proposed(reasons[0], spec),
    )


def validate_split(spec: SplitSpec) -> SplitDecision:
    """Return whether the normative contract permits this replacement.

    The caller supplies the post-revision facts (selected nodes, dependency
    edges, obligation map, freeze, ledger). A failed result always carries a
    concrete proposed decision; it never reports a raw-count stop.
    """

    if spec.authority != "plan":
        return _fail(spec, f"not-authorized: authority source is {spec.authority!r}")

    matching = [a for a in spec.plan.authorizations if a.parent == spec.parent]
    if len(matching) != 1:
        return _fail(spec, "no-exact-authorization: expected exactly one entry")
    auth = matching[0]

    if tuple(spec.children) != tuple(auth.children):
        return _fail(
            spec,
            "unlisted-child-slug: dispatched children differ from the exact "
            "authorized child list",
        )
    if len(auth.children) < 2 or len(set(auth.children)) != len(auth.children):
        return _fail(spec, "invalid-child-set: children must be two or more unique slugs")

    parent = spec.plan.changes.get(spec.parent)
    if parent is None:
        return _fail(spec, "parent-not-in-plan")
    if spec.parent in spec.plan.human_gates:
        return _fail(spec, "human-gated-parent")
    if spec.parent in spec.plan.archived or spec.parent_archived:
        return _fail(spec, "archived-parent")
    if spec.parent_accepted:
        return _fail(spec, "accepted-parent")
    if spec.parent_spec_synced:
        return _fail(spec, "parent-spec-synced")
    if spec.archived_touched:
        return _fail(
            spec,
            "archived-work-touched: " + ", ".join(spec.archived_touched),
        )

    for child in auth.children:
        if child in spec.plan.changes:
            return _fail(spec, f"child-already-planned: {child}")
        if child in spec.plan.archived:
            return _fail(spec, f"child-archived: {child}")
        if child in spec.plan.human_gates:
            return _fail(spec, f"human-gated-child: {child}")
        occupant = spec.plan.active.get(child)
        if occupant is not None and occupant != child:
            return _fail(spec, f"child-slug-collision: {child} declares {occupant}")

    if (
        spec.tier_changed
        or spec.phase_changed
        or spec.human_gates_changed
        or spec.gates_changed
        or spec.trust_changed
        or spec.acceptance_policy_changed
    ):
        return _fail(
            spec,
            "authority-boundary-change: tier, phase, gates, human boundary, "
            "trust, or acceptance policy changed",
        )

    unmet = [dep for dep in parent.depends_on if dep not in spec.completed_changes]
    if unmet:
        return _fail(spec, "unmet-prerequisite-change: " + ", ".join(unmet))

    for child in auth.children:
        child_dep = auth.child_dependencies.get(child, ())
        if spec.parent in child_dep:
            return _fail(spec, f"child-depends-on-parent: {child}")
        unknown = [
            dep
            for dep in child_dep
            if dep not in spec.selected_plan_nodes
            and dep not in spec.plan.external_dependencies
        ]
        if unknown:
            return _fail(spec, f"unknown-child-dependency: {child} -> {unknown}")

    expected_nodes = (
        set(spec.plan.changes) - {spec.parent}
    ) | set(auth.children)
    if set(spec.selected_plan_nodes) != expected_nodes:
        return _fail(
            spec,
            "selected-plan-node-set: the tracked plan must contain only the "
            "chosen nodes and no parent or unchosen node",
        )

    supplied_map = spec.obligation_map if spec.obligation_map is not None else auth.obligation_map
    seen: dict[str, str] = {}
    for child in auth.children:
        for obligation in supplied_map.get(child, ()):
            if obligation in seen:
                return _fail(
                    spec,
                    f"duplicated-obligation: {obligation} in {seen[obligation]} and {child}",
                )
            seen[obligation] = child
    parent_obligations = set(parent.obligations)
    assigned = set(seen)
    missing = sorted(parent_obligations - assigned)
    extra = sorted(assigned - parent_obligations)
    if missing:
        return _fail(spec, "orphaned-obligation: " + ", ".join(missing))
    if extra:
        return _fail(spec, "unparented-obligation: " + ", ".join(extra))
    if supplied_map != auth.obligation_map:
        return _fail(spec, "obligation-map-mismatch: dispatch differs from authorization")

    if spec.aggregate_exit is not None and spec.aggregate_exit != auth.aggregate_exit:
        return _fail(spec, "aggregate-exit-mismatch")
    if not auth.aggregate_exit.strip():
        return _fail(spec, "missing-aggregate-exit")

    for predecessor in parent.depends_on:
        owners = [
            child
            for child in auth.children
            if predecessor in auth.child_dependencies.get(child, ())
        ]
        if not owners:
            return _fail(spec, f"dropped-predecessor: {predecessor} has no entry child")

    expected_deps = {node: tuple(spec.plan.changes[node].depends_on) for node in spec.plan.changes}
    for child in auth.children:
        expected_deps[child] = tuple(auth.child_dependencies.get(child, ()))
    for node, change in spec.plan.changes.items():
        if node in expected_deps and spec.parent in change.depends_on and node != spec.parent:
            expected_deps[node] = tuple(
                dep for dep in change.depends_on if dep != spec.parent
            ) + tuple(auth.children)
    expected_deps.pop(spec.parent, None)
    if spec.result_dependencies != expected_deps:
        return _fail(
            spec,
            "dependency-remap: actual dependency edges do not preserve every "
            "predecessor and point every successor at the full child set",
        )

    if spec.reused_checkmarks:
        return _fail(
            spec,
            "old-checkmarks-used-as-acceptance: " + ", ".join(spec.reused_checkmarks),
        )

    if spec.dirty_candidate:
        if spec.freeze is None:
            return _fail(spec, "dirty-candidate-without-freeze")
        if not spec.freeze.restorable:
            return _fail(spec, "freeze-not-restorable")
        for paths in spec.rehome.values():
            for path in paths:
                if path not in spec.freeze.path_hashes:
                    return _fail(spec, f"freeze-missing-hash: {path}")
        if not spec.freeze.lineage:
            return _fail(spec, "freeze-missing-lineage")

    if not spec.materializer_available and not spec.named_supervision_declared:
        return _fail(spec, "no-authorized-materializer")

    if spec.child_dispatched_before_bound:
        return _fail(spec, "child-dispatched-before-bound")

    if spec.plan_hash != spec.bound_plan_hash:
        return _fail(spec, "plan-drift: current plan hash differs from the selection")

    non_terminal = [
        record
        for record in spec.ledger
        if record.parent == spec.parent and record.state != "bound"
    ]
    if spec.new_selection and non_terminal:
        return _fail(spec, "second-pending-selection")

    bound = [
        record
        for record in spec.ledger
        if record.parent == spec.parent and record.state == "bound"
    ]
    for record in spec.ledger:
        if record.state not in VALID_STATES:
            return _fail(spec, f"invalid-ledger-state: {record.state}")
        if (
            record.parent == spec.parent
            and record.authorization_hash != spec.authorization_hash
        ):
            return _fail(
                spec,
                "authorization-hash-mismatch: ledger authorization differs from "
                "the current selection",
            )
        if record.parent == spec.parent and record.state != "bound" and record.plan_hash != spec.plan_hash:
            return _fail(spec, "plan-drift: ledger state hash differs")
    if bound:
        if bound[-1].plan_hash != spec.plan_hash:
            return _fail(spec, "plan-drift: bound plan hash differs")
        return SplitDecision(
            ok=True,
            reasons=("already-bound",),
            state="bound",
            idempotent=True,
        )

    partial = [
        record
        for record in spec.ledger
        if record.parent == spec.parent and record.state in VALID_STATES[:-1]
    ]
    if partial:
        return SplitDecision(
            ok=True,
            reasons=(f"resume-{partial[-1].state}",),
            state="bound",
            resume_from=partial[-1].state,
        )

    return SplitDecision(ok=True, reasons=("selected-and-bound",), state="bound")


# ---------------------------------------------------------------------------
# Optional split decision
# ---------------------------------------------------------------------------


#: The two authority paths a split can take. There is no round-count or
#: corrective-budget input: a split is a property of the work, not a fallback
#: reached after a numeric allowance.
SPLIT_AUTHORITY_PATHS = ("exact", "plan-permitted")

#: The complete split-decision set. An ordinary cohesive change keeps one node;
#: an indicated but unauthorized split is a recorded proposal, not a stop.
SPLIT_DECISIONS = ("keep-one-node", "split", "carry-forward")

#: Kinds the contract refuses: no conditional split, no operator question, and
#: no auto-compilation of prose into a DAG.
RETIRED_SPLIT_KINDS = ("conditional", "operator-question", "auto-compile-prose")


@dataclass(frozen=True)
class SplitDemand:
    """The facts the model-level split decision reads.

    ``orthogonal_capabilities`` and ``independent_delivery`` are the only split
    triggers. Numeric sizing counts are not inputs here at all, so a large
    cohesive change cannot become a split by crossing a threshold.

    ``exact_authorization`` marks an exact ``split_authorizations`` entry.
    ``plan_permits_unpreauthorized_split`` marks the plan's own split rules and
    requires the verbatim ``authority_citation`` the materializer receives.
    ``plan_reserves_split_approval`` is a plan checkpoint the orchestrator
    honors instead of splitting autonomously.
    """

    orthogonal_capabilities: bool = False
    independent_delivery: bool = False
    exact_authorization: bool = False
    authority_citation: str = ""
    plan_permits_unpreauthorized_split: bool = False
    plan_reserves_split_approval: bool = False
    materializer_available: bool = True
    named_supervision_declared: bool = False

    def split_indicated(self) -> bool:
        return self.orthogonal_capabilities or self.independent_delivery

    def materializer_ready(self) -> bool:
        return self.materializer_available or self.named_supervision_declared


@dataclass(frozen=True)
class SplitDecisionRecord:
    """One recorded split decision.

    ``proposal_reason`` is a ledger record, never a terminal stop: a decision
    that cannot split records why, then narrows or carries forward and lets
    independent authorized work continue.
    """

    kind: str
    reasons: tuple[str, ...]
    proposal_reason: str | None = None
    independent_work_may_continue: bool = True


def decide_split(demand: SplitDemand) -> SplitDecisionRecord:
    """Model the optional model-level split decision.

    A split is indicated only by genuine orthogonality or independent delivery;
    an ordinary cohesive change keeps one node however large it is. When a split
    is indicated, an exact authorization is selected, a plan-permitted split is
    authored by the standard change-writer and executed by the materializer, and
    an unauthorized split is recorded as a proposal and carried forward. The
    plan's own operator checkpoint is honored rather than routed around. No step
    reads a round count or a corrective budget.
    """

    if not demand.split_indicated():
        return SplitDecisionRecord("keep-one-node", ("cohesive-one-node",))

    if demand.plan_reserves_split_approval:
        return SplitDecisionRecord(
            "carry-forward",
            ("plan-reserves-split-approval", "proposed-decision-recorded"),
            proposal_reason=(
                "the plan reserves split approval to its operator checkpoint"
            ),
        )

    if not demand.materializer_ready():
        return SplitDecisionRecord(
            "carry-forward",
            ("no-authorized-materializer", "proposed-decision-recorded"),
            proposal_reason=(
                "a split is indicated but no authorized materializer or named "
                "supervision capability declares the split action"
            ),
        )

    if demand.exact_authorization:
        return SplitDecisionRecord(
            "split",
            ("exact-authorization-selected", "materializer-executes-split"),
        )

    if demand.plan_permits_unpreauthorized_split:
        if not demand.authority_citation.strip():
            return SplitDecisionRecord(
                "carry-forward",
                ("missing-authority-citation", "proposed-decision-recorded"),
                proposal_reason=(
                    "the plan permits an unpreauthorized split but no verbatim "
                    "authority citation was supplied"
                ),
            )
        return SplitDecisionRecord(
            "split",
            (
                "plan-permitted-split",
                "change-writer-authors-child-set",
                "materializer-executes-split",
            ),
        )

    return SplitDecisionRecord(
        "carry-forward",
        ("proposed-decision-recorded", "no-exact-authorization"),
        proposal_reason=(
            "a split is indicated but the plan provides neither an exact "
            "split_authorizations entry nor permission for an unpreauthorized "
            "split"
        ),
    )



def with_freeze(spec: SplitSpec, paths: dict[str, str]) -> SplitSpec:
    """Attach a complete, restorable freeze for a dirty-candidate case."""

    return replace(
        spec,
        dirty_candidate=True,
        freeze=FreezeRecord(
            donor=f"openspec/changes/{PARENT}",
            path_hashes=dict(paths),
            lineage=("parent", "selected-plan-hash"),
            restorable=True,
        ),
    )
