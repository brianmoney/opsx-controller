## Why

The knowledge required to author plans that `opsx-plan compile` can turn into
runnable manifests is trapped inside invocation-scoped command bodies that
plain-chat models never see. A frontier model asked in an installed repo to
plan multi-stage work produces generic prose: no compile convention
(backticked `Depends on:` slugs), no loop-aware scoping, and frequent confusion
between upstream OpenSpec per-change commands and opsx-controller plan-level
commands. No single client-neutral reference exists that every adapter can
install and point at.

## What Changes

- Add `core/plan-authoring.md`, the single client-neutral reference for
  authoring compilable, well-scoped plan documents. It covers the
  before-writing checklist, the document structure contract (frontmatter,
  `## Phase N:` and `### Change:` headings, field order, closing sections),
  the eleven-rule machine-read compile convention with all four dependency
  forms, command-namespace disambiguation, current OpenSpec authoring facts
  (`skip_specs: true`, nested capability folders), loop-aware scoping
  heuristics, and self-verification including the `opsx-plan compile`
  self-check.
- Deploy the reference from every adapter installer into that adapter's global
  and project-level `opsx-controller` support directory, with install output
  and `--verify` messages naming the deployed path and its status.
- Deploy the reference through the shared orchestrator installer to
  `~/.local/lib/opsx-controller/plan-authoring.md`, so the installed runtime
  carries it regardless of which adapter performed the install.
- Add installer tests asserting the reference is deployed globally and
  per project for the OpenCode, Claude Code, and Codex CLI adapters.

## Capabilities

### New Capabilities

- `plan-authoring-guidance`: the client-neutral plan-authoring convention and
  its distribution — the reference document, its deployment into adapter
  support directories, and the per-adapter plan-authoring surfaces that defer
  to it.

### Modified Capabilities

- `shared-orchestrator-installation`: the shared runtime installation now also
  deploys the plan-authoring reference, and the installed reference path is
  part of the layout that must be identical across adapters.

## Impact

- New file: `core/plan-authoring.md`.
- Modified: `adapters/opencode/install.sh`,
  `adapters/claude-code/install.sh`, `adapters/codex-cli/install.sh`,
  `scripts/install-orchestrator.sh`.
- Modified tests: `tests/installer/test_installers.py`.
- No orchestrator runtime behavior change. The snippets, command bodies, and
  skills that point at the reference are rewritten by the follow-on change.
