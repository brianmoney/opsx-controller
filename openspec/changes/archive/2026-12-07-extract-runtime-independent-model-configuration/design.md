# Design: extract-runtime-independent-model-configuration

## Context

See `proposal.md` — Why. The state that shapes this design:

- Model configuration already has a good home. `lib/models/types.py` declares the
  four required roles and the optional ones (`lib/models/types.py:9`,
  `:14-21`), and `lib/models/resolver.py` implements the whole ladder in one
  function, `_resolve_key` (`lib/models/resolver.py:183-226`). It imports only
  `os`, `tomllib`, `pathlib`, `typing`, and `lib.models.types` — no
  `lib.orchestrator`, no `lib.supervisor`. So the configuration source is
  already runner-independent; what is not is the entry point the installers use.
- The installers reach the runner, not the resolver.
  `lib/install-common.sh:21-52` (`load_model_env`) runs
  `python3 "$OPSX_CONTROLLER_ROOT/orchestrator/opsx-plan.py" models env --adapter
  "$adapter"`, and on failure runs `... models init` and retries. It is the first
  statement of `install_global` (`adapters/opencode/install.sh:210-211`) and of
  `install_project` (`:243-250`), so it already runs before any install write —
  but it runs the deterministic runtime to do it.
- `lib/orchestrator/cmd_models.py` is the CLI that surface belongs to, and it
  also carries the supervised and allowlist inspection output
  (`cmd_models.py:82-108`, `:144-155`). Change 7 removes that CLI; this change
  must not.
- The sample configuration `models.example.toml` documents escalation roles, five
  supervised roles, the `[allowlist]` table, and two now-removed runtime
  commands, which is more surface than the supported configuration has.
- Two frozen baselines exist that touch this area:
  `tests/lib/models/test_resolver.py` (resolver behavior) and
  `tests/orchestrator/test_cmd_models.py` (the CLI). A third,
  `tests/installer/test_installers.py`, drives the real installers end to end
  with `_model_env()` (`test_installers.py:39-46`).

## Goals / Non-Goals

**Goals**

- One small entry point that answers "resolve and validate the four required
  roles for adapter X, seeding only when there is no configuration at all" with
  no plan, no manifest, no client process, and no deterministic-runtime import.
- Installer behavior that is exactly the current behavior for a machine that
  already has a four-role configuration, and an explicit, actionable failure for
  every configuration state that cannot be resolved — before any install write.
- A supported configuration surface of exactly four roles, documented in the
  sample file, with the extra keys still readable.

**Non-Goals**

- Any change to the precedence ladder, the resolver's per-role semantics, or
  `lib/models`. The new entry point consumes them.
- Removing `opsx-plan models`. The plan's `adapter-model-configuration`
  sequencing note gives that requirement to the retirement change; this change
  only stops the installers from using it.
- Migrating or repairing a user's file, moving configuration into client global
  files, or deleting the supervised runtime and its roles.
- Installing the entry point or shipping an installed-mode smoke test; the
  inventory change owns deployment.

## Decisions

### D1. The precedence ladder is unchanged — and it is what the plan says

Read from `lib/models/resolver.py`, the ladder for one configuration key, highest
precedence first:

1. `[adapters.<adapter>].<key>` in the repository-local file
   (`resolver.py:200-204`; path `<repo>/.opsx-plan/models.toml`,
   `resolver.py:25-26`, `:42`)
2. `[adapters.<adapter>].<key>` in the user-global file
   (`resolver.py:206-209`; path `~/.config/opsx-controller/models.toml`,
   `resolver.py:25`)
3. `[defaults].<key>` in the repository-local file (`resolver.py:211-215`)
4. `[defaults].<key>` in the user-global file (`resolver.py:217-220`)
5. the ambient environment variable (`resolver.py:222-224`)
6. `(None, "unresolved")` (`resolver.py:226`)

Two details recorded because they are behavior, not implementation noise:

- The ladder is applied once per key, and the variant key is resolved through the
  same ladder: `resolve()` calls `_resolve_key` for `<role>` with
  `OPSX_<ROLE>_MODEL` and again for `<role>_variant` with
  `OPSX_<ROLE>_VARIANT` (`resolver.py:107-119`, `types.py:36-38`). So a
  `reviewer_variant` in the repository `[defaults]` outranks
  `OPSX_REVIEWER_VARIANT`, exactly as the model ladder does.
