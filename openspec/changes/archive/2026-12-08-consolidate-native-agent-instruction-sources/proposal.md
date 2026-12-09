## Why

Six of the eight OpenCode native roles are still hand-authored files under
`adapters/opencode/agents/`: `opsx-orchestrator`, `opsx-change-writer`,
`opsx-review`, `opsx-integration-auditor`, `opsx-repo-hygiene`, and
`opsx-split-materializer`. They live beside three roles that are already
generated from `core/phase-agents/`, so the repository has two different
answers to "where do I edit an agent instruction?" — and the larger half of the
native contract (about 3,000 lines of body text) has no canonical
client-neutral source at all. `AGENTS.md` and `docs/adapters.md` both tell a
reader to port these bodies to `core/phase-agents/` and to never hand-edit a
rendered agent, which today is impossible for those six files.

This is the next step of the plan because the retirement change deletes the
remaining deterministic distribution surfaces and must not inherit a second,
hand-maintained instruction family.

## What Changes

- Add six canonical, client-neutral bodies to `core/phase-agents/`:
  `orchestrator.md`, `change-writer.md`, `review.md`,
  `integration-auditor.md`, `repo-hygiene.md`, and `split-materializer.md`.
  Each body is the current agent's text below its YAML frontmatter; two
  clauses that name an OpenCode path are restated client-neutrally (see below).
  `core/phase-agents/reviewer.md` (the controller-round `opsx-reviewer` body)
  stays untouched and stays distinct from the new `review.md`.
- Add six thin OpenCode templates under
  `adapters/opencode/agent-templates/`: `opsx-<role>.md.tmpl`. Each carries
  that role's current YAML frontmatter verbatim — description, `mode`,
  `hidden`, model/variant tokens, `steps`, `permission`, and `tools` — plus a
  single `{{phase_body}}` placeholder. No new template directory, and no
  template for any other distribution: these six roles have no counterpart in
  Claude Code, Codex CLI, dsh, or the plugin bundle.
- Give `scripts/generate-phase-agents.py` a **per-spec role set** so the
  render loop stops assuming every distribution renders every role. The five
  non-OpenCode specs keep rendering the three controller-round phases; the
  OpenCode spec renders those three plus the six native roles. Output set:
  5 × 3 + 1 × 9 = 24 committed generated files, 21 templates, 9 canonical
  bodies. dsh, Claude Code, Codex CLI, and the plugin bundle regenerate
  byte-identically — no new file and no changed byte in any of them.
- Make two client-specific references client-neutral in the canonical text and
  relocate the concrete client paths into the OpenCode template:
  `orchestrator.md` names "the reviewer's read-only surface" instead of the
  OpenCode reviewer file for its `source *` / `bash *` deny; and
  `split-materializer.md` resolves "the deployed `plan-authoring.md` reference
  at the client-specific locations named in your agent configuration", with the
  two concrete `.opencode/…` paths stated in the OpenCode template preamble.
- Extend the tests that pin the generated surface: the output count, the
  template count, the client-neutrality scan (now nine bodies), and the
  header/metadata maps that are keyed to three phase names become role-aware or
  stay scoped to the non-native roles; the retired-surface count and the
  native-inventory wording follow.
- Update the three places that document the authored/generated split —
  `docs/adapters.md`, `core/README.md`, and `AGENTS.md` — so no reader is told
  to hand-edit a generated native agent or that the six roles are
  hand-authored.
- No permission, tool grant, stage, tier, gate, handoff, or split-authority
  semantics change. Every `permission:` and `tools:` entry in the six
  frontmatters appears unchanged in the new templates, and the rendered
  frontmatter of each of the six agents is byte-identical to its pre-change
  committed frontmatter.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `phase-agent-generation`: the authored-body inventory becomes one body per
  generated role rather than one per controller-round phase; the canonical
  locations add the six native bodies; the output set and documented surface
  become twenty-four outputs and twenty-one templates, with each distribution
  rendering only the roles it has templates for.
- `conductor-delegation-contract`: records that the conductor's instruction
  body is authored once at `core/phase-agents/orchestrator.md` and rendered to
  the OpenCode agent. No conduct requirement changes.
- `reviewer-corrective-handoff`: records that the native reviewer's body is
  authored once at `core/phase-agents/review.md`, distinct from the
  controller-round `reviewer.md`. No review requirement changes.

## Impact

- New files: six `core/phase-agents/*.md` bodies and six
  `adapters/opencode/agent-templates/opsx-*.md.tmpl` templates.
- Regenerated files: the six `adapters/opencode/agents/opsx-*.md` native
  agents gain a generated-file header and are no longer hand-edited. All
  eighteen existing outputs are byte-identical.
- Edited: `scripts/generate-phase-agents.py`,
  `tests/adapters/test_generated_phase_agents.py`,
  `tests/adapters/test_retired_ship_surfaces.py`,
  `tests/adapters/test_native_agent_inventory.py`, `docs/adapters.md`,
  `core/README.md`, `AGENTS.md`.
- Unchanged by design: `adapters/opencode/install.sh` (it installs
  `adapters/opencode/agents/*.md` wholesale, so the new generated outputs are
  already in its inventory), every other adapter's agents, and
  `core/phase-agents/reviewer.md`.
- Deferred to the retirement change: deleting the controller-round
  `reviewer.md` body, its plugin copies, and its generator entry.
