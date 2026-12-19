# Opsx Controller Guidance (dsh)

The dsh adapter installs this `README.md`, the shared `plan-authoring.md`
reference, and the generated `opsx-modes/` bundle under the scope's support
directory (`~/.config/opsx-controller/dsh` globally or
`.opsx-controller/dsh` project-locally). It installs no worker shim,
`plan_validator.py` module, or `opsx-validate` entry point.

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
commands.

## Activation

The installer never edits a DSH profile. Activate the installed bundle through
DSH's own profile mechanism:

```sh
dsh plugin --profile <profile> add ~/.config/opsx-controller/dsh/opsx-modes
```

Use the project bundle path for a project install, or **Plugins > Add plugin**
in the DSH Web client. After activation, `OPSX Orchestrator` and each worker
appear in the Web mode picker. Role models come from the resolved
`[adapters.dsh]` model configuration; edit `models.toml` and rerun the
installer to change them. Per-change proposal, implementation, and archive
work remains upstream OpenSpec work.

The `.opsx-controller/` directory may hold this project guidance and other
project-managed state, but this adapter installs no controller state file.
