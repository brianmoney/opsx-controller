## Context

The shared `core/plan-authoring.md` reference and its installer deployment
already exist (see `add-plan-authoring-reference`). This change rewires the
surfaces that models and operators read so they defer to that reference
instead of restating it. No orchestrator runtime behavior changes.

## Goals / Non-Goals

**Goals:**
- Give every adapter one plan-authoring surface that points at the installed
  reference, project-first with a global fallback.
- State the upstream OpenSpec versus opsx-controller division of labor in the
  guidance files plain-chat models read first.
- Package a Codex `opsx-plan` skill and a Claude plugin `opsx-plan` skill
  consistent with the OpenCode and Claude adapter surfaces.

**Non-Goals:**
- Changing the compile convention, `/opsx-plan` argument handling, or any
  orchestrator code path.
- Rewriting documentation outside the three snippets and the named adapter
  files.

## Decisions

- Keep the eleven-rule compile convention solely in `core/plan-authoring.md`;
  the command and agent bodies keep only their invocation contracts and a
  reference pointer. This prevents the drift that motivated the change.
- Use the same project-first/global-fallback lookup order in every adapter so a
  project may pin a reference version without breaking global installs.
- For Codex, add a skill rather than a command because the adapter has no
  plan-run entrypoint; the skill states that limitation and reports honestly
  when no compile adapter is configured.

## Risks / Trade-offs

- [Guidance and reference drift again] → Each surface points at the reference
  path instead of copying convention text, so edits happen in one place.
- [Codex skill implies plan execution it cannot do] → The skill explicitly
  states plan-run is unsupported and routes per-change work upstream.
