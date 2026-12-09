"""Pure decision fixture for the plan convergence controls.

The runtime for convergence is a prompt contract: a unit test cannot dispatch
``opsx-orchestrator`` and cannot prove that a live model obeys the prose. This
module models the *normative* decisions the durable contract requires, so
positive and negative cases are deterministic and stdlib-only. It performs no
I/O, reads no clock, and uses no randomness:

* finding classification, with ``unknown`` as a pre-adjudication state rather
  than a fourth class;
* scope discipline, where an out-of-scope finding is a follow-up and a
  previously establishable one is a reviewer process defect;
* fix-while-narrowing keyed to stable blocker identity and closure evidence,
  with no round budget and no inherited cap; identity is the ``blocker_id``
  alone, so a reworded report of the same defect keeps its identity;
* review-dispatch independence, where the reviewer is never the writer or a
  session the writer spawned, a reviewer session an earlier round already used is
  refused so every round takes a fresh reviewer, and a tree that moved after the
  frozen revision fails the review rather than passing against the current tree;
* reviewer-owned coverage and the adjudicated field inventory, including the
  rule that a missing accepted-surface row is gate-producing and a secret value
  is never echoed;
* advisory sizing, where only genuine orthogonality or independent delivery
  warrants a split and the numeric counts never gate;
* honest per-stage token and cost reporting, where an unresolved or missing cost
  is never folded into ``$0``;
* the stale-idle-marker protocol, which waits on a live child and reconciles
  once from the ledger before any re-dispatch.

The tests that use this fixture prove the rules above. They do **not** prove
live model behaviour; that remains a contract regression until a real
orchestrator run exercises it.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass

#: The three settled finding classes. ``unknown`` is a pre-adjudication state,
#: not a fourth class, and never earns a corrective fix.
FINDING_CLASSES = (
    "introduced_by_diff",
    "adjacent_scope",
    "pre_existing",
)

#: The reviewer's ``introduced_by_diff`` values, plus the pre-adjudication
#: ``unknown`` state.
INTRODUCED_BY_DIFF_VALUES = ("yes", "no", "unknown")

#: The finding classifications this fixture's scope rules understand.
SCOPES = ("current-slice", "adjacent")


def classify_finding(adjacent_scope: bool, introduced_by_diff: str) -> str:
    """Derive one finding's class from the reviewer's two fields.

    Precedence, per *Review convergence and finding classification*:

    1. ``adjacent_scope: true`` -> ``adjacent_scope``;
    2. else ``introduced_by_diff: yes`` -> ``introduced_by_diff``;
    3. else ``introduced_by_diff: unknown`` -> ``unknown``, which is the
       pre-adjudication state, not a class: the orchestrator must resolve it
       from the diff and the evidence before any corrective fix;
    4. else -> ``pre_existing``.
    """

    if introduced_by_diff not in INTRODUCED_BY_DIFF_VALUES:
        raise ValueError(
            "introduced_by_diff must be one of "
            f"{INTRODUCED_BY_DIFF_VALUES}: {introduced_by_diff!r}"
        )
    if adjacent_scope:
        return "adjacent_scope"
    if introduced_by_diff == "yes":
        return "introduced_by_diff"
    if introduced_by_diff == "unknown":
        return "unknown"
    return "pre_existing"


def scope_action(scope: str, establishable_in_earlier_round: bool = False) -> str:
    """Return the durable disposition for one finding's scope.

    * ``adjacent`` behavior becomes a follow-up record; it neither blocks nor
      earns a fix in the current change.
    * A ``current-slice`` finding the same evidence could have established in
      an earlier round is a reviewer process defect, not a reason for another
      round.
    * Otherwise the finding is in the current change's scope.
    """

    if scope not in SCOPES:
        raise ValueError(f"scope must be one of {SCOPES}: {scope!r}")
    if scope == "adjacent":
        return "follow-up"
    if establishable_in_earlier_round:
        return "reviewer-process-defect"
    return "in-scope"


# ---------------------------------------------------------------------------
# Fix while narrowing
# ---------------------------------------------------------------------------

#: The severities a reviewer may assign. At ``poc`` and ``phase`` only
#: ``critical`` blocks; ``release`` also blocks ``warning``.
SEVERITIES = ("critical", "warning", "note")
BLOCKING_SEVERITIES = {
    "poc": ("critical",),
    "phase": ("critical",),
    "release": ("critical", "warning"),
}

#: The only outcomes of the fix-while-narrowing comparison. There is no
#: round-count outcome and no inherited budget: the decision reads blocker
#: identity and closure evidence alone.
FIX_DECISIONS = ("fix", "archive", "stop")

#: The ways a removed blocker can fail to count as closed.
CLOSURE_DISPOSITIONS = ("proved-closed", "renamed", "split", "downgraded")

#: A stop the contract names explicitly; distinct from archive and fix.
STOP_REASONS = (
    "no-shrink",
    "new-blocker",
    "renamed-blocker",
    "split-blocker",
    "downgraded-blocker",
    "missing-closure-evidence",
    "scope-outside-accepted",
)


@dataclass(frozen=True)
class ReviewFinding:
    """One finding, identified by a stable blocker id and a severity.

    ``text`` is the reviewer's wording for the finding. It is deliberately
    excluded from identity: a re-worded report of the same defect is the same
    blocker, so ``text`` may change freely between rounds without creating a new
    identity. Defaults to the empty string so existing constructor calls are
    unaffected.
    """

    blocker_id: str
    severity: str = "critical"
    text: str = ""

    def __post_init__(self) -> None:
        if self.severity not in SEVERITIES:
            raise ValueError(
                f"severity must be one of {SEVERITIES}: {self.severity!r}"
            )

    @property
    def identity(self) -> str:
        """Return the stable blocker identity: the id alone, never the text."""

        return self.blocker_id


def finding_identity(finding: ReviewFinding) -> str:
    """Return one finding's stable identity, keyed on ``blocker_id`` only.

    Requirement: a reworded finding keeps its identity, and two findings with the
    same wording and different ids are different blockers. Wording is display
    only and never participates in the key.
    """

    return finding.blocker_id


def same_blocker(first: ReviewFinding, second: ReviewFinding) -> bool:
    """Return whether two findings are the same blocker by stable identity."""

    return finding_identity(first) == finding_identity(second)



@dataclass(frozen=True)
class ClosureClaim:
    """Why one prior blocker is absent from the current blocking set.

    Only ``proved-closed`` with a non-empty basis is closure. ``renamed``,
    ``split``, and ``downgraded`` describe a blocker that moved rather than
    closed, and they force a stop.
    """

    blocker_id: str
    disposition: str = "proved-closed"
    basis: str = ""

    def __post_init__(self) -> None:
        if self.disposition not in CLOSURE_DISPOSITIONS:
            raise ValueError(
                "disposition must be one of "
                f"{CLOSURE_DISPOSITIONS}: {self.disposition!r}"
            )


@dataclass(frozen=True)
class FixAuthorization:
    """An operator's explicit permission for more fix rounds on one change.

    The authorization is exact per change and is never inherited by another
    change, so the fixture compares the named change with the current one.
    """

    change: str


@dataclass(frozen=True)
class FixDecision:
    """One fix-while-narrowing record."""

    kind: str
    reasons: tuple[str, ...]
    authorized: bool = False


def blocking_ids(
    findings: Iterable[ReviewFinding], tier: str = "poc"
) -> frozenset[str]:
    """Return the blocker ids that block at ``tier``."""

    if tier not in BLOCKING_SEVERITIES:
        raise ValueError(
            f"tier must be one of {tuple(BLOCKING_SEVERITIES)}: {tier!r}"
        )
    allowed = BLOCKING_SEVERITIES[tier]
    return frozenset(
        finding.blocker_id for finding in findings if finding.severity in allowed
    )


def _stop(
    reason: str,
    *,
    change: str,
    authorization: FixAuthorization | None,
) -> FixDecision:
    """Return a stop, or the authorized fix that the same change may take."""

    if authorization is not None and authorization.change == change:
        return FixDecision(
            "fix",
            (reason, "operator-authorized-fix-round"),
            authorized=True,
        )
    if authorization is not None:
        return FixDecision("stop", (reason, "authorization-not-this-change"))
    return FixDecision("stop", (reason,))


def fix_while_narrowing(
    previous_blocking: Iterable[str],
    findings: Iterable[ReviewFinding],
    closure: Iterable[ClosureClaim] = (),
    *,
    tier: str = "poc",
    change: str = "",
    authorization: FixAuthorization | None = None,
    outside_accepted: bool = False,
) -> FixDecision:
    """Compare the new blocking set with the previous one by stable identity.

    The signature deliberately carries no round count and no budget. A shrinking
    set may continue for as many rounds as it keeps shrinking; the only stop is
    a property of the blocking set or its evidence:

    * empty current set -> archive;
    * a prior blocker that is renamed, split, downgraded, or merely absent
      without closure evidence -> stop;
    * a new or newly blocking id -> stop (renaming creates a new id);
    * a non-shrinking set -> stop;
    * a proper subset with closure evidence for every closed id -> fix;
    * work outside the accepted surface -> stop rather than widen scope.

    When a stop is reached, an exact operator authorization for this change
    permits another fix round. An authorization for a different change does
    not, because the permission is never inherited.
    """

    previous = frozenset(previous_blocking)
    findings = tuple(findings)
    current = blocking_ids(findings, tier)
    claims = tuple(closure)

    # A claimed move is not closure and outranks the empty-set shortcut: a
    # blocker beaten down to advisory has not been closed.
    for claim in claims:
        if claim.blocker_id in previous and claim.disposition != "proved-closed":
            return _stop(
                f"{claim.disposition}-blocker",
                change=change,
                authorization=authorization,
            )

    if outside_accepted:
        return _stop(
            "scope-outside-accepted",
            change=change,
            authorization=authorization,
        )

    downgraded = sorted(
        {
            finding.blocker_id
            for finding in findings
            if finding.blocker_id in previous
            and finding.blocker_id not in current
        }
    )
    if downgraded:
        return _stop(
            "downgraded-blocker",
            change=change,
            authorization=authorization,
        )

    new = sorted(current - previous)
    if new:
        return _stop(
            "new-blocker",
            change=change,
            authorization=authorization,
        )

    if not current:
        return FixDecision("archive", ("empty-blocking-set",))

    if current == previous:
        return _stop(
            "no-shrink",
            change=change,
            authorization=authorization,
        )

    closed = previous - current
    proved = {
        claim.blocker_id
        for claim in claims
        if claim.disposition == "proved-closed" and claim.basis.strip()
    }
    if not closed <= proved:
        return _stop(
            "missing-closure-evidence",
            change=change,
            authorization=authorization,
        )
    return FixDecision("fix", ("proper-subset-with-closure-evidence",))


# ---------------------------------------------------------------------------
# Review dispatch independence
# ---------------------------------------------------------------------------

#: The reasons a review dispatch is refused. Each is a distinct defect class.
REVIEW_DISPATCH_DEFECTS = (
    "reviewer-identity-missing",
    "reviewer-is-the-writer",
    "reviewer-spawned-by-writer",
    "reviewer-session-was-the-writer",
    "reviewer-reused-from-earlier-round",
    "tree-moved-after-freeze",
)


@dataclass(frozen=True)
class ReviewDispatch:
    """One reviewer dispatch decision against the single-writer discipline.

    Requirement: a reviewer is never the writer or a session the writer spawned,
    a fresh independent reviewer is dispatched for every review round, and a
    tree that changed after the frozen revision is a failed review rather than a
    review of the current tree.

    Freshness is per round: the reviewer session the prior round used is refused
    on this round even when it is otherwise independent.
    """

    acceptable: bool
    defects: tuple[str, ...]
    verdict: str = "accepted"


def review_dispatch(
    *,
    writer_identity: str,
    reviewer_identity: str,
    writer_spawned_reviewer: bool = False,
    reviewer_session_was_writer: bool = False,
    prior_reviewer_sessions: Iterable[str] = (),
    frozen_revision: str = "",
    current_revision: str = "",
) -> ReviewDispatch:
    """Decide whether one reviewer dispatch satisfies review independence.

    * a reviewer that is the writer is refused;
    * a reviewer the writer spawned is refused, and so is a session the writer
      previously used;
    * a reviewer session any earlier round already used is refused: every review
      round takes a fresh reviewer, so reuse is a dispatch defect rather than a
      continuation;
    * a tree whose current identity differs from the frozen revision fails the
      review: the diff moved, so the result is not a partial pass.

    ``prior_reviewer_sessions`` is the reviewer-session history of the earlier
    review rounds for this change. It is empty on the first round, so round 1 is
    accepted with no prior identity; on a later round, naming a session from that
    history is a refused reuse. The argument is an identity history, never a
    count or an allowance, so it cannot reintroduce a round budget.
    """

    history = tuple(session for session in prior_reviewer_sessions if session)

    defects: list[str] = []
    if not reviewer_identity:
        defects.append("reviewer-identity-missing")
    if reviewer_identity and reviewer_identity == writer_identity:
        defects.append("reviewer-is-the-writer")
    if writer_spawned_reviewer:
        defects.append("reviewer-spawned-by-writer")
    if reviewer_session_was_writer:
        defects.append("reviewer-session-was-the-writer")
    if reviewer_identity and reviewer_identity in history:
        defects.append("reviewer-reused-from-earlier-round")

    moved = bool(frozen_revision) and current_revision != frozen_revision
    if moved:
        defects.append("tree-moved-after-freeze")

    if "reviewer-is-the-writer" in defects or "reviewer-identity-missing" in defects:
        verdict = "refused"
    elif (
        "reviewer-spawned-by-writer" in defects
        or "reviewer-session-was-the-writer" in defects
    ):
        verdict = "refused"
    elif "reviewer-reused-from-earlier-round" in defects:
        verdict = "refused"
    elif moved:
        # The reviewer is independent, but the tree moved under it: the review
        # failed rather than passing against a different snapshot.
        verdict = "failed-review"
    else:
        verdict = "accepted"

    return ReviewDispatch(
        acceptable=not defects,
        defects=tuple(defects),
        verdict=verdict,
    )


# ---------------------------------------------------------------------------
# Advisory sizing
# ---------------------------------------------------------------------------

#: Advisory observations, never gates. Nothing splits on a count alone.
ADVISORY = {
    "named_surfaces": 3,
    "pages": 3,
    "scenarios": 5,
    "tasks": 12,
    "production_diff_lines": 1000,
}


@dataclass(frozen=True)
class SizingObservation:
    """The advisory sizing counts plus the only real split triggers."""

    named_surfaces: int = 1
    pages: int = 1
    scenarios: int = 1
    tasks: int = 1
    production_diff_lines: int = 0
    orthogonal_capabilities: bool = False
    independent_delivery: bool = False

    def over_advisory(self) -> tuple[str, ...]:
        """Return the advisory dimensions this observation exceeds."""

        return tuple(
            name
            for name, maximum in ADVISORY.items()
            if getattr(self, name) > maximum
        )


def sizing_advice(observation: SizingObservation) -> tuple[str, tuple[str, ...]]:
    """Return ``keep-one-node`` or ``split`` with the durable basis.

    A split is warranted only by genuinely orthogonal capabilities or by pieces
    that must be delivered and rolled back independently. An exceeded advisory
    count is reported as an observation and never changes the advice on its
    own.
    """

    observed = observation.over_advisory()
    reasons = list(observed)
    if observation.orthogonal_capabilities or observation.independent_delivery:
        if observation.orthogonal_capabilities:
            reasons.append("orthogonal-capabilities")
        if observation.independent_delivery:
            reasons.append("independent-delivery")
        return "split", tuple(reasons)
    reasons.append("cohesive")
    return "keep-one-node", tuple(reasons)


# ---------------------------------------------------------------------------
# Reviewer-owned coverage and field inventory
# ---------------------------------------------------------------------------

COVERAGE_RESULTS = ("covered", "not-applicable", "not-covered")
COVERAGE_SCOPES = ("current-slice", "adjacent")


@dataclass(frozen=True)
class CoverageEntry:
    """One reviewer coverage result. ``scope`` is mandatory in the contract."""

    case: str
    result: str
    scope: str | None = None
    reason: str = ""

    def __post_init__(self) -> None:
        if self.result not in COVERAGE_RESULTS:
            raise ValueError(
                f"result must be one of {COVERAGE_RESULTS}: {self.result!r}"
            )
        if self.scope is not None and self.scope not in COVERAGE_SCOPES:
            raise ValueError(
                f"scope must be one of {COVERAGE_SCOPES} or None: {self.scope!r}"
            )


def coverage_gaps(entries: Iterable[CoverageEntry]) -> tuple[str, ...]:
    """Return the coverage defects the reviewer's own report must expose.

    An entry without a scope is incomplete; a ``not-covered`` current-slice case
    is a blocking gap; a ``not-covered`` adjacent case is a recorded follow-up
    and never blocks the active change.
    """

    gaps: list[str] = []
    for entry in entries:
        if entry.scope is None:
            gaps.append(f"missing-scope:{entry.case}")
        elif entry.result == "not-covered" and entry.scope == "current-slice":
            gaps.append(f"blocking-gap:{entry.case}")
    return tuple(gaps)


INVENTORY_KEYS = (
    "field",
    "source",
    "trust_class",
    "boundary",
    "control",
    "regression",
)

INVENTORY_STATUSES = ("validated", "corrected", "missing", "unverified")


@dataclass(frozen=True)
class FieldInventoryRow:
    """One adjudicated field-inventory row.

    The row deliberately has no value field: a reviewer reports the field and
    its locus, never the persisted value, so a secret cannot be echoed.
    """

    field: str
    source: str
    trust_class: str
    boundary: str
    control: str
    regression: str
    status: str = "validated"

    def __post_init__(self) -> None:
        if self.status not in INVENTORY_STATUSES:
            raise ValueError(
                f"status must be one of {INVENTORY_STATUSES}: {self.status!r}"
            )

    def as_record(self) -> dict[str, str]:
        """Return the key set the handoff carries forward."""

        return {key: getattr(self, key) for key in INVENTORY_KEYS}


def inventory_gaps(
    rows: Iterable[FieldInventoryRow],
    accepted_fields: Iterable[str],
) -> tuple[str, ...]:
    """Return the gate-producing inventory gaps for the accepted surface.

    A row the reviewer never records for an accepted field is ``missing``; a
    recorded row adjudicated ``missing`` or ``unverified`` is a gap in the
    dispatched tier's terms. A complete, trusted row is not a gap.
    """

    accepted = tuple(accepted_fields)
    present = {row.field for row in rows}
    gaps = [f"missing:{field}" for field in accepted if field not in present]
    for row in rows:
        if row.field in accepted and row.status in ("missing", "unverified"):
            gaps.append(f"{row.status}:{row.field}")
    return tuple(gaps)


_SECRET_PATTERNS = (
    re.compile(r"\bsk-[A-Za-z0-9_-]{12,}\b"),
    re.compile(
        r"(?i)\b(?:api[_-]?key|access[_-]?token|token|password|secret)\s*[:=]\s*\S+"
    ),
)


def exposes_secret(text: str) -> bool:
    """Return whether ``text`` would echo a credential-shaped value.

    The reviewer redacts a secret and reports only the field and locus; this
    predicate models that guard without needing a real credential.
    """

    return any(pattern.search(text) for pattern in _SECRET_PATTERNS)


# ---------------------------------------------------------------------------
# Cost and liveness
# ---------------------------------------------------------------------------

#: Per-stage cost statuses.
COST_STATUSES = ("estimated", "unresolved", "unavailable", "not-reported")

#: The complete stale-status action set.
STALE_STATUS_DECISIONS = ("wait", "reconcile-once", "process-result")


@dataclass(frozen=True)
class StageUsage:
    """One stage's recorded usage and cost status.

    A missing token field is ``None``: absence is ``not-reported``, never zero.
    A genuine zero is an explicit ``0`` in all three token categories.
    """

    tokens_in: int | None = None
    tokens_out: int | None = None
    cache_read_tokens: int | None = None
    cost_status: str = "estimated"
    estimated_cost: float | None = None


@dataclass(frozen=True)
class CostSummary:
    """The run's token totals and honest cost presentation.

    The three token totals sum only the categories each stage actually reported;
    a missing category contributes nothing and is reflected in that stage's
    ``not-reported`` classification, never treated as a known zero of its own.
    ``priced_subtotal`` sums only resolved estimates. ``unpriced_stage_count``
    counts stages with observed usage whose cost is unresolved or unavailable,
    and ``not_reported_stage_count`` counts stages with no observed usage or with
    a missing token category. ``present_as_zero`` is the only permission to show
    a bare ``$0``/``$0.00`` total: it is true only when at least one stage record
    exists, every stage is either estimated at an explicit zero or reports all
    three token categories as zero, and the subtotal is genuinely zero. A run
    with no stage records carries no evidence of zero usage, so it never presents
    as zero and its burn is unknown.
    """

    tokens_in: int
    tokens_out: int
    cache_read_tokens: int
    priced_subtotal: float
    unpriced_stage_count: int
    not_reported_stage_count: int
    present_as_zero: bool


def _as_stage(stage: StageUsage | Mapping[str, object]) -> StageUsage:
    if isinstance(stage, StageUsage):
        return stage
    return StageUsage(**stage)


def cost_summary(stages: Iterable[StageUsage | Mapping[str, object]]) -> CostSummary:
    """Summarize per-stage tokens and cost without inventing a zero.

    A stage that reports no usage at all is ``not-reported``. A stage with
    observed usage and an ``unresolved`` or ``unavailable`` cost is ``unpriced``
    and is never folded into the subtotal. A stage with an incomplete usage
    record — some but not all three token categories — is ``not-reported`` even
    when its cost is priced, because the missing categories are unknown rather
    than zero and an incomplete record is never a genuine-zero basis. An
    ``estimated`` stage with real usage but no cost figure is unpriced, because
    it cannot be priced.

    A bare ``$0`` presentation is allowed only when nothing is unpriced or
    not-reported and the genuine subtotal is zero, meaning every stage either
    carries an explicit zero estimate or reports all three token categories as
    zero.

    An empty stage iterable has no such evidence: no stage record exists to prove
    a genuine zero, so the summary never presents as zero and the burn is
    unknown. Reporting zero there would claim a fact the run did not establish.
    """

    tokens_in = 0
    tokens_out = 0
    cache_read_tokens = 0
    priced_subtotal = 0.0
    unpriced = 0
    not_reported = 0
    stage_count = 0
    for stage in stages:
        usage = _as_stage(stage)
        stage_count += 1
        if usage.cost_status not in COST_STATUSES:
            raise ValueError(
                f"cost_status must be one of {COST_STATUSES}: "
                f"{usage.cost_status!r}"
            )
        reported = (
            usage.tokens_in,
            usage.tokens_out,
            usage.cache_read_tokens,
        )
        if not any(value is not None for value in reported):
            not_reported += 1
            continue
        tokens_in += usage.tokens_in or 0
        tokens_out += usage.tokens_out or 0
        cache_read_tokens += usage.cache_read_tokens or 0
        complete = all(value is not None for value in reported)
        zero_tokens = not any(reported)
        if usage.cost_status in ("unresolved", "unavailable"):
            unpriced += 1
        elif usage.cost_status == "not-reported":
            not_reported += 1
        elif usage.estimated_cost is None:
            if zero_tokens and complete:
                # All three categories are present and zero: a genuine zero.
                pass
            elif zero_tokens:
                # Some categories are missing, so the zeros that remain are not
                # known zero usage; the stage cannot be a genuine-zero basis.
                not_reported += 1
            else:
                # Real usage with no cost figure cannot be priced.
                unpriced += 1
        elif not complete:
            # The cost is known but a token category is missing: the cost is
            # priced and the usage record is still incomplete.
            priced_subtotal += usage.estimated_cost
            not_reported += 1
        else:
            priced_subtotal += usage.estimated_cost
    return CostSummary(
        tokens_in=tokens_in,
        tokens_out=tokens_out,
        cache_read_tokens=cache_read_tokens,
        priced_subtotal=priced_subtotal,
        unpriced_stage_count=unpriced,
        not_reported_stage_count=not_reported,
        present_as_zero=(
            stage_count > 0
            and not unpriced
            and not not_reported
            and priced_subtotal == 0
        ),
    )


def stale_status_decision(
    ledger_in_flight: bool,
    live_child: bool,
    progress_after_marker: bool,
    terminal_result: bool,
) -> str:
    """Return ``wait|reconcile-once|process-result`` for an idle marker.

    * A terminal result is processed; the marker is not an interruption.
    * A ledger that records the stage in flight with a live child means the idle
      marker is stale: the orchestrator records it and waits. Newer progress
      (``progress_after_marker``) corroborates the live child, but the in-flight
      ledger already contradicts the marker, so waiting does not depend on it.
      Nothing is re-dispatched, cancelled, or duplicated.
    * An in-flight stage with no live child and no terminal result reconciles
      once from the ledger before any re-dispatch.
    * A marker that names no in-flight stage interrupts nothing, so the
      orchestrator records the observation and waits.
    """

    if terminal_result:
        return "process-result"
    # A live child is not interrupted when it produced progress after the marker
    # or when the in-flight ledger contradicts the marker on its own.
    if live_child and (progress_after_marker or ledger_in_flight):
        return "wait"
    if ledger_in_flight:
        return "reconcile-once"
    return "wait"
