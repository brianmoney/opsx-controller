## Why

Installing the controller today requires knowing which adapter installer to run: each of the four adapters (`opencode`, `claude-code`, `codex-cli`, `dsh`) has its own `install.sh`, and any one of them already deploys the shared orchestrator. There is no single entrypoint that installs every adapter, so a user setting up a fresh machine must discover and run each installer individually.

## What Changes

- Add a repo-root `install.sh` that installs all four adapters (opencode, claude-code, codex-cli, dsh) globally or into a project, plus the shared orchestrator.
- Support the same flags as the adapter installers: `--global`, `--project /path/to/project`, and `--verify` (composable with either mode).
- A `--only <adapter>` flag to select a subset of adapters, defaulting to all when omitted.
- Keep every existing adapter installer unchanged and runnable on its own; the universal installer delegates to them rather than duplicating their logic.
- `opsx-plan doctor` continues to verify the installed orchestrator matches the repository copy, independent of which installer (single-adapter or universal) deployed it.

## Capabilities

### New Capabilities

- `universal-installer`: a single repo-root installer that installs every supported adapter and the shared orchestrator in one invocation.

### Modified Capabilities

- `shared-orchestrator-installation`: add requirements/scenarios covering the universal installer's deployment of the shared orchestrator and its idempotency/diagnosability guarantees.

## Impact

- Adds `install.sh` at the repository root (no existing file there to conflict).
- New tests for the universal installer's flag handling and delegation to each adapter installer.
- No changes to existing adapter installers, the shared orchestrator, or `opsx-plan doctor`.
