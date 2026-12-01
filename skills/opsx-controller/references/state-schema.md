# State Schema

Scope: the deterministic controller (`opsx-plan` direct dispatch and
`opsx-run`). This is a compatibility snapshot of the worker-visible per-change
`STATE_FILE`, not full plan state and not the model-level orchestrator's run
record. The plan-level state file (`.opsx-plan/<plan-name>.state.json`) is
separate. The canonical full schema lives in the source repository at
`core/state-schema.md`; that is a docs path in the source repo, not a path
relative to an installed skill.

Adapters should persist one per-change state file that survives interrupted
runs.

Recommended minimum fields:

- `version`
- `change`
- `schema`
- `status`
- `phase`
- `round`
- `max_rounds`
- `no_progress_streak`
- `latest_fix_prompt`
- `last_result`
- `task_counts`
- `tracked_change_files`
- `context_cache`
- `last_review`
- `archive`
- `history`

Field semantics in deterministic controller rounds:

- `max_rounds` is enforced: exhausting the implement-review round budget fails
  the change.
- `no_progress_streak` counts consecutive no-progress implementation rounds and
  is checked against the run's configured `no_progress_limit` (default `2`).
- `context_cache` is initialized as a signature-bound, non-authoritative
  optimization that reuses background context across controller rounds. It only
  reduces repeated setup reads and is never authority for live status, review,
  or archive.

Resume requirements:

- reuse valid cached background context when signatures still match
- rebuild cached context when tracked prompts or artifacts change
- preserve a deduplicated change-owned file inventory for archive scope decisions
- trust a completed state only when archive metadata still matches the working
  tree
- resume blocked implement or archive runs without losing the latest fix prompt

## Model-level `opsx-orchestrator`

The model-level OpenCode orchestrator (a markdown plan, or one already-authored
change via `START_CHANGE`/`CHANGE` with no `PLAN` and no compiled manifest) does
not use a per-change `STATE_FILE` or these fields, and has no numeric corrective
or dispatch cap. It converges by stable blocker identity: after a scoped fix it
continues only while each round proves a proper-subset shrink with closure
evidence, and an empty accepted set archives. Its run checkpoint, decisions,
and evidence ledger are separate from this per-change state.