- **A file value beats an environment value, always** — including when the file
  is one this change seeded one minute earlier. The installer-facing consequence
  (a second install with a changed `OPSX_REVIEWER_MODEL` still resolves the
  seeded value) is stated in D4 and is what the wiring regression tests are
  shaped around.
- An empty or whitespace-only value is absent, not a value, in both the file
  (`_table_value`, `resolver.py:67-77`) and the environment
  (`resolver.py:222`). The entry point inherits this by using the resolver.

**This matches the plan verbatim** — plan lines 337-341 and completion criterion
10 (plan lines 1007-1015) name repository `[adapters.<adapter>]`, user
`[adapters.<adapter>]`, repository `[defaults]`, user `[defaults]`, then the
ambient environment. No discrepancy was found, so nothing in the plan is
corrected here.

**Alternative rejected:** reimplementing the ladder inside the new entry point so
it could be "stdlib-only" in the narrow sense. That is two descriptions of one
ladder in one repository, and the first symptom of drift is a machine where the
installer bakes one model and the runner resolves another. The entry point
inherits the ladder instead (D2).

### D2. A new entry point named `opsx-models`, not `opsx-plan`

`scripts/models_config.py` holds the behavior and `scripts/opsx-models` is a thin
`#!/usr/bin/env python3` shim that resolves the module and delegates `main`,
mirroring `scripts/plan_validator.py` / `scripts/opsx-validate` exactly (including
searching its own directory, then `../lib/opsx-controller/`, then `../lib/`, and
reporting every searched path with exit `2` when nothing resolves).

Why not reuse `opsx-plan`:

- the name is the deterministic CLI's, and an installed `opsx-plan` that answers
  two contracts is the ambiguity the retirement change has to unpick;
- a `models` subcommand on a runner-shaped name invites the entry point to grow
  subcommands until it is a runner again — the same failure mode the validator
  change named;
- instructions and installer code must be able to say truthfully that this step
  needs no deterministic runtime, and a distinct name is that statement.

Why it imports `lib.models` rather than owning a TOML reader: `lib.models` is the
retained configuration source (plan lines 337-352), it is stdlib-only
(`tomllib`, `dataclasses`, `pathlib`), and it never imports the runner. The
entry point's dependency contract is therefore: **the Python standard library
plus the retained `lib.models` package, and never `orchestrator`,
`lib.orchestrator`, or `lib.supervisor`**. The shim adds the correct `lib`
parent to `sys.path` by layout (checkout: the parent of `scripts/`; global:
`~/.local/lib/opsx-controller`; project: `<project>/.opsx-controller`), and when
no `lib/models` resolves it reports the searched paths and exits `2` — an
environment problem, not a configuration verdict.

**Alternative rejected:** `lib/models/cli.py` inside the retained package. It
would put an operator-facing command surface inside a data package, and the
inventory change installs the entry point as data next to an executable, which is
the `opsx-validate` shape this repository already documents.

### D3. Entry-point contract

**Input.** `opsx-models --adapter <name>`, exactly one adapter, no other
options. The adapter is required: the entry point has no plan to read and must
not guess, which is the one place it deliberately differs from
`opsx-plan models env`.

**Output.** On success, stdout carries shell `export` statements that the caller
evaluates:

```
export OPSX_CONTROLLER_MODEL='...'
export OPSX_IMPLEMENTER_MODEL='...'
export OPSX_REVIEWER_MODEL='...'
export OPSX_ARCHIVER_MODEL='...'
export OPSX_<ROLE>_VARIANT='...'     # only for roles whose variant resolved
export OPSX_<OPTIONAL_ROLE>_MODEL='...'  # only when an existing file defines one
```

Values are quoted for shell evaluation; the four required exports are always
emitted on success. Diagnostics — identifier-syntax violations, variant-label
findings, and a note when a file was seeded — go to stderr, one per line, each
naming the role. Output is deterministic for a given file set and environment so
a caller can diff two runs.

Diagnostic message classes are fixed here so a test can assert them rather than
a prefix:

