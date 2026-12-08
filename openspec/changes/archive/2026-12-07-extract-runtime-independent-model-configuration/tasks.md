# Tasks: extract-runtime-independent-model-configuration

Every task is complete only when the named command runs and produces the stated
result. All 30 tasks in this file are complete and each was verified by the
command stated beside it. No installer was executed against the operator's real
`$HOME`, no runtime module was deleted, and no commit was made by the
implementer.

Ordering rule: the entry point and its tests land and pass before any installer
calls it, and the installer is rewired and re-verified before the sample file and
the spec deltas are finalized, so no surface names a tool that is absent or
failing at the moment it is written. This is an ordering intent inside one round,
not a mid-change commit: the archiver produces the single commit at archive time.

## 1. Entry point source

- [x] 1.1 Add `scripts/models_config.py`: a small resolver/validation module that
  accepts exactly one `--adapter <name>` selector, resolves the four required
  roles and their variants through the retained `lib.models` package (adding the
  correct `lib` parent to `sys.path` by layout: the parent of `scripts/`, then
  `../lib/opsx-controller`, then `../lib` relative to its own resolved path),
  prints shell-evaluable `export` lines for the four required roles and every
  resolved variant plus any resolved unsupported role, prints identifier-syntax
  findings and advisory variant-label findings on stderr naming each role (a
  resolved variant is a pass-through value: it is never rejected, never changes
  the exit code, and never suppresses an export), reports a present but
  unreadable or unparseable configuration file by reusing the
  `lib.models.resolver.ModelConfigError` text and exiting `1`, seeds
  `~/.config/opsx-controller/models.toml` with exactly the four required roles
  (and any supplied `OPSX_<ROLE>_VARIANT`) only when neither configuration file
  exists and all four `OPSX_<ROLE>_MODEL` values are present, never writes when a
  configuration file exists, and returns exit `0` (resolved and printed), `1`
  (fail-closed configuration), `2` (usage/IO). It imports only the standard
  library plus `lib.models`, and never imports `orchestrator`, `lib.orchestrator`,
  or `lib.supervisor`. Verify:
  `python3 scripts/models_config.py --adapter opencode` with no file and
  `OPSX_CONTROLLER_MODEL`/`OPSX_IMPLEMENTER_MODEL`/`OPSX_REVIEWER_MODEL`/
  `OPSX_ARCHIVER_MODEL` exported into a temporary `HOME` exits 0 and prints four
  `export OPSX_*_MODEL=` lines, and
  `python3 scripts/models_config.py` exits 2.

- [x] 1.2 Add `scripts/opsx-models` as an executable (`chmod 0755`)
  `#!/usr/bin/env python3` shim that resolves `models_config.py` from its own
  directory first, then `../lib/opsx-controller/`, then `../lib/`, delegates
  `main`, propagates its exit code, and reports every searched path with exit 2
  when no module resolves. It does not reuse the `opsx-plan` name. Verify:
  `test -x scripts/opsx-models` succeeds,
  `./scripts/opsx-models --adapter opencode` exits 0 in the same temporary-`HOME`
  setup as 1.1, `./scripts/opsx-models` exits 2, and
  `grep -c "opsx-plan" scripts/opsx-models` prints `0`.

## 2. Entry-point tests

Each task adds a named case to `tests/scripts/test_models_config.py` (new module
beside the existing `tests/scripts/__init__.py`), each independently runnable with
`python3 -m unittest tests.scripts.test_models_config -v`. Temporary `HOME` and
repository directories are created per test; no test reads or writes the real
user configuration.

- [x] 2.1 Add the seed-and-resolve case: no configuration file at either
  location, all four `OPSX_<ROLE>_MODEL` values present, and one
  `OPSX_<ROLE>_VARIANT` present — assert exit 0, that the user-global file is
  created, that it contains exactly `controller`, `implementer`, `reviewer`,
  `archiver` and the supplied variant and no other role, and that the emitted
  exports equal the values it was seeded from. Verify:
  `python3 -m unittest tests.scripts.test_models_config -v` exits 0 and the run
  names this test.

