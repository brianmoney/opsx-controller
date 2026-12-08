## Why

Operators driving a single OpenSpec change with a frontier model get their best
results when the change is run **end-to-end in one invocation**, the operator
supplies the ordered steps, and the model is told it **must** delegate every
unit of work to sub-agents. No surface in this repo does that today, so the
sequence is re-authored in chat on every change:

- `opsx-run <change-id>` drives implement → review → archive, but it requires an
  already-authored change, owns a deterministic phase state machine, and is
  pinned to OpenCode. It is a controller, not an orchestration prompt.
- Upstream `/opsx-ff`, `/opsx-propose`, `/opsx-continue`, `/opsx-apply`,
  `/opsx-verify`, and `/opsx-archive` each perform one step, carry no delegation
  mandate, and leave the operator to sequence them, hold the gates, and re-paste
  the steps each time.
- `/opsx-plan` authors a plan document; it does not run one change.

The result is that a frontier primary model burns its scarce context doing work
a cheap sub-agent should have done, and the run-to-conclusion sequence lives in
operator habit instead of a shipped, testable surface.

## What Changes

- Add a `/opsx-ship <change-id>` command that drives exactly one OpenSpec change
  to conclusion — author artifacts, implement, verify, review, archive — in a
  single invocation.
- Accept the operator's ordered steps **inline** as an optional `STEPS:` block
  after the change id. When the block is omitted, the ordered scope is the
  change's authored `tasks.md`, in file order. Steps are authoritative for
  order and scope and never silently widen or drop authored scope.
- Mandate sub-agent delegation **mechanically**, not only in prose: the
  command runs as a conductor that has no edit or mutating-shell capability, so
  every artifact write, code change, test run, and validation is a dispatched
  sub-agent's job. A client that cannot dispatch sub-agents fails closed with a
  diagnostic instead of falling back to doing the work inline.
- Sequence upstream OpenSpec skills for the lifecycle, reusing this repo's
  existing `opsx-implementer`, `opsx-reviewer`, and `opsx-archiver` workers as
  the delegation targets for the controller rounds, with a bounded
  review/verify loop and fail-closed gates.
- Ship the surface for `opencode`, `claude-code`, and `codex-cli` from one
  canonical client-neutral body, with a drift check, and document it.
- State explicitly that this is **not** a controller replacement: it owns no
  durable state, no retry budget, and no phase machine, and it does not change
  `opsx-plan`, `opsx-run`, or their specs.

## Capabilities

### New Capabilities

- `per-change-conclusion-command`: the `/opsx-ship` contract — input and step
  resolution, the delegation mandate and its enforcement, the ordered upstream
  OpenSpec lifecycle, the fail-closed gates and bounded loop, cross-client
  installation, and the boundary against plan-level orchestration and
  `opsx-run`.

### Modified Capabilities

None. The command composes upstream OpenSpec steps and the existing worker
agents without changing `plan-driven-opencode-execution`,
`plan-driven-claude-code-execution`, `codex-cli-adapter`, or
`phase-agent-generation` behavior.

## Impact

- **Core**: new canonical command body `core/commands/opsx-ship.md`.
- **Generation**: extend `scripts/generate-phase-agents.py` (or add a sibling
  generator) to render the command surfaces from the canonical body, with a
  `--check` drift gate.
- **Adapters**: new `adapters/opencode/agents/opsx-ship.md` (conductor, edit
  denied, read-only shell allowlist, `task` allowed) and
  `adapters/opencode/commands/opsx-ship.md`; new
  `adapters/claude-code/skills/opsx-ship/SKILL.md` with `allowed-tools`
  excluding `Edit`/`Write`/`MultiEdit`; new
  `adapters/codex-cli/skills/opsx-ship/SKILL.md`; new
  `plugins/opsx-controller/skills/opsx-ship/SKILL.md`.
- **Installer**: no script change needed for the existing glob-based installs;
  the Codex `--plugin` bundle regenerates as usual. dsh ships no command or
  skill surface and is out of scope.
- **Docs**: `README.md` command table, `docs/adapters.md`, and the
  `opsx-controller` skill's adapter reference.
- **Tests**: new drift/content tests for the command surfaces, a conductor
  permission-contract test, and installer assertions that each client installs
  the new surface.
- **No change** to worker agents, orchestrator code, plan manifests, telemetry,
  or the vendored upstream `openspec-*` skills.
