## MODIFIED Requirements

### Requirement: The `claude-code` adapter supplies direct stage invoke defaults

`ADAPTER_DEFAULTS` for `claude-code` SHALL provide
`implement_invoke`, `review_invoke`, and `archive_invoke` and SHALL NOT provide
the legacy `invoke` fallback.

Each default SHALL invoke the Claude Code CLI in print mode against the corresponding installed worker agent (`opsx-implementer`, `opsx-reviewer`, `opsx-archiver`), select the stage model from the corresponding `OPSX_*_MODEL` environment variable, and request a machine-readable result envelope.

The value of each `OPSX_*_MODEL` variable SHALL be the value resolved for the `claude-code` adapter and activated by the orchestrator before dispatch, rather than a value shared across adapters. A model configured for a different adapter SHALL NOT reach a Claude Code stage invocation.

Each default SHALL be overridable in the plan `[plan]` table.

#### Scenario: Claude Code plan runs direct without manifest invoke overrides

- **WHEN** a plan sets `adapter = "claude-code"` and configures no stage invokes
- **THEN** the plan resolves all three stage invokes from adapter defaults and takes the direct dispatch path

#### Scenario: Legacy invoke configuration is not a fallback

- **WHEN** a Claude Code plan provides an `invoke` value without a complete set of direct stage invokes
- **THEN** the plan fails closed and reports the missing direct stage keys instead of launching the legacy command

#### Scenario: Stage model is the Claude Code value, not a shared one

- **WHEN** the configuration sets different `implementer` models for the `opencode` and `claude-code` adapters and a `claude-code` plan dispatches an implement stage
- **THEN** the dispatched command carries the `claude-code` value

#### Scenario: Operator overrides a single stage invoke

- **WHEN** a plan sets `adapter = "claude-code"` and overrides only `review_invoke`
- **THEN** the overridden command is used for review and adapter defaults are used for implement and archive
