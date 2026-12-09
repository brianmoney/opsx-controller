## REMOVED Requirements

### Requirement: `opsx-plan` directly dispatches Claude Code phase workers

**Reason**: This requirement describes `opsx-plan` dispatching Claude Code phase workers - the direct stage invokes, invoke-string expansion, result-envelope unwrapping, and unattended permission handling. The runner is deleted and the Claude Code adapter installs no execution agent, so nothing dispatches a Claude Code worker.

**Migration**: None. Claude Code keeps its authoring surface only, which `claude-code-plan-authoring` owns; plan- and change-level execution runs under the OpenCode `opsx-orchestrator`.

### Requirement: Claude Code installation excludes the legacy drive skill

**Reason**: This requirement describes `opsx-plan` dispatching Claude Code phase workers - the direct stage invokes, invoke-string expansion, result-envelope unwrapping, and unattended permission handling. The runner is deleted and the Claude Code adapter installs no execution agent, so nothing dispatches a Claude Code worker.

**Migration**: None. Claude Code keeps its authoring surface only, which `claude-code-plan-authoring` owns; plan- and change-level execution runs under the OpenCode `opsx-orchestrator`.

### Requirement: The `claude-code` adapter supplies direct stage invoke defaults

**Reason**: This requirement describes `opsx-plan` dispatching Claude Code phase workers - the direct stage invokes, invoke-string expansion, result-envelope unwrapping, and unattended permission handling. The runner is deleted and the Claude Code adapter installs no execution agent, so nothing dispatches a Claude Code worker.

**Migration**: None. Claude Code keeps its authoring surface only, which `claude-code-plan-authoring` owns; plan- and change-level execution runs under the OpenCode `opsx-orchestrator`.

### Requirement: The worker input block is passed as the client prompt

**Reason**: This requirement describes `opsx-plan` dispatching Claude Code phase workers - the direct stage invokes, invoke-string expansion, result-envelope unwrapping, and unattended permission handling. The runner is deleted and the Claude Code adapter installs no execution agent, so nothing dispatches a Claude Code worker.

**Migration**: None. Claude Code keeps its authoring surface only, which `claude-code-plan-authoring` owns; plan- and change-level execution runs under the OpenCode `opsx-orchestrator`.

### Requirement: Stage invoke strings expand environment variables

**Reason**: This requirement describes `opsx-plan` dispatching Claude Code phase workers - the direct stage invokes, invoke-string expansion, result-envelope unwrapping, and unattended permission handling. The runner is deleted and the Claude Code adapter installs no execution agent, so nothing dispatches a Claude Code worker.

**Migration**: None. Claude Code keeps its authoring surface only, which `claude-code-plan-authoring` owns; plan- and change-level execution runs under the OpenCode `opsx-orchestrator`.

### Requirement: Claude Code worker output is unwrapped from the result envelope

**Reason**: This requirement describes `opsx-plan` dispatching Claude Code phase workers - the direct stage invokes, invoke-string expansion, result-envelope unwrapping, and unattended permission handling. The runner is deleted and the Claude Code adapter installs no execution agent, so nothing dispatches a Claude Code worker.

**Migration**: None. Claude Code keeps its authoring surface only, which `claude-code-plan-authoring` owns; plan- and change-level execution runs under the OpenCode `opsx-orchestrator`.

### Requirement: Claude Code direct workers run without interactive permission prompts

**Reason**: This requirement describes `opsx-plan` dispatching Claude Code phase workers - the direct stage invokes, invoke-string expansion, result-envelope unwrapping, and unattended permission handling. The runner is deleted and the Claude Code adapter installs no execution agent, so nothing dispatches a Claude Code worker.

**Migration**: None. Claude Code keeps its authoring surface only, which `claude-code-plan-authoring` owns; plan- and change-level execution runs under the OpenCode `opsx-orchestrator`.

## ADDED Requirements

### Requirement: This capability is retired and imposes no obligation

No requirement of this capability SHALL apply. No requirement SHALL require `opsx-plan` to dispatch a Claude Code worker, a Claude Code stage-invoke default, invoke-string expansion, result-envelope unwrapping, or unattended permission handling.

Claude Code is an authoring adapter, which `claude-code-plan-authoring` owns, and `conductor-delegation-contract` names the single execution authority.

#### Scenario: Claude Code executes nothing

- **WHEN** an operator uses the Claude Code adapter
- **THEN** no requirement asks it to dispatch a phase worker, and its role is plan authoring and per-change routing upstream

