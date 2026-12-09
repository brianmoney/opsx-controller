## 1. Canonical phase bodies

- [x] 1.1 Create `core/phase-agents/{implementer,reviewer,archiver}.md` by
  extracting the client-neutral text from the OpenCode agents
  (`adapters/opencode/agents/opsx-*.md`): preamble, input-field block, required
  workflow, evidence-based completion and accepted-deferral policy, manual-task
  rule, guardrails/classification/fix-prompt rules, and the final-response
  contract.
- [x] 1.2 Preserve the machine-readable JSON contracts verbatim (implementer
  and archiver success/blocked fields, reviewer verdict/finding fields) and
  keep client-specific steps (tool instructions, CLAUDE.md read step, dsh
  preamble, frontmatter) out of the bodies.

## 2. Adapter templates

- [x] 2.1 Add `adapters/<adapter>/agent-templates/opsx-<phase>.<ext>.tmpl` for
  OpenCode, Claude Code, Codex CLI, dsh, and the Claude plugin, each with a
  single `{{phase_body}}` placeholder.
- [x] 2.2 Move the existing client-specific metadata and step text into the
  matching template: OpenCode frontmatter/permissions and `{env:}` tokens,
  Claude Code `tools`/`model: inherit`/`effort`, Codex TOML
  `sandbox_mode`/model/effort, dsh H1 preamble and no frontmatter.

## 3. Generator and generated outputs

- [x] 3.1 Add stdlib `scripts/generate-phase-agents.py` rendering the
  OpenCode, Claude Code, Codex, and dsh agents plus the Codex plugin and
  `plugins/opsx-controller` agent copies, deterministically and with the
  generated header (design D2/D3).
- [x] 3.2 Add a `--check` mode that exits non-zero listing any output that
  differs from the committed file.
- [x] 3.3 Regenerate and commit all outputs, including
  `adapters/codex-cli/plugin/agents/opsx-archiver.toml` and the Claude plugin
  agents.

## 4. Tests

- [x] 4.1 Add `tests/adapters/test_generated_phase_agents.py`: render into a
  temporary directory, byte-compare every output, assert single-placeholder
  templates, and assert preserved metadata (`{env:}` tokens present, Codex
  sandbox modes, Claude tools/effort, dsh files without frontmatter).
- [x] 4.2 Extend `tests/adapters/test_phase_completion_instructions.py`:
  include the archiver in the Codex bundle parity check and add Claude plugin
  parity against the generated Claude Code agents.
- [x] 4.3 Ensure the suite leaves the tracked tree clean; update
  `tests/installer/test_installers.py` only if regeneration makes an assertion
  stale.

## 5. Documentation

- [x] 5.1 Document authored versus generated files and the regeneration
  command in `AGENTS.md`, `docs/adapters.md`, and `core/README.md`.

## 6. Validation

- [x] 6.1 Run `python3 -m unittest discover -t . -s tests`,
  `node tests/opencode/test-opsx-usage-emitter.js`,
  `openspec validate --all --strict`, and the generator's `--check` mode.
