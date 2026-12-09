## REMOVED Requirements

### Requirement: Claude authoring is packaged for adapter and plugin use

**Reason**: This requirement keeps the adapter and plugin authoring packaging, which
this change preserves, but two of its clauses and one of its scenarios are written
against the retired deterministic runtime: it authorizes `opsx-run` "for the
supported manual single-change loop", its division-of-labor scenario reserves
"plan compile, plan run, and the supported `opsx-run` manual loop", and its
global-install scenario asserts that "`opsx-plan` and `opsx-run` are available from
the shared user-level executable location". This change deletes both executables,
so those clauses and that scenario cannot hold. A `MODIFIED` delta cannot drop a
scenario, so the requirement is restated below under a distinct name with the
authoring packaging and the upstream routing intact.

**Migration**: Nothing to do. The Claude adapter and plugin keep packaging the
`opsx-plan` skill and the `opsx-plan-author` agent, and still defer plan conventions
to `core/plan-authoring.md` and per-change work to upstream OpenSpec. Plan-level
execution is the OpenCode `opsx-orchestrator`; Claude Code has no executable
surface.

## ADDED Requirements

### Requirement: Claude authoring packaging ships no execution executable

The standalone Claude adapter SHALL package the `opsx-plan` skill and
`opsx-plan-author` agent. The standalone Claude plugin SHALL package equivalent
artifacts and expose `/opsx-controller:opsx-plan <planning request>` with
namespaced agent delegation. These surfaces SHALL defer plan conventions to the
installed shared reference and SHALL direct per-change propose, apply, archive, and
verify work to upstream OpenSpec.

These surfaces SHALL NOT teach, advertise, or require a deterministic execution
executable: they SHALL name no `opsx-plan`, `opsx-run`, or `opsx-watch-plan`
command, and SHALL NOT teach the deleted `opsx-drive` workflow. A Claude install
SHALL deploy no executable and no execution agent.

#### Scenario: Plugin exposes the namespaced authoring command

- **WHEN** Claude Code loads `plugins/opsx-controller` through `--plugin-dir`
- **THEN** the plugin exposes `/opsx-controller:opsx-plan` and delegates its
  authoring request to the plugin-scoped `opsx-plan-author` agent

#### Scenario: Guidance defers per-change work upstream

- **WHEN** an operator asks a Claude plan-authoring surface how to create or
  execute an individual change
- **THEN** it points to upstream OpenSpec per-change commands and reserves the
  controller for plan authoring, naming no plan-run or single-change executable

#### Scenario: A global Claude install deploys no executable

- **WHEN** an operator installs the Claude adapter globally
- **THEN** no `opsx-plan`, `opsx-run`, or `opsx-watch-plan` executable exists at
  the shared user-level executable location, and the installed surface is the
  authoring skill, the `opsx-plan-author` agent, the support README, and the
  `plan-authoring.md` reference
