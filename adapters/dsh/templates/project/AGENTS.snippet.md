## OpenSpec Controller Workflow (dsh)

The shared plan-authoring reference is the single source of truth for
compilable plan documents. Read it first when you need the full machine-read
convention: `.opsx-controller/dsh/plan-authoring.md` (project-first) or
`~/.config/opsx-controller/dsh/plan-authoring.md` (global fallback).

### Upstream OpenSpec (per-change)

Upstream OpenSpec provides per-change operations. The dsh adapter installs no
worker shim or execution roles, so run per-change operations with the upstream
OpenSpec CLI directly.

### opsx-controller (plan-level)

The dsh adapter provides plan-authoring guidance only:

- Follow the shared `plan-authoring.md` reference to write a plan. The dsh
  adapter does not install a plan runtime or dispatch workers.

dsh reads this `AGENTS.md` from the working directory natively and merges it
with the stable startup file in `DSH_HOME`.