| Class | Exit | Message (role and file named where applicable) |
|---|---|---|
| identifier violation | `0` | `<role>: '<id>' is a provider-prefixed identifier, which the claude-code adapter does not accept` / `<role>: '<id>' is missing the required 'provider/' prefix that the opencode adapter requires` — verbatim from `resolver.validate` (`resolver.py:242-251`), one line per violating role |
| variant finding | `0` | `<role>: variant '<label>' is not one of the documented variant labels` |
| seeded | `0` | `seeded <path> with the four required roles` |
| unreadable file | `1` | `cannot read model configuration file <path>: <os error>` (propagated `ModelConfigError`, `resolver.py:59`) |
| invalid TOML | `1` | `invalid TOML in model configuration file <path>: <parse error>` (propagated `ModelConfigError`, `resolver.py:64`) |
| missing environment | `1` | `missing OPSX_<ROLE>_MODEL for: <roles>; would have seeded <path>` |
| unresolved role | `1` | `<role> is unresolved; define it in <file>` |

The two parse-failure strings are the resolver's, reused unchanged: the entry
point reports `ModelConfigError`'s text and exits `1` rather than inventing a
second wording for one condition.

**Exit codes.**

| Code | Meaning |
|---|---|
| `0` | The four required roles resolved and were validated; exports printed |
| `1` | Fail-closed configuration state: a required role is unresolved, no file exists and the environment is incomplete, or a present configuration file is unreadable or not valid TOML (naming the file) |
| `2` | Usage or I/O error: missing `--adapter`, an unknown option, a positional argument, or no resolvable `models_config.py`/`lib.models` |

`1` means "fix the configuration"; `2` means "I could not be run as asked". The
installer aborts on both, but the operator's next action differs, and a
separate code lets a test prove the distinction.

**Non-capabilities.** It writes at most one file — the seeded configuration in
D4, and only when neither configuration file exists. It never rewrites an
existing file, never deletes one, never dispatches, never spawns a subprocess,
never opens a network connection, never reads a plan, and never imports the
deterministic runtime. It is installable as data: a module plus an executable
entry point, with no installation performed by this change.

### D4. Seeding semantics

The five states, stated exhaustively; the entry point is the only seeding path an
installer uses.

| State | Behavior | Exit |
|---|---|---|
| No configuration file at either location, all four `OPSX_<ROLE>_MODEL` non-empty | Write `~/.config/opsx-controller/models.toml` containing a `[defaults]` table with exactly `controller`, `implementer`, `reviewer`, `archiver` (plus any non-empty `OPSX_<ROLE>_VARIANT` as `<role>_variant`), then resolve and emit exports | `0` |
| No configuration file at either location, one or more `OPSX_<ROLE>_MODEL` missing or empty | Write nothing; name every missing `OPSX_<ROLE>_MODEL` on stderr with the file that would have been seeded | `1` |
| A configuration file exists and defines all four required roles | Resolve through the unchanged ladder, emit exports, write nothing | `0` |
| A configuration file exists and leaves a required role unresolved | Write nothing; name the unresolved role and the file that must define it | `1` |
| A file exists with escalation, supervised, or allowlist keys | Read only what the ladder and the allowlist requirement define; never reject the file for the extra keys | `0` (if the four required roles resolve) |

Precisions that matter:

- **No built-in table.** The seeded file contains only what the environment
  supplied. With an incomplete environment nothing is invented, which is why
  first-run installation succeeds only when all four values are present.
- **The seed is `[defaults]`, not per-adapter.** A seeded file that wrote
  `[adapters.opencode]` would silently make every other adapter's install depend
  on a table it never wrote. `[defaults]` is what the current `models init`
  writes and what the precedence ladder applies to every adapter.
- **The existing file is the authority.** "Incomplete" is decided after the whole
  ladder, not by inspecting a table: a role supplied by `[defaults]` or by the
  environment is resolved even if the adapter table omits it. The failure message
  names the file that must define the role — the repository-local file when one
  exists and is consulted, otherwise the user-global file — and states that the
  file was not modified.
- **Seeding is not a repair.** A file that exists but is incomplete is never
  appended to, rewritten, or backed up. The operator edits it.
- **Seeding writes exactly one file.** A seeding run creates the user-global
  configuration path and its parent directory, and nothing else: no repository
  path, no `models.example.toml` copy, no log, no backup, no lock. The test
  asserts that by a full before/after manifest of the temporary `HOME` plus a
  clean `git status --porcelain --untracked-files=all` for the repository.