- [x] 2.2 Add the fail-closed missing-environment case: no configuration file and
  one or more `OPSX_<ROLE>_MODEL` values missing or whitespace-only — assert
  non-zero exit `1`, no file created at either configuration path, and a
  diagnostic naming every missing `OPSX_<ROLE>_MODEL` variable (the D3
  `missing OPSX_<ROLE>_MODEL for: <roles>; would have seeded <path>` line; the
  test asserts the names and the would-have-seeded path, not the line grouping).
  Include a case with all four absent and a case with exactly one absent, so
  "names every missing variable" is proven beyond a single-role accident. Verify:
  `python3 -m unittest tests.scripts.test_models_config -v` exits 0 and the run
  names both cases.

- [x] 2.3 Add the existing-complete-file case: a user-global file that defines the
  four required roles for the adapter — assert exit 0, that the emitted exports
  equal `lib.models.resolve`'s result for the same file and environment, and that
  the file's bytes and `st_mtime_ns` are identical after the run and after a
  second consecutive run. Verify:
  `python3 -m unittest tests.scripts.test_models_config -v` exits 0 and the run
  names this test.

- [x] 2.4 Add the existing-incomplete-file case: an existing file that omits a
  required role — assert exit `1`, a diagnostic naming both the role and the
  consulted file, that the bytes are identical after the run, and that no file
  was created at the other configuration path. Include the repository-local and
  the user-global variant, so the named file is proven to be the consulted one.
  Verify: `python3 -m unittest tests.scripts.test_models_config -v` exits 0 and
  the run names both variants.

- [x] 2.5 Add the unsupported-keys case: a file that defines
  `implementer_escalation`, `acceptance_reviewer`, and an `[allowlist]` table
  alongside the four required roles — assert exit 0, no diagnostic rejecting the
  file, and that the four required exports are unaffected. Verify:
  `python3 -m unittest tests.scripts.test_models_config -v` exits 0 and the run
  names this test.

- [x] 2.6 Add the taxonomy, parity, and containment cases: exit `2` for a missing
  `--adapter`, an unknown option, and a positional argument, distinguished from
  exit `1`; parity of the entry point's stdout with the four `OPSX_*_MODEL`
  exports when invoked as `python3 scripts/models_config.py` and as
  `./scripts/opsx-models`; and a static assertion over the module's syntax tree
  that its imports are an allowlist (standard library plus `lib.models`) with no
  `orchestrator`/`lib.orchestrator`/`lib.supervisor` import, no `subprocess` or
  `os.system`, and no write mode on an `open` of a path. Record in the test's
  docstring that the static scan reduces rather than proves the absence of
  process launches. Verify:
  `python3 -m unittest tests.scripts.test_models_config -v` exits 0 and the run
  names the taxonomy, parity, and containment tests.

- [x] 2.7 Add the identifier-diagnostic cases, one assertion each, all against a
  temporary `HOME`:
  (a) opencode with `[adapters.opencode].reviewer = "gpt-5.4"` — assert exit `0`,
  the four `OPSX_*_MODEL` exports present, and stderr carrying the line
  `reviewer: 'gpt-5.4' is missing the required 'provider/' prefix that the
  opencode adapter requires` (the `resolver.validate` wording);
  (b) claude-code with `[adapters.claude-code].implementer =
  "deepseek/deepseek-v4-pro"` — assert exit `0` and stderr containing
  `implementer: 'deepseek/deepseek-v4-pro' is a provider-prefixed identifier,
  which the claude-code adapter does not accept`;
  (c) opencode with **both** `reviewer = "gpt-5.4"` and `archiver = "gpt-5.4"` —
  assert exit `0` and one diagnostic line per role, with both role names
  present, proving validation reports every violating role rather than stopping
  at the first;
  (d) a control run over the same file with `archiver` removed — assert exit `1`
  naming `archiver` and the file, so the only fatal path is the missing role, not
  the identifier finding.
  Verify: `python3 -m unittest tests.scripts.test_models_config -v` exits 0 and
  the run names each of the four cases.

