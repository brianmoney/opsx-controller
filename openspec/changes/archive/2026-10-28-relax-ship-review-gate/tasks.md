# relax-ship-review-gate Tasks

## 1. Conductor contract

- [x] 1.1 Rewrite the `## Gates (fail closed)` bullet in `core/commands/opsx-ship.md` so only a `critical` finding is blocking, `warning`/`note` findings are advisory, and a `fail` verdict with only advisory findings is treated as advisory.
- [x] 1.2 Update the `## Retry budget` accounting and exhaustion bullets to reference blocking `critical` findings while allowing an advisory corrective round at the conductor's discretion.
- [x] 1.3 Update the `## Bounded review loop` closing paragraph so advisory findings never force another round.
- [x] 1.4 Add the advisory-findings-as-notes entry to the `## Final report` ledger.

## 2. Surfaces

- [x] 2.1 Mirror the canonical body into the hand-authored `adapters/opencode/agents/opsx-ship.md`.
- [x] 2.2 Regenerate the four command surfaces and the Codex plugin bundle, and confirm `scripts/generate-phase-agents.py --check` passes.

## 3. Tests

- [x] 3.1 Extend `tests/adapters/test_ship_command_surfaces.py` with assertions that the canonical body states the critical-only gate and the advisory ledger.
- [x] 3.2 Confirm the OpenCode conductor contract tests still enforce the no-edit/no-shell boundary.

## 4. Validation

- [x] 4.1 Run `python3 -m unittest discover -t . -s tests`.
- [x] 4.2 Run `node tests/opencode/test-opsx-usage-emitter.js`.
- [x] 4.3 Run `openspec validate relax-ship-review-gate --strict`.