- **A TOML-valid file can still be structurally wrong, and that is not a parse
  error.** A role mapped to a non-string (`reviewer = 42`), or
  `[adapters.opencode]` present as something other than a table, parses fine and
  then reads as absent: `_table_value` returns `None` for a non-string leaf and
  for a non-mapping node (`resolver.py:67-77`), so the role resolves to
  `(None, "unresolved")`. The run therefore fails closed through the
  unresolved-role row above, naming the role and the consulted file — it is not
  a second parse-error class, and the entry point does not raise for it.
  Rejecting such a file with a dedicated structural diagnostic would require
  editing `lib/models`, which this change does not do.
- **Config beats environment — including immediately after a seed.** A seed is a
  one-time environment capture, not a live binding. Once the file exists,
  `_resolve_key` consults the repository-local file, the user-global file, and
  the `[defaults]` tables before it ever reads `OPSX_<ROLE>_MODEL`
  (`resolver.py:200-224`), so a second install with a changed
  `OPSX_REVIEWER_MODEL` and the seeded file present still resolves the **seeded**
  value. Changing an installed role after the first run therefore means editing
  the file; changing it before any file exists means exporting the variable.
  This is existing, correct behavior that this change preserves, and the two
  regression tests in D10's parity set are designed around it: one edits the
  temporary file and re-installs (config wins over a stale environment), the
  other keeps a four-role file with no variant key and exports
  `OPSX_REVIEWER_VARIANT` (ambient environment wins where no file entry exists,
  and no seeding can occur because a file is present).
- **Optional/secondary roles are emitted, never seeded.** See D5.

### D5. Required roles and optional roles after this change

**Required (supported, seeded, validated, fail-closed):** `controller`,
`implementer`, `reviewer`, `archiver` — the four native roles, unchanged in
identity from `types.py:9`.

**Optional/secondary (readable, not supported):** `implementer_escalation`,
`supervisor`, `supervised_author`, `acceptance_reviewer`, `fixer`, `verifier`
(`types.py:14-21`). After this change they are:

- never seeded — first-run seeding writes the four base roles only, even when
  `OPSX_IMPLEMENTER_ESCALATION_MODEL` is set;
- never validated — no identifier or role check is performed or reported for
  them;
- not documented as supported — the sample file in D7 lists the four roles and
  does not show these keys;
- still readable — a file that defines one resolves it through the same ladder,
  and the entry point emits its export when it resolves, so an existing machine
  whose supervised artifacts were rendered from those values keeps installing
  them byte-identically until the retirement change removes them;
- never an error on their own — an unresolved optional role does not change the
  exit code.

That is the narrowest reading of "remove escalation, supervised, and allowlist
roles from supported install and validation while leaving unknown keys unread
rather than rejected" (plan lines 353-355): the supported surface shrinks; the
file format does not become stricter.

### D6. Installer wiring

`lib/install-common.sh:load_model_env` becomes one call to the entry point plus
one failure branch, replacing the two-call seed-and-retry dance:

1. `output="$(python3 "$OPSX_CONTROLLER_ROOT/scripts/models_config.py" ... )"` —
   actually invoked through the shim `"$OPSX_CONTROLLER_ROOT/scripts/opsx-models"
   --adapter "$adapter"`, reached through the controller source tree exactly as
   today, so installing one adapter still never depends on another adapter having
   installed the runtime. The entry point is used from the checkout, not from
   `PATH`. Only stdout is captured; the entry point's stderr stays on the
   installer's stderr, so a variant advisory or seeded note is reported to the
   operator rather than becoming shell text that `eval` would execute.
2. On exit `0`, `eval "$output"` and return, exactly as today.
3. On exit `1`, the entry point's stderr has already named every missing role and
   the file to edit; print the four-role example and `exit 1`.
4. On exit `2`, print the same actionable block plus a line naming the invocation
   that failed, and `exit 1`.

Because `load_model_env` is the first statement of both `install_global` and
`install_project` and the scripts run under `set -euo pipefail`, the abort
happens before the first `install`/`mkdir` of an adapter payload: no artifact is
ever written with an empty model, and no partial install is left behind by a
model-configuration failure. The retry loop disappears with the runner: there is
no second seeding attempt, because seeding is now the entry point's own behavior
(D4) and a failed seed must abort rather than silently continue.

The four-role example printed on failure drops `implementer_escalation` from the
message `load_model_env` prints today (`install-common.sh:43-49`).

