## 1. Orchestrator execution path

- [x] 1.1 Remove `drive_change()` and the `drive` stage branch from `orchestrator/opsx-plan.py` so the run loop only dispatches implement, review, acceptance, fix, verify, and archive stages
- [x] 1.2 Remove the `invoke` and `max_attempts` configuration keys from the orchestrator loader and run loop
- [x] 1.3 In `lib/orchestrator/planref.py`, fail closed in `load_plan` when any of `implement_invoke`, `review_invoke`, or `archive_invoke` is missing, with an error naming all three required keys; back the check with `planref.is_direct_mode`

## 2. Adapter defaults and compiler guidance

- [x] 2.1 Drop `invoke` from every `ADAPTER_DEFAULTS` entry in `lib/orchestrator/base.py`, retiring the `codex-cli` `$opsx-drive` default
- [x] 2.2 Update `lib/orchestrator/compiler.py` schema guidance and the generated sample so it emits only `implement_invoke`, `review_invoke`, and `archive_invoke` and neither `invoke` nor `max_attempts`
- [x] 2.3 Update `orchestrator/samples/sample-plan.toml` to the reduced direct-dispatch key set

## 3. Tests

- [x] 3.1 Update the `invoke`/`max_attempts` fixtures in `tests/orchestrator/test_opsx_plan.py`, `tests/orchestrator/test_compiler.py`, `tests/orchestrator/test_logs.py`, and `tests/orchestrator/test_telemetry.py`
- [x] 3.2 Remove legacy-drive-mode behavior tests and add a test asserting a plan missing a stage invoke fails closed with an error naming all three keys
- [x] 3.3 Add tests asserting `codex-cli` `ADAPTER_DEFAULTS` defines no legacy `invoke`/`max_attempts` key and that a Codex plan without stage invokes fails closed

## 4. Validation

- [x] 4.1 Confirm `python3 orchestrator/opsx-plan.py status orchestrator/samples/sample-plan.toml` loads cleanly
- [x] 4.2 Run `python3 -m unittest discover -t . -s tests` and `node tests/opencode/test-opsx-usage-emitter.js` and confirm both pass
- [x] 4.3 Confirm `grep -n "drive_change\|ADAPTER_DEFAULTS.*invoke" orchestrator/opsx-plan.py lib/orchestrator/base.py` returns no live code
