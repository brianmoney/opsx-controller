## 1. Universal Installer Script

- [x] 1.1 Add `install.sh` at the repository root that sources `lib/install-common.sh` and parses `--global`, `--project <path>`, `--verify`, and `--only <adapters>` flags, rejecting `--only` values that are not valid adapter names with a usage error listing the valid names
- [x] 1.2 Implement delegation to each adapter installer (`opencode`, `claude-code`, `codex-cli`, `dsh`) in fixed order, passing through the mode and `--verify`, and defaulting to all four adapters when `--only` is omitted
- [x] 1.3 Run with `set -e`, tracking per-adapter success/failure so a partial failure reports which adapters completed and which failed
- [x] 1.4 Add a `--help`/usage message documenting `--global`, `--project <path>`, `--verify`, and `--only <adapters>`

## 2. Tests

- [x] 2.1 Add tests in `tests/installer/` that run the universal installer with `--global` against a temporary HOME and assert every adapter's artifacts (skills, commands, agents, plugins) plus the shared `opsx-plan`/`opsx-run`/`opsx-watch-plan` executables and runtime libraries are installed
- [x] 2.2 Add a test that `--global --only opencode` installs only the opencode adapter and none of the claude-code, codex-cli, or dsh artifacts
- [x] 2.3 Add a test that `--only <invalid>` exits non-zero with a usage error listing valid adapter names
- [x] 2.4 Add a test that an adapter that fails to install (simulated) causes a non-zero exit while previously completed adapters' artifacts remain installed
- [x] 2.5 Add a test that the universal installer with `--verify` runs each selected adapter's verification path

## 3. Documentation

- [x] 3.1 Update `AGENTS.md` maintainer notes so the deploy-after-change command can use `bash install.sh --global --verify` as the single reinstall step, while noting adapter-specific re-runs remain available
- [x] 3.2 Add a usage note to the root `README.md` (or equivalent) describing `bash install.sh --global`, `--project`, `--only`, and `--verify`
