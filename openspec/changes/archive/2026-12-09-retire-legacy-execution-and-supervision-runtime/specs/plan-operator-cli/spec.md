## REMOVED Requirements

### Requirement: Operators can archive a completed plan

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Operators can activate a plan for subsequent commands

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Operator commands resolve an omitted plan deterministically

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Stale active-plan pointers fail closed

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Successful compile and explicit run activate plans

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Status output identifies the active plan

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: `opsx-plan run` supports a spend budget based on run telemetry

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Spend-budget stops report unresolved stage costs conservatively

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Spend-budget stops preserve resumable plan state

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: `opsx-plan` supports batch approval and acceptance gates

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: `opsx-plan reset --failed` resets all failed changes to pending

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: `opsx-plan status` prints the next unblocking command for blocked changes

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: `opsx-plan logs` surfaces the latest relevant stage log for a resolved plan

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: `opsx-plan logs` supports deterministic filtering and listing

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: `opsx-plan logs` supports follow mode and clear missing-log handling

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: `opsx-plan models` exposes model resolution to operators

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Operators can run a deterministic `opsx-plan doctor` preflight

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: `doctor` checks the known plan-independent environment gotchas

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: `doctor` verifies worker agents for direct-dispatch plans

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: `doctor` resolves and validates plan-aware requirements when a plan is available

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Run start reuses doctor checks as warnings only

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Plans may configure a best-effort run-event notification command

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Notification payloads use a stable event schema

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: The orchestrator emits notifications for listed change and delivery milestones

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Notification-command failures never change run outcomes

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Operator documentation describes the upgraded `opsx-plan` workflow end to end

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Operator documentation makes default-off and override behavior explicit

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Operator documentation covers the `pause_before_human_only` key

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: The `opsx-plan supervise` namespace reports backend capability

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Enabling supervision fails closed on an unsupported host

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Existing diagnostics remain available without the boundary

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Operator documentation describes the boundary behavior

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Mutating commands acquire the worktree execution lock

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: An ordinary mutating command is refused when it would race a supervised execution

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Diagnostics and gate commands do not acquire the execution lock

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Operator documentation describes the execution lock behavior

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Gate and mutating commands in a registered supervised job are broker mediated

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Operator documentation describes broker-mediated approval behavior

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: `opsx-plan supervise` provides the supervised job lifecycle commands

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Operator documentation describes the supervised lifecycle

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: `opsx-plan status` surfaces supervised job state

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Operator steering commands return a durable request identity and safe-boundary acknowledgement

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: `opsx-plan supervise` provides the watchdog surface

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Operator documentation describes the watchdog and reconstitution behavior

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: `opsx-plan autopilot` drives a plan unattended

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Autopilot auto-resets bounded transient worker failures

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Autopilot escalates non-transient failures without retrying

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Autopilot gives `pause_before` gates a notification and veto window

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Autopilot escalation records a digest and stays down

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Autopilot records its decisions in a durable event log

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Autopilot configuration resolves file, environment, and CLI overrides

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Autopilot notification failures never stop the run loop

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: `opsx-plan reset` requires `--force` to reset a done change

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Repository documentation describes the direct-dispatch-only execution model

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Documentation states adapter support for compile and plan-run

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Repository documentation teaches no deleted surface or retired key

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: `opsx-plan autopilot install` binds the unit to a repository and plan

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Autopilot classifies environment failures as deterministic or transient

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

### Requirement: Deterministic environment failures pause durably until operator resume

**Reason**: This requirement describes an `opsx-plan` subcommand - its arguments, output, exit codes, plan resolution, gate or lock behaviour, notification hooks, or operator documentation. `orchestrator/opsx-plan.py` and every `lib/orchestrator` command module are deleted by this change, so the command surface no longer exists.

**Migration**: None, and there is deliberately no alias. Plan-level runs are driven by the OpenCode `opsx-orchestrator` agent, and per-change propose, apply, archive, and verify work uses the upstream OpenSpec commands and skills.

## ADDED Requirements

### Requirement: This capability is retired and imposes no obligation

No requirement of this capability SHALL apply. There SHALL be no `opsx-plan` command surface: no subcommand, flag, exit-code contract, plan resolution order, batch gate, reset, log, model-inspection, doctor, notification, lock, or autopilot behaviour SHALL be required, and no operator documentation SHALL describe one.

Plan-level orchestration is the model-level `opsx-orchestrator` route, and per-change propose, apply, archive, and verify work is upstream OpenSpec. This capability SHALL NOT be reintroduced as an alias, a shim, or a compatibility wrapper.

#### Scenario: No operator CLI is required

- **WHEN** an operator wants to start, inspect, gate, or resume a plan run
- **THEN** no requirement names an `opsx-plan` subcommand, and the documented route is the model-level orchestrator and the upstream OpenSpec commands

#### Scenario: No compatibility alias exists

- **WHEN** a tool or document still refers to `opsx-plan`
- **THEN** no requirement obliges the repository to provide it, and the reference is stale documentation rather than a supported surface

