# opsx-controller support (Codex CLI)

The Codex CLI adapter is **authoring only**. It installs plan-authoring skills,
the shared validator, and support docs, and does not dispatch plan execution.
Plan-level conduction is performed by the native OpenCode `opsx-orchestrator`,
which delegates authoring, implementation, review, archive, and auditing to its
worker agents. Upstream OpenSpec owns the per-change artifacts and the propose,
apply, archive, and verify workflow; the controller's `opsx-archiver` executes
the archive move and spec sync.

Plans follow `core/plan-authoring.md` and are validated read-only with
`opsx-validate`. There is no compiler, TOML manifest, watcher, supervisor, or
per-change controller state, and Codex plan-run is unsupported.

## Installed surface

This file can live in either location:

- project scope: `.codex/opsx-controller/README.md`
- global scope: `~/.codex/opsx-controller/README.md`

Installed artifacts:

- The `opsx-plan` and `opsx-controller` skills under `.agents/skills/`
  (project scope) or `~/.agents/skills/` (global scope).
- The shared validator pair: `opsx-validate` and `plan_validator.py`.
- This support README and `plan-authoring.md`.

## Authoring only

Use the `opsx-plan` skill to author a phased Markdown plan under `docs/plans/`
and run `opsx-validate` over it. To execute a plan, use a client that runs the
native `opsx-orchestrator`; this adapter installs no plan-execution or
worker-dispatch surface.

## Run state and evidence

When a plan is executed under OpenCode, a run's ledger lives under
`.opsx-run/<UTC-timestamp>-<plan-or-change-slug>/` with `checkpoint.md` and
`events.jsonl`. It is ignored run state and must never be committed.

The retired per-change controller state under `.opsx-plan/` is not used; that
directory now holds only optional repository-local model configuration and
residual legacy state.

## Model configuration

Four roles — `controller`, `implementer`, `reviewer`, and `archiver` — resolve
from `~/.config/opsx-controller/models.toml`, then
`<repo>/.opsx-plan/models.toml`, then
`OPSX_<ROLE>_MODEL` / `OPSX_<ROLE>_VARIANT`. Re-run the adapter installer after
changing a model.

## References

- `plan-authoring.md` in this directory.
- `core/plan-authoring.md`, `docs/adapters.md`, and `skills/opsx-controller/` in
  the source repository.

## Operational note

After changing `.codex/` configuration or `.agents/skills/`, restart Codex CLI
so the updated surfaces are loaded.
