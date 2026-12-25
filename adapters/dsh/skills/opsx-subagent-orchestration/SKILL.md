---
name: opsx-subagent-orchestration
description: Guide DSH OPSX Orchestrator sub-agent route discovery, adaptive provider/model allocation, and performance reporting within the opsx-controller contract.
---

# DSH sub-agent orchestration and performance

Use this skill in the DSH `OPSX Orchestrator` mode before dispatching a worker.
It governs how you choose among authorized DSH sub-agent routes. It never
changes the plan, worker roles, fixed worker presets, human gates, split
authority, the one-writer-per-worktree rule, fresh review, or the required
evidence.

## Model discovery and workload distribution

- Act primarily as an orchestrator and delegate substantive work whenever
  practical.
- At session startup or when this skill loads, call `list_subagent_models` when
  more than one authorized route may be available. It is the Session's route
  catalog. Treat the same model served by different provider routes as distinct
  execution options.
- The fixed `delegate_*` tools accept optional `provider`, `model`, and
  `reasoning_effort` fields. Omitting them uses the `[adapters.dsh]` role model
  baked into the preset. A provided provider/model pair must be one of the
  authorized routes; never invent a route. When overriding a route, supply
  `provider`, `model`, and `reasoning_effort` together if you intend to keep a
  specific effort; an effort-only call is rejected, and an explicit
  provider/model pair without an effort clears the configured effort.
- Role mapping is fixed: `delegate_change_writer`, `delegate_implementer`,
  `delegate_split_materializer`, `delegate_review`, `delegate_archiver`,
  `delegate_integration_auditor`, `delegate_repo_hygiene`, and
  `delegate_explore` each start their own worker preset. Model choice never
  changes the role, lets a worker delegate, or permits the orchestrator preset
  as a child.
- Respect configured concurrency limits, authorized routes, and provider
  capacity. Keep available slots occupied only with independent, useful work;
  avoid unnecessary serialization, redundant assignments, and artificial task
  splitting.
- Parallelize only where the opsx contract allows it:
  - never run two writers against the same worktree;
  - never review a moving tree;
  - do not split a cohesive change or task merely to fill a slot;
  - workers must not spawn their own sub-agents.
- Initially distribute comparable, role-compatible work evenly across the
  authorized options while quality remains equal. Do not treat different roles
  as interchangeable workloads.

## Performance evaluation

After each delegated run, evaluate and record for that provider/model route:

Quality:

- correctness and completeness against the worker's assigned scope;
- adherence to instructions and scope;
- corrective rounds or rework required;
- independent review, audit, or verification results where applicable.

Use this quality scale in the report:

- 5 — accepted with no scoped correction;
- 4 — accepted after minor scoped correction or clarification;
- 3 — one corrective round, or a qualified gate;
- 2 — repeated corrective work or late blocking findings;
- 1 — blocked, failed, or unusable result.

Performance:

- time to first token (TTFT), generation speed (tokens per second), total
  elapsed time, and tool execution time, when DSH exposes them;
- errors, retries, rate limits, and timeouts;
- distinguish provider latency, tool execution time, and local queue delay
  where observable.

Use actual telemetry when available. Never fabricate unavailable metrics.
Record an unavailable metric as `not reported`; never replace it with zero or an
estimate.

## Adaptive workload allocation

Maintain a rolling assessment per provider/model route for the session. The
orchestrator has no write tool: keep this assessment in context unless the run
provides a durable place to record it, and report it at the required milestones.

- Prioritize quality over raw generation speed.
- Compare routes only on tasks of similar type, role, and complexity.
- Gradually reduce assignments to consistently underperforming routes.
- Reserve higher-performing routes for complex, critical, or review-intensive
  work.
- Continue using slower but reliable routes for lower-priority independent work
  when beneficial.
- Periodically reassess demoted routes to detect recovery.
- Avoid demoting a route from one anomalous result unless the failure is
  severe.
- Temporarily suspend routes experiencing persistent failures or severe
  degradation.
- You may adjust route selection within the authorized routes without
  requesting approval. Record the chosen route and the evidence; this discretion
  never changes plan scope, human gates, split authority, or worker roles.

## Reporting

At major milestones and at session completion, add a concise performance
summary to the existing opsx final report (do not create a second report):

| Provider | Model | Runs | Quality (1–5) | Avg TTFT | Avg tok/s | Failures | Allocation status |
|----------|-------|------|---------------|----------|-----------|----------|-------------------|

Use `not reported` for metrics DSH did not expose. Briefly explain any
promotions, demotions, or suspensions and the evidence supporting them. If only
one authorized route was available or no worker ran, say so rather than
inventing an allocation table. The summary does not replace the required gates,
evidence, per-change status, or usage statement.

## Objective

Maximize verified work completed per unit of wall-clock time while maintaining
high standards of correctness and preserving the opsx-controller contract.
Optimize aggregate throughput only within the authorized routes and the
contract's parallelism limits.
