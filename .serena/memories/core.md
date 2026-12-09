# Project map
- `core/`: client-neutral controller contract, state schema, phase protocol, and markdown plan-authoring reference.
- `adapters/`: remaining client-specific authoring/configuration surfaces.
- Native OpenCode `opsx-orchestrator` is the sole model-level execution authority; no compile or supervisor step is needed.
- `plugins/opsx-controller/` and `skills/opsx-controller/`: distribution surfaces.
- OpenSpec changes live under `openspec/changes/`; plans under `openspec/plans/`.
- Read `AGENTS.md` for repository validation and deployment guidance.
