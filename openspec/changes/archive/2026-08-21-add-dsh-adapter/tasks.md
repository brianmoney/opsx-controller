# Tasks: add-dsh-adapter

## 1. Worker shim

- [x] 1.1 Create `adapters/dsh/bin/opsx-dsh-worker` (Python 3, stdlib only, executable) with CLI parsing for `--role {implementer,reviewer,archiver}` plus the worker input block as the final positional argument
- [x] 1.2 Implement binary resolution in the shim: `$DSH_BINARY` (path or `PATH` lookup) → `shutil.which("dsh")` → pinned `["npx", "--yes", "@deepseek-ai/dsh@0.1.0-rc.7"]` fallback constant with a re-validation comment; fail closed with a diagnostic naming all three sources when none resolve
- [x] 1.3 Implement role-instruction lookup (project `.opsx-controller/dsh/agents/` relative to cwd first, then global `~/.config/opsx-controller/dsh/agents/`), failing closed with a diagnostic when the role file is missing
- [x] 1.4 Implement model-to-patch mapping: split `OPSX_<ROLE>_MODEL` into provider/model, apply the built-in `deepseek` → `deepseek-official` map plus the `OPSX_DSH_PROVIDER_MAP` JSON overlay, write a flat entry-override YAML patch (`agent-default-model`) under `$DSH_HOME/patches/`, and append `--patch <file>`; no model env → no `--patch`; never write secrets into patches or prompts
- [x] 1.5 Implement controlled runtime env: `DSH_HOME` precedence (ambient `DSH_HOME` → `OPSX_DSH_HOME` → default user state dir), default `DSH_PERMISSION_MODE=workspace-write` / `DSH_TOOLS_MODE=code` / `DSH_TELEMETRY_DISABLED=1` without overriding operator-set values, and write the stable startup `AGENTS.md` into `DSH_HOME` only when absent
- [x] 1.6 Implement prompt composition (role instructions + worker input block) and final `os.execvpe` into `dsh --profile headless [--patch …] <prompt>`, structured as `build_argv()`/`main()` so tests never exec

## 2. Adapter package

- [x] 2.1 Create `adapters/dsh/agents/opsx-implementer.md` carrying the full implement phase workflow per the dsh-adapter spec (input parsing, live OpenSpec status/instructions, state file, context cache, task reread, fix-prompt priority, minimal edits, immediate task marking, no git mutations, exactly one final JSON object)
- [x] 2.2 Create `adapters/dsh/agents/opsx-reviewer.md` carrying the full review phase workflow per the spec (strict finding classification, all-counts-zero pass gate, fix prompt on fail, exactly one final JSON object)
- [x] 2.3 Create `adapters/dsh/agents/opsx-archiver.md` carrying the full archive phase workflow per the spec (explicit commit scope incl. change-directory deletion staging, fail-closed ambiguity, delta spec sync, dated archive move, exact commit message, restore on commit failure, exactly one final JSON object)
- [x] 2.4 Create `adapters/dsh/support/opsx-controller-state-README.md` and `adapters/dsh/templates/project/AGENTS.snippet.md` (dsh reads project `AGENTS.md` from cwd natively)
- [x] 2.5 Create `adapters/dsh/install.sh` sourcing `lib/install-common.sh`: `--global` installs the shim to `~/.local/bin` and role/support files to `~/.config/opsx-controller/dsh/`; `--project <path>` installs role/support files to `<project>/.opsx-controller/dsh/`; both run `load_model_env dsh` and call `scripts/install-orchestrator.sh`; usage error on no mode
- [x] 2.6 Add the Node type-stripping check to the installer: when `node` is present but `process.features.typescript` is falsy, or neither `dsh` nor `npx` is detectable, print a warning naming the check (warn, not fail)

## 3. Orchestrator registry

- [x] 3.1 Add `ADAPTER_CLIENTS["dsh"] = "dsh"` and `ADAPTER_DEFAULTS["dsh"]` (state file `.opsx-controller/{change}.json`; invokes `opsx-dsh-worker --role implementer|reviewer|archiver`) to `lib/orchestrator/base.py`
- [x] 3.2 Add `COMPILE_CLIENTS["dsh"] = {"executable": "dsh", "supported": False}` to `lib/orchestrator/compiler.py`
- [x] 3.3 Add the dsh installer mapping in `lib/orchestrator/doctor.py` and make the dsh executable check accept `dsh` or `npx` on `PATH` (pinned fallback means dsh itself need not be installed)
- [x] 3.4 Verify telemetry model attribution for dsh stages falls back to invocation config (no `--agent`/`--model` in the invoke); add `telemetry.py` agent-dir entries only if verification shows a gap

## 4. Config and docs

- [x] 4.1 Add an `[adapters.dsh]` example table to `models.example.toml`
- [x] 4.2 Update `docs/adapters.md` with a dsh section (shim contract, binary resolution, model patch, env, install modes, Node requirement)
- [x] 4.3 Update adapter rosters in `README.md`, `core/README.md`, `orchestrator/README.md`, and `AGENTS.md` (including the Maintainer Notes installer list)
- [x] 4.4 Add the dsh note to `core/plan-authoring.md` command namespaces (no slash commands; `opsx-run` unsupported, like Codex CLI) and to `skills/opsx-plan-manifest/references/schema.md` plus its synced copies
- [x] 4.5 Regenerate `scratchpad/golden/*compile-help.out` golden files (the `--adapter` choices list widens with the new `COMPILE_CLIENTS` entry)

## 5. Tests

- [x] 5.1 Create `tests/adapters/` package with `__init__.py` and `test_opsx_dsh_worker.py`: binary-resolution order with fake executables, `$DSH_BINARY`, and fake `npx` on a synthetic `PATH`; patch-file content and provider overlay; env defaults and operator-override preservation; `DSH_HOME` precedence; prompt composition; missing-role-file failure — no real dsh, no exec
- [x] 5.2 Add `DshAdapterDefaultsTests` to `tests/orchestrator/test_opsx_plan.py` mirroring the claude-code suite: dsh defaults resolve, plan overrides win, direct path dispatches via mocked `invoke_direct_stage`
- [x] 5.3 Add dsh cases to `tests/installer/test_installers.py`: run the real `install.sh --global` under a fake `$HOME` and assert shim, role files, support files, and orchestrator runtime deployment
- [x] 5.4 Add dsh cases to `tests/orchestrator/test_doctor.py`: installer mapping and the `dsh`-or-`npx` executable check
- [x] 5.5 Add the unsupported-adapter compile rejection case for dsh to `tests/orchestrator/test_compiler.py`

## 6. Validation

- [x] 6.1 Run `python3 -m unittest discover -t . -s tests` from the repository root and fix any failures
- [x] 6.2 Run `node tests/opencode/test-opsx-usage-emitter.js` from the repository root and fix any failures
- [x] 6.3 Run `openspec validate add-dsh-adapter --strict` and fix any findings
