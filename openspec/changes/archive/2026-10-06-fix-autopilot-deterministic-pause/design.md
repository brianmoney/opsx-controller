## Context

`cmd_autopilot` has exactly two exit codes today: 0 for human-attention
escalations and plan completion, and 2 for environment failures and uncaught
`PlanError`s. The systemd unit retries only non-zero exits, so every
deterministic environment failure restart-loops until `StartLimitBurst` trips.

## Decisions

### D1: Classify by failure surface, default to transient

| Failure surface | Class |
| --- | --- |
| Tracked worktree dirty (autopilot preflight or engine refusal) | deterministic |
| Plan resolution failure or missing `opsx-plan` executable | deterministic |
| Engine refusal whose reported reason names a dirty tree or uncommitted archive changes | deterministic |
| Execution lock held by another live process | transient |
| Any other engine exit 2 | transient |

Only known deterministic markers pause. Anything unclassified keeps today's
exit-2 retry behavior, so the change fails open toward retry rather than
silently parking a run that might recover. Marker matching reuses the error
lines autopilot already captures for the escalation digest.

### D2: Exit 0 on pause rather than `RestartPreventExitStatus=2`

`RestartPreventExitStatus=2` was rejected because 2 is shared with transient
environment failures, which must still be retried by systemd. Writing the pause
marker and exiting 0 leaves the unit down under the existing
`Restart=on-failure` without changing the unit's retry contract.

### D3: The pause marker is the durable state

`.opsx-plan/autopilot-paused.json` is written atomically (tmp + fsync +
`os.replace`, reusing the `_load_ap_state`/`_save_ap_state` pattern) with keys
`class`, `reason`, `created_at`, and `suggested_action`. `.opsx-plan/` is
already gitignored and is explicitly ignored by
`groundtruth.tracked_tree_clean`, so the marker cannot dirty the tree it
reports.

Every autopilot entry reads the marker before resolving the plan:

- marker present — append one `paused` event, exit 0, no new escalation and no
  notification spam;
- marker absent — normal operation.

### D4: Resume re-validates before clearing

`opsx-plan autopilot resume` re-runs the deterministic preflight checks. It
clears the marker and exits 0 only when they pass; otherwise it reports the
still-failing check and exits 2. `opsx-plan autopilot status` is read-only and
prints pause state (class, reason, timestamp, suggested action) plus plan and
change status.

### D5: One escalation per pause transition

The transition into paused writes the marker, appends one digest to
`.opsx-plan/escalations.jsonl`, and sends at most one ntfy push. Later starts
while paused append only an event to `.opsx-plan/autopilot-events.jsonl`. The
existing `_escalate` notification dedup remains as a second guard.

## Risks

- The pause check runs before plan resolution so that a malformed plan cannot
  prevent `resume` and `status` from working.
- `--once` honors the marker too; operators debugging an environment failure
  can still run the engine directly with `opsx-plan run` or clear the pause
  with `resume`.
- Autopilot's preflight currently runs before any event log is created; the new
  code must initialize the events path before writing the pause event.
