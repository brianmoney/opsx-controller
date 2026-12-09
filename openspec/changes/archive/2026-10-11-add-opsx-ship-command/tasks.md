# Tasks

## 1. Canonical command body

- [x] 1.1 Author `core/commands/opsx-ship.md`: the client-neutral `/opsx-ship` body with the input contract (single change id, optional inline `STEPS:` block, `tasks.md` fallback), the conductor role and delegation mandate, the ordered upstream OpenSpec lifecycle (resolve → author → validate → apply → verify → review → archive), the fail-closed gates, the bounded review/verify loop, and the final-report content.
- [x] 1.2 Keep the body free of client-specific tokens (no `opencode`, `Claude`, `Codex`, `dsh`, or client tool names); client framing lives only in the adapter frontmatter and preambles.
- [x] 1.3 State the boundary explicitly in the body: no durable state, no phase machine, no retry budget beyond the reviewed bound, no plan manifest, and no change to `opsx-plan` or `opsx-run`.
- [x] 1.4 Require a delegation ledger in the final report (every sub-agent dispatched, and the gate outcome for each lifecycle stage).
- [x] 1.5 Require a client-capability precheck: when the client cannot dispatch sub-agents, stop with a diagnostic and do not perform the work inline.

## 2. OpenCode surface

- [x] 2.1 Add `adapters/opencode/agents/opsx-ship.md` as a conductor agent: `mode: primary`, permissions `edit: deny`, `bash: deny` (no shell allowlist at all — OpenCode matches raw command text with wildcards and cannot exclude `--output`, redirection, pipelines, or chaining, so any allowlisted prefix is a mutation escape), `task: allow`, `question: allow`; every shell command is delegated to a sub-agent. Negative regressions prove `git diff`/`git log` `--output`, redirection, pipelines, and chaining match no allow rule and are denied.
- [x] 2.2 Add `adapters/opencode/commands/opsx-ship.md` with frontmatter `agent: opsx-ship` and the canonical body; confirm OpenCode accepts a custom primary agent name in command frontmatter, falling back to a documented built-in agent plus the permission block if it does not.
- [x] 2.3 Do not add the conductor to `agent-templates/`; it is a hand-authored surface like `opsx-supervisor` and `opsx-plan-author`, not a generated phase agent.

## 3. Claude Code surface

- [x] 3.1 Add `adapters/claude-code/skills/opsx-ship/SKILL.md` with frontmatter `allowed-tools` limited to delegation and read-only tools (`Task`, `Read`, `Glob`, `Grep`, `TodoWrite`) with no `Bash` entry at all (Claude Code prefix `Bash(...)` rules cannot exclude `--output`, redirection, pipelines, or chaining), and excluding `Edit`, `Write`, and `MultiEdit`, so editing, shell mutation, and shell escapes are impossible for the conductor.
- [x] 3.2 Add the namespaced variant `plugins/opsx-controller/skills/opsx-ship/SKILL.md` following the existing `opsx-plan` plugin-skill convention, and list it in `plugins/opsx-controller/README.md`.

## 4. Codex CLI surface

- [x] 4.1 Add `adapters/codex-cli/skills/opsx-ship/SKILL.md` carrying the canonical body and the client-specific preamble.
- [x] 4.2 Ship `adapters/codex-cli/skills/opsx-ship/SKILL.md` as an honest fail-closed surface and remove the nonoperational profile: Codex CLI cannot dispatch a separately writable sub-agent beneath a read-only conductor (spawned agents inherit the parent session permission profile, agent roles cannot override `sandbox_mode`/`permission_profile`/`approval_policy`, and multi-agent depth is a top-level `[agents]` key, not a `[profiles.*]` key), so the skill stops with a precise diagnostic naming the missing capability, ships no invalid profile prerequisite, and the docs and tests validate the refusal rather than claiming a working escalation.
- [x] 4.3 Regenerate the committed Codex plugin bundle with `adapters/codex-cli/install.sh --plugin` so `adapters/codex-cli/plugin/skills/opsx-ship/SKILL.md` is included.

## 5. Generation and drift

- [x] 5.1 Extend `scripts/generate-phase-agents.py` with a command-surface family that renders `core/commands/opsx-ship.md` into the three adapter surfaces (and the plugin variant), reusing the single-placeholder and generated-marker conventions.
- [x] 5.2 Ensure `python3 scripts/generate-phase-agents.py --check` fails when any committed `opsx-ship` surface drifts from the canonical body.
- [x] 5.3 Update the generator's module docstring and any reference to its scope; keep the script filename to avoid breaking existing references.

