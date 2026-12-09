## Why

`/opsx-ship` is a second, competing per-change conductor. It owns its own
canonical body (`core/commands/opsx-ship.md`), its own generator family, four
generated surfaces plus a bundle copy, a hand-authored OpenCode agent, a retired
capability contract (`per-change-conclusion-command`), 31 dedicated tests, and
operator-facing routes in the repository's entry documentation. Every one of
those surfaces exists only to launch a conductor that the plan replaces: after
phase 1, the approved model-level path is one `opsx-orchestrator` invocation
driving either a named Markdown plan or a standalone already-authored change,
and per-change propose/apply/archive/verify work belongs to the upstream
OpenSpec commands and skills.

Leaving the ship surfaces in place is not neutral. A reader who follows
`README.md`, `AGENTS.md`, `skills/opsx-controller/SKILL.md`,
`core/plan-authoring.md`, or `adapters/opencode/agents/opsx-orchestrator.md` is
told that a second interactive conductor is the sanctioned route for one
already-authored change, and the generator's second canonical family keeps a
command surface family alive that nothing else in the architecture will own.
This change deletes that conductor and re-points every instruction it owned at
the two native routes, so there is one lifecycle for per-change work rather than
two.

## What Changes

- **BREAKING** for operators of `/opsx-ship`: the command, the conductor agent,
  the three adapter skills, the plugin skill, the Codex bundle copy, and the
  generator family that rendered them are removed. There is no alias, wrapper,
  deprecation shim, or forwarding command; `/opsx-ship` stops existing.
- Delete the canonical ship command body `core/commands/opsx-ship.md` and the
  four `<distribution>/command-templates/opsx-ship.md.tmpl` wrappers, and remove
  the now-empty `core/commands/` and four `command-templates/` directories.
- Delete the four generated surfaces (`adapters/opencode/commands/opsx-ship.md`,
  `adapters/claude-code/skills/opsx-ship/`,
  `adapters/codex-cli/skills/opsx-ship/`,
  `plugins/opsx-controller/skills/opsx-ship/`), the Codex bundle copy
  `adapters/codex-cli/plugin/skills/opsx-ship/`, and the hand-authored
  `adapters/opencode/agents/opsx-ship.md` (337 lines, never generated).
- Reduce `scripts/generate-phase-agents.py` to a single canonical source family:
  delete `COMMAND_BODY`, `_COMMAND_SPECS` and its comment block, and the
  command-surface loop in `render_outputs`, and rewrite the module docstring
  from "two canonical source families" to the one it actually has. `PHASES` and
  `_SPECS` are untouched, so the output set falls from 22 files to 18 and
  `--check` reports `ok: 18 generated file(s) up to date`.
- Update `tests/adapters/test_generated_phase_agents.py` for the reduced output
  set: drop `_COMMAND_TEMPLATE_DIRS`, set the count to 18, correct the assertion
  text, and stop copying `core/commands` into the drift-check fixture. The
  template-count assertion is unaffected.
- Delete `tests/adapters/test_ship_command_surfaces.py` (21 tests) and
  `tests/adapters/test_ship_conductor_contract.py` (10 tests), and delete the
  four ship installer tests, keeping the handoff-gate agent test and its class.
  Replace the deleted coverage with one retirement parity test module that pins
  the absence of every owned ship surface while proving archived, completed-plan,
  and handoff mentions remain.
- Remove already-installed ship assets in all three adapters: OpenCode's stale
  command list plus the installed `opsx-ship` agent, the Claude Code skill
  directory, and the Codex CLI skill directory together with its plugin bundle
  copy.
- Re-point the operator documentation this change owns — `README.md`,
  `AGENTS.md`, `core/plan-authoring.md`, `core/README.md`,
  `skills/opsx-controller/SKILL.md`,
  `skills/opsx-controller/references/adapters.md`,
  `adapters/opencode/agents/opsx-orchestrator.md`, `docs/adapters.md`, and
  `plugins/opsx-controller/README.md` — at the two native routes: a named
  Markdown plan, and a standalone already-authored change driven by
  `opsx-orchestrator`, with upstream OpenSpec commands and skills owning
  per-change work. The Codex bundle copies under `adapters/codex-cli/plugin/`
  are regenerated, not hand-edited.
- Retire `per-change-conclusion-command`, amend `conductor-delegation-contract`
  for its route set, and amend `phase-agent-generation` for its output set and
  its documentation requirement.
- Historical wording is preserved: archived changes, completed plan documents,
  and `docs/handoffs/` records are untouched, and `plan-handoff-gate` is not
  amended here.

## Capabilities

### New Capabilities

None. This change removes a route and narrows two existing contracts; it does
not introduce behavior that needs a new capability.

### Modified Capabilities

- `per-change-conclusion-command`: retire. Every live requirement — change and
  step-list resolution, sub-agent delegation, lifecycle sequencing and handoff,
  the fail-closed gates and retry budget, the installed client surfaces, the
  `opsx-plan`/`opsx-run` boundary, and delegated shell framing — is removed, and
  the capability keeps one supersession requirement stating that it is retired
  and imposes no per-change conclusion obligation.
- `conductor-delegation-contract`: the purpose paragraph stops naming the
  `/opsx-ship` legacy conductor as a parallel route, and one requirement states
  that the capability covers exactly the two native model-level routes plus
  upstream per-change routing. Every existing conductor requirement and its live
  scenarios are preserved unchanged.
- `phase-agent-generation`: the generator's output set is stated as exactly the
  eighteen distributed phase-agent files with no command or skill surface
  family, and the documentation requirement is amended so the documented surface
  is phase-agent-only. The single-canonical-body, template, drift-check, and
  client-metadata requirements are preserved unchanged.

## Impact

- **Deleted source (2,196 lines):** `core/commands/opsx-ship.md` (286),
  `adapters/opencode/agents/opsx-ship.md` (337), four generated surfaces
  (292 + 294 + 319 + 294), the Codex bundle copy (319), and four command
  templates (6 + 8 + 33 + 8), plus the five now-empty directories.
- **Deleted tests (764 lines, 31 tests):** `test_ship_command_surfaces.py`
  (442 lines, 21 tests), `test_ship_conductor_contract.py` (322 lines, 10
  tests), and four ship installer tests.
- **Edited source:** `scripts/generate-phase-agents.py` (single source family, 18
  outputs), `adapters/opencode/install.sh`, `adapters/claude-code/install.sh`,
  `adapters/codex-cli/install.sh`, and
  `tests/adapters/test_generated_phase_agents.py`.
- **Edited tests and docs:** `tests/installer/test_installers.py`, one new
  parity test module, and the nine documentation files named above.
- **Specs:** one capability retired, two amended. The retired capability's
  directory is retained with a single supersession requirement, because OpenSpec
  strict validation rejects a spec whose requirement set is empty and the archive
  flow does not delete a synced capability directory.
- **Not changed:** deterministic `opsx-run` / `opsx-plan` (a later gated change),
  `plan-handoff-gate` (owned by change 7), archived changes, plan documents,
  `docs/handoffs/`, and any run-state under `.opencode/`.
- **Carried by nothing:** no retry budget, store-routing table, zero-finding
  review gate, or mandatory separate verification stage is ported to another
  surface. The behavior leaves with the command.
- **Operator step:** installed ship artifacts disappear only after the adapter is
  reinstalled (they are removed by the installers, not by this change), and an
  already-running session keeps its loaded definition until it restarts.