**What is deliberately not touched:** `OPSX_MODEL_ROLES`,
`install_supervised_agents`, and `verify_supervised_agents_and_skill`
(`install-common.sh:95-98`, `:159-287`). They render the supervised agents from
resolved optional exports; removing them is the retirement change's job, and
leaving them keeps a supervised machine's install byte-identical.

### D7. `models.example.toml` cleanup

The example file keeps its role templates per adapter and its per-adapter
identifier forms, and loses everything outside the supported surface:

- delete the escalation example lines and the supervised-role prose
  (`models.example.toml:16-19`, `:21-33`, `:76`, `:83`, `:90`, `:96`, `:102`);
- delete the `[allowlist]` prose and the commented `[allowlist]` table
  (`:35-45`, `:106-109`);
- delete the `opsx-plan run` / `opsx-plan compile` / `opsx-plan models init` /
  `opsx-plan doctor` instructions and replace the seeding sentence with the
  entry point and the four-role rule (`:7`, `:53-63`, `:70-71`);
- keep and restate the precedence ladder, because it is unchanged and is the
  reason the file exists (`:8-13`);
- keep the per-adapter identifier forms verbatim — opencode `provider/model`,
  claude-code bare alias, codex-cli bare OpenAI id, dsh `provider/model`
  (`:65-69`) — because the plan requires the Claude and Codex forms to stay
  documented;
- keep `[defaults]` and every `[adapters.<adapter>]` table with only the four
  roles, so copying the file still produces a resolvable configuration.

### D8. Validation reports; it does not abort the install

The entry point validates the four required roles and their effective variants,
and reports each finding on stderr. It does not turn a finding into a non-zero
exit, because:

- the current installer path does not: `opsx-plan models env` prints the four
  exports and exits `0` while `validate()`'s warnings are printed only by
  `models show` (`cmd_models.py:110-114`, `:133-156`). Making a syntax
  violation fatal here would refuse to install on machines that install fine
  today — the "breaking existing user configs" risk below;
- `tests/installer/test_installers.py:_model_env()` supplies
  `test-provider/test-*` identifiers to **every** adapter
  (`test_installers.py:39-46`), which is a provider-prefixed identifier and
  therefore a claude-code violation under `resolver.validate`. A fatal
  violation would break the whole installer suite for a reason unrelated to
  this change;
- the plan's success parameters ask for resolution and seeding behavior, not
  for new admission control.

So: identifier-syntax findings and variant-label findings are named per role and
never change the exit code. Required-role resolution failures are the only
fail-closed condition, plus an unreadable or unparseable file.

**The variant label is a pass-through label that is reported, never rejected.**
This is the adjudication the earlier draft left open, and it is deterministic
here:

- A resolved variant is a provider- and model-specific string
  (`xhigh`/`minimal`/`none`/vendor-specific names), not a closed enum the
  installer may enforce. The repository itself already ships one that
  `lib/models/types.py:31` does not list: `install-common.sh:105` keeps `xhigh`
  as the OpenCode reviewer's built-in default.
- The entry point therefore applies exactly two variant rules: (a) an effective
  variant, when present, is a non-empty string — which the resolver already
  guarantees, because `_table_value` returns only a stripped non-empty `str` and
  treats a non-string as absent (`resolver.py:67-77`); and (b) a label outside
  the documented known set is **reported** on stderr and otherwise ignored. No
  variant value ever changes the exit code, produces an unresolved role, omits
  an export, or reaches the install as an error. The `variant` is emitted as
  resolved and the adapter bakes it verbatim.
- The documented known set is **advisory only**. `CANONICAL_VARIANTS`
  (`types.py:31`, `low`/`medium`/`high`/`max`) stays exactly as it is — this
  change does not edit `lib/models` — and the entry point's diagnostic names the
  advisory set without implying rejection. `xhigh` therefore resolves, exports,
  renders into `opsx-reviewer.md`, and exits `0`; its presence in the report is
  at most one informational line, never a failure.
- **The installed behavior is unchanged.** `OPSX_VARIANT_DEFAULT_REVIEWER=xhigh`
  (`install-common.sh:105`) keeps being the fallback when no variant resolves, so
  a machine that installs `variant: "xhigh"` today installs `variant: "xhigh"`
  after this change. This change neither extends `CANONICAL_VARIANTS` nor changes
  the reviewer default; extending the documented set to include the shipped
  defaults is the documentation-reconciliation change's call, recorded in Open
  Questions.

