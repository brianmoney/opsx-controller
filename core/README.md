# opsx-controller core

Client-neutral contracts and plan-authoring guidance for model-level OpenSpec
conduction. The `opsx-orchestrator` role is the sole execution authority,
rendered as the native OpenCode agent and as the DSH `OPSX Orchestrator` mode
preset; deterministic runtime, TOML compile/manifest tooling, controller-round
distribution, watcher, and supervisor runtime are retired. No compile or
supervisor step is needed.

- `plan-authoring.md`: reference for markdown implementation plans
- `phase-protocol.md`: native implement, review, archive, evidence, and convergence contracts
- `phase-agents/`: canonical native role bodies rendered to OpenCode agents and DSH mode presets

Per-change propose/apply/archive/verify remains upstream OpenSpec work.
OpenCode and DSH execute through `opsx-orchestrator`; Claude Code and Codex CLI
remain authoring-only surfaces.
