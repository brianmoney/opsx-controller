# reviewer-corrective-handoff Specification

## Purpose

Define the durable corrective handoff contract between reviewer and implementer
workers so that every failed review provides a self-contained, machine-readable
handoff and every retry implementer can act on it without ambiguity.

## Requirements

### Requirement: Failed reviews produce a self-contained corrective handoff

When a review worker returns a failing verdict, its `fix_prompt` SHALL be a
self-contained corrective handoff with labeled `CHANGE`, `FINDINGS`,
`CORRECTIVE GUIDANCE`, and `VERIFY` sections. The reviewer SHALL return an empty
`fix_prompt` only for a passing verdict with no `introduced_by_diff` blocking
findings.

#### Scenario: Review failure includes actionable findings
- **WHEN** a reviewer finds a missing regression and incorrect terminal-state
  handling for change `preserve-handoff-reports`
- **THEN** its failed review handoff identifies that change, describes both
  findings with their severity and relevant code locations, directs the
  correction, and names the required regression and validation command

#### Scenario: Clean review has no corrective handoff
- **WHEN** a reviewer returns `verdict=pass` with all finding counts zero
- **THEN** it returns an empty `fix_prompt` and an empty `findings` array

#### Scenario: Structured findings accompany the prose handoff
- **WHEN** a reviewer returns a failing verdict describing two blocking
  `introduced_by_diff` findings in its `FINDINGS` section
- **THEN** its `findings` array carries two corresponding entries, each with a
  severity, at least one locus, a statement, `introduced_by_diff`, and
  `adjacent_scope`

#### Scenario: Loci are repository-root-relative
- **WHEN** a finding concerns the function `_apply_coordination_outcome` in
  `src/knowledge_forge/sources/gmail/intake.py`
- **THEN** its locus entry is
  `src/knowledge_forge/sources/gmail/intake.py:_apply_coordination_outcome`
  rather than a bare filename, a bare symbol, or an absolute path

#### Scenario: Structured findings do not displace the prose handoff
- **WHEN** a failing review returns both a `fix_prompt` and a `findings` array
- **THEN** the `fix_prompt` still contains all four labeled sections and is
  what the next implementer receives as corrective scope

#### Scenario: A blocking finding carries a concrete failure mechanism

- **WHEN** tests pass by trusting supplied fixture assertions but the accepted requirement needs observations from a live execution path
- **THEN** the reviewer cites that requirement, the false-green case, and verification that distinguishes the supplied assertions from actual producer observations

#### Scenario: An adjacent finding stays out of the corrective handoff
- **WHEN** a review finds a real defect in the next slice's page while the
  active change's accepted success parameters are met
- **THEN** the finding is `adjacent_scope`, appears in `out_of_scope[]`, and is
  absent from `FINDINGS`, `fix_prompt`, and `findings`

#### Scenario: A pre-existing finding is a carry-forward, not a correction
- **WHEN** a review finds a defect that predates the diff and the diff neither
  exposes nor worsens it
- **THEN** the finding is `pre_existing`, appears in `out_of_scope[]`, and does
  not enter the corrective handoff

#### Scenario: A pass may still report out-of-scope items
- **WHEN** every accepted success parameter is met and one adjacent concern was
  found
- **THEN** the verdict is `pass`, `fix_prompt` and `findings` are empty, and
  `out_of_scope[]` records the adjacent concern

#### Scenario: A finding without classification is incomplete
- **WHEN** a finding omits `introduced_by_diff` or `adjacent_scope`
- **THEN** the review is incomplete and the orchestrator does not use the
  finding to authorize a corrective round

### Requirement: Retry implementers execute the reviewer corrective handoff

An implementer receiving a non-empty `LATEST_FIX_PROMPT` SHALL treat every
finding, corrective guideline, and verification requirement in that handoff as
the highest-priority scope for the retry round.

#### Scenario: Fresh implementer receives a failed review handoff
- **WHEN** a failed review advances a change from review to a new implementation
  round
- **THEN** the next implementer receives the persisted complete corrective
  handoff and implements its listed corrections and verification requirements

#### Scenario: Handoff contradicts current change artifacts
- **WHEN** the corrective handoff requires behavior that conflicts with the
  active change specification
- **THEN** the implementer returns a blocked result identifying the conflict
  rather than guessing which requirement wins

#### Scenario: A recurring critical requires root-cause reassessment

- **WHEN** the same critical defect survives an implementation correction
- **THEN** the next corrective handoff preserves its locus and explains the inadequate prior fix
- **AND** the implementer reassesses the execution/evidence path and verifies the root-cause correction before claiming closure

### Requirement: Plan-level reviews use an adversarial coverage matrix the reviewer derives

A plan-level change review SHALL test the case classes the change's surfaces
imply and report a result for every one. The reviewer SHALL derive the matrix
from the accepted spec, design, and changed surfaces, and a missing matrix in the
dispatch SHALL NOT be permission to skip cases. The matrix SHALL be derived from
the accepted spec, design, and changed surfaces. It SHALL NOT be a generic
checklist unrelated to the change.

#### Scenario: The reviewer, not the orchestrator, derives the matrix
- **WHEN** the orchestrator dispatches a review with the accepted success
  parameters and slice surfaces but no case list
