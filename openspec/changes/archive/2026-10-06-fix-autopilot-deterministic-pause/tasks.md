## 1. Classification and pause marker

- [x] 1.1 In `lib/orchestrator/cmd_autopilot.py`, add the pause-marker path
  constant (`.opsx-plan/autopilot-paused.json`) and load/write/clear helpers
  modeled on `_load_ap_state`/`_save_ap_state` (atomic tmp, fsync, os.replace).
- [x] 1.2 Add an environment classifier that maps preflight surfaces and
  captured engine error text to `deterministic` or `transient` per design D1,
  exposing the matched reason for the escalation digest.
- [x] 1.3 At the top of `cmd_autopilot` (before plan resolution), honor an
  existing pause marker: append one `paused` event to
  `.opsx-plan/autopilot-events.jsonl` and return 0. `--once` and explicit
  `systemctl --user start` must both no-op this way.
- [x] 1.4 Route deterministic preflight failures (dirty tracked tree,
  unresolvable plan, missing executable) through `_escalate` and the marker,
  then return 0. Transient failures keep returning 2.
- [x] 1.5 In the run loop, when the engine exits 2, classify the captured
  output: deterministic causes pause (marker, one escalation, return 0);
  transient keeps the existing escalation and return 2.
- [x] 1.6 Ensure the pause transition appends exactly one escalation digest and
  sends at most one ntfy push; later starts while paused append only events.

## 2. Status and resume commands

- [x] 2.1 Add `status` and `resume` to the `autopilot` action parser and
  dispatch in `orchestrator/opsx-plan.py` (choices beside `run`/`install`).
- [x] 2.2 Implement `status` (read-only pause state plus plan/change status)
  and `resume` (re-run deterministic preflight; clear the marker and exit 0 on
  success; report the failing check and exit 2 otherwise) in
  `lib/orchestrator/cmd_autopilot.py`.

## 3. Unit template and documentation

- [x] 3.1 Update the comment block in `systemd/opsx-autopilot.service.in` to
  describe deterministic-pause versus transient-retry; do not change
  `Restart=` or `StartLimit*`.
- [x] 3.2 Update `docs/opsx-autopilot-runbook.md` (environment escalation and
  troubleshooting sections), `docs/opsx-plan-operator-workflow.md` (autopilot
  recovery), `orchestrator/README.md`, and `skills/opsx-plan-ops/SKILL.md`.

## 4. Tests and validation

- [x] 4.1 Extend `tests/orchestrator/test_cmd_autopilot.py`: dirty-tree
  preflight pauses once, exits 0, and writes the marker plus one digest; a
  second start no-ops with no new escalation; `resume` refuses while dirty and
  clears after the tree is clean; transient lock/environment failures still
  exit 2; `--once` honors the marker.
- [x] 4.2 Update `tests/orchestrator/test_cmd_autopilot_install.py` if it pins
  the template comment text.
- [x] 4.3 Run `python3 -m unittest discover -t . -s tests`,
  `node tests/opencode/test-opsx-usage-emitter.js`, and
  `openspec validate --all --strict`.