- [x] 2.8 Add the variant-label cases, proving the label is a pass-through value
  that is reported when out of set and never rejected: (a) `[adapters.opencode]`
  with `reviewer_variant = "xhigh"` — assert exit `0`,
  `OPSX_REVIEWER_VARIANT='xhigh'` on stdout, the four model exports unaffected,
  and stderr **containing** exactly the line
  `reviewer: variant 'xhigh' is not one of the documented variant labels`
  (asserted with `assertIn`, so a run that emits no advisory for `xhigh` fails
  this case rather than passing it); no other variant diagnostic is permitted,
  and the advisory is non-fatal — `high`/`medium`/`low`/`max` stay advisory-only,
  no admission control is introduced, and the exit code stays `0`;
  (b) `reviewer_variant = "ultra"` (not a documented label) — assert exit `0`, the
  same four model exports, the same `reviewer` model export unaffected, and stderr
  containing
  `reviewer: variant 'ultra' is not one of the documented variant labels`;
  (c) `reviewer_variant = 5` and `reviewer_variant = "   "` — assert exit `0`,
  no `OPSX_REVIEWER_VARIANT` export for `reviewer`, and no variant diagnostic,
  proving a non-string and a whitespace-only variant are absent rather than
  errors;
  (d) the negative control `[adapters.opencode].reviewer_variant = "high"`
  (a member of the documented advisory set) — assert exit `0`,
  `OPSX_REVIEWER_VARIANT='high'` on stdout, and stderr carrying **no** line
  matching `variant '` at all, so the advisory is proven to fire only for a
  label outside the documented set rather than unconditionally. Verify:
  `python3 -m unittest tests.scripts.test_models_config -v` exits 0 and the run
  names each of the four cases.

- [x] 2.9 Add the unreadable-configuration case: an existing user-global file
  chmod `000` (skipped with `unittest.skipIf(os.geteuid() == 0, ...)`, because
  root reads it anyway). Assert exit `1`, stderr containing
  `cannot read model configuration file <path>` with the path, no complete
  four-role export set on stdout, the file's bytes unchanged, no file created at
  the repository-local or any other configuration path, and a full recursive
  before/after manifest of the temporary `HOME` (relative path, size, and
  content hash per regular file, plus directories) identical. Verify:
  `python3 -m unittest tests.scripts.test_models_config -v` exits 0 and the run
  names this test (or reports it skipped as root, and is run non-root once in
  the round's evidence).

- [x] 2.10 Add the malformed-configuration cases: (a) a file whose body is not
  valid TOML (for example `[defaults\nreviewer = `) and (b) a file containing
  bytes that are not UTF-8 — assert for each: exit `1`, stderr containing
  `invalid TOML in model configuration file <path>` with the path, no complete
  four-role export set on stdout, the file's bytes unchanged, no other
  configuration file created, and the temporary `HOME` manifest unchanged.
  Verify: `python3 -m unittest tests.scripts.test_models_config -v` exits 0 and
  the run names both cases.

- [x] 2.11 Add the TOML-valid but structurally wrong cases: (a) `[adapters]` with
  `opencode = "not-a-table"`, and (b) `[adapters.opencode]` with `reviewer = 42`.
  Assert for each: exit `1`; a diagnostic naming the unresolved role and the
  consulted file (`reviewer is unresolved; define it in <path>` for (b), and the
  first unresolved required role for (a)); the file's bytes unchanged; and no
  `invalid TOML` diagnostic, proving the structural case fails closed through the
  unresolved-role class rather than being reported as a parse error. Verify:
  `python3 -m unittest tests.scripts.test_models_config -v` exits 0 and the run
  names both cases.

- [x] 2.12 Add the seeding write-set case: full recursive before/after manifest of
  the temporary `HOME` across a seeding run (no configuration file, all four
  `OPSX_<ROLE>_MODEL` present). Assert exactly one new regular file —
  `.config/opsx-controller/models.toml` — and only its parent directory, and no
  other added, removed, or modified path anywhere under `HOME`. Run
  `git status --porcelain --untracked-files=all` in the repository before and
  after the same test process and assert both outputs are empty, proving the
  seed wrote nothing inside the repository. Verify:
  `python3 -m unittest tests.scripts.test_models_config -v` exits 0 and the run
  names this test.

## 3. Installer wiring

These regressions are shaped around the ladder as it really is: a configuration
file value outranks the ambient `OPSX_*_MODEL`/`OPSX_*_VARIANT` variable for the
same role, and a first run with no file **seeds** the file from the environment.
A file, once seeded, is the authority — so changing an installed role after the
first run means editing `models.toml` (3.3), while a role or variant that no file
entry supplies comes from the environment (3.4). A test that changes only the
environment after a seeded run proves nothing, because the seeded file wins.

- [x] 3.1 Rewrite `lib/install-common.sh:load_model_env` to make one call to
  `"$OPSX_CONTROLLER_ROOT/scripts/opsx-models" --adapter "$adapter"`, capturing
  its stdout only and leaving its stderr connected to the installer's stderr (no
  `2>&1`, so the advisory variant and seeded-file diagnostics are reported to the
  operator instead of being folded into the shell text that gets evaluated),
  evaluate the captured stdout on success, and on any non-zero exit print a
  four-role example (no `implementer_escalation` line) and `exit 1`. Remove the
  `opsx-plan models env` / `models init` invocations and the
  seed-and-retry branch. Keep `OPSX_MODEL_ROLES`, `install_supervised_agents`, and
  `verify_supervised_agents_and_skill` unchanged. Verify:
  `grep -n "opsx-plan" lib/install-common.sh` returns no match,
  `grep -n "implementer_escalation" lib/install-common.sh` returns no match, and
  `bash -n lib/install-common.sh` exits 0.

