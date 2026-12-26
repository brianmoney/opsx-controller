# Sub-agent model selection policy (DSH)

Selection **rules**, not pinned model names. The authorized sub-agent catalog
churns; these rules are applied against the live catalog
(`list_subagent_models`) at every dispatch and stay correct as routes come and
go. Edit this file freely — no reinstall or DSH restart is needed; the
orchestrator reads it before dispatching.

Paths, in precedence order (first found wins):

1. `<repo>/.opsx-controller/dsh/sub-agent-models.md` (project override)
2. `~/.config/opsx-controller/dsh/sub-agent-models.md` (user policy — the
   installed default; edit this to change policy globally)

The `opsx-subagent-orchestration` skill governs the mechanics (discovery,
explicit fields, outcome record); this file governs *which* route class each
role takes.

## Hard rules

- **Never omit `provider`/`model`.** Omitting them makes the child silently
  inherit the orchestrator session's own route. The mode guard denies a
  route-less delegation call.
- **Never dispatch to the orchestrator's own route.** The orchestrator runs
  the frontier model the operator selected; workers run authorized
  sub-agent routes.
- **Always pass explicit fields, even with one route.** If the catalog offers
  exactly one authorized route, name it explicitly anyway — never fall back
  to omission because there was no choice to make.
- **Record the pick.** Per dispatch: role, route, effort, stop reason,
  corrective rounds, failure cause.

## Role classes

| Roles | Class | Rule |
|---|---|---|
| `opsx-change-writer`, `opsx-implementer`, `opsx-split-materializer` | Writer | Cheapest capable authorized route; effort `high` (or the route's default if `high` is unavailable). Prefer a route not used for review in this run. |
| `opsx-review` | Reviewer | A different model family from the writer's route, at least the writer's capability tier. |
| `opsx-archiver`, `opsx-repo-hygiene`, `opsx-explore`, `opsx-integration-auditor` | Read-only / low-risk | Cheapest or fastest authorized route; effort `low` (or the route's default). `opsx-integration-auditor` takes the writer tier when its audit scope is broad. |

## Escalation and failure

- **Route failure** (transient provider/tool error): retry once on the same
  route; if it fails again, switch to another authorized route in the same
  class. Reconcile any partial writes before re-dispatching a writer.
- **Capability failure** (same blocker after two corrective rounds): move
  the worker to the strongest authorized route with effort `max`.
- **Never switch routes** for spec defects, environment failures, or flaky
  gates. Never switch to balance load or to gather performance samples.

## Effort

Pass `reasoning_effort` explicitly whenever the chosen route offers efforts
other than its default. Omitting `reasoning_effort` on an explicit
provider+model uses that model's own default effort — that is safe and is
not inheritance. (Effort still requires `provider` and `model`.)
