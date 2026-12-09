"""Pure decision fixture for run mode, stage set, tier, ledger, and denial.

The native orchestrator is a prompt contract: a unit test cannot dispatch
``opsx-orchestrator`` and cannot prove that a live model obeys the prose. This
module models the *normative* decisions about a run's shape rather than about
findings, handoff, or splits, so positive and negative cases are deterministic
and stdlib-only. It performs no I/O, reads no clock, uses no randomness, and
spawns nothing:

* entry mode — a named plan versus a standalone already-authored change, with
  ``authors_change`` false in standalone mode and a fail-closed defect for an
  omitted ``PLAN_PATH``, a literal ``PLAN: none``, both selectors at once, more
  than one standalone slug, or a standalone request to author;
* the ``poc``/``phase`` stage set, the author stage on named plans only, the
  release-only qualification stage and exactly one fresh
  ``opsx-integration-auditor`` dispatch, and no verification-only stage at
  ``poc`` or ``phase``;
* tier precedence — the selected node's ``**Acceptance:**`` override, then the
  explicit invocation value, then the plan frontmatter, then ``poc``, with the
  source recorded;
* a node override applying to that node only and never lowering a mandatory gate
  or a human gate;
* the bounded six-field ledger row, with an extra or missing field refused and
  no record-only writer dispatch;
* the permission-denial rule — one reformulation attempt, then the stage is
  reported unqualified, and a third form is refused.

The tests that use this fixture prove the rules above. They do **not** prove
live model behaviour, prompt efficacy, or that a dispatched session obeys the
prose; that remains a contract regression until a real orchestrator run
exercises it.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Mapping

#: The two accepted entry modes.
MODES = ("named-plan", "standalone")

#: Every acceptance tier the contract names.
TIERS = ("poc", "phase", "release")

#: The provenance vocabulary the orchestrator records for the resolved tier.
TIER_SOURCES = ("node", "invocation", "plan", "default")

#: The ``poc``/``phase`` stage list, in order. Author is dropped for a
#: standalone run; release appends exactly its own two stages.
STAGE_IDS = (
    "resolve",
    "author",
    "validate",
    "implement",
    "review",
    "fix-while-narrowing",
    "archive",
    "handoff-record",
    "record",
)

#: The stage titles the shipped prose uses, keyed by id.
STAGE_TITLES = {
    "resolve": "Resolve",
    "author": "Author",
    "validate": "Validate",
    "implement": "Implement",
    "review": "Review",
    "fix-while-narrowing": "Fix while narrowing",
    "archive": "Archive",
    "handoff-record": "Handoff record",
    "record": "Record",
    "qualification": "Qualification",
    "integration-audit": "Fresh integration audit",
}

#: The worker or role each stage dispatches. A ``poc``/``phase`` run never
#: dispatches the release auditor.
STAGE_OWNERS = {
    "resolve": "scout",
    "author": "opsx-change-writer",
    "validate": "opsx-change-writer",
    "implement": "opsx-implementer",
    "review": "opsx-review",
    "fix-while-narrowing": "opsx-implementer",
    "archive": "opsx-archiver",
    "handoff-record": "opsx-archiver",
    "record": "orchestrator",
    "qualification": "orchestrator",
    "integration-audit": "opsx-integration-auditor",
}

#: The stages only ``release`` adds. ``poc`` and ``phase`` dispatch no auditor
#: and have no verification-only stage.
RELEASE_ONLY_STAGES = ("qualification", "integration-audit")

#: Stage ids a run must never carry. A verification-only dispatch at ``poc`` or
#: ``phase``, and a second matrix/ledger stage, are exactly what this catches.
RETIRED_STAGE_IDS = (
    "verification",
    "verification-only",
    "coverage-matrix",
    "ledger-service",
)


# ---------------------------------------------------------------------------
# Entry mode
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ModeSelection:
    """One resolved entry mode and the defects that make it unusable."""

    mode: str
    change: str
    authors_change: bool
    plan_path: str
    defects: tuple[str, ...] = ()

    @property
    def ok(self) -> bool:
        """True when no input defect was found."""

        return not self.defects


def _unique(items: list[str]) -> tuple[str, ...]:
    return tuple(dict.fromkeys(items))


def select_mode(
    *,
    plan: str = "",
    plan_path: str = "",
    start_change: str = "",
    change: str = "",
    authors_change: bool | None = None,
) -> ModeSelection:
    """Resolve the run's entry mode from the invocation fields.

    Requirement: a standalone run (``START_CHANGE: <slug>``, or ``CHANGE`` with
    no ``PLAN``) consumes an already-authored change and never authors one, and
    a named plan is never treated as standalone.

    ``plan`` is the ``PLAN`` input; ``plan_path`` is the ``PLAN_PATH`` field the
    run records and forwards (the plan path, or exactly ``none``). Fail-closed
    defects:

    * an omitted ``PLAN_PATH`` is a missing input, never standalone;
    * a literal ``PLAN: none`` is a rejected input, never a standalone form;
    * a ``PLAN`` supplied with ``START_CHANGE`` is contradictory;
    * a standalone run is exactly one slug: both selectors, more than one
      ``CHANGE`` id, or no slug at all is an input error;
    * a standalone run that asks to author is refused, and its
      ``authors_change`` is always false.
    """

    plan = (plan or "").strip()
    plan_path = (plan_path or "").strip()
    start = (start_change or "").strip()
    change_ids = tuple(
        item.strip() for item in (change or "").split(",") if item.strip()
    )
    defects: list[str] = []

    if plan_path == "":
        defects.append("plan-path-omitted")
    if plan == "none":
        defects.append("plan-none-is-not-a-standalone-form")

    named_plan = bool(plan) and plan != "none"
    if named_plan:
        mode = "named-plan"
        slug = ",".join(change_ids)
        authors = True
        if start:
            defects.append("plan-with-start-change")
        if plan_path == "none":
            defects.append("named-plan-with-none-plan-path")
        elif plan_path and plan_path != plan:
            defects.append("plan-path-mismatch")
    else:
        mode = "standalone"
        if start and change_ids:
            defects.append("both-standalone-selectors")
        if len(change_ids) > 1:
            defects.append("standalone-selects-more-than-one-change")
        if not start and not change_ids:
            defects.append("standalone-without-slug")
        slug = start or (change_ids[0] if len(change_ids) == 1 else "")
        # A standalone run has no plan section to author from, so it can never
        # author, reconstruct, or infer the change from the selector.
        authors = False
        if plan_path != "none":
            defects.append("standalone-plan-path-not-none")

    if authors_change is True and mode == "standalone":
        defects.append("standalone-cannot-author")

    return ModeSelection(
        mode=mode,
        change=slug,
        authors_change=authors,
        plan_path=plan_path,
        defects=_unique(defects),
    )


# ---------------------------------------------------------------------------
# Stage set
# ---------------------------------------------------------------------------


def stages_for(tier: str, mode: str = "named-plan") -> tuple[str, ...]:
    """Return the ordered stage ids for one tier and entry mode.

    Requirement: ``poc`` and ``phase`` run the same stage set — resolve, author
    on a named plan only, validate, implement, review, fix while narrowing,
    archive, handoff record, record — and ``release`` adds exactly one fresh
    ``opsx-integration-auditor``. No verification-only stage exists at ``poc``
    or ``phase``.
    """

    if tier not in TIERS:
        raise ValueError(f"tier must be one of {TIERS}: {tier!r}")
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}: {mode!r}")

    stages = list(STAGE_IDS)
    if mode == "standalone":
        stages.remove("author")
    if tier == "release":
        stages.extend(RELEASE_ONLY_STAGES)
    return tuple(stages)


def audit_dispatches(tier: str, mode: str = "named-plan") -> tuple[str, ...]:
    """Return the release-audit dispatches for one tier and mode.

    Exactly one at ``release``; none at ``poc`` or ``phase``.
    """

    return tuple(
        STAGE_OWNERS[stage]
        for stage in stages_for(tier, mode)
        if stage == "integration-audit"
    )


def stage_id_for_title(title: str) -> str:
    """Map one prose stage title to its decided stage id.

    Requirement: the shipped numbered stage list and this decision model name the
    same stages in the same order, so a reordered, added, or dropped prose stage
    is a contract drift rather than a cosmetic edit. An unknown title is refused
    instead of being silently skipped.
    """

    for stage_id, stage_title in STAGE_TITLES.items():
        if stage_title == title:
            return stage_id
    raise ValueError(f"unknown prose stage title: {title!r}")


def stage_ids_for_titles(titles: Iterable[str]) -> tuple[str, ...]:
    """Map an ordered prose stage-title list to ordered decided stage ids."""

    return tuple(stage_id_for_title(title) for title in titles)


def stage_owners_for_titles(titles: Iterable[str]) -> tuple[str, ...]:
    """Map an ordered prose stage-title list to its decided stage owners."""

    return tuple(STAGE_OWNERS[stage_id_for_title(title)] for title in titles)


# ---------------------------------------------------------------------------
# Tier resolution
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class TierResolution:
    """The resolved acceptance tier and the source that produced it."""

    tier: str
    source: str


def resolve_tier(
    node_override: str | None = None,
    invocation: str | None = None,
    plan_acceptance: str | None = None,
) -> TierResolution:
    """Resolve the acceptance tier with its recorded source.

    Requirement: the selected node's ``**Acceptance:**`` override, then the
    explicit invocation value, then the plan frontmatter, then ``poc``, with the
    source recorded as ``node``, ``invocation``, ``plan``, or ``default``. An
    invalid value is refused rather than silently coerced.
    """

    for value in (node_override, invocation, plan_acceptance):
        if value not in (None, "") and value not in TIERS:
            raise ValueError(f"acceptance tier must be one of {TIERS}: {value!r}")

    if node_override in TIERS:
        return TierResolution(node_override, "node")
    if invocation in TIERS:
        return TierResolution(invocation, "invocation")
    if plan_acceptance in TIERS:
        return TierResolution(plan_acceptance, "plan")
    return TierResolution("poc", "default")


#: The mandatory gates each tier keeps in force. A lower tier never removes a
#: gate the plan's own tier requires.
GATES_BY_TIER = {
    "poc": (
        "smoke-path",
        "safety",
        "credential-disclosure",
        "truthful-claims",
    ),
    "phase": (
        "smoke-path",
        "safety",
        "credential-disclosure",
        "truthful-claims",
        "phase-success-parameters",
        "phase-gate",
    ),
    "release": (
        "smoke-path",
        "safety",
        "credential-disclosure",
        "truthful-claims",
        "phase-success-parameters",
        "phase-gate",
        "release-qualification",
        "digest-binding",
        "clean-host",
        "rollback-restore",
    ),
}


def gates_for(tier: str) -> frozenset[str]:
    """Return the mandatory gates one tier requires."""

    if tier not in TIERS:
        raise ValueError(f"tier must be one of {TIERS}: {tier!r}")
    return frozenset(GATES_BY_TIER[tier])


@dataclass(frozen=True)
class NodeTier:
    """One node's effective tier, with the plan's gates still in force."""

    node: str
    tier: str
    source: str
    plan_tier: str
    mandatory_gates: frozenset[str]
    human_gate_preserved: bool


def tier_for_node(
    node: str,
    override: str | None = None,
    resolved: str = "poc",
    *,
    plan_tier: str | None = None,
    human_gated: bool = False,
) -> NodeTier:
    """Apply a node ``**Acceptance:**`` override to exactly that node.

    Requirement: a node override applies to one node only and never lowers a
    mandatory gate or a human gate. The mandatory gate set is therefore read
    from the plan's own tier, never from the node's effective tier, and a
    resolved human gate stays in force whatever the tier.
    """

    if resolved not in TIERS:
        raise ValueError(f"resolved tier must be one of {TIERS}: {resolved!r}")
    if override not in (None, "") and override not in TIERS:
        raise ValueError(f"override must be one of {TIERS}: {override!r}")

    plan_acceptance = plan_tier or resolved
    if plan_acceptance not in TIERS:
        raise ValueError(f"plan tier must be one of {TIERS}: {plan_acceptance!r}")

    effective = override if override in TIERS else resolved
    return NodeTier(
        node=node,
        tier=effective,
        source="node" if override in TIERS else "resolved",
        plan_tier=plan_acceptance,
        mandatory_gates=gates_for(plan_acceptance),
        human_gate_preserved=bool(human_gated),
    )


# ---------------------------------------------------------------------------
# Ledger and denial
# ---------------------------------------------------------------------------

#: The bounded six-field ledger row. No seventh field and no second schema.
LEDGER_FIELDS = (
    "change",
    "stage",
    "dispatch",
    "gate result",
    "evidence path",
    "next action",
)

#: A record-only update never earns its own writer dispatch.
RECORD_ONLY_DISPATCH_ALLOWED = False

#: The complete denial decision set, in attempt order.
DENIAL_DECISIONS = ("redispatch-once", "unqualified", "refused")

#: A denied delegate command is the caller's dispatch defect, never a failed
#: gate and never a check result.
DENIAL_IS_A_FAILED_CHECK = False


def record_only_dispatch_allowed() -> bool:
    """Return whether a bookkeeping-only dispatch is permitted. Never."""

    return RECORD_ONLY_DISPATCH_ALLOWED


def ledger_row(
    fields: Mapping[str, str] | None = None,
    **values: str,
) -> dict[str, str]:
    """Return one validated six-field ledger row.

    Requirement: the ledger row is exactly ``change``, ``stage``, ``dispatch``,
    ``gate result``, ``evidence path``, and ``next action``. An extra field or a
    missing field is refused rather than silently dropped, and a record-only
    update is written into the stage reply instead of being dispatched.
    """

    row: dict[str, str] = dict(fields or {})
    row.update(values)
    missing = [name for name in LEDGER_FIELDS if name not in row]
    extra = [name for name in row if name not in LEDGER_FIELDS]
    if missing or extra:
        raise ValueError(
            "ledger row must carry exactly "
            f"{LEDGER_FIELDS}: missing={missing} extra={extra}"
        )
    return {name: row[name] for name in LEDGER_FIELDS}


def denial_decision(attempt: int) -> str:
    """Return the decision after a delegate permission denial.

    Requirement: a denial permits exactly one reformulation attempt, a denial on
    that single re-dispatch is terminal — the stage is reported unqualified, not
    retried — and a third form is refused.
    """

    if not isinstance(attempt, int) or attempt < 1:
        raise ValueError(f"attempt must be a positive integer: {attempt!r}")
    if attempt == 1:
        return "redispatch-once"
    if attempt == 2:
        return "unqualified"
    return "refused"