The tests this produces are the two variants of one assertion, and neither is
optional: `xhigh` resolves, reports its advisory line, and installs without a
failure exit — asserted both at the entry point (task 2.8a, where a run that emits
no `reviewer: variant 'xhigh' is not one of the documented variant labels` line
fails) and on the rendered artifact (task 3.6, where `opsx-reviewer.md` must carry
`variant: "xhigh"` after a `0` exit) — and an unknown label (`ultra`, not a
documented label) produces a non-fatal report with the section-3 install still
exiting `0`.

### D9. Baseline test modifications

No test created by an archived change is modified by this change. The report is
recorded here anyway, because the convention this plan established (the
`replace-plan-compile-dependency-with-readonly-validation` design, D4b) is that a
needed modification must be reported rather than silenced — and the honest
statement here is that none is needed, with the invariant that keeps each
baseline valid:

| File | Owner | Why it is unchanged |
|---|---|---|
| `tests/lib/models/test_resolver.py` | archived `register-supervised-model-roles` | `lib/models` is not edited, so every ladder and optional-role assertion still describes the code |
| `tests/orchestrator/test_cmd_models.py` | archived `register-supervised-model-roles` | `lib/orchestrator/cmd_models.py` is not edited; the CLI still seeds all roles and still prints supervised rows and the allowlist |
| `tests/installer/test_installers.py` | pre-plan | end-to-end installer behavior is preserved: `_model_env()` supplies all four required values, so a temp `HOME` with no file takes the seed-and-succeed path of D4 |

The new tests assert the new entry point's contract; they do not weaken or
replace a baseline assertion. Adding new *test cases* to
`tests/installer/test_installers.py` (the wiring regressions in section 3) is not
a modification in the sense of this table: no existing assertion and no existing
test in that file changes, and the file's `_model_env()` and `_run_installer()`
helpers are reused as they are. What the table asserts is that the ladder, the
CLI, and the end-to-end seed path keep describing unchanged code. If
implementation finds a baseline assertion must change after all, the change is
reported in an amended version of this subsection naming the file, each changed
assertion, and the requirement that sanctions it — before the change is
archived.

### D10. Acceptance-surface enumeration

The change's acceptance surface is exactly this list; the scenarios in the two
delta specs and the tasks cover only it.

**Error taxonomy.** Entry-point terminal states are exit `0` (resolved and
printed), `1` (fail-closed configuration: unresolved required role, no file with
incomplete environment, unreadable or unparseable file), and `2` (usage/IO: no
`--adapter`, unknown option, positional argument, unresolvable module). Within
`1`, the message classes are: "missing `OPSX_<ROLE>_MODEL` for: …" (no file),
"`<role>` is unresolved; define it in `<file>`" (existing file, which is also
what a TOML-valid but structurally wrong file produces — a role mapped to a
non-string or an adapter table that is not a table simply does not resolve, D4),
"cannot read model configuration file `<path>`" (permission denied, and any
other `OSError` on read), and "invalid TOML in model configuration file
`<path>`" (unparseable body, or bytes that are not UTF-8). The last two are the
resolver's own `ModelConfigError` text, reused unchanged.

Within `0`, diagnostic classes are identifier-syntax violation for `opencode`
(missing `provider/`), identifier-syntax violation for `claude-code`
(provider-prefixed), a variant label outside the advisory documented set (D8; a
non-string or whitespace-only variant key is absent, so it produces no
diagnostic), and the seeded-file note. `codex-cli` and `dsh` have no identifier
rule, which is existing behavior and is recorded as such rather than silently
absent. No diagnostic within `0` changes the exit code, suppresses an export, or
aborts an install. The installer's own failure path is one class: non-zero from
`load_model_env` before any install write.

**Scope and registry cases.** Missing file / present complete file / present
incomplete file / file with only unsupported keys / file with an unparseable body
/ file that exists but cannot be read (permissions) / TOML-valid file that is
structurally wrong (adapter table not a table, role mapped to a non-string);
missing, empty, and whitespace-only environment values; a non-string and a
whitespace-only variant key; an adapter that defines nothing and inherits
`[defaults]`; a repository-local file that overrides the user-global file;
resolution outside a git repository (user-global only). Aliasing, disabled, and
duplicate entries do not apply: the file is keyed by adapter and role with no
registry, and a duplicate key is TOML's own error (reported as exit `1` naming
the file).

