# Tasks

## 1. Canonical explore body and generated DSH mode bundle

- [x] 1.1 Add `core/phase-agents/explore.md` as the read-only scout body (preflight packet, status packet, no edits/commits/delegation) and verify `python3 scripts/generate-phase-agents.py --check` reports no `opsx-explore` OpenCode agent while the file carries no client-specific token checked by `test_canonical_bodies_avoid_client_specific_steps`.
- [x] 1.2 Add the DSH distribution to `scripts/generate-phase-agents.py`: templates `adapters/dsh/mode-templates/persona.md.tmpl`, `cordis.patch.yml.tmpl`, `index.js.tmpl`, `package.json.tmpl`, `bundle-README.md.tmpl`, and generated outputs under `adapters/dsh/opsx-modes/`; reject a rendered persona containing `{{` with a clear `GenerateError`, and verify `python3 scripts/generate-phase-agents.py` followed by `--check` reports the widened declared output set as up to date.
- [x] 1.3 Author the preset patch template: nine `@deepseek-ai/dsh-agent-preset` rows with ids `opsx-orchestrator` (display name `OPSX Orchestrator`), `opsx-change-writer`, `opsx-review`, `opsx-integration-auditor`, `opsx-repo-hygiene`, `opsx-split-materializer`, `opsx-implementer`, `opsx-archiver`, `opsx-explore`; each row mounts persona, required tools, and the guard row, with the tool and delegation boundaries from design D2/D3. Verify by parsing the rendered YAML and asserting every preset id, display name, and allowed tool set.
- [x] 1.4 Implement the mode guard template `index.js` for the DSH bundle: per-mode tool allowlist via `ctx.tools.guard()`, delegation denial for workers, and the read-only shell command classifier covering `bash` and `pwsh` arguments, redirection, metacharacters, wrappers, and mutating git/file commands. Verify with a Node unit test (`node --test` or a plain script under `tests/`) exercising allowed and denied commands and tool names against a fake guard context.
- [x] 1.5 Add DSH preset personas as generated outputs from the eight existing canonical bodies plus `explore.md`, with the HTML generator marker comment at the top of each `modes/opsx-*.md`, and verify `python3 scripts/generate-phase-agents.py --check` in both directions (hand-edit detected, temporary render byte-identical).

## 2. DSH installer and retained inventory

- [x] 2.1 Extend `adapters/dsh/install.sh` to resolve DSH role models once before the first write, split each required role identifier at the first `/`, fail closed on an unresolved role or an identifier without a non-empty provider and model, and substitute provider/model/variant tokens into the generated patch with the existing default variants. Verify with isolated-HOME installer tests covering success, a missing slash, and an unresolved role leaving the destination unchanged.
- [x] 2.2 Deploy the generated `opsx-modes/` bundle directory under the scope's DSH support directory in `--global` and `--project` modes without modifying any DSH profile file, and print the `dsh plugin --profile <profile> add <bundle-dir>` activation instruction. Verify both scopes list the bundle files and leave a fake `$DSH_HOME/profiles` tree unchanged.
- [x] 2.3 Update `--verify` to require the support README, `plan-authoring.md`, and every generated bundle file, compare installed personas against the canonical body render, and validate required preset ids; update `--dry-run` to report the bundle path without writing. Verify `--verify` fails on a missing or diverged bundle file, `--dry-run` leaves the tree unchanged, and both remain write-free.
- [x] 2.4 Add the `opsx-modes/` retained inventory paths in `lib/install-common.sh` and keep the old `agents/` directory retired and attribution-based; verify `--verify` reports an attributed retired `agents/` file as present, keeps an unattributable one, and the bundle files are recognized as retained.
- [x] 2.5 Update the DSH support README and `adapters/dsh/templates/project/AGENTS.snippet.md` to describe the installed modes, their activation, and the invocation fields; verify with the support-doc test expecting `opsx-orchestrator`, `.opsx-run/`, and `plan-authoring.md` in the doc.

## 3. Adapter and operator documentation

- [x] 3.1 Update `docs/adapters.md` and `README.md` so DSH is listed as supporting plan-level execution through the selectable `OPSX Orchestrator` mode, with the mode list, activation command, invocation examples, model mapping, and the tested DSH version. Verify the retired ship-surface test still passes and no live doc calls DSH authoring-only.
- [x] 3.2 Update `AGENTS.md`, `core/README.md`, `skills/opsx-controller/SKILL.md`, and `skills/opsx-controller/references/adapters.md` to name DSH modes alongside OpenCode execution and to keep canon that plan-level conduction belongs to `opsx-orchestrator`, now rendered in both clients. Verify `python3 -m unittest discover -t . -s tests` passes the doc tests.
- [x] 3.3 Update `core/plan-authoring.md`'s client namespace note where it states dsh has no agent selection and update the DSH support-doc reference; verify `openspec validate --all --strict` and the plan-validator drift test still pass.

## 4. Test suite updates and integration checks

- [x] 4.1 Update generator tests (`tests/adapters/test_generated_phase_agents.py`, `test_native_agent_inventory.py` where the role set includes `explore`) for the DSH distribution, the widened output count, the `{{` rejection, and the eight-plus-explore canonical bodies; verify the tests fail on a hand-edited DSH output.
- [x] 4.2 Add DSH mode artifact tests under `tests/adapters/` asserting the nine presets, orchestrator tool boundary, worker delegation denial, fixed child-preset mapping, role model mapping, and guard behavior through the generated template; verify with `python3 -m unittest discover -t . -s tests`.
- [x] 4.3 Extend `tests/installer/test_installers.py` for DSH bundle deployment, model rendering from `[adapters.dsh]` and defaults, fail-closed unqualified model, verify/dry-run behavior, no profile-file writes, and no validator pair; verify the targeted tests and full suite pass.
- [x] 4.4 Update affected spec-gated tests for the changed requirement statements (no doc claims DSH authoring-only; the archiver and reviewer body-source checks include the DSH preset) and verify `openspec validate --all --strict`, `python3 scripts/generate-phase-agents.py --check`, and `python3 -m unittest discover -t . -s tests` all pass.

## Workflow follow-up

- After implementation and review, archive the change and verify the DSH installer against a disposable HOME with `bash adapters/dsh/install.sh --global --verify`.
