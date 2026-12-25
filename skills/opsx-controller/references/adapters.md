# Adapter and execution model

The `opsx-orchestrator` role is the sole execution authority, rendered as the
native OpenCode agent and as the DSH `OPSX Orchestrator` mode preset, and
conducts markdown plans directly. The deterministic `opsx-plan`/`opsx-run`
runtime, TOML compiler/manifests, autopilot/watcher, supervised-service
runtime, controller-round distribution, and DSH dispatch shim are retired. No
compile or supervisor step is needed.

It has two native modes: a named Markdown plan conducted change by change, and
an already-authored standalone change selected with `START_CHANGE: <slug>` (or
`CHANGE` with no `PLAN`). Supplying `PLAN` with `START_CHANGE`, or selecting
more than one slug, fails closed before any worker starts.

Use `core/plan-authoring.md` for the shared markdown plan guidance. Per-change
propose/apply/archive/verify remain upstream OpenSpec operations.

## Adapter boundary

OpenCode and DSH execute through `opsx-orchestrator`: OpenCode uses its native
agent, and DSH selects the generated `OPSX Orchestrator` mode preset after the
installer activates its `opsx-modes/` bundle in a selected DSH profile, or
after manual activation in DSH. DSH also installs `/opsx-plan`,
`/opsx-controller`, and the model-invocable `opsx-subagent-orchestration` skill;
the last governs the orchestrator's authorized sub-agent route selection and
performance reporting. Claude Code and Codex CLI are authoring only. The support
matrix, installed surfaces, activation command and defaults, and execution
status for each adapter are in `docs/adapters.md`.

## Model configuration and installs

Model configuration is described in `docs/adapters.md` ("Model configuration and
observability"):
the user file `~/.config/opsx-controller/models.toml`, the repository-local
`<repo>/.opsx-plan/models.toml`, and the precedence ladder. The installer's
retained inventory, attribution, `--verify` contract, and upgrade cleanup note
are in the same document's "Install" section.