- **THEN** the reviewer derives the case matrix from the accepted spec, design,
  and changed surfaces and reports a result for every case

#### Scenario: Error-path cases are required
- **WHEN** a change adds read handlers over generated or persisted state
- **THEN** the review matrix includes permission-denied, unreadable, malformed,
  and missing-state cases and the required response classification for each

#### Scenario: Cache-collision case is required
- **WHEN** a change caches handler results keyed by request parameters
- **THEN** the matrix includes a valid-default-then-invalid-parameter case and
  requires the invalid request to keep its protocol error

#### Scenario: Maximum-size case is required
- **WHEN** a change exposes a bounded page or response
- **THEN** the matrix includes the documented maximum, not only the default

#### Scenario: Next-phase compatibility is required
- **WHEN** the next planned change will modify the same files or consume the new
  contract
- **THEN** the matrix includes the files and contract points the next change
  depends on

### Requirement: Reviewers report coverage for every required case

The plan-level reviewer SHALL report each required matrix case as `covered`,
`not-applicable`, or `not-covered`, with evidence. A case marked `covered` SHALL
cite the actual test, command, or observed behavior.

#### Scenario: Uncovered required case blocks acceptance
- **WHEN** a required permission-denied case is not covered by a test or an
  observed reproduction
- **THEN** the reviewer returns a blocking finding with the case id, expected
  behavior, and observed behavior

#### Scenario: Not-applicable case is justified
- **WHEN** a matrix case does not apply to the change
- **THEN** the reviewer records `not-applicable` with a one-sentence reason

#### Scenario: Coverage is machine-readable
- **WHEN** the reviewer returns its verdict
- **THEN** the final JSON includes a coverage array with case id, result, and
  evidence for every required case

### Requirement: The reviewer adjudicates the persisted-field inventory

The reviewer SHALL independently inspect the actual diff and artifacts, validate
or correct every supplied row, discover rows the implementer omitted, and
adjudicate each row as `validated`, `corrected`, `missing`, or `unverified` with
the evidence it checked. It SHALL return the adjudicated rows in
`field_inventory[]`, and that array SHALL be the inventory the orchestrator
passes forward as the next round's `FIELD_INVENTORY`.

#### Scenario: An omitted accepted-surface field blocks
- **WHEN** the implementer omits a persisted field that flows into an accepted
  rendered surface and the reviewer discovers it
- **THEN** the reviewer returns it with `row_status: missing` and as a blocking
  finding whose severity blocks at the dispatched tier

#### Scenario: The adjudicated inventory is passed forward
- **WHEN** a corrective fix follows a review that returned `field_inventory[]`
- **THEN** the next review receives those adjudicated rows as `FIELD_INVENTORY`
  and re-adjudicates them instead of receiving a regenerated inventory

#### Scenario: An adjacent-scope omission does not block
- **WHEN** the omitted field belongs to a surface outside the change’s accepted
  success parameters
- **THEN** the reviewer records it `missing` with `adjacent_scope: true` and does
  not block the active change

#### Scenario: An unverified row is not a pass
- **WHEN** the reviewer cannot check a row’s control or regression and accepted
  behavior depends on that field
- **THEN** the row is `unverified` and blocking, not `validated`

### Requirement: Post-archive findings are carry-forward items, not reopened changes

When a reviewer, implementer, or auditor finds a defect or missing verification
in an already archived change while working on a later change, the finding SHALL
be recorded as a carry-forward item rather than a finding against the active
change. The record SHALL name the archived change, the active change, the locus
(`path[:symbol]`), observed and required behavior, evidence, impact, and whether
it affects a later planned change.

#### Scenario: Reviewing change two finds a defect in change one
- **WHEN** the change-two review finds that an archived change-one handler
  returns the wrong error for a missing file
- **THEN** the reviewer records a carry-forward item naming change one and the
  handler locus, returns no corrective handoff for the archived change, and
  reports the change-two verdict on change two’s own scope

#### Scenario: A newly exposed defect belongs to the active change
- **WHEN** change two’s diff makes an archived change-one path reachable in a new
  way and that path now fails
- **THEN** the finding is reported against change two, with the archived origin
  named, because the active diff introduced the observable failure

#### Scenario: Change writer declines prior archived scope
- **WHEN** `opsx-change-writer` is authoring change two and a prior archived
  finding is present in the dispatch context
- **THEN** it does not amend the archived change, records the finding as
  out-of-scope carry-forward, and authors only change two

#### Scenario: Implementer declines prior archived scope
- **WHEN** `opsx-implementer` is implementing change three and the dispatch
  names a defect in change one’s archived implementation
- **THEN** it does not edit the archived change or adopt the archived finding as
  change three’s scope; if change three’s own accepted scope requires the same
  behavior, it implements that scope against change three and records the
  archived origin in its report

#### Scenario: Carry-forward does not block the next change by itself
- **WHEN** a carry-forward item has no effect on the next change’s dependencies
  or accepted behavior
- **THEN** the orchestrator records it and proceeds with the next planned change
  instead of stopping or reopening the archive

#### Scenario: Carry-forward that affects a later change blocks that change
- **WHEN** a carry-forward item invalidates a contract a later planned change
  depends on
- **THEN** the later change fails or blocks on its own acceptance criteria with
  the carry-forward item named, and the archived change remains closed

### Requirement: The first review is full-scope and every re-review covers the regression surface