**Cache invariants.** Not applicable as a cache: no memo, no key, no reuse across
runs. What does apply is the no-write invariant, asserted as: two consecutive
successful runs over one existing configuration leave the file's bytes and
`st_mtime_ns` identical, and leave `git status --porcelain` unchanged; a
fail-closed run — unresolved role, unreadable file, unparseable file — leaves the
filesystem unchanged; a seeding run creates exactly one file (the user-global
configuration path) and nothing else, which is asserted by a full before/after
filesystem manifest of the temporary `HOME` plus a clean
`git status --porcelain --untracked-files=all` in the repository. There is no
single-flight or stale-while-revalidate behavior, and the entry point never
subprocesses. Config-beats-environment (D4) is the one behavior that looks like
staleness and is not: it is the ladder, and the seeding regression proves it by
changing the environment and expecting the file's value.

**Parity checks.** Three surfaces must agree and are asserted together: (a) the
entry point and `lib.models.resolve` return the same model, variant, and source
for the same file set and environment, so the installer's bake and the runner's
resolution cannot diverge while both exist; (b) the seed writer and the resolver
agree, i.e. the file the entry point seeds re-resolves to exactly the values it
was seeded from; (c) the four `OPSX_*_MODEL` exports the entry point prints are
the values `install_agent` substitutes into the rendered agent, checked against
a rendered artifact in two directions — the file value winning over a changed
`OPSX_*_MODEL` when a seeded file exists, and the ambient `OPSX_<ROLE>_VARIANT`
winning when the four-role file carries no variant key; (d) `models.example.toml`'s
role keys and the entry point's required-role set are the same set.

**Guards.** No authentication, authorization, tenant, or rate limit applies.
The guards are the ones this surface really has: the entry point never writes an
existing file (asserted by bytes plus mtime before/after, and by an
import/call allowlist for the module: no `subprocess`, no `os.system`, no write
mode on an `open` of an existing path, no `lib.orchestrator` /
`lib.supervisor` import); first-run seeding writes only under the user-global
configuration directory or the path the environment resolves, never into the
repository under test, proved by the full-`HOME` manifest plus the repository's
clean `git status --porcelain --untracked-files=all`; the installer aborts before
the first install write, proved by running an installer with an incomplete
existing configuration into a temp `HOME` and comparing a before/after manifest
of the **whole install destination tree**, not only the agent files.

### D11. Spec-delta shape, and the change-3 / change-7 boundary

`adapter-model-configuration` is amended, not retired, and it is amended twice in
this plan. The plan's own sequencing note (plan lines 112-116) is the authority
for what belongs here:

> change 3 keeps `lib/models` and its precedence and only narrows the supported
> role set; the `opsx-plan models` CLI still exists and is simply no longer used
> by installers. Change 7 removes the CLI surface it no longer needs.

So this delta MODIFIES the storage requirement (four native required roles, the
optional keys no longer supported but still readable), the precedence
requirement (ladder unchanged, variant ladder stated for the first time, both
verified against `resolver.py`), the identifier-validation requirement (performed
by the entry point, reported not fatal) and the installer requirement (the entry
point, its call site, seeding, and fail-closed abort); it ADDS the entry-point
contract requirement; and it leaves every requirement about the `opsx-plan
models` CLI, the allowlist, the supervised policy, and supervised pricing exactly
as it is, because the code those requirements describe still runs and the
retirement change deletes it. Removing a live requirement early would make the
spec silent about behavior the tree still has — the stale-requirement failure in
the opposite direction.

`shared-orchestrator-installation` gains one ADDED requirement for the installer
side of the same behavior. Its existing requirements describe deployed artifacts,
`opsx-plan doctor`, the supervisor package, and autopilot packaging; none of them
changes here, and the model-setup behavior it gains is scoped to "resolve and
validate before writing, seed only on a first run, fail closed on an incomplete
existing file".

No requirement is removed outright. No capability is retired.

## Risks / Trade-offs

- **Model-config drift between adapters.** A seeded `[defaults]` table applies to
  every adapter, while per-adapter identifier syntax differs, so one seed can
  satisfy resolution and still be wrong for one adapter. → The entry point
  resolves and validates per adapter at install time, reports the per-adapter
  syntax findings on stderr, and the parity check in D10 asserts the seeded file
  re-resolves to the seeded values. The example file keeps one table per adapter
  so an operator sees the differing forms.
