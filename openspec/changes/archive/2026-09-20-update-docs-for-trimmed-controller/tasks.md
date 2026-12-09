## 1. Root and orchestrator references

- [x] 1.1 Update `README.md` so it describes the trimmed execution model: correct the "works the same way… Codex CLI" claim to match per-adapter compile/plan-run support, state that a plan missing any stage invoke fails closed, and reword the Orchestrator Reference table row away from "adapter invocation". Confirm the Documentation table's Plan-Authoring Reference row is accurate.
- [x] 1.2 Update `orchestrator/README.md`: remove or reframe the legacy-drive and adapter-default invocation framing, state that direct dispatch is the only execution model and that a plan missing any of `implement_invoke`/`review_invoke`/`archive_invoke` fails closed, state Codex CLI plan-run is unsupported, and point plan-doc authoring at `core/plan-authoring.md`.
- [x] 1.3 Update the repo-root `AGENTS.md` project description and any surface mentions so they describe the trimmed model and route plan authoring to `core/plan-authoring.md`.

## 2. `docs/` and `core/`

- [x] 2.1 Update `docs/adapters.md`: align the per-adapter "What it contains" deployed-file lists (including the deployed `plan-authoring.md` reference) and the capability table, restate the Codex CLI capability as plan-run unsupported (no hand-written stage-invoke opt-in), and mark the `/opsx-drive` deprecation note as historical/removed.
- [x] 2.2 Update `docs/opsx-plan-operator-workflow.md`: ensure the manifest schema tables and prose describe only the current key set (no `invoke`/`max_attempts`), state the fail-closed direct-dispatch requirement, and correct the Codex CLI support statements.
- [x] 2.3 Update `docs/claude-code-parity.md`: align the Codex CLI parity/out-of-scope statement with plan-run being unsupported.
- [x] 2.4 Update `core/README.md` and `core/model-efficiency-workflow.md`: align file listings and descriptions with the trimmed surface, remove legacy drive-path prose, and point plan authoring at `core/plan-authoring.md`.

## 3. Skills and plugin packages

- [x] 3.1 Update `skills/opsx-plan-manifest/references/schema.md`: confirm the key tables list only the current configuration keys (no retired `invoke`/`max_attempts`) and cross-reference `core/plan-authoring.md` for plan-doc authoring.
- [x] 3.2 Rewrite `skills/opsx-controller/SKILL.md` and `skills/opsx-controller/README.md` around plan-level orchestration plus deferral of per-change propose/apply/archive/verify to upstream OpenSpec, keeping the pointer to `core/plan-authoring.md`.
- [x] 3.3 Update `plugins/opsx-controller/README.md` to state plan-level orchestration, point authoring at the shared reference, and describe per-change work going through upstream OpenSpec.

## 4. Verification

- [x] 4.1 Confirm `grep -rn "opsx-drive\|opsx-author\|opsx-verify-auto\|opsx-archive-no-prompt" README.md docs/ core/ skills/ plugins/ AGENTS.md` returns no live workflow references (historical/removal notes excepted).
- [x] 4.2 Confirm every document that mentions plan authoring points at `core/plan-authoring.md` and that no manifest documentation lists retired `invoke`/`max_attempts` keys.
- [x] 4.3 Run `openspec validate --all`, `python3 -m unittest discover -t . -s tests`, and `node tests/opencode/test-opsx-usage-emitter.js`; all pass.