The first review of a change SHALL be full-scope: it SHALL read the change's
accepted success parameters, proposal, design, tasks, and spec deltas, the actual
diff, and the evidence packet, and SHALL enumerate every blocking finding it can
establish from that scope, not only findings visible in the stated diff.

#### Scenario: The first review establishes the whole accepted surface
- **WHEN** a change's accepted scope includes a scope/registry case, an error
  envelope, a cache invariant, and a page
- **THEN** the first review reports findings for all four areas it can establish,
  not only for the latest diff hunk

#### Scenario: A fresh reviewer is used every round
- **WHEN** a corrective fix is dispatched
- **THEN** the next review is a different session that the orchestrator spawned,
  not the writer and not the writer's child

#### Scenario: A moving diff fails the review
- **WHEN** the diff changes after the reviewer starts
- **THEN** the reviewer reports a moving target and does not pass a mixed
  revision

#### Scenario: Serial discovery is a process defect
- **WHEN** a later review reports a current-slice defect whose evidence was
  present and unchanged in the first review
- **THEN** the orchestrator records a reviewer process defect and does not grant
  an additional fix solely for that finding

#### Scenario: New evidence permits a later finding
- **WHEN** a correction changes the diff and newly exposes a current-slice
  failure
- **THEN** the reviewer may report it as `introduced_by_diff` in the next round

#### Scenario: A re-review reads the regression surface
- **WHEN** a second review follows a narrow correction
- **THEN** it reads the corrective diff, the prior findings, and the regression
  surface, and reports each prior finding's status

#### Scenario: Severity is stable across rounds
- **WHEN** the same defect class is blocking in one round and advisory in the next
- **THEN** the reviewer records an explicit adjudication note naming the reason
  for the change

#### Scenario: The native reviewer body has one authored source
- **WHEN** a native reviewer instruction clause changes
- **THEN** the change is made in `core/phase-agents/review.md` and reaches the
  installed reviewer agent through regeneration, without editing the reviewer
  agent file or the distinct controller-round `core/phase-agents/reviewer.md`
  body

### Requirement: Prior blockers close only through a stable identity and structured evidence

Every blocking finding SHALL carry a stable `blocker_id` derived from its
requirement and locus, never from its severity, wording, or round. The same
defect SHALL keep the same id across rounds; a renamed or split defect SHALL be a
new id and therefore a new blocker.

#### Scenario: The first review has no prior blockers to close
- **WHEN** a reviewer performs the first review of a change
- **THEN** it returns `prior_blockers: []` and the orchestrator does not treat
  that empty array as closure proof for any defect

#### Scenario: Structured closure evidence permits archive
- **WHEN** a prior `critical` finding returns with `state: closed` and
  `closure_evidence` naming the regression test, command, exit code, and count
  that prove the defect is gone, and the review has no blocking finding
- **THEN** the orchestrator treats the accepted set as empty and may archive

#### Scenario: An empty closure record fails closed
- **WHEN** a re-review after prior blockers reports no blocking finding but
  returns `prior_blockers: []`
- **THEN** the orchestrator does not archive and reports the residual blockers
  with their evidence

#### Scenario: A severity downgrade is not closure
- **WHEN** a re-review reports a prior `critical` blocker as `closed` only because
  its severity is now lower, with no verifiable `closure_evidence`
- **THEN** the entry is `still_open` and the orchestrator does not treat the
  accepted set as empty

### Requirement: Reviewers judge the slice's accepted success parameters

The reviewer SHALL judge only the change's accepted success parameters and the
coverage matrix derived from them. It SHALL NOT expand the review into the next
slice's concerns, hardening the plan did not accept, or a preferred future
design.

#### Scenario: The next slice's concern is adjacent
- **WHEN** a review of the current slice finds that the next planned page will
  need a different cache key
- **THEN** the reviewer records it as `adjacent_scope` and does not block the
  current slice

#### Scenario: An evidence-format preference does not block
- **WHEN** the writer retained a command transcript instead of the reviewer's
  preferred log format and the behavior is proved
- **THEN** the reviewer records a note and does not return a blocking finding

#### Scenario: An equivalent proof is enough
- **WHEN** a preferred artifact is missing but an equivalent test, command, or
  reproduction is named with its result
- **THEN** the reviewer accepts the equivalent proof and does not block on the
  missing preferred artifact

#### Scenario: A false claim still blocks
- **WHEN** the evidence contradicts a claim in the change's report
- **THEN** the reviewer returns a blocking finding even if the evidence format is
  acceptable

#### Scenario: Unaccepted hardening is a follow-up
- **WHEN** a `poc` change could be hardened beyond its accepted smoke path
- **THEN** the reviewer records the hardening as a follow-up, not a blocking
  finding

### Requirement: The reviewer owns coverage and separates current-slice failures from adjacent scope

The reviewer SHALL derive the coverage matrix from the change's accepted spec,
design, and changed surfaces; the orchestrator SHALL NOT impose a separate matrix
or make a missing matrix permission to skip cases.

#### Scenario: The reviewer derives the matrix
- **WHEN** the orchestrator does not supply a coverage matrix
- **THEN** the reviewer derives one from the accepted artifacts and changed
  surfaces and reports every case

#### Scenario: A current-slice gap blocks
- **WHEN** a required current-slice permission-denied case has no test or
  reproduction
