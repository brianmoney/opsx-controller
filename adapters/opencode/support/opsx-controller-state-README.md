# opsx-controller support (OpenCode)

`opsx-orchestrator` is the sole plan-level execution authority. It conducts a
named Markdown plan change by change, or drives one already-authored change, and
delegates authoring, implementation, review, archive, and auditing to the native
worker agents. Upstream OpenSpec owns the per-change artifacts and the propose,
apply, archive, and verify workflow; the controller's `opsx-archiver` executes
the archive move and spec sync.

Plans follow `core/plan-authoring.md` and are validated read-only with
`opsx-validate`. There is no compiler, TOML manifest, watcher, supervisor, or
per-change controller state.

## Installed surface

- Eight native agents: `opsx-orchestrator`, `opsx-change-writer`,
  `opsx-implementer`, `opsx-review`, `opsx-archiver`,
  `opsx-integration-auditor`, `opsx-repo-hygiene`, and
  `opsx-split-materializer`.
- The `/opsx-plan` authoring command and the `opsx-controller` skill.
- The shared validator pair: `opsx-validate` and `plan_validator.py`.
- This support README and `plan-authoring.md`.

## Modes

- **Named plan** — `PLAN: <path>`, with optional `ACCEPTANCE`, `HUMAN_GATES`,
  `MODE`, `BASE`, and `BUDGET` fields. The authoring surfaces default to
  `docs/plans/`.
- **Standalone change** — `START_CHANGE: <slug>`, or `CHANGE: <slug>` with no
  `PLAN`. The change must already be authored through upstream OpenSpec; the
  orchestrator does not author it.

Supplying `PLAN` with `START_CHANGE`, both standalone selectors at once, or more
than one selected slug fails closed before any worker starts.

## Run state and evidence

A run's ledger lives under `.opsx-run/<UTC-timestamp>-<plan-or-change-slug>/`
with `checkpoint.md` (current fields, replaced in full) and `events.jsonl`
(append-only). It is ignored run state and must never be committed. Archive is a
freeze: a defect found afterwards is a carry-forward item, never a reopened
archived change.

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
