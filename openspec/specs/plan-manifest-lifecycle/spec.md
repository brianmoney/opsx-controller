# plan-manifest-lifecycle Specification

## Purpose
TBD - created by archiving change standardize-plan-manifest-lifecycle. Update Purpose after archive.

## Requirements

### Requirement: Completed plans retire to an archived subdirectory

Completed authored Markdown plan documents SHALL retire to
`openspec/plans/archived/`, retaining the Markdown source. Retirement SHALL move
or copy the document only and SHALL require no compile step, no manifest write,
and no loader round trip.

A compiled manifest that already accompanies a historical plan SHALL be retained
in place as history. It SHALL NOT be produced, regenerated, verified, or treated
as the authority for the plan's content.

#### Scenario: A completed plan retires with its source

- **WHEN** a completed plan at `openspec/plans/example.md` is retired
- **THEN** its Markdown source resides at `openspec/plans/archived/example.md`

#### Scenario: A historical manifest is retained as history

- **WHEN** `openspec/plans/archived/example.toml` already exists beside a
  retired plan
- **THEN** it is left in place, is never regenerated or verified, and no live
  requirement depends on its content

#### Scenario: Archived pair keeps both artifacts together

- **WHEN** a completed plan `openspec/plans/example.md` and its historical
  `openspec/plans/example.toml` are retired
- **THEN** both files reside at `openspec/plans/archived/example.md` and
  `openspec/plans/archived/example.toml`, and the manifest is retained as
  history rather than produced or verified

### Requirement: Supervision storage leaves JSON execution state authoritative and unchanged

For unregistered legacy jobs, the JSON execution state under `.opsx-plan/`
SHALL remain the authoritative state record for plan execution, whether or
not any supervisor ledger exists. The supervisor ledger SHALL NOT be stored
under `.opsx-plan/` or anywhere else inside the repository worktree, and
introducing supervision storage SHALL NOT change the JSON execution state's
format, location, or read/write semantics for unregistered jobs. Legacy jobs
without a supervised registration SHALL keep their existing JSON handling
with no dependency on the supervisor package or ledger.

For a registered supervised job, the broker and supervisor ledger SHALL be
the phase authority, and the JSON execution state SHALL be a projection of
broker and ledger state rather than a competing authority: direct JSON writes
SHALL NOT release gates, satisfy checkpoints, or alter supervised identity,
and the projection SHALL be derivable from broker-recorded receipts and
ledger records.

#### Scenario: Legacy runs are untouched by the supervisor package

- **WHEN** an ordinary (non-supervised) plan run executes with the supervisor
  package present
- **THEN** its JSON execution state handling is unchanged and no supervisor
  ledger is created or consulted

#### Scenario: The ledger never lands in the worktree

- **WHEN** a supervisor ledger is created for a supervised job
- **THEN** the ledger file resides in service-owned storage outside the
  repository worktree, and no ledger file appears under `.opsx-plan/`

#### Scenario: The JSON projection follows broker state

- **WHEN** a broker receipt changes the gate state of a registered job and
  the JSON projection is regenerated
- **THEN** the projected state matches the broker and ledger records, and any
  direct JSON edit that disagrees with them has no authority

### Requirement: Interrupted supervised execution never records a false completion

An interrupted or restarted supervised execution SHALL determine completion only
from the canonical plan, archive, and fast-check evidence re-derived after
restart, and SHALL NOT mark a change or a plan complete from a pre-interruption
claim, a partial archive side effect, or a worker assertion. When that canonical
ground truth is incomplete, the job SHALL resume, record a correct human wait, or
surface a blocker rather than complete.

#### Scenario: Completion follows re-derived evidence, not a dead worker's claim

- **WHEN** a supervised execution is killed at the result or verification
  checkpoint and a fresh service reconstructs the job
- **THEN** completion is determined from the canonical plan, archive, and
  fast-check evidence and the killed worker's completion claim is not accepted

#### Scenario: A partial archive is not completion

- **WHEN** an interrupted execution left a partial archive or a post-archive
  fast check did not pass
- **THEN** the change is not marked complete and an appropriate fresh review is
  required before completion is reasserted

#### Scenario: A recorded human wait is not resolved to completion

- **WHEN** a restart reconstructs a job whose human wait is still open
- **THEN** the wait remains open until a durable receipt releases it and the job
  is not marked complete in the meantime