- [x] 3.2 Add the first-run seeding and resolution regression: run
  `bash adapters/opencode/install.sh --global` with `HOME` at a temp directory,
  no configuration file at either location, and the four `OPSX_*_MODEL` values
  (plus one `OPSX_<ROLE>_VARIANT`) in the environment. Assert exit `0`; that
  `<tmp>/.config/opsx-controller/models.toml` exists and contains exactly the
  four required roles (and the supplied variant) and no other role; that a full
  recursive before/after manifest of `<tmp>` shows the seeded file as the only
  new configuration path; and that
  `grep -n '^model:' <tmp>/.config/opencode/agents/opsx-reviewer.md` shows the
  supplied reviewer model. State in the test's docstring that the follow-up
  resolution for any later run comes from this seeded file, not from the
  environment. Verify: `python3 -m unittest tests.installer.test_installers -v`
  exits 0 and the run names this test.

- [x] 3.3 Add the effective-configuration-change regression, shaped around the
  real ladder: reuse the successful install of 3.2. First capture the rendered
  `opsx-reviewer.md` `model:`/`variant:` lines and assert they equal the seeded
  values, so the starting point is proven. Then **edit the temporary
  `models.toml`** to add `[adapters.opencode]` with a different `reviewer`
  identifier and `reviewer_variant = "minimal"`, leaving `OPSX_REVIEWER_MODEL`
  and `OPSX_REVIEWER_VARIANT` in the environment at the seeded values, and re-run
  the same installer. Assert exit `0`;
  `grep -n '^model:' <tmp>/.config/opencode/agents/opsx-reviewer.md` shows the
  file's identifier and `^variant:` shows `"minimal"` — only possible if the
  configuration file outranks the environment, which is the ladder the entry
  point reuses; and the other three installed agents still carry their seeded
  models unchanged. Verify:
  `python3 -m unittest tests.installer.test_installers -v` exits 0 and the run
  names this test.

- [x] 3.4 Add the environment-only resolution regression with no seeding
  possible: with a temp `HOME` that already holds a four-role
  `models.toml` carrying **no** variant keys, export `OPSX_REVIEWER_VARIANT=high`
  and an `OPSX_REVIEWER_MODEL` different from the file's value, then run the
  installer. Assert exit `0`; that the rendered `opsx-reviewer.md` carries the
  file's model (config beats environment) and `variant: "high"` from the
  environment (no file entry, so the ladder reaches the ambient variable); that
  the diagnostic "seeded" line is absent, because a present file means seeding
  cannot occur; and that the configuration file's bytes and `st_mtime_ns` are
  unchanged. Verify: `python3 -m unittest tests.installer.test_installers -v`
  exits 0 and the run names this test.

