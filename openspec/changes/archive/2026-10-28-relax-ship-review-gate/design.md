# Design: relax-ship-review-gate

## Context

- `/opsx-ship` is a conductor-only interactive command: the canonical body lives
  in `core/commands/opsx-ship.md`, is rendered into the four committed command
  surfaces, and is mirrored by hand into
  `adapters/opencode/agents/opsx-ship.md`.
- Before this change, the `## Gates (fail closed)` and `## Bounded review loop`
  sections forced a corrective implement → verify → fresh-review round for
  every `critical`, `warning`, or `note` finding. Each such round consumed one
  unit of the in-memory retry budget, so a sound change could exhaust the budget
  on advisory findings alone.
- The deterministic planner already encodes the desired policy: its
  `skip_warning` / `skip_suggestion` gate treats only `critical` findings as
  blocking, with warning and suggestion opt-outs. The interactive conductor had
  no equivalent latitude.
- The conductor holds no edit or shell capability, owns no durable state, and
  ends with an in-memory delegation ledger (`## Final report`) that is the only
  place run-level notes can be recorded.

## Goals / Non-Goals

**Goals:**

- Align the interactive `/opsx-ship` archive gate with the deterministic
  planner's critical-only policy while leaving the conductor's discretion
  intact.
- Make advisory findings visible without making them blocking, by recording
  them as notes in the final delegation ledger.
- Keep every committed surface and the hand-authored OpenCode agent in sync
  with the canonical contract.

**Non-Goals:**

- No change to `opsx-plan`, `opsx-run`, or plan-manifest behavior. The plan
  orchestration paths keep their strict default and the existing
  `--skip-warning` / `--skip-suggestion` opt-outs.
- No change to the reviewer worker contract: the reviewer still emits
  `critical` / `warning` / `note` findings and a `verdict`, unchanged.
- No telemetry, durable state, or state-schema change.
- No durable retry budget; the budget remains conductor-local and in-memory.
- No new command, flag, or input directive.

## Decisions

### D1. Archive is gated on `critical == 0`

The gate becomes: archive when the fresh review reports zero `critical`
findings and every other gate passes. `warning` and `note` findings are
advisory and never block archive on their own. This mirrors the deterministic
`skip_warning` / `skip_suggestion` policy exactly, so the two controller paths
agree on what "blocking" means.

Alternatives rejected: a per-severity allowlist or a `--skip-*` style flag on
the interactive command (the conductor has no shell and no flag surface, and it
would duplicate the planner's opt-outs); keeping the strict gate and only
softening the messaging (leaves the forced-round behavior unchanged).

### D2. A `fail` verdict with only advisory findings is advisory

If the reviewer returns `verdict: fail` but its only findings are `warning` or
`note`, the conductor treats the verdict as advisory. The gate keys off finding
severity, not the raw verdict, so a strict reviewer cannot stall an otherwise
sound change.

Alternatives rejected: changing the reviewer's verdict semantics. That would
desynchronize the deterministic planner, which still derives blocking behavior
from finding severities and would then disagree with the reviewer's own
contract; it also expands the change beyond the conductor.

### D3. The conductor may spend at most one retry unit per material advisory finding

The conductor *may*, at its discretion, dispatch one corrective round for an
advisory finding it judges material, bounded by the existing retry budget and
its normal `retry_count < retry_limit` accounting. It is never *required* to.
This preserves the escape hatch for a genuinely important warning without
restoring the forced-round behavior.

Alternatives rejected: a separate advisory budget (adds a second counter and
complicates the exhaustion report); forbidding advisory rounds entirely (removes
useful discretion for material findings).

### D4. Advisory findings are recorded as ledger notes, not in state or the commit message

When the run archives despite advisory findings, the final delegation ledger
lists those `warning` and `note` findings as the run's notes. This is the only
durable-ish record in this path.

Alternatives rejected: persisting notes in orchestrator state (this command owns
no state, and adding state would cross into `opsx-plan` scope); putting notes in
the archive commit message (the archive message is contract-fixed and shared
with the deterministic archiver).

### D5. Canonical body regenerated; hand-authored OpenCode agent mirrored

The contract edit is made once in `core/commands/opsx-ship.md`, then the four
committed command surfaces and the Codex plugin bundle are regenerated with
`scripts/generate-phase-agents.py`. The OpenCode conductor agent is not rendered
from a template in this path, so its body is mirrored by hand to match.
`scripts/generate-phase-agents.py --check` is the drift guard.

## Risks / Trade-offs

- **Advisory findings can be archived without correction.** A real but
  non-critical defect may ship. Mitigation: advisory findings are surfaced in
  the final delegation ledger as the run's notes, and the conductor retains
  discretion to spend a corrective round on a material one.
- **Conductor drift between canonical body and the hand-mirrored OpenCode
  agent.** Mitigation: the surface tests assert the critical-only gate and the
  advisory ledger on every committed surface, and the generator `--check`
  catches template drift.
- **The installed copy under `~/.config/opencode` only changes after the
  maintainer reruns `install.sh`.** The repo can look correct while the local
  runtime still enforces the old strict gate until redeployed.
