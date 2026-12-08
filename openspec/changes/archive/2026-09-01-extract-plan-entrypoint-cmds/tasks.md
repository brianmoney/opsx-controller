## 1. Baseline and shared wiring

- [x] 1.1 Fix the 4 currently-failing tests (stale `$HOME` assertion in `tests/orchestrator/test_opsx_plan.py`; `repo=` kwarg missing from `fake_cmd_status_inner` fakes in `tests/orchestrator/test_delivery.py`) and record a green-suite baseline count
- [x] 1.2 Capture golden `opsx-plan status`, `logs`, `doctor`, `models show`, `approve --help`, and `use` outputs on a fixture repo for byte-compare after the move

## 2. Extract status command

- [x] 2.1 Create `lib/orchestrator/cmd_status.py` with `cmd_status`, `cmd_status_inner`, `display_order`, and `_print_model_banner` moved verbatim from the entrypoint
- [x] 2.2 Wire the `status` argparse dispatch to `cmd_status.cmd_status` and re-point moved-module references to engine helpers through the entrypoint module object (design D3)
- [x] 2.3 Move status-related tests to `tests/orchestrator/test_cmd_status.py`, update import and patch targets, and verify the golden status output is byte-identical

## 3. Extract gate commands

- [x] 3.1 Create `lib/orchestrator/cmd_gates.py` with `cmd_approve`, `cmd_accept`, `cmd_reset`, and `resolve_changes` (including the shared plan-positional heuristic)
- [x] 3.2 Wire the `approve`, `accept`, and `reset` argparse dispatch to the new module and re-point references per design D3
- [x] 3.3 Move gate-related tests to `tests/orchestrator/test_cmd_gates.py`, update import and patch targets, and verify no test is deleted or skipped

## 4. Extract remaining operator commands

- [x] 4.1 Create `lib/orchestrator/cmd_use.py` and `lib/orchestrator/cmd_archive_plan.py` (with `_git_mv_or_rename`), wire dispatch, and move their tests
- [x] 4.2 Create `lib/orchestrator/cmd_models.py` (`cmd_models_show`, `cmd_models_env`, `cmd_models_init`, `_resolve_models_adapter`), wire the `models` subparsers, and move their tests
- [x] 4.3 Create `lib/orchestrator/cmd_doctor.py` and `lib/orchestrator/cmd_logs.py` (with `_describe_filters`, `_tail_log`, `_follow_log`), wire dispatch, and move their tests from `test_opsx_plan.py`/`test_logs.py`
- [x] 4.4 Create `lib/orchestrator/cmd_run_one.py`, wire both the `run-one` subparser and the `opsx-run` executable-name dispatch in `main()` to it, and move its tests

## 5. Entrypoint cleanup and verification

- [x] 5.1 Remove the extracted definitions and now-unused imports from `orchestrator/opsx-plan.py`; confirm `run`, `compile`, and the dispatch engine remain intact and the file is materially smaller. Re-point the retained bodies' calls to moved helpers through the new modules: `cmd_run` calls `cmd_status.cmd_status_inner(...)` (was entrypoint-local `cmd_status_inner`) at the three call sites, and `cmd_run`/`cmd_compile` continue to call the entrypoint-local `write_active_plan`.
- [x] 5.2 Add a smoke test per moved command asserting a patched engine definition is observed (wrong-module patch must fail), and a test that importing each new module does not parse args, spawn processes, or touch `.opsx-plan/`
- [x] 5.3 Run the mechanical import-cycle check over `lib/orchestrator/` and verify no `spec_from_file_location` entrypoint load exists inside `lib/`
- [x] 5.4 Run the full suite (`python3 -m unittest discover -t . -s tests` and `node tests/opencode/test-opsx-usage-emitter.js`), confirm test count is at least the baseline, and byte-compare the golden outputs from 1.2
- [x] 5.5 Run `openspec validate extract-plan-entrypoint-cmds --strict` and re-run the global installer (`bash adapters/opencode/install.sh --global --verify`) to deploy the new modules
