# Adapter Guidance

Scope: the deterministic `opsx-plan`/`opsx-run` dispatch path and the legacy
`/opsx-ship` conductor. The model-level OpenCode `opsx-orchestrator` (see
`SKILL.md`) uses a markdown plan or one already-authored change with no
compiled manifest and no durable per-change state, so the matrix and installer
notes below do not describe it.

## Adapter capability matrix

`opsx-plan` runs a plan's changes through the direct implement-review-archive
path: one bounded worker subprocess per stage, plan-owned round control, stage
logs, and telemetry. Direct dispatch is gated purely on configuration — a plan
takes it whenever `implement_invoke`, `review_invoke`, and `archive_invoke` are
all set, regardless of adapter. A plan missing any of the three stage invokes
fails at load time with a `PlanError`; there is no fallback execution path.

For manual single-change control outside a plan run, use
`opsx-run <change-id>` (equivalently `opsx-plan run-one <change-id>`); it is
pinned to the OpenCode adapter and drives the same implement-review-archive loop
with no manifest required. Claude Code and dsh run a single change through a
one-change plan manifest with the matching `adapter` and `opsx-plan run`, and
Codex CLI plan-run is unsupported.

The OpenCode and Claude Code adapters also ship `/opsx-ship <change-id>`: the
interactive, model-orchestrated path that drives one already-authored change to
conclusion in a single invocation (author missing artifacts, implement, verify,
review, archive) and mandates sub-agent delegation for every unit of work. It
owns no durable state, phase machine, or plan manifest and does not replace
`opsx-plan`/`opsx-run`, which remain the deterministic controller entrypoints.
The Codex CLI adapter ships the same skill but it fails closed as unsupported:
Codex CLI spawns agents under the parent session's permission profile and its
agent role configuration cannot override the sandbox, so it cannot dispatch a
separately writable sub-agent beneath a read-only conductor.

| Adapter | Direct dispatch defaults | Usage/model source |
|---|---|---|
| `opencode` | Supported (`ADAPTER_DEFAULTS`) | OpenCode plugin sidecar (`opencode_plugin`), plus worker JSON and log metadata |
| `claude-code` | Supported (`ADAPTER_DEFAULTS`) | Claude Code result envelope (`claude_result_json`), plus worker JSON and log metadata |
| `codex-cli` | Unsupported. `codex-cli` ships no `ADAPTER_DEFAULTS` invokes, so a plan that relies on adapter defaults fails closed at load time with a `PlanError` naming all three required keys. | Worker JSON and log metadata only (no dedicated envelope/sidecar source) |
| `dsh` | Supported (`ADAPTER_DEFAULTS` dispatch `opsx-dsh-worker --role <stage>`) | Worker JSON and log metadata only (no dedicated envelope/sidecar source) |

Worker JSON parsed from the stage's own one-line JSON result always takes
precedence over any adapter-specific source. See
`docs/opsx-plan-operator-workflow.md` for the full usage-source precedence
chain.

## OpenCode

Source repo installer:

```bash
bash adapters/opencode/install.sh --global
```

Or per project:

```bash
bash adapters/opencode/install.sh --project /path/to/project
```

## Claude Code

Source repo installer:

```bash
bash adapters/claude-code/install.sh --global
```

Or per project:

```bash
bash adapters/claude-code/install.sh --project /path/to/project
```

## Other Clients

If a client supports custom prompts, commands, skills, or subagents, map the
same controller contract onto three phases:

- implement
- review
- archive

For the deterministic contract, preserve the durable state contract, strict
review gate, and explicit archive scope behavior. The model-level path instead
keeps a fresh independent reviewer each round, tier-based blocking under the
unchanged safety floor, verified shrinking/closure convergence, and explicit
archive scope, but not the deterministic per-change state contract.
