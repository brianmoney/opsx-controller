## Why

`opsx-plan` resolves the OpenSpec CLI exclusively through `shutil.which("openspec")`, which finds only a globally-installed binary. OpenSpec currently installs its commands and skills per repository, and the project is converging on a global installer that will be the default. Until both install styles are first-class, opsx-plan must not hard-fail when OpenSpec is present only as a repo-local dependency (`node_modules/.bin/openspec`) or only globally.

## What Changes

- Resolve the `openspec` CLI by looking first for a repo-local install (`<repo>/node_modules/.bin/openspec`), then falling back to a global binary on `PATH`.
- Update the `opsx-plan doctor` "openspec" check (and the run-start preflight warnings) to use this repo-first resolution.
- Update the OpenSpec-initialized check to resolve the same way (it drives both the version probe and the `openspec list --json` root probe).
- When no repo-local or global `openspec` is found, fail closed with instructions to initialize OpenSpec (e.g. `npx openspec@latest init`, or `npm install -g @fission-ai/openspec`) instead of the current generic "install openspec" hint.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `plan-operator-cli`: the plan-independent `doctor` environment check for the `openspec` executable changes from "available on `PATH`" to "available repo-locally first, then on `PATH`", with an initialize-OpenSpec remediation when neither is present.

## Impact

- `lib/orchestrator/doctor.py` (`_check_openspec_on_path`, `_installed_openspec_version`, `_check_openspec_initialized`): new repo-first resolver and remediation wording.
- `orchestrator/opsx-plan.py`: two call sites pass the repo root to `_check_openspec_on_path`.
- `tests/orchestrator/test_doctor.py`: updated assertions and a new repo-local-precedence test.
- `docs/opsx-plan-operator-workflow.md`: doctor check description and sample output.
