# Opsx Controller Guidance (dsh)

The dsh adapter installs this `README.md`, the shared `plan-authoring.md`
reference, and the generated `opsx-modes/` bundle under the scope's support
directory (`~/.config/opsx-controller/dsh` globally or
`.opsx-controller/dsh` project-locally). It also installs the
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
commands.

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
`OPSX Orchestrator` and each worker appear in the Web mode picker. Role models
come from the resolved `[adapters.dsh]` model configuration; the provider part
before the first `/` must be a provider route registered in the selected DSH
profile. Edit `models.toml` and rerun the installer to change them. The
orchestrator loads `opsx-subagent-orchestration` before worker dispatch and can
ask `list_subagent_models` for the Session's authorized routes; each fixed
delegation tool accepts optional authorized provider/model choices, with the
configured role model as its default. The installed `/opsx-plan` and
`/opsx-controller` user skills invoke the same plan-authoring and workflow
guidance. Per-change proposal, implementation, and archive work remains
upstream OpenSpec work.

The `.opsx-controller/` directory may hold this project guidance and other
project-managed state, but this adapter installs no controller state file.
