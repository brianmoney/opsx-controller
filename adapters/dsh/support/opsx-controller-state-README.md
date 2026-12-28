# Opsx Controller Guidance (dsh)

The dsh adapter installs this `README.md`, the shared `plan-authoring.md`
reference, the `sub-agent-models.md` sub-agent route-selection policy, and
the generated `opsx-modes/` bundle under the scope's support directory
(`~/.config/opsx-controller/dsh` globally or `.opsx-controller/dsh`
project-locally). It also installs the
`opsx-controller`, `opsx-plan`, and `opsx-subagent-orchestration` skills under
the DSH skill root (`$DSH_HOME/skills` globally or `<project>/.dsh/skills`). It
installs no worker shim, `plan_validator.py` module, or `opsx-validate` entry
point.

Use `plan-authoring.md` to author implementation plans. Keep plan structure,
dependencies, and validation rules aligned with that client-neutral source of
truth. A plan run writes its ledger under `.opsx-run/` in the target repository.

## OPSX modes

The generated mode bundle installs the `OPSX Orchestrator` mode
(`opsx-orchestrator`), the worker presets (`opsx-change-writer`,
`opsx-implementer`, `opsx-split-materializer`, `opsx-review`,
`opsx-integration-auditor`, `opsx-repo-hygiene`, `opsx-archiver`), and the
DSH-only read-only `opsx-explore` scout. Select `OPSX Orchestrator` in the DSH
mode picker to conduct a plan or an already-authored change:

`PLAN: <path>` names a plan (for example `PLAN: docs/plans/example-plan.md`)
and `ACCEPTANCE: <tier>` selects its effective tier.

A standalone already-authored change uses `START_CHANGE: <slug>` (for example
`START_CHANGE: example-change`); `CHANGE: <slug>` without `PLAN` is the
alternate standalone form. The orchestrator delegates only to its fixed worker
presets; workers cannot delegate, and read-only modes refuse mutating shell
commands. The five writer presets run under DSH's PTC executor (`run_code`
plus the generated SDK for their allowed tools); the orchestrator and read-only
presets stay native and deny `run_code`. The mode guard also hides
inherited host-profile tools outside a mode's allowlist from that preset and
its descendants: allowlisted capabilities remain governed by the guard,
preset-local rows shadow same-named globals, and the reserved `run_code` name
is never masked. Read-only shell modes allow
only `git` read verbs, `openspec` read verbs, and safe text search/read
commands (`grep`, `rg`, `ls`, `find`, `cat`, `head`, `tail`, `wc`, `stat`,
`file`, `pwd`) through the shell tool's read-only classifier, with no pipes,
redirection, command substitution, unquoted globs or braces, wrappers,
interpreters, or test runners. A check those modes
cannot prove is `unqualified` with the exact qualifying command, never passed.

## Activation and skills

The installer activates the bundle through DSH's own plugin command in one
profile:

```sh
dsh plugin --profile <profile> add link:<bundle-dir>
```

Select the profile with `--profile <name>` (top-level `--dsh-profile <name>`) or
`DSH_PROFILE`. A global install also uses the single initialized profile when
one exists and fails when several exist without a selection; a project install
activates only when a profile is selected. `--no-activate` skips activation,
and **Plugins > Add plugin** in the DSH Web client is the manual fallback.

After activation, start a new DSH session if the profile does not reload live;
`OPSX Orchestrator` and each worker appear in the Web mode picker. Preset rows
recompose live, but a mounted preset plugin's module code (including the mode
guard) stays loaded until the DSH host restarts; restart the host after
changing or reinstalling the bundle. The installer warns when a running host
predates the installed bundle, and `--verify` fails with `restart required` on
that state. The delegation tools carry no baked model definitions, and
`[adapters.dsh]` role
models are not read by this adapter: omitted route fields would silently
inherit the orchestrator session's own route, so every dispatch must pass an
explicit authorized `provider` and `model`. The orchestrator loads
`opsx-subagent-orchestration` before worker dispatch, reads the
`sub-agent-models.md` policy under this support directory (a project
`.opsx-controller/dsh/sub-agent-models.md` overrides it), and discovers the
live authorized routes with `list_subagent_models`; the mode guard denies
route-less delegation calls. The installed `/opsx-plan` and
`/opsx-controller` user skills invoke the same plan-authoring and workflow
guidance. Per-change proposal, implementation, and archive work remains
upstream OpenSpec work.

The `.opsx-controller/` directory may hold this project guidance and other
project-managed state, but this adapter installs no controller state file.