- [x] 3.5 Add the failed-install destination regression: install successfully once
  into a temp `HOME`, capture a full recursive manifest of the whole install
  destination tree `<tmp>/.config/opencode` (relative path, size, `st_mtime_ns`,
  content hash per regular file, plus directories), then edit the temp
  `models.toml` to remove `archiver` and re-run the installer. Assert a non-zero
  exit; stderr naming `archiver` and the configuration file path; the
  configuration file's bytes unchanged; and the post-run destination manifest
  byte-for-byte identical to the captured one — every file and mtime, not only
  the agent files. Verify:
  `python3 -m unittest tests.installer.test_installers -v` exits 0 and the run
  names this test.

- [x] 3.6 Add the installed out-of-set variant regression, proving the shipped
  `xhigh` label reaches a rendered installed artifact verbatim and that the
  advisory is non-fatal end to end: with a temp `HOME` holding a four-role
  `models.toml` that carries **no** variant keys, export
  `OPSX_REVIEWER_VARIANT=xhigh` — the label `lib/install-common.sh:105` ships as
  `OPSX_VARIANT_DEFAULT_REVIEWER` and `lib/models/types.py:31`'s advisory set does
  not list — and run `bash adapters/opencode/install.sh --global`. Assert exit `0`
  with no failure diagnostic and no unresolved-role guidance on stderr;
  `grep -n '^variant:' <tmp>/.config/opencode/agents/opsx-reviewer.md` prints
  `variant: "xhigh"` exactly, proving the resolved label is baked verbatim and the
  installer's built-in default is not substituted over a resolved value; stderr
  carries the advisory line
  `reviewer: variant 'xhigh' is not one of the documented variant labels` and no
  other variant diagnostic (the report is what keeps the advisory-set mismatch
  visible, and the install still succeeds); and the other three installed agents
  still render their documented in-set variants unchanged. This is advisory-only
  and changes no installed behavior: the documented known set stays advisory, the
  reviewer's built-in default stays `xhigh`, and no admission control is added.
  Verify: `python3 -m unittest tests.installer.test_installers -v` exits 0 and the
  run names this test.

## 4. Sample configuration

- [x] 4.1 Clean `models.example.toml` to the supported surface: keep the
  precedence ladder, the four-role rule, the variant explanation, and the
  per-adapter identifier forms (opencode `provider/model`, claude-code bare
  alias, codex-cli bare OpenAI id, dsh `provider/model`); delete the escalation
  examples, the supervised-role prose, the `[allowlist]` prose and table, and
  every `opsx-plan models init` / `opsx-plan models show` / `opsx-plan doctor` /
  `opsx-plan compile` / `opsx-plan run` instruction; keep `[defaults]` and every
  `[adapters.<adapter>]` table carrying only the four roles. Verify:
  `grep -n "escalation\|supervisor\|allowlist\|opsx-plan" models.example.toml`
  returns no match, and
  `python3 -c "import tomllib;d=tomllib.load(open('models.example.toml','rb'));allowed={'controller','implementer','reviewer','archiver','controller_variant','implementer_variant','reviewer_variant','archiver_variant'};assert set(d)=={'defaults','adapters'},sorted(d);assert set(d['defaults'])<=allowed;assert all(set(t)<=allowed for t in d['adapters'].values());print('ok')"`
  prints `ok`.

## 5. Spec deltas

- [x] 5.1 Confirm the two delta specs this change owns:
  `specs/adapter-model-configuration/spec.md` modifies the storage, precedence,
  identifier-validation, and installer requirements and adds the non-runner
  entry-point requirement, while leaving every `opsx-plan models`, allowlist,
  supervised-policy, and supervised-pricing requirement untouched;
  `specs/shared-orchestrator-installation/spec.md` adds the installer model-setup
  requirement. Verify:
  `openspec show extract-runtime-independent-model-configuration --json --deltas-only`
  lists deltas for exactly these two capabilities, and
  `openspec validate extract-runtime-independent-model-configuration --strict`
  exits 0.

