## REMOVED Requirements

### Requirement: `/opsx-ship` resolves one change and an ordered step list

**Reason**: This requirement defines the retired command's input contract — one
OpenSpec change id plus an optional authoritative `STEPS:` block, with rejection
of a missing or multi-change input and fail-closed handling of a step that
contradicts the change's authored artifacts. No surface accepts that input after
retirement, so change resolution, step ordering, and the conflicting-step
failure have no subject.

**Migration**: None required. An operator who wants one change driven selects
the `opsx-orchestrator` agent with `START_CHANGE: <change-id>`, or `CHANGE:
<change-id>` with no plan, and works through the change's authored tasks with
the upstream OpenSpec apply skill; no step list is parsed because no command
owns one.

### Requirement: Every unit of work is dispatched to a sub-agent

**Reason**: This requirement constrains the retired conductor's own conduct: it
may not edit files, author or amend artifacts, or run implementation work, and
must delegate every unit of work to a sub-agent through the host client's task
facility. With no conductor command, there is no dispatch mandate and no
"client cannot dispatch sub-agents" fail-closed case to state. Conductor conduct
that survives for the native model-level conductor is owned by
`conductor-delegation-contract` and is not restated by a deleted command.

**Migration**: None. Where a conductor still exists, its delegation and denial
rules are the ones `conductor-delegation-contract` already states.

### Requirement: The command sequences the upstream OpenSpec lifecycle to conclusion

**Reason**: This requirement made the command drive resolve, author, validate,
implement, verify, review, commit-and-archive, and handoff in one ordered
lifecycle, discover exactly one OpenSpec store id and thread `--store` through
the whole run, derive the required artifact set from `applyRequires`, and record
a final delegation ledger with its own independent handoff confirmation. No
command sequences that lifecycle, selects a store, or writes that ledger.

**Migration**: None required. A plan-level run is sequenced by
`opsx-orchestrator` and its handoff is recorded by the `plan-handoff-gate`
contract; per-change propose, apply, archive, and verify work is served by the
upstream OpenSpec commands and skills.

### Requirement: Gates fail closed and the review loop is bounded

**Reason**: This requirement carried the retired command's gate set: `openspec
validate --strict` as a format-only gate, task checkboxes as the completion
gate, a fresh review before archive, critical-blocking/advisory classification,
a conductor-local `RETRIES:` budget with its exhaustion report, single
permitted re-dispatch of a denied command, and a delta-spec sync gate before the
archive move. All of it is scoped to a command that no longer exists. Nothing is
transferred: this change deliberately does not port the retry budget or a
zero-finding review gate to any surviving surface, so there is no successor to
move the requirement to.

**Migration**: None, and no surface inherits a retry budget. Review and
corrective-handoff rules for a plan run remain where they already live — in the
review and handoff capabilities — unchanged by this retirement.

### Requirement: Supported clients install the surface with delegation enforced

**Reason**: This requirement mandated the canonical body, the four rendered
client surfaces, the OpenCode conductor agent's editing-denying and
shell-denying permissions, the Claude Code skill's tool set with no `Bash` at
all, the Codex CLI skill that fails closed as unsupported, and the plugin
bundle's namespaced copy — each with a drift check. Every one of those artifacts
is deleted by this change, so there is no surface to author, render, install, or
drift-check, and no client is expected to install one.

**Migration**: None required. Each adapter installer now removes a previously
installed ship command, skill, agent, and bundle copy, so a machine that already
had the surface ends with no ship artifact and `--verify` still succeeds.

### Requirement: The command does not replace plan-level orchestration or `opsx-run`

**Reason**: This requirement existed only to bound the ship command relative to
the other entrypoints — no durable run state, no phase machine, no durable retry
budget, no writes to orchestrator state or telemetry, no plan manifest, and a
documented statement that it is distinct from `opsx-plan` and `opsx-run`. With
the command gone the boundary is vacuous: nothing is left to bound, and no
documentation may describe the command at all.

**Migration**: None required. The fates of `opsx-plan` and `opsx-run` are
governed by their own capabilities and by a later gated change; this retirement
neither extends nor removes them.

### Requirement: The conductor frames delegated shell commands within the target agent's configured permissions

**Reason**: These framing rules — check each intended command form against the
target delegate's deny rules, name an interpreter by absolute path instead of a
`source` activation preamble, never reach a denied form through `bash -c`,
`sh -c`, `eval`, or `env`, and never widen a delegate's permissions — were
stated for the retired command's dispatches. The same conduct for the native
model-level conductor is owned by `conductor-delegation-contract`; keeping a
second statement here would describe a delegate that is never dispatched.

**Migration**: None. The framing and denial rules of
`conductor-delegation-contract` are unchanged by this retirement.

## ADDED Requirements

### Requirement: The `/opsx-ship` conductor is retired with no successor route

This capability SHALL be treated as retired and SHALL impose no obligation to
accept a change id, an ordered step list, or a retry budget, and no obligation
to drive a single change to conclusion in one invocation.

No supported entrypoint, installer inventory entry, skill, command, generated
output, or live operator instruction SHALL install, invoke, or route
`/opsx-ship`. No compatibility alias, deprecation shim, or forwarding wrapper
SHALL be provided in its place.

Per-change propose, apply, archive, and verify work SHALL be served by the
upstream OpenSpec commands and skills; the supported model-level routes SHALL be
a named Markdown implementation plan and a standalone already-authored change,
both driven by `opsx-orchestrator`.

Archived change records, completed plan documents, and explicitly historical
notes SHALL retain their existing wording and SHALL NOT be read as a supported
route.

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
