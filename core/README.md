# opsx-controller core

Client-neutral contracts and plan-authoring guidance for model-level OpenSpec
conduction. The native OpenCode `opsx-orchestrator` is the sole execution
authority; deterministic runtime, TOML compile/manifest tooling, controller-round
distribution, watcher, and supervisor runtime are retired. No compile or
supervisor step is needed.

- `plan-authoring.md`: reference for markdown implementation plans
- `phase-protocol.md`: native implement, review, archive, evidence, and convergence contracts
- `phase-agents/`: eight canonical native OpenCode role bodies

Per-change propose/apply/archive/verify remains upstream OpenSpec work. The
remaining supported adapters provide authoring/configuration surfaces; execution
is conducted by the native OpenCode orchestrator.