- **THEN** the reviewer returns a blocking finding with the case id, expected
  behavior, and observed behavior

#### Scenario: An adjacent gap does not block
- **WHEN** a next-phase compatibility case is `not-covered` and the current
  change's accepted parameters do not require it
- **THEN** the reviewer records it as `adjacent` and does not block the current
  slice

#### Scenario: Next-phase compatibility is adjacent by default
- **WHEN** the matrix includes a file the next change will modify
- **THEN** the coverage entry is `adjacent` unless the current change's accepted
  success parameters require that file's behavior now

#### Scenario: Coverage is machine-readable and scoped
- **WHEN** the reviewer returns its verdict
- **THEN** every `coverage[]` entry carries `case`, `scope`, `result`, and
  `evidence`

#### Scenario: A future slice is not current proof
- **WHEN** a current-slice case is `not-covered` because the next change will
  exercise it
- **THEN** the reviewer does not mark it `covered` and records the current-slice
  gap

### Requirement: Each handoff section carries its stated duty

`CHANGE` SHALL identify the active change. `FINDINGS` SHALL include every
blocking `introduced_by_diff` finding with its severity, its relevant file or
symbol, its observed behavior, and its required behavior. `CORRECTIVE GUIDANCE`
SHALL prescribe the implementation approach or invariants that correct the
findings. `VERIFY` SHALL name the focused regressions and validation commands
that demonstrate the correction.

#### Scenario: A handoff section states its own content
- **WHEN** a failing review returns a handoff with all four labeled sections
- **THEN** `CHANGE` names the change, each `FINDINGS` entry carries severity,
  location, observed and required behavior, `CORRECTIVE GUIDANCE` prescribes the
  approach, and `VERIFY` names the regressions and commands

### Requirement: A blocking finding names its requirement and a concrete failing case

Each blocking finding SHALL cite the violated accepted requirement and a concrete
failing case with expected versus observed behavior, and its verification
requirements SHALL address the failure mechanism not merely task labels or
implementer claims.

#### Scenario: A finding that names only a task label is incomplete
- **WHEN** a finding says a task is incomplete without the requirement it
  violates or a failing case
- **THEN** the reviewer supplies the violated requirement and the
  expected-versus-observed behavior before the handoff is complete

### Requirement: The reviewer inspects the execution path behind a finding

Reviewers SHALL independently inspect the required execution path and the
observation producer, limiting synthetic fixtures and test doubles to the
evidence scope they actually exercise.

#### Scenario: A finding is established from the producer, not a double
- **WHEN** a behavior is asserted through a test double rather than the
  observation producer
- **THEN** the reviewer inspects the required execution path and restricts the
  double to the evidence scope it exercises

### Requirement: Accepted deferrals are disclosed outside the corrective handoff

Explicitly accepted nonessential deferrals reflected in the current scope, specs,
or tasks SHALL be disclosed in the summary or in artifact references, not in the
corrective handoff, the `findings` array, or the finding counts, including as a
`note`.

#### Scenario: An accepted deferral is disclosed, not filed as a finding
- **WHEN** a nonessential behavior is explicitly accepted as deferred in the
  change's scope
- **THEN** the reviewer names the deferral in the summary and keeps it out of
  `FINDINGS`, `fix_prompt`, `findings`, and the finding counts

### Requirement: A deferral label waives no accepted obligation

A worker's deferral label SHALL NOT waive essential accepted-scope behavior, an
unsupported required guarantee, or an active unchecked task.

#### Scenario: A deferral label does not excuse an unchecked task
- **WHEN** a worker labels an essential accepted-scope behavior deferred while a
  task that would prove it is unchecked
- **THEN** the label waives nothing and the missing behavior remains blocking

### Requirement: Every finding is classified from two supplied fields

Every finding SHALL carry `introduced_by_diff` (`yes`, `no`, or `unknown`) and
`adjacent_scope` (`true` or `false`). The reviewer SHALL classify it with this
precedence: `adjacent_scope: true` → `adjacent_scope`; else `introduced_by_diff:
yes` → `introduced_by_diff`; else `pre_existing`.

#### Scenario: Both classification fields decide one classification
- **WHEN** a finding carries `adjacent_scope: false` and `introduced_by_diff: no`
- **THEN** the reviewer classifies it `pre_existing`

### Requirement: Only introduced-by-diff findings enter the corrective handoff

Only `introduced_by_diff` findings SHALL appear in the prose `FINDINGS` section,
the `fix_prompt`, or the machine-readable `findings` array.
`introduced_by_diff: unknown` SHALL NOT enter the corrective handoff; the
orchestrator resolves it from the diff and evidence before another round.

#### Scenario: An unknown classification waits for the orchestrator
- **WHEN** a finding's `introduced_by_diff` is `unknown`
- **THEN** it stays out of `FINDINGS`, `fix_prompt`, and `findings` until the
  orchestrator resolves it from the diff and evidence

### Requirement: Other classifications are returned in the out-of-scope array

An `adjacent_scope` finding SHALL be returned in `out_of_scope[]` with
`classification: "adjacent_scope"` and SHALL NOT block the active change. A
`pre_existing` finding SHALL be returned there with `classification:
"pre_existing"` and is a carry-forward item, not corrective scope.

