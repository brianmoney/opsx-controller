# per-change-conclusion-command Specification

## Purpose

Define `/opsx-ship`, a client-neutral command that drives exactly one OpenSpec
change to conclusion in a single invocation: it accepts an optional
operator-supplied ordered step list, sequences the upstream OpenSpec lifecycle,
and enforces sub-agent delegation for every unit of work.

## Requirements

### Requirement: The `/opsx-ship` conductor is retired with no successor route

This capability SHALL be treated as retired and SHALL impose no obligation to
accept a change id, an ordered step list, or a retry budget, and no obligation to
drive a single change to conclusion in one invocation.

No supported entrypoint, installer inventory entry, skill, command, generated
output, or live operator instruction SHALL install, invoke, or route
`/opsx-ship`. No compatibility alias, deprecation shim, or forwarding wrapper
SHALL be provided in its place.

#### Scenario: A retired command installs nothing

- **WHEN** any supported adapter installer runs, globally or into a project
- **THEN** it installs no `opsx-ship` command, skill, or agent, it removes a
  previously installed `opsx-ship` artifact, and its verification still passes

#### Scenario: A per-change request routes upstream

- **WHEN** an operator needs propose, apply, archive, or verify work for a single
  change outside a plan run
- **THEN** the operator instruction names the upstream OpenSpec commands and
  skills and no controller-owned per-change command

#### Scenario: Historical mentions keep their wording

- **WHEN** an archived change, a completed plan document, or a handoff record
  mentions `/opsx-ship`
- **THEN** its text is unchanged and it is read as history rather than as a
  supported route

### Requirement: Per-change work and model-level routes replace the conductor

Per-change propose, apply, archive, and verify work SHALL be served by the
upstream OpenSpec commands and skills; the supported model-level routes SHALL be a
named Markdown implementation plan and a standalone already-authored change, both
driven by `opsx-orchestrator`. Archived change records, completed plan documents,
and explicitly historical notes SHALL retain their existing wording and SHALL NOT
be read as a supported route.

#### Scenario: The two supported routes are the only model-level routes

- **WHEN** an operator has model-level per-change work to run
- **THEN** the documented routes are a named Markdown plan and a standalone
  already-authored change, both conducted by `opsx-orchestrator`