- [x] 5.2 Confirm the change's `.openspec.yaml` carries no `skip_specs` marker and
  that the modified requirement headers match the live spec exactly (archive
  replaces by header). Verify:
  `grep -n "skip_specs" openspec/changes/extract-runtime-independent-model-configuration/.openspec.yaml`
  returns no match, and
  `for h in "Model selection is stored per adapter and per role" "Model resolution follows a defined precedence order" "Resolved identifiers are validated against adapter identifier syntax" "Adapter installers resolve models through the resolver"; do grep -Fq "### Requirement: $h" openspec/specs/adapter-model-configuration/spec.md && echo "found: $h"; done`
  prints all four lines.

## 6. Verification

- [x] 6.1 Prove a fresh global install resolves with no runner on `PATH`: with a
  temporary `HOME` and an empty temporary `PATH` directory prepended, assert
  `bash -c 'PATH=<tmpdir>:/usr/bin:/bin command -v opsx-plan'` exits non-zero and
  prints nothing, then run
  `env HOME=<tmp> PATH=<tmpdir>:/usr/bin:/bin OPSX_CONTROLLER_MODEL=... OPSX_IMPLEMENTER_MODEL=... OPSX_REVIEWER_MODEL=... OPSX_ARCHIVER_MODEL=... bash adapters/opencode/install.sh --global`
  and assert exit 0, that `<tmp>/.config/opsx-controller/models.toml` contains
  exactly the four roles, and that the installed agents carry those model values.
  Verify: the `command -v` check exits non-zero with empty output and the install
  exits 0 with the seeded file present.

- [x] 6.2 Prove the same for a fresh project install: repeat 6.1 with
  `bash adapters/opencode/install.sh --project <tmp-project>` and the same
  temporary `HOME`, asserting exit 0 and the installed project agents carrying
  the resolved values. Verify: the command exits 0 and
  `grep -n "model:" <tmp-project>/.opencode/agents/opsx-implementer.md` shows the
  supplied implementer model.

- [x] 6.3 Prove an existing four-base-role configuration resolves identically
  through both surfaces: with a fixture file defining the four roles and one
  variant, assert that `lib.models.resolve(adapter, repo=...)` and the entry
  point's exports report the same roles, models, variants, and sources, and that
  the fixture file's bytes and `st_mtime_ns` are unchanged after two runs. The
  resolver itself is unchanged by this change, so this is the parity proof that
  the installer-facing path cannot drift from the resolution surface while both
  exist. Verify: `python3 -m unittest tests.scripts.test_models_config -v` exits 0
  and the run names the parity test.

- [x] 6.4 Run the Python suite: `python3 -m unittest discover -t . -s tests` from
  the repository root. Verify: exit status 0, including `tests/scripts/`,
  `tests/lib/models/`, and `tests/installer/`, and the run's tail reports `OK`.

- [x] 6.5 Run the Node suite: `node tests/opencode/test-opsx-usage-emitter.js`
  from the repository root. Verify: exit status 0 with its success output.

- [x] 6.6 Run the OpenSpec gates:
  `openspec validate extract-runtime-independent-model-configuration --strict`
  and `openspec validate --all --strict`. Verify: both exit 0 and both report a
  pass.

- [x] 6.7 Confirm the change stayed in scope: `git status --short` shows only
  this change's artifacts, `scripts/models_config.py`, `scripts/opsx-models`,
  `tests/scripts/test_models_config.py`, new test cases appended to
  `tests/installer/test_installers.py` (3.2-3.6 add cases there and modify none
  of its existing tests), `lib/install-common.sh`, and `models.example.toml`.
  Then run
  `git diff --name-only HEAD -- openspec/specs lib/models lib/orchestrator orchestrator scripts/install-orchestrator.sh adapters/claude-code adapters/codex-cli adapters/dsh install.sh`
  and confirm the output is empty. Verify: the first command lists no path
  outside that set, the second prints nothing and exits 0, and
  `git diff --name-only HEAD -- openspec/plans` prints nothing because this
  change does not edit the plan.
