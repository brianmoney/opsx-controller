## 1. Guidance snippets

- [x] 1.1 Rewrite `adapters/opencode/templates/project/AGENTS.snippet.md` around the upstream/controller division of labor and the installed `plan-authoring.md` pointer
- [x] 1.2 Rewrite `adapters/claude-code/templates/project/CLAUDE.snippet.md` around the same division of labor and reference pointer
- [x] 1.3 Rewrite `adapters/codex-cli/templates/project/AGENTS.snippet.md`, adding that Codex plan-run is unsupported

## 2. Invocation surfaces

- [x] 2.1 Slim `adapters/opencode/commands/opsx-plan.md` to its invocation contract and defer the compile convention to the installed reference
- [x] 2.2 Slim `adapters/claude-code/agents/opsx-plan-author.md` to its invocation contract and defer to the installed reference
- [x] 2.3 Add `adapters/codex-cli/skills/opsx-plan/SKILL.md` that reads the reference project-first with a global fallback and reports honestly with no compile adapter
- [x] 2.4 Add the `opsx-plan` skill to `plugins/opsx-controller/` for Claude plugin parity and defer its conventions to the reference

## 3. Installer and packaging

- [x] 3.1 Deploy the Codex `opsx-plan` skill from `adapters/codex-cli/install.sh` for global, project, and plugin modes and update the plugin packaging path

## 4. Tests and validation

- [x] 4.1 Add installer tests asserting the Codex `opsx-plan` skill deploys globally, per project, and into the plugin bundle
- [x] 4.2 Run `python3 -m unittest discover -t . -s tests` and `node tests/opencode/test-opsx-usage-emitter.js`
