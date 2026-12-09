## Purpose

Define how `opsx-plan` directly dispatches Claude Code phase workers when the `claude-code` adapter is configured with all three stage invokes.

## Requirements

### Requirement: This capability is retired and imposes no obligation

No requirement of this capability SHALL apply. No requirement SHALL require `opsx-plan` to dispatch a Claude Code worker, a Claude Code stage-invoke default, invoke-string expansion, result-envelope unwrapping, or unattended permission handling.

Claude Code is an authoring adapter, which `claude-code-plan-authoring` owns, and `conductor-delegation-contract` names the single execution authority.

#### Scenario: Claude Code executes nothing

- **WHEN** an operator uses the Claude Code adapter
- **THEN** no requirement asks it to dispatch a phase worker, and its role is plan authoring and per-change routing upstream
