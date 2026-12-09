## Why

The orchestrator retained a legacy single-command drive path — `drive_change()`,
an `invoke` fallback command, and a `max_attempts` retry key — that predates the
direct-dispatch execution model. A manifest missing any direct stage invoke
silently fell back to nested `/opsx-drive` instead of failing closed, and the
`codex-cli` adapter default pointed plan runs at the removed `/opsx-drive`
surface. Keeping two execution models means a misconfigured plan hides behind a
deprecated path instead of reporting the keys it needs.

## What Changes

- Remove `drive_change()`, the `drive` stage branch in the orchestrator's run
  loop, and the `invoke` and `max_attempts` configuration keys.
- When any of `implement_invoke`, `review_invoke`, or `archive_invoke` is
  missing, fail closed with an error naming all three required keys instead of
  falling back to legacy drive mode.
- **BREAKING**: drop the `invoke` fallback from every `ADAPTER_DEFAULTS` entry,
  retiring the `codex-cli` `$opsx-drive` default so Codex manifests fail closed
  with the new guidance.
- Update `lib/orchestrator/compiler.py` schema guidance and
  `orchestrator/samples/sample-plan.toml` to the reduced direct-dispatch key
  set.
- Update the `invoke`/`max_attempts` fixtures in the orchestrator tests, remove
  legacy-drive-mode behavior tests, and add a test for the fail-closed
  non-direct-mode error.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `plan-driven-opencode-execution`: The direct-dispatch requirement rejects a
  plan before dispatch when any stage invoke is missing and names all three
  required keys; the requirement that a partial configuration falls back to the
  nested controller is replaced by the fail-closed scenario.
- `plan-driven-claude-code-execution`: The `claude-code` adapter defaults no
  longer provide the legacy `invoke` fallback, so a plan supplying `invoke`
  without a complete set of direct stage invokes fails closed.
- `adapter-aware-plan-compilation`: Generated manifest guidance documents only
  the three direct stage invoke keys and neither `invoke` nor `max_attempts`.
- `codex-cli-adapter`: The adapter defines no legacy `invoke` or `max_attempts`
  plan default; a Codex plan missing direct stage invokes fails closed with
  guidance naming all three required keys.

## Impact

- `orchestrator/opsx-plan.py`, `lib/orchestrator/base.py`,
  `lib/orchestrator/planref.py`, `lib/orchestrator/compiler.py`, and
  `orchestrator/samples/sample-plan.toml`.
- Tests: `tests/orchestrator/test_opsx_plan.py`,
  `tests/orchestrator/test_compiler.py`, `tests/orchestrator/test_logs.py`,
  `tests/orchestrator/test_telemetry.py`.
- No change to the strict review gate, `opsx-run` behavior, the worker agents,
  or the removed legacy command surfaces handled by
  `remove-legacy-command-surfaces`.
