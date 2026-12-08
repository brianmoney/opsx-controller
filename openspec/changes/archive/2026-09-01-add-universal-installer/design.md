## Context

See `proposal.md` - Why. The repository already has four standalone adapter installers (`adapters/<adapter>/install.sh`), each supporting `--global`, `--project <path>`, and `--verify`. Each global installer already invokes `scripts/install-orchestrator.sh` to deploy the shared `opsx-plan`/`opsx-run`/`opsx-watch-plan` executables and runtime libraries. `lib/install-common.sh` holds shared utilities (flag handling conventions, `load_model_env`, verify helpers) that the adapters source.

## Goals / Non-Goals

**Goals:**
- Provide one repo-root `install.sh` that installs every adapter plus the shared orchestrator.
- Reuse the existing adapter installers as the single source of adapter-install logic (delegate, don't reimplement).
- Match the existing flag surface: `--global`, `--project <path>`, `--verify`, plus a new `--only <adapter>` for subset selection.

**Non-Goals:**
- Changing the behavior or interface of any existing adapter `install.sh`.
- Changing the shared orchestrator install path or `opsx-plan doctor` checks.
- Removing or consolidating the individual adapters' own installers.

## Decisions

**1. A thin repo-root `install.sh` that delegates to each adapter installer.**
The universal installer parses `--global`/`--project`/`--verify`/`--only` and then invokes `bash adapters/<adapter>/install.sh <mode> [--verify]` for each selected adapter. Each adapter call installs the shared orchestrator via its own `install_orchestrator` step (global and project modes alike), so the shared pieces are deployed exactly once per adapter invocation - which is harmless because the orchestrator install is idempotent and replace-in-place.
- *Alternative considered:* reimplementing adapter-specific logic centrally. Rejected - it would fork the install logic and let the four installers and the universal one drift apart.
- *Alternative considered:* a script that only installs the shared orchestrator, requiring the user to run adapter installers separately. Rejected - that is the current confusing state this change removes.

**1b. Project installs deploy a project-scoped, self-contained orchestrator runtime.**
`--project` installs the shared orchestrator under `<project>/.opsx-controller/`: the `opsx-plan`, `opsx-run`, and `opsx-watch-plan` executables in `.opsx-controller/bin` and the `metrics`, `pricing`, `models`, and `orchestrator` runtime packages plus `samples` and `plan-authoring.md` under `.opsx-controller/lib`/`.opsx-controller/samples`. The installed entrypoint resolves its runtime by its own location (`.opsx-controller/lib`), so it runs without importing from a repository checkout. `.opsx-controller/.gitignore` keeps `lib/`, `bin/`, `samples/`, and per-change `*.json` state out of the project's git history while leaving the dsh adapter's tracked `.opsx-controller/dsh/` support files untouched.
- *Alternative considered:* a single `.opsx-controller/bin` with runtime packages elsewhere. Rejected - keeping `bin/` and `lib/` siblings mirrors the global layout (`~/.local/bin` + `~/.local/lib/opsx-controller`) so discovery logic stays uniform.
- *Alternative considered:* installing project runtimes to `~/.local` like global installs. Rejected - a project install must be self-contained inside the project so the installed executables keep working when HOME differs (e.g. CI or another user).

**2. `--only <adapter>` limits selection, defaulting to all four.**
The flag accepts a comma-separated list (e.g. `--only opencode,claude-code`). Unrecognized adapter names are rejected with a usage error listing valid names. This keeps a single flag for both single-adapter and multi-adapter selection.
- *Alternative considered:* multiple positional args. Rejected - inconsistent with the rest of the installer flag surface.

**3. Ordering is stable and deterministic.**
Adapters run in a fixed order (opencode, claude-code, codex-cli, dsh) so output and behavior are reproducible. `--verify` is passed through to each adapter and the universal installer reports each adapter's verification result.

**4. No new shared state.**
The universal installer introduces no new config files or state beyond what the adapter installers already manage. `opsx-plan doctor` continues to be the diagnosability surface and works unchanged because the shared orchestrator deployment mechanism is identical.

## Risks / Trade-offs

- [Running four installers makes partial failure possible (one adapter fails after others succeeded)] → The script runs `set -e`; on failure it reports which adapter(s) completed and which failed, so the operator can rerun with `--only` for the remaining ones. This also argues for the subset-selection flag.
- [Delegation means behavior drifts if a future adapter changes its flag conventions] → The universal installer passes flags through verbatim and its tests exercise each adapter's delegation path against a fake adapter installer, catching convention drift.
- [Installing all four adapters globally is more surface than a user may want] → `--only` addresses this; the default of "all" matches the goal of a one-shot fresh-machine setup.

## Migration Plan

- Add `install.sh` at the repository root.
- No migration needed for existing installs: the universal installer is additive, and every existing adapter installer keeps working standalone.
- Rollback: remove the root `install.sh`; no existing behavior is affected.

## Open Questions

None.