#### Scenario: Each non-corrective classification has its out-of-scope entry
- **WHEN** a review returns one adjacent-scope and one pre-existing finding
- **THEN** both appear in `out_of_scope[]` with their own `classification` values
  and neither blocks the active change

### Requirement: The findings array mirrors the prose handoff

A review worker SHALL additionally return a machine-readable `findings` array
carrying the same current-slice findings the prose handoff describes. Each entry
SHALL provide its `blocker_id`, `severity`, a `locus` array, a `statement`
describing the observed and required behavior, `introduced_by_diff`, and
`adjacent_scope`.

#### Scenario: Every prose finding has a structured twin
- **WHEN** a failing handoff describes one blocking finding
- **THEN** the `findings` array carries one entry with `blocker_id`, `severity`,
  `locus`, `statement`, `introduced_by_diff`, and `adjacent_scope`

### Requirement: A blocker id is a stable identity for the defect

The `blocker_id` SHALL be a stable identity for the underlying defect, derived
from its requirement and locus rather than from severity, wording, or round.

#### Scenario: A reworded finding keeps its identity
- **WHEN** the same defect is described in different words in the next round
- **THEN** its `blocker_id` is unchanged because it derives from the requirement
  and locus

### Requirement: Locus entries are repository-root-relative paths

Every `locus` entry SHALL be a repository-root-relative path, optionally suffixed
with `:<symbol>` naming the function, class, or constant the finding concerns. A
locus entry SHALL NOT be an absolute path, a bare symbol without its file, or a
path relative to a subdirectory of the repository.

#### Scenario: A subdirectory-relative locus is rejected
- **WHEN** a finding's locus is written as `intake.py:_apply_coordination_outcome`
  rather than a repository-root-relative path
- **THEN** the locus is rejected as one of the three prohibited forms

### Requirement: A passing verdict returns an empty findings array

The `findings` array SHALL be present and empty for a passing verdict.
`out_of_scope[]` SHALL be empty when every finding is current-slice scope, and a
passing verdict MAY carry `out_of_scope[]` entries.

#### Scenario: A pass reports only out-of-scope entries
- **WHEN** a review passes with one adjacent concern recorded
- **THEN** `findings` is present and empty while `out_of_scope[]` carries the
  concern

### Requirement: The prose handoff remains the implementer's corrective input

The prose `fix_prompt` SHALL remain the implementer's corrective input, and the
`findings` array SHALL NOT replace it or change its required sections.

#### Scenario: A changed findings schema leaves the prose sections intact
- **WHEN** the `findings` array gains a field
- **THEN** the `fix_prompt` sections remain exactly `CHANGE`, `FINDINGS`,
  `CORRECTIVE GUIDANCE`, and `VERIFY`

### Requirement: A contradictory or unsafe correction yields a blocked result

If current change artifacts or live repository evidence make a requested
correction contradictory or unsafe, the implementer SHALL return its existing
blocked result instead of inventing an alternative requirement.

#### Scenario: An unsafe correction is blocked rather than renegotiated
- **WHEN** the handoff asks for a change that live repository evidence shows is
  unsafe
- **THEN** the implementer returns its blocked result instead of inventing an
  alternative requirement

### Requirement: A retry corrects the root cause and reassesses a recurrence

A retry implementer SHALL correct the root cause and use appropriate focused
verification, including a meaningful false-green regression where applicable. If
the same critical recurs after a correction, the workers SHALL reassess why the
earlier fix failed before another patch.

#### Scenario: A retry proves the correction with a focused regression
- **WHEN** a retry adds the missing guard a failed review named
- **THEN** it also adds a focused regression that fails without that guard

### Requirement: The reviewer verifies closure of the retried correction

The reviewer SHALL independently verify closure and retain the same locus for the
same defect, explaining why the earlier correction was insufficient.

#### Scenario: A closed blocker keeps its locus and explains the earlier miss
- **WHEN** a retry corrects a prior blocker and the reviewer verifies closure
- **THEN** the handoff retains that defect's locus and explains why the earlier
  correction failed

### Requirement: The orchestrator supplies scope and never the matrix

The orchestrator SHALL supply the change's accepted success parameters and slice
surfaces. It SHALL NOT generate, derive, or impose the matrix itself, and SHALL
NOT supply a substitute matrix or reject a review for deriving its own.

#### Scenario: The orchestrator supplies parameters, not cases
- **WHEN** the orchestrator dispatches a plan-level review
- **THEN** it supplies the accepted success parameters and slice surfaces and
  neither supplies nor rejects a derived matrix

### Requirement: Expected read errors are required matrix cases

The matrix SHALL include, where applicable, the expected read errors: permission
denied, unreadable file, malformed persisted state, missing state, and the
required success, unavailable, or error envelope.

#### Scenario: The response envelope is a case of its own
- **WHEN** a change adds a read handler that can return success, unavailable, or
  error
- **THEN** the matrix carries a case for each envelope alongside the four read
  failures

### Requirement: Invalid parameters and cache-key collisions are required cases

The matrix SHALL include, where applicable, invalid parameters and cache-key
collisions, including a valid default request followed by an invalid value that
previously shared the same cache key.

#### Scenario: An invalid value is a case even beside a valid default
- **WHEN** a change caches handler results keyed by request parameters
- **THEN** the matrix carries the valid-default and invalid-value cases and
  requires the invalid request to keep its protocol error

