## 1. Author the reference document

- [x] 1.1 Create `core/plan-authoring.md` with the before-writing checklist (`AGENTS.md`, source material, `openspec/config.yaml`, `openspec/specs/`, active and archived change ids)
- [x] 1.2 Document the document structure contract: frontmatter, `## Phase N:` and `### Change:` headings, six change-body fields in order, and closing sections including `## Suggested Manual Gates`
- [x] 1.3 Document the eleven-rule machine-read compile convention and the four dependency forms with a worked example and summary table
- [x] 1.4 Document command-namespace disambiguation (upstream `/opsx-*` per-change vs opsx-controller plan-level) and the client-specific spellings, with the rule to verify the repository's actual registration
- [x] 1.5 Document current OpenSpec facts: `skip_specs: true` for docs-only/refactor changes and nested capability folders under `openspec/specs/`
- [x] 1.6 Document loop-aware scoping heuristics: one concern per change, executable success parameters, create-stage scope discipline, real-only edges, gates on judgment, runnable-horizon rule, security sequencing, and separating extraction from behaviour change
- [x] 1.7 Document self-verification (dependency scan, `opsx-plan compile` self-check, honest manual fallback) and a pointer to the `opsx-plan-manifest` skill for the TOML half

## 2. Deploy through the shared orchestrator installer

- [x] 2.1 In `scripts/install-orchestrator.sh`, copy `core/plan-authoring.md` to `plan-authoring.md` under the global runtime dir (`~/.local/lib/opsx-controller/`) and the project runtime dir
- [x] 2.2 Ensure repeated installs overwrite the managed reference so it is refreshed, not left stale

## 3. Deploy through each adapter installer

- [x] 3.1 In `adapters/opencode/install.sh`, install the reference into the global and project `opsx-controller` support directories and print the deployed path
- [x] 3.2 In `adapters/claude-code/install.sh`, install the reference into the global and project `opsx-controller` support directories and print the deployed path
- [x] 3.3 In `adapters/codex-cli/install.sh`, install the reference into the global and project `opsx-controller` support directories (including the plugin packaging path) and print the deployed path
- [x] 3.4 In each adapter's `--verify` mode, compare the deployed copy against `core/plan-authoring.md` and report match, differ, or missing with the path

## 4. Tests and verification

- [x] 4.1 Add installer tests asserting the shared orchestrator install deploys `~/.local/lib/opsx-controller/plan-authoring.md` with repository content
- [x] 4.2 Add installer tests asserting each adapter deploys the reference globally and into a project support directory
- [x] 4.3 Add assertions that installer output and `--verify` name the reference path and status
- [x] 4.4 Run `python3 -m unittest discover -t . -s tests` and `node tests/opencode/test-opsx-usage-emitter.js` from the repository root and confirm both pass
