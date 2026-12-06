"""Foundational orchestrator primitives: logging, timestamps, plan status.

Zero dependencies on any other orchestrator module — everything else may
import this one.
"""
from __future__ import annotations

import re
import sys
from datetime import datetime, timezone
from pathlib import Path

DONE = "done"
PENDING = "pending"
RUNNING = "running"
FAILED = "failed"
SKIPPED = "skipped"

ARCHIVE_DIR_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-")
TASK_RE = re.compile(r"^- \[(?P<done>[ xX])\]\s+")
# A task line whose text ends with "(manual)" (case-insensitive, trailing
# whitespace tolerated) is an operator-only manual task. Every consumer
# classifies tasks with this same marker so implement, review, and archive
# gates treat a task identically.
MANUAL_TASK_RE = re.compile(r"\(manual\)\s*$", re.IGNORECASE)


def classify_task_line(line: str) -> str:
    """Classify a raw tasks-file line as ``manual`` or ``automatable``.

    Callers must only pass lines already matched by ``TASK_RE``; the marker
    is detected on the raw line so wrapped task text still classifies.
    """
    return "manual" if MANUAL_TASK_RE.search(line) else "automatable"

ADAPTER_CLIENTS = {
    "opencode": "opencode",
    "claude-code": "claude",
    "codex-cli": "codex",
    "dsh": "dsh",
}

# Populated by the entrypoint's `_ensure_runtime_modules()` immediately after
# `lib.orchestrator` becomes importable. That function runs before the
# package exists on sys.path, so it cannot set this attribute directly at
# computation time — it assigns here right after the import succeeds. Empty
# until then; nothing in this package reads it at import time.
_RUNTIME_ROOTS: tuple[Path, ...] = ()

# Adapter defaults. Both fields accept a {change} placeholder and may be
# overridden in the [plan] table. Verify the invoke command for your client
# version before an unattended run.
ADAPTER_DEFAULTS = {
    "opencode": {
        "state_file": ".opencode/opsx-controller/{change}.json",
        "implement_invoke": (
            'opencode run --agent opsx-implementer --model "$OPSX_IMPLEMENTER_MODEL" '
            '--variant "$OPSX_IMPLEMENTER_VARIANT"'
        ),
        "review_invoke": (
            'opencode run --agent opsx-reviewer --model "$OPSX_REVIEWER_MODEL" '
            '--variant "$OPSX_REVIEWER_VARIANT"'
        ),
        "archive_invoke": (
            'opencode run --agent opsx-archiver --model "$OPSX_ARCHIVER_MODEL" '
            '--variant "$OPSX_ARCHIVER_VARIANT"'
        ),
        # Supervised-only stages. OpenCode is the first adapter to support the
        # acceptance stage; an adapter without these defaults fails closed at
        # dispatch rather than silently skipping acceptance.
        "acceptance_invoke": (
            'opencode run --agent opsx-acceptance-reviewer '
            '--model "$OPSX_ACCEPTANCE_REVIEWER_MODEL" '
            '--variant "$OPSX_ACCEPTANCE_REVIEWER_VARIANT"'
        ),
        "fix_invoke": (
            'opencode run --agent opsx-fixer --model "$OPSX_FIXER_MODEL" '
            '--variant "$OPSX_FIXER_VARIANT"'
        ),
        "verify_invoke": (
            'opencode run --agent opsx-verifier --model "$OPSX_VERIFIER_MODEL" '
            '--variant "$OPSX_VERIFIER_VARIANT"'
        ),
    },
    "claude-code": {
        "state_file": ".claude/opsx-controller/{change}.json",
        "implement_invoke": (
            'claude -p --agent opsx-implementer --model "$OPSX_IMPLEMENTER_MODEL" '
            "--permission-mode bypassPermissions --output-format json"
        ),
        "review_invoke": (
            'claude -p --agent opsx-reviewer --model "$OPSX_REVIEWER_MODEL" '
            "--permission-mode bypassPermissions --output-format json"
        ),
        "archive_invoke": (
            'claude -p --agent opsx-archiver --model "$OPSX_ARCHIVER_MODEL" '
            "--permission-mode bypassPermissions --output-format json"
        ),
    },
    "codex-cli": {
        "state_file": ".opsx-controller/{change}.json",
    },
    "dsh": {
        "state_file": ".opsx-controller/{change}.json",
        "implement_invoke": "opsx-dsh-worker --role implementer",
        "review_invoke": "opsx-dsh-worker --role reviewer",
        "archive_invoke": "opsx-dsh-worker --role archiver",
    },
}


