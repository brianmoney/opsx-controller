# Adapter Reference

The sole execution authority is the native OpenCode `opsx-orchestrator`, which
conducts markdown plans at the model level. The deterministic `opsx-plan` and
`opsx-run` runtime, TOML compiler/manifests, autopilot/watcher, supervised
runtime, controller-round distribution, and DSH dispatch shim are retired. No
compile or supervisor step is required. Other retained adapter/plugin surfaces
support authoring and configuration; they are not independent dispatch engines.

Plan authoring is described in [core/plan-authoring.md](../core/plan-authoring.md).
An already-authored standalone change can be selected by `START_CHANGE:<slug>`
(or `CHANGE:<slug>` without `PLAN`). Per-change propose/apply/archive/verify
remain upstream OpenSpec operations.
`opsx-run` is retired; `opsx-split-materializer` is the authorized split writer
when an exact authorization or plan permission exists.
An exact `split_authorizations` entry defines authorized children and their
obligation mapping.

## Native agent generation

Eight native OpenCode roles are generated from eight canonical bodies in
`core/phase-agents/`, eight templates, and eight committed outputs. The roles
are orchestrator, change-writer, review, integration-auditor, repo-hygiene,
split-materializer, implementer, and archiver. Edit canonical bodies/templates
and use `python3 scripts/generate-phase-agents.py`; `--check` detects drift.

## Install

Use the supported adapter installer for the authoring/configuration payload you
need. The global installer entrypoint is `bash install.sh --global --verify`.
No shared deterministic runtime, watcher, supervisor service, or DSH worker
shim is deployed.