### Requirement: The maximum allowed size is a required case

The matrix SHALL include, where applicable, the maximum allowed response or page
size, not only the default size.

#### Scenario: A default-only size check is incomplete
- **WHEN** a bounded response documents a maximum above its default
- **THEN** the matrix carries a case at that maximum

### Requirement: Cache and concurrency invariants are required cases

The matrix SHALL include, where applicable, the concurrent cache, single-flight,
stale-while-revalidate, no-write, and no-subprocess invariants.

#### Scenario: A cache change carries its concurrency cases
- **WHEN** a change caches or coalesces concurrent requests
- **THEN** the matrix carries the concurrent, single-flight,
  stale-while-revalidate, no-write, and no-subprocess cases

### Requirement: Next-phase compatibility is a required matrix case

The matrix SHALL include, where applicable, the files and contracts the next
change will rely on or modify.

#### Scenario: A next-phase contract is a case before it changes
- **WHEN** the next planned change will consume a contract this change introduces
- **THEN** the matrix carries that contract point

### Requirement: An uncovered required case is blocking or a follow-up

A case marked `not-covered` SHALL be a blocking finding when it concerns accepted
behavior or a required invariant; otherwise it SHALL be an explicit follow-up.

#### Scenario: An uncovered invariant blocks, an uncovered preference does not
- **WHEN** one `not-covered` case concerns a required invariant and another
  concerns a behavior the change did not accept
- **THEN** the first is a blocking finding and the second is an explicit
  follow-up

### Requirement: Re-running the writer's tests is not coverage

A review that only re-runs the writer's existing tests SHALL NOT satisfy the
coverage-reporting obligation.

#### Scenario: The writer's own suite is not the coverage record
- **WHEN** a review re-runs only the writer's existing tests
- **THEN** the coverage obligation is not satisfied

### Requirement: One coverage record, referenced but never duplicated

The reviewer's report SHALL be the single coverage record for the change. The
orchestrator SHALL reference the report path and its verdict in the ledger and
final report, and SHALL NOT generate a matrix, copy or re-state the `coverage[]`
array, or keep a second coverage record beside the report.

#### Scenario: The ledger cites the report and copies nothing
- **WHEN** the orchestrator writes the ledger and the final report
- **THEN** it references the report path and verdict without restating the
  `coverage[]` array

### Requirement: The implementer returns a row per persisted field

For every persisted field that flows into a rendered, templated, or wire surface,
the implementer SHALL return an inventory row naming the field, its source, its
trust class, its boundary, its control, and its regression.

#### Scenario: A rendered field arrives with its six row values
- **WHEN** an implementer adds a persisted field that reaches a rendered surface
- **THEN** its row names the field, source, trust class, boundary, control, and
  regression

### Requirement: The orchestrator passes the inventory without regenerating it

The orchestrator SHALL pass the implementer's inventory to the fresh reviewer
without regenerating it.

#### Scenario: The inventory is handed over unchanged
- **WHEN** the orchestrator dispatches the fresh reviewer
- **THEN** the implementer's inventory rows arrive unregenerated

### Requirement: The reviewer redacts a value it may not echo

The reviewer SHALL NOT echo a secret value, token, or credential; it redacts the
value and reports the field and locus only.

#### Scenario: A credential field is reported, not repeated
- **WHEN** an inventory row concerns a token or credential
- **THEN** the reviewer reports the field and locus and redacts the value

### Requirement: A missing accepted-surface row is a tier-blocking finding

A `missing` row that concerns an accepted rendered, templated, or wire surface
SHALL be a gate-producing blocking finding in the dispatched tier's own terms —
`critical` at `poc` and `phase`, the tier's blocking severity at `release` — with
`introduced_by_diff` and `adjacent_scope` set, and SHALL count toward
`blocking_count` and the verdict. It SHALL NOT be recorded as an advisory.

#### Scenario: The dispatched tier decides the missing row's severity
- **WHEN** a `missing` row concerns an accepted wire surface at `release`
- **THEN** its severity is the tier's blocking severity and it counts toward
  `blocking_count`

### Requirement: An unverified row is blocking or an advisory, never a pass

An `unverified` row SHALL NOT be a pass: it SHALL be blocking when the accepted
success parameters depend on that field, and otherwise an advisory naming what
would qualify it.

#### Scenario: An unverified row outside accepted parameters is an advisory
- **WHEN** an unverified row's field lies outside the accepted success parameters
- **THEN** it is an advisory naming what would qualify it

### Requirement: A missing row outside accepted parameters is adjacent scope

A `missing` row about behavior outside the accepted success parameters SHALL be
`adjacent_scope` and SHALL NOT block.

#### Scenario: An out-of-scope omission is classified, not dropped
- **WHEN** a missing row concerns behavior the change did not accept
- **THEN** it carries `adjacent_scope` and stays out of the blocking count

### Requirement: Every emitting surface carries the carry-forward fields

Every surface that emits a carry-forward item — including `opsx-change-writer`
and the plan mode of `opsx-implementer` — SHALL carry the archived change, the
active change, the locus, observed and required behavior, evidence, impact, and
the later-change effect; a contract that omits `observed` or `required` is
incomplete.