## 6. Documentation

- [x] 6.1 Add `/opsx-ship` to the `README.md` command surface table and to the "single already-authored change" guidance, distinguishing it from `opsx-run`.
- [x] 6.2 Update `docs/adapters.md` with the new surface per adapter and the Codex sub-agent depth prerequisite.
- [x] 6.3 Point the `skills/opsx-controller` adapter reference at `/opsx-ship` as the interactive one-change path, and note that `opsx-plan`/`opsx-run` remain the deterministic controller entrypoints.

## 7. Tests

- [x] 7.1 Add a drift/content test asserting each committed `opsx-ship` surface matches the canonical body and carries its client-specific capability restriction.
- [x] 7.2 Add a conductor permission-contract test asserting the installed OpenCode agent denies `edit`, denies mutating bash, and allows `task`; follow the `tests/supervisor/test_agent_contracts.py` pattern of installing into a temporary HOME.
- [x] 7.3 Extend `tests/installer/test_installers.py` to assert each supported client installs the new surface (`opencode` command + agent, `claude-code` skill, `codex-cli` skill and plugin bundle entry).
- [x] 7.4 Assert the canonical body and rendered bodies contain no client-specific tokens, mirroring the existing canonical-body token test.

## 8. Verification

- [x] 8.1 Run `openspec validate add-opsx-ship-command --strict`.
- [x] 8.2 Run `python3 -m unittest discover -t . -s tests` from the repository root.
- [x] 8.3 Run `node tests/opencode/test-opsx-usage-emitter.js` from the repository root.
- [x] 8.4 Run `python3 scripts/generate-phase-agents.py --check` and confirm no drift.
- [x] 8.5 Run `bash install.sh --global --verify` and confirm every adapter installs and verifies the new surface.
- [x] 8.6 Run a live `/opsx-ship <change-id>` smoke against a disposable project with a real sub-agent dispatch (for example via the installed OpenCode conductor agent against a temporary project and HOME), capture the delegation ledger showing every unit of work performed by a sub-agent, and confirm that no `.opsx-plan/` state was created or modified.

### Round-4 live smoke evidence (2026-10-11)

Fresh full end-to-end smoke against the current round-3 conductor (post `bash: deny` / `edit: deny` change), so this evidence postdates the change the round-3 review flagged as unverified.

- **Isolated-HOME install:** `HOME=/tmp/opencode/shipsmoke-r4a/home bash install.sh --global --verify` — exit 0 (opencode + claude-code + codex-cli + dsh), with model config at `<iso>/.config/opencode/opencode.jsonc` and `<iso>/models.toml`.
- **Disposable project:** `/tmp/opencode/shipsmoke-r4a/proj` (OpenSpec change `smoke-change`, `design.md` intentionally absent).
- **Run:** `HOME=<iso> opencode run --command opsx-ship --agent opsx-ship --model opencode-go/deepseek-v4.1-flash --auto --format json smoke-change`.
- **Delegation ledger** (`/tmp/opencode/shipsmoke-r4a/run.jsonl`) — 7 genuine `task` dispatches, all `completed`: general (resolve) → general (author `design.md`) → general (validate) → `opsx-implementer` (apply task 1.1) → general (verify) → `opsx-reviewer` (fresh review, 0 critical / 0 warning / 0 note, verdict `pass`) → `opsx-archiver` (archive). Conductor tool use was limited to `read`/`glob`/`todowrite`/`task`; zero `bash`/`edit`/`write` calls.
- **Tool-boundary proof** (`/tmp/opencode/shipsmoke-r4a/probe.jsonl`): a direct conductor probe reports `TOOL_NOT_OFFERED: bash` and `TOOL_NOT_OFFERED: edit`; no `PROOF.txt` could be created.
- **Outcome:** `smoke-artifact.txt` = `ship smoke` (11 bytes); change moved to `openspec/changes/archive/2026-10-11-smoke-change/`; main spec synced to `openspec/specs/smoke/spec.md`; no `.opsx-plan/` created in the disposable project; repo `.opsx-plan/` state hash unchanged (`c711f16c72fd4915dabf84e8ea2bb19f4cb5bb7b571d26c77942989aab72bb99`).
