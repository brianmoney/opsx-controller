## OpenSpec Controller Workflow (dsh)

The shared plan-authoring reference is the single source of truth for
compilable plan documents. Read it first when you need the full machine-read
convention: `.opsx-controller/dsh/plan-authoring.md` (project-first) or
`~/.config/opsx-controller/dsh/plan-authoring.md` (global fallback).

### Upstream OpenSpec (per-change)

Upstream OpenSpec provides per-change operations. The dsh adapter installs a
generated OPSX mode bundle, not a worker shim or execution runtime; run
per-change operations with the upstream OpenSpec CLI directly.

### opsx-controller (plan-level)

Select the `OPSX Orchestrator` (`opsx-orchestrator`) mode in DSH to conduct a
plan or an already-authored change. The installer deploys the `opsx-modes/`
bundle under `.opsx-controller/dsh/` (or `~/.config/opsx-controller/dsh/`
globally), installs the `/opsx-plan`, `/opsx-controller`, and
`opsx-subagent-orchestration` skills under `.dsh/skills/` (or
`$DSH_HOME/skills`), and activates the bundle in a selected profile with DSH's
own plugin command:

```sh
dsh plugin --profile <profile> add link:<bundle-dir>
```

Select the profile with `--dsh-profile <name>` or `DSH_PROFILE`; a project
install activates only when a profile is selected, and `--no-activate` skips
activation. **Plugins > Add plugin** in DSH Web is the manual fallback. The
orchestrator takes `PLAN: <path>` for a plan, or `START_CHANGE: <slug>` /
`CHANGE: <slug>` (without `PLAN`) for a standalone change, for example
`START_CHANGE: example-change`, and delegates to the installed worker presets.
Run state lives under `.opsx-run/`. Follow the shared `plan-authoring.md`
reference to write a plan, or invoke `/opsx-plan <request>`.

dsh reads this `AGENTS.md` from the working directory natively and merges it
with the stable startup file in `DSH_HOME`.
