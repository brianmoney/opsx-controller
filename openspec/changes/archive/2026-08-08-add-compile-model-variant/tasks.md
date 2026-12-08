## 1. Compiler variant resolution

- [x] 1.1 Extend the compile model-resolution helper in `lib/orchestrator/compiler.py` so it returns (or exposes alongside the model) the resolved controller variant from the same `resolve_models(adapter)` result, keeping the existing fail-closed model errors unchanged.

## 2. OpenCode argv variant passthrough

- [x] 2.1 Thread the optional variant through `run_compile_client` / `_build_compile_argv` so the OpenCode compile invocation appends `--variant <variant>` when a variant is resolved, and omits the flag entirely when it is not (including the `--file` prompt path).
- [x] 2.2 Ensure the Claude Code compile argv is unchanged (no variant flag) regardless of whether a controller variant resolved.
- [x] 2.3 Update the `cmd_compile` log line in `orchestrator/opsx-plan.py` to report the variant when one is applied.

## 3. Tests

- [x] 3.1 Add/adjust tests in `tests/orchestrator/test_compiler.py`: argv contains `--variant <value>` when `controller_variant` resolves for opencode; argv has no `--variant` when unresolved; Claude Code argv never carries a variant.
- [x] 3.2 Run `python3 -m unittest discover -t . -s tests` and `node tests/opencode/test-opsx-usage-emitter.js` from the repo root; both suites pass.

## 4. Documentation

- [x] 4.1 Update `models.example.toml` so the variant comments note that compile honors `controller_variant` for OpenCode.
- [x] 4.2 Update any compile-facing doc that describes the compile invocation (`orchestrator/README.md` and/or adapter docs) to mention `--variant` passthrough for OpenCode and its no-op for Claude Code.
- [x] 4.3 Maintainer note: after merge, re-run `bash adapters/opencode/install.sh --global --verify` to deploy the updated orchestrator runtime.
