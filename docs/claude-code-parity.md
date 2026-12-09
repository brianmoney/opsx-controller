# Claude Code adapter status

The former deterministic `opsx-plan`/`opsx-run` compilation and execution path
has been retired. TOML manifests, shared runtime installation, and adapter
plan-run parity are no longer supported. There is one execution authority:
model-level conduction by the native OpenCode `opsx-orchestrator`; no compile or
supervisor step is needed.

The remaining Claude Code adapter materials are authoring/configuration
surfaces, not a plan execution engine. Per-change OpenSpec propose, apply,
archive, and verify remain upstream operations.
