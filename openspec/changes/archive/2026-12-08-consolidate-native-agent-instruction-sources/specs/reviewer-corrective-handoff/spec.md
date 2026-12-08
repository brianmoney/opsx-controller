## MODIFIED Requirements

### Requirement: The first review is full-scope and every re-review covers the regression surface

The first review of a change SHALL be full-scope: it SHALL read the change's
accepted success parameters, proposal, design, tasks, and spec deltas, the
actual diff, and the evidence packet, and it SHALL enumerate every blocking
finding it can establish from that scope, not only findings visible in the
stated diff.

Every review SHALL be performed by a **fresh independent** reviewer, never by
the writer and never by a session the writer spawned. The reviewer SHALL review a
**frozen diff** bound to the exact reviewed revision (`REVIEWED_REVISION`) or to
an immutable accepted candidate. A diff that changes during review SHALL be
reported as a moving target and SHALL NOT be reviewed as a mixed revision.

The native reviewer's instruction body SHALL be authored once, client-neutrally,
at `core/phase-agents/review.md`, and SHALL be rendered to the OpenCode reviewer
agent by `scripts/generate-phase-agents.py`. It is distinct from
`core/phase-agents/reviewer.md`, which is the instruction body for the
controller-round reviewer role; neither body SHALL be substituted for the other,
and the reviewer agent file SHALL NOT be authored or edited by hand. This clause
records where the native reviewer body lives; it changes no review requirement
of this capability.

Every re-review that follows a scoped fix SHALL read the corrective diff, the
prior findings, and the regression surface the findings could plausibly affect.
It SHALL NOT review only the last correction, and it SHALL report each prior
finding as closed, still open, or superseded. It SHALL escalate to full scope
only when the corrective diff changed the accepted surface rather than
correcting within it.

A reviewer SHALL NOT introduce a current-slice blocking finding in a later round
when the same evidence was available in the first review and the diff has not
changed in a way that exposes it. Such a finding SHALL be recorded as a reviewer
process defect and SHALL NOT by itself extend the fix cycle. New evidence, a
changed diff, or a prior finding that was not actually closed MAY justify a later
current-slice finding.

Severity SHALL remain stable for the same defect class across rounds. A class may
change severity only with an explicit adjudication note that names the new
evidence.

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
