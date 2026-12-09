# Design: extract-plan-entrypoint-cmds

## Context

See proposal.md. The entrypoint (`orchestrator/opsx-plan.py`, 3,773 lines)
currently owns the stage-dispatch engine (`cmd_run`, `cmd_compile`,
`run_direct_change`, reconcile, model env, notifications) plus ten
self-contained operator command handlers. The existing
`orchestrator-module-layout` spec already requires extracted modules to be
concern-named, acyclic, and importable without executing the CLI. This design
fixes the concrete module boundaries for the next extraction round.

Shared definitions several handlers rely on: `planref` (plan
resolution/loading, active-plan pointer), `state_mod`, `groundtruth`,
`base`, the `logs` module, the models resolver, and entrypoint-local helpers
`classify`, `single_line`, `write_active_plan`, `validate_dsh_state_files`,
`sync_direct_worker_state`, `reconcile`, `resolve_changes`, `display_order`,
`build_single_change_config`, `write_single_change_manifest`,
`run_direct_change`, `run_doctor_checks`, `handle_sigint`.

## Goals / Non-Goals

Goals:
- Move each self-contained handler, together with the private helpers only it
  uses, into one concern-named module under `lib/orchestrator/`.
- Keep the extraction behavior-preserving: same names, signatures, output,
  and exit codes.
- Keep tests green by updating import/patch targets, without weakening any
  assertion.

Non-Goals:
- Not moving `cmd_run`, `cmd_compile`, or the stage-dispatch engine.
- Not changing subcommand registration, the `opsx-run` dispatch, or the
  installer.
- Not refactoring handler logic beyond relocating it.

## Decisions

### D1: One module per command group

New modules: `lib/orchestrator/cmd_status.py` (`cmd_status`,
`cmd_status_inner`, `display_order`, `_print_model_banner`),
`cmd_gates.py` (`cmd_approve`, `cmd_accept`, `cmd_reset`, `resolve_changes` —
the three share `resolve_changes`; each also carries an inline copy of the
same plan-positional heuristic, which stays inline since this change makes no
behavioral refactor),
`cmd_use.py`, `cmd_run_one.py`, `cmd_archive_plan.py` (with
`_git_mv_or_rename`), `cmd_models.py` (`cmd_models_show`, `cmd_models_env`,
`cmd_models_init`, `_resolve_models_adapter`), `cmd_doctor.py` (`cmd_doctor`),
and `cmd_logs.py` (`cmd_logs`, `_describe_filters`, `_tail_log`,
`_follow_log`).

Rationale: matches the established one-concern-per-module rule and the
existing `report.py`/`dashboard.py` precedent. A single `commands.py` module
was considered and rejected: it would recreate a second god-module and make
the import-cycle check meaningless.

Name-collision check (spec requirement): none of the names shadows a builtin
or stdlib module. `cmd_logs`/`cmd_doctor` are deliberately prefixed because
`logs` and `doctor` modules already exist in the package and hold the
check/selection functions these handlers call.

### D2: Entrypoint-local helpers move with their only consumer

Helpers used by exactly one handler move into that handler's module
(`_print_model_banner` → `cmd_status`; `_git_mv_or_rename` →
`cmd_archive_plan`; `_tail_log`/`_follow_log`/`_describe_filters` →
`cmd_logs`; `_resolve_models_adapter` → `cmd_models`). Helpers shared by two
or more moved handlers (`resolve_changes`, `display_order`) move into the
module of their most central consumer (`cmd_gates`, `cmd_status` respectively)
and are referenced cross-module through the module object, per the
cross-module reference requirement. The plan-positional heuristic is three
inline copies (one in each of `cmd_approve`/`cmd_accept`/`cmd_reset`), not a
shared helper; it stays inline, which is safe because the three move into the
same `cmd_gates` module.

Helpers whose consumers stay in the entrypoint (`reconcile`,
`sync_direct_worker_state`, `validate_dsh_state_files`, `write_active_plan`,
`single_line`, `classify`, `build_single_change_config`,
`write_single_change_manifest`, `run_direct_change`, `run_doctor_checks`,
`handle_sigint`) stay in the entrypoint. Moved modules reference them through
the entrypoint module object (the entrypoint remains importable by file path,
as tests already do).

Rationale: moving engine helpers into the package would create an
entrypoint→package→entrypoint dependency cycle, which the spec rejects.
Alternatives considered: (a) a `shared.py` in the package holding the engine
helpers — rejected because `reconcile`/`run_direct_change` are large and
coupled to the stage engine, and extracting them is a separate, riskier
change; (b) leaving the handlers in place — rejected, that is the status quo.