#### Scenario: A carry-forward record missing a required field is incomplete
- **WHEN** a surface emits a carry-forward item without the required behavior
- **THEN** the record is incomplete

### Requirement: A carry-forward item reopens nothing

A carry-forward item SHALL NOT cause the archived change to be reopened, its
archived delta to be edited, or an unplanned change to be inserted into the
running plan.

#### Scenario: No unplanned change enters the plan
- **WHEN** a carry-forward item needs work beyond the active change
- **THEN** no unplanned change is inserted and the archived delta is untouched

### Requirement: No corrective verdict targets an archived change

The reviewer SHALL NOT return a `fix` verdict or a non-empty corrective handoff
whose scope is the archived change.

#### Scenario: An archived defect earns no fix verdict
- **WHEN** the only blocking defect belongs to an archived change
- **THEN** the reviewer returns no `fix` verdict and no corrective handoff for it

### Requirement: A newly exposed or worsened defect belongs to the active change

If the archived defect is newly exposed or newly worsened by the active change's
diff, the finding SHALL be reported against the active change instead, with both
the active locus and the archived origin named.

#### Scenario: A newly reachable failure is the active change's
- **WHEN** the active diff makes an archived path fail in a new way
- **THEN** the finding names both the active locus and the archived origin

### Requirement: Later workers do not repair prior archived findings

`opsx-change-writer` and `opsx-implementer` SHALL NOT repair a prior archived
change's findings as part of a later change, including changes 2 and 3, unless
that later change's own accepted scope independently requires the behavior; they
SHALL report the finding as out of scope for the active change and leave it to
the carry-forward record.

#### Scenario: A later change declines an archived defect
- **WHEN** a later change's own accepted scope does not require the archived
  behavior
- **THEN** the worker does not repair it and records it as out-of-scope
  carry-forward

### Requirement: Carry-forward classification changes no coverage duty

The reviewer SHALL keep the adversarial coverage matrix and the `coverage[]`
output contract for the active change; carry-forward classification changes only
which change owns a finding, not the required coverage.

#### Scenario: The active change keeps its coverage matrix
- **WHEN** a review records a carry-forward item
- **THEN** it still reports the active change's coverage matrix and `coverage[]`
  entries

### Requirement: Every review uses a fresh independent reviewer

Every review SHALL be performed by a fresh independent reviewer, never by the
writer and never by a session the writer spawned.

#### Scenario: A review session is spawned outside the writer's tree
- **WHEN** a correction is ready for review
- **THEN** the orchestrator spawns a reviewer session that the writer neither owns
  nor spawned

### Requirement: A review is bound to a frozen diff

The reviewer SHALL review a frozen diff bound to the exact reviewed revision
(`REVIEWED_REVISION`) or to an immutable accepted candidate. A diff that changes
during review SHALL be reported as a moving target and SHALL NOT be reviewed as a
mixed revision.

#### Scenario: The review names the revision it read
- **WHEN** a review begins
- **THEN** its diff is bound to `REVIEWED_REVISION` or to an immutable accepted
  candidate

### Requirement: The native reviewer body has one authored source

The native reviewer's instruction body SHALL be authored once, client-neutrally,
at `core/phase-agents/review.md`, and SHALL be rendered by
`scripts/generate-phase-agents.py` to the OpenCode reviewer agent and to the DSH
`opsx-review` mode preset. It is distinct from `core/phase-agents/reviewer.md`,
which is the instruction body for the controller-round reviewer role; neither
body SHALL be substituted for the other, and neither rendered reviewer preset
SHALL be authored or edited by hand.

#### Scenario: The controller-round body is not the native body
- **WHEN** a reviewer instruction is needed for the native reviewer agent or
  the DSH reviewer preset
- **THEN** it comes from `core/phase-agents/review.md` and never from the
  controller-round `reviewer.md`

### Requirement: A re-review reads the regression surface, not only the correction

Every re-review that follows a scoped fix SHALL read the corrective diff, the
prior findings, and the regression surface the findings could plausibly affect.
It SHALL NOT review only the last correction, and it SHALL report each prior
finding as closed, still open, or superseded.

#### Scenario: Each prior finding is reported closed, open, or superseded
- **WHEN** a re-review follows a scoped fix
- **THEN** every prior finding is reported as `closed`, `still_open`, or
  `superseded`

### Requirement: Escalation to full scope needs a changed accepted surface

A re-review SHALL escalate to full scope only when the corrective diff changed
the accepted surface rather than correcting within it.

#### Scenario: A correction inside the accepted surface stays scoped
- **WHEN** the corrective diff corrects within the accepted surface
- **THEN** the re-review stays scoped instead of escalating

### Requirement: A late finding from unchanged evidence is a process defect

A reviewer SHALL NOT introduce a current-slice blocking finding in a later round
when the same evidence was available in the first review and the diff has not
changed in a way that exposes it; such a finding SHALL be recorded as a reviewer
process defect and SHALL NOT by itself extend the fix cycle. New evidence, a
changed diff, or a prior finding that was not actually closed MAY justify a later
current-slice finding.

#### Scenario: A prior blocker not actually closed may be reported again
- **WHEN** a prior finding was not actually closed
- **THEN** the reviewer may report it again as a current-slice finding

### Requirement: Severity is stable for a defect class across rounds

