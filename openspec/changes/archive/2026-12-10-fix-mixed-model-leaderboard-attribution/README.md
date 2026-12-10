# fix-mixed-model-leaderboard-attribution

The leaderboard construction in lib/metrics/aggregator.py overwrites per-change implementer models with the last record, losing attribution when escalation changes the model mid-run.

## Archive disposition: moot (2026-12-10)

Archived without implementation, with `--skip-specs`, so no spec delta is applied.
No task was started; the change was never dispatched through a plan run.

Both premises this change was written against have since been retired:

1. **The named command surface is gone.** The proposal and spec describe
   `opsx-plan report` reading telemetry. That command and
   `lib/orchestrator/report.py` were deleted by
   `2026-12-09-retire-legacy-execution-and-supervision-runtime` (archive commit
   `f9424a9`). `lib/metrics` survives only as offline aggregation with no
   command surface. The leaderboard contract itself is still live, but it lives
   in `openspec/specs/plan-run-observability/spec.md` ("Model-combination
   leaderboard groups by stage role"), not in a `mixed-model-leaderboard`
   capability.
2. **The motivating scenario is retired.** `openspec/specs/implementer-model-escalation/spec.md`
   now states that the capability "is retired and imposes no obligation": there
   is no review-failure escalation threshold and no escalation model swap at
   dispatch. The proposal's headline case (rounds 1-2 on a base model, round 3+
   on an escalation model) no longer occurs.

The change was already carried as a known follow-up by
`openspec/plans/agent-first-architecture-overhaul-plan.md` ("not archived, may
reference retired CLI commands, and is not evidence of a live requirement"), and
touching it was an explicit non-goal of that plan. Archiving as moot closes the
follow-up rather than repairing a change whose premise no longer exists.

Residual observation, deliberately not fixed here: `_build_leaderboard` still
assigns `impl_model = mk` per record, so a change with implement records under
two different models is attributed to the last model. If that behaviour ever
matters again, it should be raised as a fresh change against the live
`plan-run-observability` requirements.
