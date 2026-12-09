## MODIFIED Requirements

### Requirement: `doctor` checks the known plan-independent environment gotchas

The `doctor` command SHALL check whether the installed orchestrator copy under `~/.local/bin` matches the repository orchestrator copy by content hash.

The `doctor` command SHALL check that every model role resolves for the target adapter, reporting each resolved model together with its resolution source, and SHALL fail when any role is unresolved. The target adapter SHALL be the resolved plan's adapter when a plan is available; otherwise it SHALL be the explicit `--adapter` value or the default `opencode` value.

The `doctor` command SHALL check that each resolved model identifier is valid for the target adapter's identifier syntax, and SHALL fail when a resolved identifier is provider-prefixed for the `claude-code` adapter or lacks a `provider/` prefix for the `opencode` adapter.

The `doctor` command SHALL check that the configured adapter client executable is available on `PATH`, and that the `openspec` CLI is available either repo-locally (`<repo>/node_modules/.bin/openspec`) or, failing that, on `PATH`. `openspec` resolution SHALL prefer the repo-local install over the global one.

The `doctor` command SHALL check that the tracked worktree contains no tracked `__pycache__` directories or tracked `.pyc` files.

The `doctor` command SHALL check that the tracked tree is clean.

#### Scenario: Doctor detects a stale installed orchestrator copy

- **WHEN** the repository copy of `opsx-plan` differs from the installed `~/.local/bin` copy
- **THEN** `opsx-plan doctor` reports that the install is stale and tells the operator to rerun the relevant installer

#### Scenario: Doctor detects unresolved model roles

- **WHEN** one or more model roles cannot be resolved for the target adapter
- **THEN** `opsx-plan doctor` reports each unresolved role and exits non-zero

#### Scenario: Doctor reports the resolution source for each model

- **WHEN** an operator runs `opsx-plan doctor` and all roles resolve
- **THEN** the model check reports each resolved model together with whether it came from a configuration file or the ambient environment

#### Scenario: Doctor rejects a provider-prefixed identifier under Claude Code

- **WHEN** the target adapter is `claude-code` and a role resolves to a provider-prefixed identifier such as `deepseek/deepseek-v4-pro`
- **THEN** `opsx-plan doctor` fails the identifier-syntax check, names the offending role, and exits non-zero instead of allowing the run to fail later at stage dispatch

#### Scenario: Doctor rejects a bare identifier under OpenCode

- **WHEN** the target adapter is `opencode` and a role resolves to an identifier with no `provider/` prefix
- **THEN** `opsx-plan doctor` fails the identifier-syntax check, names the offending role, and exits non-zero

#### Scenario: Doctor detects missing CLI dependencies

- **WHEN** `openspec` is unavailable both repo-locally and on `PATH`, or the configured adapter client is not available on `PATH`
- **THEN** `opsx-plan doctor` reports the missing executable name, tells the operator to initialize OpenSpec (e.g. `npx openspec@latest init`), and exits non-zero

#### Scenario: Doctor prefers a repo-local openspec install

- **WHEN** the repository has `node_modules/.bin/openspec` and `openspec` is also on `PATH`
- **THEN** `opsx-plan doctor` resolves the repo-local binary for the `openspec` check

#### Scenario: Doctor accepts a repo-local openspec when global is absent

- **WHEN** the repository has `node_modules/.bin/openspec` and no `openspec` is on `PATH`
- **THEN** `opsx-plan doctor` reports the `openspec` check as passing

#### Scenario: Doctor detects tracked bytecode artifacts

- **WHEN** the tracked tree contains a tracked `__pycache__` directory or tracked `.pyc` file
- **THEN** `opsx-plan doctor` reports the tracked bytecode artifact and tells the operator to remove it from version control

#### Scenario: Doctor detects a dirty tracked tree

- **WHEN** tracked files have uncommitted modifications
- **THEN** `opsx-plan doctor` reports that the tracked tree is dirty and tells the operator to clean or commit the changes before running unattended work
