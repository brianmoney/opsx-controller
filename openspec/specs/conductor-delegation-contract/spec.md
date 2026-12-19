# conductor-delegation-contract Specification

## Purpose
Define the conduct contract for a model-level conductor — an agent that holds no
edit or shell capability and drives an OpenSpec change or plan to conclusion by
delegating every unit of work to sub-agents under those sub-agents' own
configured permission rules.

This capability covers the model-level route: `opsx-orchestrator` driving a
named plan or a standalone change. The deterministic `opsx-plan` / `opsx-run`
runtime is not a conductor and is out of scope. The former `/opsx-ship`
per-change conductor has been retired and is not a supported route; no conduct
contract for it is stated here or anywhere else.

## Requirements

### Requirement: A conductor names only command forms its delegate may run

Every command a conductor names runs in a delegate under that delegate's
permission rules. It MUST choose a permitted form before dispatching, and MUST:
compare each form to the delegate's deny rules; name a repository environment's
interpreter by absolute path when required, and MUST NOT instruct a delegate to
`source` an activation script; reach no command through `bash -c`, `sh -c`,
`eval`, or `env` for a broad allow rule; and prefer one read-only command per
dispatch over a compound script.

#### Scenario: A delegate denies the activation preamble
- **WHEN** a conductor is about to dispatch work requiring a repository
  environment to a delegate whose configuration denies `source *`
- **THEN** it names the environment's interpreter by absolute path instead of a
  `source` preamble

#### Scenario: A batched command is not used to gather evidence
- **WHEN** a conductor needs several independent inspection results from a
  read-only delegate
- **THEN** it dispatches the commands separately rather than as one compound
  script

### Requirement: A conductor treats a delegate denial as its own dispatch defect

A permission denial returned by a delegate MUST be treated as a conductor dispatch
defect, never as a failed gate and never as a check result. The conductor MUST
record the delegate and the denied command text, and MUST re-dispatch the same
work once in a command form that delegate's configuration permits. It MUST NOT
request a permission change, edit a delegate's configuration, or substitute an
agent with wider permissions for that evidence.

#### Scenario: A denial is not a failed check
- **WHEN** a delegate reports that a tool call was refused by its configured
  rules
- **THEN** the conductor records the gate as not obtained, distinct from a check
  that ran and failed

#### Scenario: A second denial stops the work
- **WHEN** the single permitted re-dispatch is also denied
- **THEN** the conductor records the gate as unqualified, names what would
  qualify it, and stops rather than attempting a third form or substituting a
  wider-permission agent

#### Scenario: A conductor does not widen permissions to proceed
- **WHEN** the only available command form is denied for a delegate
- **THEN** the conductor names the command to the operator as an operator
  command, or replaces it with a permitted read-only equivalent, and records the
  denial

### Requirement: A conductor never substitutes a wider-permission agent for a gate

A gate that requires a specific read-only worker MUST be cleared only by a fresh
dispatch of that worker. A delegate without that read-only configuration MUST NOT
clear the gate, however review-shaped its output; the evidence it gathers is
supporting context only.

#### Scenario: A general agent cannot clear the review gate
- **WHEN** a conductor has dispatched a non-read-only general agent to inspect
  work because the contracted reviewer was unavailable
- **THEN** the review gate remains unqualified, and the conductor records the
  substitution rather than reporting the gate as passing

### Requirement: The conductor contract covers the two supported model-level routes

The conductor contract SHALL cover exactly two supported routes: a named Markdown
implementation plan, and a standalone already-authored change selected by slug.
`opsx-orchestrator` SHALL drive both, one change at a time, in dependency order
for a plan.

#### Scenario: Only the two native routes are conductor routes

- **WHEN** an operator selects a model-level conductor route
- **THEN** the offered routes are a named Markdown plan and a standalone
  already-authored change, and no per-change `/opsx-ship` route is offered

#### Scenario: Per-change work routes upstream

- **WHEN** one change needs propose, apply, archive, or verify work outside a
  plan run
- **THEN** the instruction names the upstream OpenSpec commands and skills, and
  no conductor command is reached for that work

#### Scenario: The conductor body has one authored source

- **WHEN** a clause of the conductor's instruction body is changed
- **THEN** the change is made in `core/phase-agents/orchestrator.md` and reaches
  the installed conductor agent through regeneration, with no hand-edited agent
  file and no second copy of the clause in any adapter template

### Requirement: A second delegate denial is terminal for the work

When a re-dispatched command is denied again, the denial MUST be terminal for that
work: the conductor MUST NOT attempt a third form, MUST record the gate as
unqualified naming what would qualify it, and MUST stop rather than continue to a
conclusion that depends on it. An unqualified gate MUST NOT be reported as a
pass, and a conductor whose report would otherwise describe the run as complete
MUST name the unqualified gate, the delegate, and the denied command.

#### Scenario: An unqualified gate keeps the report open

- **WHEN** the re-dispatched form is denied and the run would otherwise report
  completion
- **THEN** the report names the unqualified gate, the delegate, and the denied
  command instead of reporting a pass

### Requirement: The conductor's instruction body has one authored source

The conductor's instruction body SHALL be authored once, client-neutrally, at
`core/phase-agents/orchestrator.md`, and SHALL be rendered by
`scripts/generate-phase-agents.py` to the OpenCode conductor agent and to the
DSH `opsx-orchestrator` mode preset. The agent file and preset SHALL NOT be
hand-edited, and the frontmatter, permissions, tool identifiers, and DSH
delegation rows SHALL live in that distribution's template, not the canonical
body.

#### Scenario: A hand-edited conductor agent is not authoritative

- **WHEN** the installed OpenCode conductor agent file or the generated DSH
  conductor preset persona differs from its generated rendering
- **THEN** the difference is drift resolved by regenerating from
  `core/phase-agents/orchestrator.md`, not by editing the installed file

### Requirement: The retired per-change conductor is not a supported route

The retired `/opsx-ship` per-change conductor SHALL NOT be a supported route and
SHALL NOT be restated as one by this capability: no conductor requirement SHALL
describe, authorize, install, or require it. Per-change propose, apply, archive,
and verify work outside a plan run SHALL route to the upstream OpenSpec commands
and skills rather than to a controller-owned conductor.

#### Scenario: No conductor requirement reinstates the retired route

- **WHEN** a new requirement is proposed for this capability
- **THEN** it describes no per-change `/opsx-ship` conductor and no
  controller-owned per-change command