### D3: Moved modules reference entrypoint definitions via the imported module object

The entrypoint is a script, not a package module, so moved modules cannot
`from lib.orchestrator.x import y` an engine helper. Instead the entrypoint,
immediately after importing the new modules, publishes itself to them (the
same post-import assignment pattern already used for
`base._RUNTIME_ROOTS`): `cmd_gates._entry = sys.modules[__name__]`. Moved code
refers to it through a module-global, `_entry`, and makes qualified lookups
like `_entry.reconcile(...)` or `_entry.classify(...)` (there is no `self`;
these are module-level functions). The entrypoint sets `_entry` on every new
module it imports, before any handler is invoked. Cross-module references
between the new modules continue to use the owning module object
(`base.log(...)`, `state_mod.rec(...)`) per the existing spec.

Rationale: keeps a single canonical definition location (the spec's stated
goal for patchability) without importing the script by file path from three
places. Tests that patch engine definitions will patch them on the entrypoint
module object exactly where the calling code resolves them. Note that `_entry`
is a runtime object reference, not an import, so an `_entry`-mediated cycle is
invisible to the static acyclicity check over `lib/orchestrator/`; guarding
against it is a runtime/test concern, covered by the smoke tests in task 5.2
rather than by the import graph.

### D4: Test modules move with the code

Tests currently in `tests/orchestrator/test_opsx_plan.py` (and
`test_delivery.py`) that exercise a moved handler move into a matching test
module (`tests/orchestrator/test_cmd_status.py`, `test_cmd_gates.py`, etc.).
The moved handler is invoked through its module
(`lib.orchestrator.cmd_status.cmd_status(...)`), but the test still loads the
entrypoint by file path (the existing `load_opsx_plan()` helper) first:
loading it populates every moved module's `_entry` with the entrypoint module
object and supplies the patch targets for engine helpers. Because of this,
`_entry` is never relied on as `None` in a moved test; a moved handler that
references engine helpers (e.g. `status`, the gates, `use`, `doctor`,
`run-one`) must have `_entry` populated before it is called. Monkeypatch
targets stay where the calling code resolves the definition (per D3, engine
definitions are patched on the entrypoint module object; package and
cross-module references such as `state_mod.rec` are patched on
`lib.orchestrator.state`). Tests for `cmd_run`/`cmd_compile` stay in
`test_opsx_plan.py`. The 4 currently-failing tests (stale `$HOME`
assertion, `fake_cmd_status_inner` kwargs) are fixed as part of this move.

## Risks / Trade-offs

- [Patch-target drift] a moved test patches an engine helper on the new
  module instead of the entrypoint object, so the patch silently misses →
  the spec's "patch applied to the wrong module is detected" scenario plus a
  smoke test per moved command that asserts the patched path is taken.
- [`_entry` not populated] a moved test invokes a handler that references
  engine helpers without first loading the entrypoint (so `_entry` is `None`)
  → the handler raises `AttributeError` rather than silently passing. D4 pins
  the rule: moved tests always load the entrypoint before calling such a
  handler. Unlike an import cycle, this cannot be caught statically; the
  per-command smoke tests in task 5.2 exercise the `_entry`-mediated path.
- [Import-cycle regression] a moved module imports an engine helper by name
  from the entrypoint file path in multiple places → the existing mechanical
  acyclicity check over `lib/orchestrator/` plus a grep for
  `importlib.util.spec_from_file_location` in `lib/` (must be absent). Note
  the `_entry` object reference is not an import, so this check does not cover
  it (handled by the preceding `_entry`-not-populated risk).
- [Behavior drift] output ordering depends on definition order (e.g.
  `display_order` uses `cfg["order"]` only, so low risk; `cmd_status_inner`
  prints per-role models via `ROLES`) → byte-compare a captured
  `status`/`logs`/`doctor`/`models show` output before and after on a fixture
  repo.
- [Installer staleness] installed runtime missing the new modules →
  covered by the existing partial-install diagnosis requirement (the
  `lib.orchestrator` import is already guarded with a message naming the
  package); no new installer work.

## Migration Plan

Single change, no user-facing migration:
1. Add the new modules; move handlers + private helpers verbatim.
2. Point argparse dispatch at the module functions.
3. Move/update tests.
4. Re-run the full suite; run the maintainer installer
   (`bash adapters/opencode/install.sh --global --verify`) to deploy.
Rollback: revert the commit; no state-format or config changes are involved.

## Open Questions

None.