- **Breaking existing user configurations.** A stricter surface could refuse a
  file that installs today. → The ladder is untouched, extra keys are tolerated,
  optional roles stay readable and are still exported when present, syntax and
  variant findings stay advisory (D8), and the only new failure is a missing
  required role — which the current path already fails on
  (`cmd_models_env`, `cmd_models.py:133-140`). The end-to-end installer suite
  runs unchanged as the regression proof.
- **Keeping the runner path as a fallback.** The tempting "if the new entry point
  fails, try `opsx-plan models env`" branch would keep the dependency alive and
  would make the retirement change look safe until it is not. → No fallback is
  written: `load_model_env` has one path, and the failure branch exits. The
  runner remains available for operators (`opsx-plan models`) until change 7,
  which is a separate surface from the installer.
- **Two seeders while both exist.** `opsx-plan models init` still seeds every
  role it can find, while the entry point seeds four. → The divergence is
  bounded to the optional roles, documented here, and owned by change 7, which
  deletes the CLI. The installer never calls the CLI, so no install path observes
  the difference.
- **The entry point grows into a runner.** It already resolves models; the next
  step is "and then dispatch". → No subcommands, no flags beyond `--adapter`, no
  plan reading, no subprocess, and the dependency contract in D3 is asserted by
  the import allowlist in D10.
- **Install-time behavior is only proved with a real installer.** The unit tests
  exercise the entry point; the wiring test must run an actual installer into a
  temp `HOME` with `opsx-plan` absent from `PATH`. → That is a named task, not an
  operator step.

## Migration Plan

Order inside one round, with the reason for each position:

1. `scripts/models_config.py` and `scripts/opsx-models`, plus
   `tests/scripts/test_models_config.py`; the entry point's tests pass before
   anything calls it.
2. `lib/install-common.sh:load_model_env` rewired to the entry point, then the
   installer suite re-run — this is where a preserved-behavior regression would
   appear.
3. `models.example.toml` reduced to the supported surface.
4. The two delta specs.

No mid-change commit is required: the only committer is the archiver at archive
time. Rollback is reverting this change's commit; because the runner still exists
until change 7, reverting restores the old `load_model_env` and nothing else
observes the difference. There is no installed-state migration: a machine with a
four-role `models.toml` resolves identically before and after, and a machine with
no file takes the seed path on its first installer run after the change rather
than before it.

## Open Questions

- **The `opsx-plan models` CLI requirement stays with change 7 — decided.** An
  earlier draft read the change-3 brief as asking for the CLI requirement to be
  replaced by the entry point now. It does not: the plan's sequencing note (plan
  lines 112-116) gives the CLI's removal to the retirement change, the code the
  requirement describes still runs, and this change only stops the installers
  from calling it (D11). No requirement is removed here, and change 7 removes the
  CLI requirement in full.
- **Variant labels: decided here, residual documentation deferred.** `xhigh`
  (`install-common.sh:105`) is accepted and reported per D8, `CANONICAL_VARIANTS`
  stays advisory and unedited, and the installed reviewer default does not
  change. Whether the documented known set should be extended to include the
  labels the adapters actually ship (`xhigh`, and any vendor-specific label a
  provider accepts) is left to the documentation-reconciliation change, which
  also owns reconciling `types.py:31`'s comment with the shipped defaults. This
  change fixes neither, and the advisory report is what keeps the mismatch
  visible in the meantime.
- **Documentation surfaces (accepted deferral, not a task here).**
  `docs/adapters.md:62-67`, `core/model-efficiency-workflow.md:29-31`,
  `docs/opsx-plan-operator-workflow.md:132-136`, and the Codex ops skill still
  instruct `opsx-plan models init`/`show`. They are owned by the runtime-removal
  and documentation-reconciliation changes; documentation cleanup is not part of
  this change, and no documentation task is added.
- **A stricter identifier character class is not adopted.** The enumerated
  surface validates the two adapter rules the tree already implements — a
  required `provider/` prefix for `opencode`, no `/` for `claude-code`
  (`resolver.py:242-251`). A character-class rule (for example rejecting
  whitespace or a colon inside an identifier segment) would be new admission
  control the plan has not accepted, so it is not specified, not tested, and not
  claimed; it would need a plan change first.