# ---------------------------------------------------------------------------
# Worker failure markers.
#
# A worker transcript that ends before its final JSON object is classified by
# these tables. They are defined here, once, because the stage parser
# (orchestrator/opsx-plan.py) and the autopilot wrapper
# (lib/orchestrator/cmd_autopilot.py) must agree about what a denial looks
# like; two copies drifted apart in the past.
#
# Each entry is a ``(marker, source)`` pair. ``source`` records where the
# wording is attested from and is one of ``MARKER_SOURCES``:
#
#   deny          OpenCode's deny path: a configured permission rule forbids
#                 the call before it runs.
#   ask           OpenCode's ask path: an unattended run cannot answer the
#                 permission prompt and auto-rejects it.
#   provider-log  A provider error body attested in recorded stage logs under
#                 .opsx-plan/logs/, not in the OpenCode binary.
#   alias         Retained wording that no recorded transcript attests. It is
#                 labelled here so it can never be mistaken for observed
#                 OpenCode or provider output.
# ---------------------------------------------------------------------------
MARKER_SOURCE_DENY = "deny"
MARKER_SOURCE_ASK = "ask"
MARKER_SOURCE_PROVIDER_LOG = "provider-log"
MARKER_SOURCE_ALIAS = "alias"

MARKER_SOURCES: tuple[str, ...] = (
    MARKER_SOURCE_DENY,
    MARKER_SOURCE_ASK,
    MARKER_SOURCE_PROVIDER_LOG,
    MARKER_SOURCE_ALIAS,
)

PERMISSION_REJECTION_MARKER_ATTRIBUTIONS: tuple[tuple[str, str], ...] = (
    # OpenCode ask path.
    ("permission requested", MARKER_SOURCE_ASK),
    ("auto-rejecting", MARKER_SOURCE_ASK),
    ("The user rejected permission", MARKER_SOURCE_ASK),
    # OpenCode deny path. OpenCode prefixes the sentence with "Error: " on
    # its own line, so the bare sentence is the stable substring to match.
    (
        "The user has specified a rule which prevents you from using this specific tool call",
        MARKER_SOURCE_DENY,
    ),
)

PROVIDER_FAILURE_MARKER_ATTRIBUTIONS: tuple[tuple[str, str], ...] = (
    # Observed in recorded stage logs as "Error: The usage limit has been
    # reached" (add-supervision-budgets.review.r2.{1,2,3}.log).
    ("The usage limit has been reached", MARKER_SOURCE_PROVIDER_LOG),
    # Retained for backward compatibility. No recorded log contains these as
    # provider output: they appeared only where a worker echoed this table's
    # source text, so they are explicitly labelled non-attested.
    ("Insufficient Balance", MARKER_SOURCE_ALIAS),
    ("insufficient credits", MARKER_SOURCE_ALIAS),
    ("quota exceeded", MARKER_SOURCE_ALIAS),
    ("billing hard limit", MARKER_SOURCE_ALIAS),
)

# Simple marker-only projections for call sites that only iterate strings.
# Every consumer shares these same objects.
PERMISSION_REJECTION_MARKERS: tuple[str, ...] = tuple(
    marker for marker, _source in PERMISSION_REJECTION_MARKER_ATTRIBUTIONS
)
PROVIDER_FAILURE_MARKERS: tuple[str, ...] = tuple(
    marker for marker, _source in PROVIDER_FAILURE_MARKER_ATTRIBUTIONS
)

# Reason prefixes. The stage parser builds its parse-failure reasons from
# these and _is_retriable_invalid_output classifies them back, so retriability
# is decided by an explicit classification rather than by string ordering.
PERMISSION_DENIAL_REASON_PREFIX = "permission denied before JSON output"
PROVIDER_FAILURE_REASON_PREFIX = "provider failure before JSON output"
INVALID_OUTPUT_REASON_PREFIX = "expected a final JSON object line"


class PlanError(Exception):
    pass


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def log(msg: str) -> None:
    print(f"[opsx-plan {datetime.now().strftime('%H:%M:%S')}] {msg}", flush=True)


def ensure_own_root_on_syspath() -> None:
    """Re-add this package's own runtime root to sys.path if missing.

    Mirrors the entrypoint's own startup `sys.path` bootstrap, for modules
    that may be imported and called in isolation (e.g. a stage-recording
    call path) without that bootstrap having already run in-process.
    Unlike the entrypoint, this module's own file location already pins the
    one correct root (`lib/orchestrator/base.py`'s grandparent), so there is
    no candidate list to search.
    """
    root = str(Path(__file__).resolve().parents[2])
    if root not in sys.path:
        sys.path.insert(0, root)
