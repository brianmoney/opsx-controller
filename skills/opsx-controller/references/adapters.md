# Adapter and execution model

The native OpenCode `opsx-orchestrator` is the sole execution authority and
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

OpenCode executes. Claude Code and Codex CLI are authoring only; DSH is
authoring only and unsupported for execution. The support matrix, installed
surfaces, and execution status for each adapter are in `docs/adapters.md`.

## Model configuration and installs

Model configuration is described in `docs/adapters.md` ("Model configuration and
observability"):
the user file `~/.config/opsx-controller/models.toml`, the repository-local
`<repo>/.opsx-plan/models.toml`, and the precedence ladder. The installer's
retained inventory, attribution, `--verify` contract, and upgrade cleanup note
are in the same document's "Install" section.
