## Why

Autopilot cannot distinguish environment failures that an operator must fix
from transient ones, so it signals every environment-class failure with exit 2.
The shipped systemd unit uses `Restart=on-failure`, so systemd restarts the unit
every 30 seconds until `StartLimitBurst` trips.

The 2026-10-06 incident showed the cost: a single preflight refusal (a dirty
tracked worktree) produced five restarts in three minutes, tripped the start
limit, and left the unit `failed` for roughly ten hours with no further signal.
The dirty tree is identical on every restart, so every retry was wasted.

The current preflight paths are also silent: `cmd_autopilot` returns 2 for a
dirty tracked tree, an unresolvable plan, or a missing `opsx-plan` executable
without appending an escalation digest or event, so only the first engine
attempt ever notifies and the later preflight failures notify nobody.

## What

- Classify environment failures as deterministic (dirty tracked worktree,
  unresolvable plan or executable, engine fail-fast refusals that require an
  operator) or transient (execution-lock contention, unclassified engine
  exit 2).
- On a deterministic failure, write a durable pause marker
  `.opsx-plan/autopilot-paused.json`, append exactly one escalation digest and
  event, and exit 0 so `Restart=on-failure` leaves the unit down.
- Honor the pause marker at the top of every autopilot entry point (including
  `--once` and an explicit `systemctl --user start`), so a paused unit no-ops
  with exit 0 until an operator resumes.
- Add `opsx-plan autopilot status` and `opsx-plan autopilot resume`; `resume`
  re-runs preflight and clears the marker only when the environment is clean.
- Keep transient environment failures on exit 2 so systemd still retries them.
- Update the unit template comments and operator documentation to describe the
  split. `Restart=on-failure` and the StartLimit bounds stay unchanged.

## Impact

- `lib/orchestrator/cmd_autopilot.py` — failure classification, pause-marker
  lifecycle, status/resume entry points, preflight escalation.
- `orchestrator/opsx-plan.py` — `autopilot` action dispatch and parser.
- `systemd/opsx-autopilot.service.in` — comment block (service behavior
  unchanged; the unit remains installed-but-disabled data).
- `tests/orchestrator/test_cmd_autopilot.py`, plus
  `tests/orchestrator/test_cmd_autopilot_install.py` if it pins template text.
- `docs/opsx-autopilot-runbook.md`, `docs/opsx-plan-operator-workflow.md`,
  `orchestrator/README.md`, `skills/opsx-plan-ops/SKILL.md`.
