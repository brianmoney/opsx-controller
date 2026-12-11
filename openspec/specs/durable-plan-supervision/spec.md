# durable-plan-supervision Specification

> **Dormant as of 2026-09-19.** The supervision stack is stopped and disabled
> and its separate service/worker principals are unprovisioned for new work;
> day-to-day unattended operation is handled by `opsx-plan autopilot`. This
> capability remains implemented and valid when provisioned, and this
> specification is retained as the living contract.

## Purpose

Durable, versioned supervision storage for plan execution: a schema-versioned
SQLite ledger that records supervised jobs, actions, incidents, and protected
job policy in trusted storage outside any writable worktree, so intent and
evidence survive restarts and every later supervision change builds on one
accepted contract.

## Requirements

### Requirement: This capability is retired and imposes no obligation

No requirement of this capability SHALL apply. This capability SHALL be treated
as retired: it SHALL impose no obligation on plan execution, review, archive,
handoff, model configuration, installation, or documentation, and no requirement
derived from it SHALL require a supervision ledger, a supervised job, a watchdog,
a supervised service, a supervised agent, a broker-mediated approval, or a
supervision projection.

#### Scenario: No supervision surface is required

- **WHEN** an operator plans, authorizes, archives, or hands off a change
- **THEN** no requirement of this capability asks for a supervision service, ledger, supervised agent, or projection, and the native run completes without one

#### Scenario: Existing supervision data is inert

- **WHEN** a machine still holds a supervisor store or a supervised job record from a previous install
- **THEN** it is neither read as run authority nor modified, and the native route proceeds from the repository state

### Requirement: Native execution authority absorbs the retired supervision contract

The native execution authority is the OpenCode `opsx-orchestrator`, whose run
ledger, human gates, acceptance tiers, review convergence, split materialization,
and handoff record are owned by `plan-handoff-gate`, `task-completeness-gates`,
`adaptive-plan-splitting`, and `reviewer-corrective-handoff`. Data already written
to a supervisor store SHALL be left in place and SHALL NOT be read as authority
for a native run.

#### Scenario: The native run owns the record

- **WHEN** a native plan run records a ledger entry, stops at a human gate, closes
  a review round, or hands off a completed change
- **THEN** the owning capability named here supplies that contract and no
  supervision requirement is consulted
