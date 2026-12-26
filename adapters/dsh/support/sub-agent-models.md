# Sub-agent model selection policy (DSH) — STUB

Capability and cost are **separate axes**. DSH exposes no prices at dispatch
time, so the operator-maintained copy of this file ranks routes on both
axes; the orchestrator applies it against the live catalog
(`list_subagent_models`). Edit the deployed copy freely: no reinstall or
DSH restart needed; the orchestrator reads it before dispatching.

This repository ships only the stub. Fill in the tier table and preference
order in your own copy and keep it out of the repo:

- user policy: `~/.config/opsx-controller/dsh/sub-agent-models.md`
  (installed default; installer seeds it once and never overwrites)
- project override: `<repo>/.opsx-controller/dsh/sub-agent-models.md`

Paths in precedence order (first found wins): project override, then the
user policy above.

The `opsx-subagent-orchestration` skill governs the mechanics (discovery,
explicit fields, outcome record); this file governs *which* routes each
role may take, in what preference order.

## Capability tiers

Routes below the role's required tier are never acceptable, however free.

| Tier | Meaning | Routes (operator-defined) |
|---|---|---|
| F | Frontier-class | _(fill in: provider/model routes)_ |
| L | Local/small | _(fill in)_ |

When the catalog churns, slot new routes into a tier here. A route not
listed in any tier is unranked: treat it as tier L until ranked. Note that
the same model on several plans is one capability family — list every plan
route in the tier, but count them as one family for review independence.

## Cost preference (within a tier only)

Marginal cost under current plans, cheapest first. Preference order applies
**only among routes of equal capability** — never trade capability for cost.

1. _(fill in: unlimited-plan routes first)_
2. _(fill in: discounted routes)_
3. _(fill in: standard-price routes)_

## Hard rules

- **Never omit `provider`/`model`.** Omitting them makes the child silently
  inherit the orchestrator session's own route. The mode guard denies a
  route-less delegation call.
- **Never dispatch below the role's capability tier**, however cheap.
- **Never dispatch to the orchestrator's own route.** The orchestrator runs
  the frontier model the operator selected; workers run authorized
  sub-agent routes.
- **Always pass explicit fields, even with one route.** If the catalog offers
  exactly one authorized route in tier, name it explicitly anyway — never
  fall back to omission because there was no choice to make.
- **Record the pick.** Per dispatch: role, route, effort, stop reason,
  corrective rounds, failure cause.

## Role classes

| Roles | Required tier | Rule |
|---|---|---|
| `opsx-change-writer`, `opsx-implementer`, `opsx-split-materializer` | F | First preference order within tier F; effort `high` (or the route's default if `high` is unavailable). Prefer a route not used for review in this run. |
| `opsx-review` | F | A different model **family** from the writer's route where the catalog offers one, at least the writer's tier; otherwise the next route in preference order. |
| `opsx-archiver`, `opsx-repo-hygiene`, `opsx-explore` | L acceptable | Cheapest route that meets the task; tier L welcome. Effort `low` (or the route's default). |
| `opsx-integration-auditor` | F | As writers. Takes the writer tier always — its audit scope is broad. |

## Escalation and failure

- **Route failure** (transient provider/tool error): retry once on the same
  route; if it fails again, move to the next route in preference order
  within the same tier. Reconcile any partial writes before re-dispatching
  a writer.
- **Capability failure** (same blocker after two corrective rounds): move
  the worker to the strongest authorized route with effort `max`.
- **Never switch routes** for spec defects, environment failures, or flaky
  gates. Never switch to balance load or to gather performance samples.

## Effort

Pass `reasoning_effort` explicitly whenever the chosen route offers efforts
other than its default. Omitting `reasoning_effort` on an explicit
provider+model uses that model's own default effort — that is safe and is
not inheritance. (Effort still requires `provider` and `model`.)
