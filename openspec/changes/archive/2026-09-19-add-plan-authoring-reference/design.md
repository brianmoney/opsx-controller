## Context

See `proposal.md` - Why for motivation. The relevant current state:

- Plan-authoring guidance currently lives in invocation-scoped command bodies
  (`adapters/opencode/commands/opsx-plan.md`,
  `adapters/claude-code/agents/opsx-plan-author.md`) that a model in plain
  chat never reads.
- Upstream OpenSpec 1.7.0 generates per-change commands with client-specific
  spellings, distinct from opsx-controller's plan-level `opsx-plan`/`opsx-run`
  commands; authors confuse the two namespaces.
- Each adapter installs a support directory global and per project:
  `~/.config/opencode/opsx-controller/`, `~/.claude/opsx-controller/`, and
  `~/.codex/opsx-controller/` (plus project-level equivalents).
- A shared installer (`scripts/install-orchestrator.sh`) deploys the common
  runtime to `~/.local/lib/opsx-controller` and defines the layout that all
  adapters must produce identically.

## Goals / Non-Goals

**Goals:**

- One authoritative, client-neutral reference document that a plain-chat
  model can find from installed project guidance.
- The reference deployed to every adapter support directory (global and
  project) and to the shared installed runtime, never drifting per adapter.
- Installer output and `--verify` mode report the deployed reference path and
  whether it matches the repository source.

**Non-Goals:**

- Rewriting snippets, command bodies, or skills to point at the reference;
  that is the follow-on `rewrite-plan-guidance-surfaces` change.
- Changing the compile convention or any orchestrator runtime behavior.
- Introducing a new npx `skills/` package for plan authoring.

## Decisions

### Decision: Single reference lives in `core/`, not in each adapter

The document is client-neutral and stored once at `core/plan-authoring.md`.
Each adapter installs a copy; none owns or forks it. Alternatives considered:
a per-adapter document (guarantees drift), or leaving the convention inside
command bodies (invisible to plain chat). A single source with copies at
install time keeps one authoritative text while still being discoverable.

### Decision: Deploy to both project-level and global support paths

Installing into the project's support directory means a model working in that
repository finds it without depending on a prior global install; the global
copy is the fallback. The follow-on surfaces resolve project-first, global
second.

### Decision: Deploy through the shared orchestrator installer as well

`scripts/install-orchestrator.sh` copies the reference to
`~/.local/lib/opsx-controller/plan-authoring.md`. This keeps the installed
runtime layout identical across adapters and makes the reference available to
compile prompts and diagnostics regardless of which adapter installed it. It
also matches the existing pattern for the canonical sample pair.

### Decision: Verify by content comparison, not existence only

Adapters' `--verify` mode compares the deployed copy against
`core/plan-authoring.md` with `cmp` and reports match/differ/missing, so a
stale deployed copy is visible rather than silently accepted. Repeated installs
overwrite the managed copy, matching the idempotency rule for the shared
runtime.

## Risks / Trade-offs

- Reference drifts from OpenSpec facts (e.g. schema changes) → the document
  states that facts hold at authoring time and directs models to verify
  against the repository's `openspec/config.yaml` and `openspec/specs/`.
- Four deploy targets (three adapters plus shared) can diverge → installers
  copy from one source path and tests assert each target's content.
- A project copy can shadow a newer global copy → project-first resolution is
  intentional; re-installing into the project refreshes it.

## Migration Plan

Additive only. Installers copy the new file on install and overwrite it on
reinstall. No existing deployed artifact changes shape; rollback is reverting
the change and reinstalling.