Severity SHALL remain stable for the same defect class across rounds. A class may
change severity only with an explicit adjudication note that names the new
evidence.

#### Scenario: A severity change names its new evidence
- **WHEN** a defect class's severity changes between rounds
- **THEN** an adjudication note names the new evidence

### Requirement: The first review has no prior blockers to close

The first review SHALL return an empty `prior_blockers[]` because it has no prior
blocking findings.

#### Scenario: A first review reports no closure entries
- **WHEN** a reviewer performs the first review of a change
- **THEN** it returns `prior_blockers: []`

### Requirement: A re-review reports one closure entry per prior blocker

Every re-review SHALL return a machine-readable `prior_blockers[]` array with
exactly one entry per prior blocking `blocker_id` from `PRIOR_FINDINGS`, each
carrying its `blocker_id`, a `state` of `closed`, `still_open`, or `superseded`,
its `closure_evidence` — a verifiable path, git object, command, exit code, or
count, or `none` when it is not closed — its `superseded_by` (the new
`blocker_id` when the state is `superseded`, or `none`), and `severity_before`
and `severity_now`.

#### Scenario: Three prior blockers get three entries
- **WHEN** `PRIOR_FINDINGS` carries three blocking identities
- **THEN** `prior_blockers[]` carries exactly three entries with their states,
  evidence, and severities

### Requirement: No severity downgrade, rename, or split is closure

A `closed` entry without verifiable `closure_evidence` SHALL be treated as
`still_open`. A severity downgrade SHALL NOT count as closure, and a renamed or
split defect SHALL NOT count as closure of the original blocker.

#### Scenario: A split blocker does not close the original
- **WHEN** a prior blocker is split into two new identities
- **THEN** neither new identity closes the original blocker

### Requirement: The orchestrator fails closed on an incomplete closure record

The orchestrator SHALL consume `prior_blockers[]` rather than reconstruct closure
from prose. When a re-review that follows prior blockers returns an empty or
incomplete `prior_blockers[]`, or reports a `closed` entry without verifiable
evidence, it SHALL fail closed: it SHALL NOT archive and SHALL report the
residual blockers with their evidence.

#### Scenario: An incomplete closure record blocks the archive
- **WHEN** a re-review omits one prior blocker from `prior_blockers[]`
- **THEN** the orchestrator does not archive and reports the residual blockers
  with their evidence

### Requirement: Behavior outside the accepted parameters is a new slice

A real behavior outside the accepted success parameters SHALL be recorded as
`adjacent_scope` and proposed as a new slice, and SHALL NOT block the active
change; a real defect that the change's accepted scope requires SHALL block.

#### Scenario: An accepted-scope defect still blocks
- **WHEN** a defect lies inside the change's accepted success parameters
- **THEN** it blocks the active change

### Requirement: An evidence-format preference does not block

An evidence-format preference — log shape, transcript style, preferred artifact
type, evidence field ordering, or a preferred command spelling — SHALL NOT be a
blocking finding when a test, command, or observed reproduction otherwise proves
the behavior.

#### Scenario: A preferred command spelling is not a finding
- **WHEN** the evidence uses another command spelling and proves the behavior
- **THEN** the reviewer records a note, not a finding

### Requirement: An equivalent proof replaces a missing preferred artifact

A missing preferred artifact SHALL NOT block when an equivalent proof is named,
and the reviewer SHALL record the substitution as a note, not a finding.

#### Scenario: A substitution is recorded as a note
- **WHEN** a preferred artifact is replaced by an equivalent proof
- **THEN** the reviewer records the substitution as a note

### Requirement: Faithfulness still blocks regardless of ceremony

A false claim SHALL remain blocking, and a defect in accepted behavior SHALL
remain blocking; this requirement lowers ceremony, not truthfulness.

#### Scenario: Lower ceremony does not lower truthfulness
- **WHEN** a defect in accepted behavior is otherwise well documented
- **THEN** it remains blocking

### Requirement: Each derived case has one scoped coverage entry

The reviewer SHALL keep one `coverage[]` entry per case it derived. Each entry
SHALL include its `scope` (`current-slice` or `adjacent`), its `result`
(`covered`, `not-applicable`, or `not-covered`), and the `evidence` — the test,
command, or observed reproduction and its result.

#### Scenario: One derived case gets one entry
- **WHEN** the reviewer derives five cases
- **THEN** `coverage[]` carries five entries, each with `scope`, `result`, and
  `evidence`

### Requirement: A current-slice gap blocks and an adjacent gap does not

A `not-covered` current-slice case that concerns accepted behavior or a required
invariant SHALL be a blocking finding. A `not-covered` adjacent case SHALL be
recorded and SHALL NOT block the active change, and a next-phase compatibility
case SHALL be `adjacent` unless the change's accepted success parameters require
the next slice's behavior now.

#### Scenario: A next-phase case required now becomes current-slice
- **WHEN** the accepted success parameters require the next slice's behavior now
- **THEN** that compatibility case is `current-slice`

### Requirement: A coverage gap is never promoted by a later slice

A coverage entry that omits `scope` SHALL be incomplete, and a `not-covered` case
SHALL NOT be promoted to `covered` because a later slice will cover it.

#### Scenario: An entry without a scope is incomplete
- **WHEN** a coverage entry omits `scope`
- **THEN** the entry is incomplete
