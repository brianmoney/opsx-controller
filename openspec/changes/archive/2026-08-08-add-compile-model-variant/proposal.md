## Why

`controller_variant` already resolves through the model resolver and `opsx-plan
models env` already exports `OPSX_CONTROLLER_VARIANT`, but nothing consumes it:
`opsx-plan compile` invokes `opencode run --model <model>` directly (no agent
file), so the controller model always runs at its provider-default reasoning
effort. Operators who pin variants for the implementer/reviewer/archiver agents
cannot do the same for compilation, even though compile is one of the most
reasoning-sensitive stages (it must emit a well-formed manifest DAG).

## What Changes

- `opsx-plan compile` resolves the `controller` role's variant alongside its
  model and passes it to the OpenCode compile client via `opencode run
  --variant <variant>` when a variant is resolved.
- When no controller variant is resolved, compile omits the flag entirely so
  the client's built-in default applies (no behavior change for operators who
  never configured `controller_variant`).
- Claude Code compilation ignores variants: the Claude CLI has no
  reasoning-variant flag, so `controller_variant` has no effect for
  `--adapter claude-code` (documented, not an error).

## Capabilities

### New Capabilities
<!-- none -->

### Modified Capabilities

- `adapter-aware-plan-compilation`: compile now resolves the controller role's
  reasoning variant and passes it to the OpenCode compile client; omission
  semantics when unresolved, and Claude Code's no-op behavior, become specified
  behavior.

## Impact

- Code: `lib/orchestrator/compiler.py` (model/variant resolution for compile,
  OpenCode argv construction), `orchestrator/opsx-plan.py` (`cmd_compile` call
  site and log line).
- Tests: `tests/orchestrator/test_compiler.py` (variant passthrough, omission
  when unresolved, Claude Code unaffected).
- Docs: `models.example.toml` comments mention compile honoring
  `controller_variant`; orchestrator/compile-facing docs updated where they
  describe the compile invocation.
- No config-file format changes: `controller_variant` keys already resolve
  through the existing resolver precedence ladder.
