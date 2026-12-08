## 1. Repo-first openspec resolver

- [x] 1.1 Add `_OPENSPEC_BIN_NAMES = ("openspec", "openspec.cmd", "openspec.exe")` and a `_resolve_openspec_binary(repo)` helper in `lib/orchestrator/doctor.py` that returns `repo/node_modules/.bin/openspec` when present, else `shutil.which("openspec")`, else `None`
- [x] 1.2 Update `_check_openspec_on_path` to accept `repo` and resolve via `_resolve_openspec_binary`; rename its label to "openspec available (repo or global)" and change the failure remediation to instruct `npx openspec@latest init` (or `npm install -g @fission-ai/openspec`)
- [x] 1.3 Update `_installed_openspec_version` to accept `repo` and resolve via `_resolve_openspec_binary`
- [x] 1.4 Update `_check_openspec_initialized` to resolve via `_resolve_openspec_binary(repo)`, pass `repo` to `_installed_openspec_version`, and use the initialize-OpenSpec remediation when no binary is found

## 2. Entrypoint call sites

- [x] 2.1 Pass `repo` to `doctor._check_openspec_on_path(repo)` in `run_doctor_checks` (`orchestrator/opsx-plan.py`)
- [x] 2.2 Pass `repo` to `doctor._check_openspec_on_path(repo)` in `run_preflight_warnings` (`orchestrator/opsx-plan.py`)

## 3. Tests

- [x] 3.1 Update the two `_check_openspec_on_path` tests in `tests/orchestrator/test_doctor.py` to pass `self.repo` and assert the new remediation text
- [x] 3.2 Add a test that `_check_openspec_on_path` passes when `self.repo/node_modules/.bin/openspec` exists and `shutil.which` returns `None`
- [x] 3.3 Update the two `_installed_openspec_version` tests to pass `self.repo`
- [x] 3.4 Confirm the existing `_check_openspec_initialized` tests still pass (temp repo has no local `node_modules`, so they fall through to the mocked `shutil.which`)

## 4. Documentation

- [x] 4.1 Update the doctor check table row and the sample doctor output in `docs/opsx-plan-operator-workflow.md` to reflect the new label and repo-first resolution

## 5. Verification

- [x] 5.1 Run `python3 -m unittest discover -t . -s tests`
- [x] 5.2 Run `node tests/opencode/test-opsx-usage-emitter.js`
- [x] 5.3 Run `openspec validate resolve-openspec-repo-first --strict`
