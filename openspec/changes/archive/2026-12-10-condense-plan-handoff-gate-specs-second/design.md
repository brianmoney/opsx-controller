# Design: condense-plan-handoff-gate-specs-second

## Context

Finding F1 of `reconcile-agent-first-documentation-and-verify-execution` records
that `openspec validate --all --strict` fails across pre-existing specs after the
CLI moved from 1.9.0 to 2.3.0, with `openspec/specs/` untouched, and defers the
repair to a follow-up series. Batches 1–9 established the procedure this change
follows: `condense-single-long-requirement-specs` (batch 1) the direct-`## Purpose`
edit, `condense-adapter-model-configuration-specs` (2) the coverage-table form,
`condense-adaptive-plan-splitting-specs` (3) the split discipline after review,
`condense-archive-commit-hygiene-specs` (4) the compression record,
`condense-authoring-contract-specs` (5) the multi-capability batch,
`condense-adapter-and-installer-specs` (6) the arity-driven split record,
`condense-phase-agent-generation-specs` (7) the per-file inventory,
`condense-plan-authoring-guidance-specs` (8) the over-fragmentation review and the
re-measurement discipline, and `condense-plan-handoff-gate-specs-first` (9) the
field and gate inventories this change extends. This change is batch 10 of 12 and
the second of the two changes that share `plan-handoff-gate`.

Facts established while authoring this change at `6204397`, all reproduced by the
commands recorded under *Authoring-time verification record* below:

- **The CLI is 2.3.0**, the version that made requirement length a strict-mode
  failure, and the threshold is a constant (`500`), not project configuration.
- **The capability carries eight of the corpus' 27 remaining length findings.**
  `openspec validate plan-handoff-gate --type spec --json` reports
  `Requirement text is very long` at `requirements[10]`, `[11]`, `[12]`, `[13]`,
  `[14]`, `[15]`, `[17]` and `[19]`. It carries no placeholder `Purpose`.
- **This change owns those eight indices and nothing else.** Indices 0–9 belong to
  the archived `condense-plan-handoff-gate-specs-first`; indices 16 (203
  characters) and 18 (498) carry no finding and are rewritten by neither change;
  indices 20–52 are the requirements batch 9 split out and are not touched.
- **The eight live bodies, measured with the validator's own extraction:**
  `1539 1231 668 1575 992 623 835 602` — 8,065 characters in total, 1.20× to
  3.08× the limit. The smallest gap to the limit is index 19 at 602; there is no
  in-place condensation in this batch.
- **The extraction basis.** "Requirement text" is the prose after
  `### Requirement: <name>` up to the first `#{1,6}` header, with blank lines and
  `**Metadata**:`-style lines skipped, each remaining line trimmed and joined with
  `\n`, so **each line break counts as one character**. Wrapping is therefore part
  of the measured length. Every length in this document is that extraction's
  answer. It reproduces the CLI's own reading exactly: it yields the eight
  over-500 lengths at the eight reported indices and keeps indices 16 (203), 18
  (498) and every other live requirement under 500.
- **No body in this change contains a fenced code block**, so no fence line is
  included in any count and the fence-inclusive and fence-exclusive sums coincide
  here.
- **A delta is one requirement, not one capability section**, so this change's
  delta count is its MODIFIED+ADDED requirement count: 27.
- **A MODIFIED block that drops a scenario the main spec still has is an ERROR**,
  and a MODIFIED body over 500 characters is only warned about when it is
  *longer* than the live body. Neither check would catch a 460-character body that
  lost a clause, so this change measures both properties itself.
- **The corpus baseline at `6204397`, before this change's directory existed:**
  `openspec validate --all --strict --json` reports **27** requirement-length
  findings across **3** capabilities (`plan-handoff-gate` 8,
  `plan-run-observability` 9, `reviewer-corrective-handoff` 10) and **1**
  placeholder-`Purpose` finding (`plan-run-observability`), `26 passed` and
  `3 failed` out of 29 items.
- **Scenario inventory:** 102 `#### Scenario:` blocks in the capability. The eight
  rewritten requirements hold 28 of them (8 + 4 + 2 + 5 + 3 + 2 + 2 + 2); all 28
  stay in their MODIFIED block. The other 74 belong to the 45 untouched
  requirements and are absent from this delta.
- **Size shape:** 8,065 live characters become 8,008 delta characters across 27
  bodies (296.6 per body, longest 462). The 57-character net *decrease* is measured
  under the CLI's own extraction; the per-requirement sums are in D4.
- **The fields and paths this change writes about already exist in the live text:**
  `introduced_by_diff`, `adjacent_scope`, `pre_existing`, `cap_override`, `BUDGET`,
  `path[:symbol]`, `HUMAN_GATES`, `human_gates`, `START_CHANGE`, `CHANGE`, `PLAN`,
  the six ledger field names, `coverage[]`, and `HEAD`. This change introduces no
  new path, field, environment variable, or wire value (D8, `FIELD_INVENTORY`).

## Goals / Non-Goals

**Goals:**

- Make the eight remaining over-length requirement bodies readable to 2.3.0 at
  ≤500 characters each, with no obligation, enumerated item, named field, scope
  qualifier, or scenario lost.
- Prove clause by clause that every obligation survives across the eight rewritten
  requirements and the 19 requirements split out of them, including a complete
  inventory of the handoff-record fields and of the gate obligations.
- Deliver the plan's joint confirmation: the archived first change's ten deltas and
  this change's eight account for every clause of the original eighteen-requirement
  text.
- Leave the capability at zero length findings, the ownership boundary exact (eight
  indices addressed, 45 requirements untouched), and no other capability's text
  touched.

**Non-Goals:**

- Touching indices 0–9, 16, 18, or 20–52. Their text is not in this delta.
- Changing the handoff contract, any handoff-record field, the review-convergence
  policy, the gate semantics, or any orchestrator, archiver, auditor, hygiene-writer,
  reviewer, or liveness behaviour. The plan puts all of them out of scope, and task
  8.1 proves no non-artifact path moved.
- Re-litigating what the requirements say. Where a clause is verbose but sound, it
  is preserved rather than clarified (D7).
- Repairing the live defects this batch reads (Observations). The plan's Explicit
  Non-Goals reserve an unrelated repair to a separate change.

## Decisions

### D1. Condense first; split only at a behaviour boundary

Per requirement, in this order (the plan's Rewrite Discipline rules 1 and 2):

1. **Condense.** Delete restatement, duplicated rationale, and words carrying no
   obligation. Every enumerated obligation stays in requirement prose: the three
   finding classes and their precedence, the eight carry-forward record fields, the
   three-leg gate ladder and its exits, the six ledger fields and the packet
   inventory, the three operator-statement prohibitions, the interruption
   conditions, and the seven things a plan may not loosen.
2. **Split.** If the condensed form still exceeds 500 characters because it states
   two or more independent behaviours, split at the behaviour boundary: the
   MODIFIED requirement keeps its original name, its first behaviour, and **all**
   of its existing scenarios; each additional behaviour becomes an ADDED
   requirement with its own name and one new scenario.

Applied here, no requirement condenses under the limit without a split: the
smallest live body is 602 and the shortest faithful condensation of its two
behaviours measures 605 (index 19). The boundaries chosen, and why each is a
behaviour rather than a paragraph:

| Requirement | Behaviour kept in MODIFIED | Behaviours split out |
|---|---|---|
| *Review convergence is fix while narrowing* | the fix-round definition, fix-only-blocking-`introduced_by_diff`, the by-stable-identity comparison, and the empty-set archive | five: the proper-subset continue rule with its three closure conditions; the stop outcomes; the per-change operator authorization; the no-cap prohibition with the profile observation; the single wall-clock runaway guard and its stop |
| *Findings are classified before another fix* | the three-class taxonomy and its definitions | three: the two reviewer-supplied fields and the derivation precedence; the `unknown` adjudication; the per-class dispositions |
| *Post-archive findings are carried forward, not reopened* | the carry-forward record and its eight fields | one: the no-reopening rule with the later-change consequence |
| *Human gates are resolved and enforced* | the three-leg resolution ladder, replacement, and `none` clearing | four: owned-slug validation; the fail-closed unmatched-slug preflight; the gated change and its dependents; the no-bypass floor |
| *Bookkeeping is bounded and six fields per row* | the six fields, the decision prose, and the no-duplicate-schema rule | two: the stage-reply write discipline; the evidence packet |
| *Operator statements are quoted once* | the definition, quote-once, and no-attestation-schema rule | one: the three prohibitions and the conflict stop |
| *A liveness check does not interrupt a live child* | the observation rule and the wait duty | two: the prohibitions on acting against a live child's stage; the confirmed-absence interruption and its reconcile |
| *Controller specs set the floor and a plan may only tighten them* | the floor, the tighter-rule rule, the no-loosening prohibition, and plan drift | one: the plan's tightening permission and plan silence |

Three properties of the split matter and are checked in the coverage tables:

- **No compound obligation is fragmented.** "X only when C" forms stay whole: the
  proper-subset continue rule keeps all three closure conditions in one body; the
  pre-existing disposition keeps "recorded as carry-forward" and "never reopens" in
  one body; the `unknown` rule keeps "SHALL NOT earn a fix" with the resolution and
  the recording duty; the interruption rule keeps all four conditions with its
  reconcile; the gate floor keeps the no-bypass list with the "no plan, tier, split,
  or operator convenience lowers them" consequence. A body that states one condition
  and its closed outcome is never split across two bodies.
- **Each named field stays with the duty it serves.** `introduced_by_diff` and
  `adjacent_scope` stay with the derivation; `cap_override` and `BUDGET` stay with
  the guard they define; the carry-forward fields stay with the record; `human_gates`
  and `HUMAN_GATES` stay with the ladder and the validation; the six ledger fields
  stay with the row; `coverage[]` stays with the no-duplication rule; the packet's
  identities stay with the packet.
- **Every ADDED requirement is readable on its own.** No added body leans on an
  antecedent that exists only in a sibling: each names the object it constrains
  (`A blocking set …`, `**No shrink, …**`, `An operator MAY …`, `There SHALL be no
  …`, `The only runaway guard …`, `The reviewer …`, `The evidence packet …`, `A
  change in the resolved human-gate set …`, `The orchestrator …`, `A stage …`).
  Batches 3, 4, 6, 7, 8 and 9 were each flagged for the antecedent failure, and D4a
  re-checks all 19.

### D2. Split-boundary rationale, and which splits are length-forced

Every one of the 19 added bodies exceeds 500 characters when combined with the body
it was split from. Measured pairs, lowest first: 510, 570, 575, 599, 605, 622, 632,
633, 633, 637, 667, 667, 671, 682, 719, 723, 724, 736, 764. So the split away from
the host is forced by length in all 19 cases, and no merge with the host was
possible at the wordings recorded here.

Six *adjacent pairs* of split-off bodies would still fit under 500 if merged:
`A non-shrinking or reshaped blocker stops the run` + `More fix rounds need an
authorization recorded once per change` (431), the latter + `No cap override,
numeric cap, unchanged-diff rule, or inherited budget exists` (397), the latter +
`Only a genuine wall-clock limit stops the run` (460), `The classification is
derived from two reviewer-supplied fields` + `An unknown classification is resolved
before a fix` (494), the latter + `Each classification has one disposition` (490),
and `A live child’s stage is never logged as stale or re-dispatched` + `A stage is
interrupted only on a confirmed absence` (451). Each is kept apart on rule 2's
behaviour ground, stated here so the choice is checkable rather than implied:

- **Stop outcomes vs operator authority (431).** The first body states what the
  orchestrator does when the set fails to narrow; the second states what only the
  operator may grant. Different actors, and the authorization is a recorded,
  per-change artefact the stop rule does not mention.
- **Authorization vs the no-cap prohibition (397).** A grant of more rounds is not
  a cap; merging them would put a permission and a prohibition about the same word
  ("rounds") in one body and invite reading the grant as a numeric limit.
- **No-cap prohibition vs the wall-clock guard (460).** One body forbids numeric
  gates and demotes the dispatch profile to an observation; the other defines the
  single positive runaway guard and its stop. Prohibition and guard fail
  independently.
- **Derivation vs unknown adjudication (494).** The derivation is a total function
  over two supplied fields; `unknown` is the value that function must not settle,
  and its rule adds an adjudication duty and a recording duty the derivation does
  not state.
- **Unknown adjudication vs dispositions (490).** What resolves a value and what
  each class earns are different questions; `adjacent_scope` and `pre_existing`
  dispositions would be unreadable in a body titled by `unknown`.
- **Live-child prohibitions vs the interruption rule (451).** Not acting on a live
  child and interrupting an absent one are the two halves of one liveness check but
  have different subjects (a live child vs no live child) and different tests.

At the requirement level, the boundaries chosen are:

- **Index 10 splits into six bodies.** The convergence loop has six decisions that
  fail independently: what a fix round is and which findings it may touch; whether
  a shrink is proved; whether a non-shrink stops; whether the operator has
  authorized another round; whether a numeric cap exists at all; and whether the
  wall clock (and only it) stops the run. The six bodies measure 405 / 319 / 266 /
  165 / 232 / 228.
- **Index 11 splits into four.** Taxonomy (414), derivation (309), `unknown` (185),
  dispositions (305). Merging the taxonomy with the derivation measures 723 and with
  the dispositions 719; the derivation and the dispositions are 614 together, and
  folding three class outcomes into one paragraph would separate them from the two
  supplied fields that produce them.
- **Index 12 splits in two.** The record (348) and the no-reopening rule (319)
  measure 667 together with the eight fields intact; the record is what the ledger
  gains and the no-reopening rule is what the run may not do.
- **Index 13 splits into five.** The ladder (378), the owned-slug validation (254),
  the fail-closed preflight (289), the gated change and its dependents (358), and
  the floor (255). A merge of the validation with the preflight is 543 and of the
  preflight with the gated change 647, so those are length-separated as well as
  behaviour-separated; the validation and the floor are 509 together.
- **Index 14 splits into three.** The row and its schema (462), the stage-reply
  write discipline (302), the packet (220). The write discipline and the packet are
  522 merged, so that pair is length-separated too.
- **Index 15 splits in two.** Quote-once with the schema prohibition (300) and the
  three non-conversion prohibitions with the conflict stop (322); 622 merged.
- **Index 17 splits into three.** The observation and wait duty (317), the
  prohibitions (193), the interruption rule (258); 510 and 575 against the host.
- **Index 19 splits in two.** The floor and the no-loosening rule (437), and the
  tightening permission with plan silence (168); 605 merged.
- **Bodies deliberately not split further.** `No cap override, numeric cap,
  unchanged-diff rule, or inherited budget exists` (232) keeps the prohibition list
  with the profile observation because both say the same thing about the same
  object: nothing numeric in the run is a gate. `An unknown classification is
  resolved before a fix` (185) keeps the SHALL NOT with its resolution and
  recording duties because a prohibition detached from its adjudication would read
  as an absolute bar on any `unknown` finding, which the live text does not say.

### D3. What is deleted, and what is kept verbatim

Every normative clause of the eight rewritten requirements has a row in the
coverage tables below. Wording changes that are more than re-wrapping:

1. **Index 10, the decision bullets become sentences.** The live body's four
   bullet outcomes (`empty set`, `proper subset with closure evidence`, `no shrink…`,
   `no longer acceptable`) are distributed: the empty set stays in the MODIFIED
   body, the proper-subset outcome becomes one ADDED body, and the two stop
   outcomes become one ADDED body. All four outcomes survive; none is demoted into
   a scenario.
2. **Index 17, the rationale inside the logging prohibition is deleted.** The live
   text says `It SHALL NOT log a stale-idle marker as a ledger record or a stage
   event — the marker is a stale observation of a live child, not evidence about it
   —`. The em-dash appositive restates the first sentence's `An idle session marker
   is an observation, not an interruption.` and is deleted as rationale; the
   prohibition and both of its objects (`a ledger record`, `a stage event`) are kept
   verbatim.
3. **Index 11, the numbered precedence list becomes inline prose.** The live text's
   three numbered steps are kept in the same order with the same three labels and
   arrows; only the list markers are removed. No branch is dropped and the `else`
   chain that makes the derivation total is preserved.
4. **Index 12, `SHALL be recorded …` and `The record SHALL include …` stay two
   `SHALL`s.** The two live sentences are kept as two sentences; the fields are not
   folded into a participial phrase. This is deliberate: batch 9 recorded one
   elliptical modal merge, and this batch does not add another.
5. **Index 13, `It SHALL stop before starting the gated change` becomes `and SHALL
   stop before starting it`.** The pronoun's antecedent is `a change in the resolved
   human-gate set`, named in the same sentence, so the merge of the two live
   sentences loses nothing and the body keeps its subject after the split.
6. **Index 14, `It SHALL NOT duplicate … : the reviewer's report remains … and is
   referenced by path and verdict` keeps its colon and its apposition.** The `and
   is` is dropped by ellipsis; `remains the single coverage record`, `referenced by
   path and verdict`, and `never copied or re-stated in the ledger or the final
   report` all survive.
7. **Index 15, `An operator statement` is not repeated before each `SHALL NOT`.**
   The live text already omits it after the first (`SHALL NOT substitute … , and
   SHALL NOT widen`); the delta keeps exactly that shape.
8. **Index 17, `the orchestrator SHALL continue waiting` moves from the second
   sentence to the end of the conditional.** The live conditional and its two
   alternatives (`the child has produced progress more recently than the marker`,
   `or the marker is contradicted by the child's in-flight state`) are kept in
   order and in full; the duty is unchanged.
9. **Index 19, the two loosen sentences are joined.** `A plan SHALL NOT loosen …`
   and `A provision that would loosen the floor SHALL be void … and recorded as
   plan drift` become one sentence joined by `and`, with both `SHALL`s intact and
   all seven named things preserved.
10. **Re-wrapping.** Every body is wrapped at 78 columns instead of the live
    paragraph-per-line layout.

What is deliberately **not** deleted, though a condensation pass might have tempted
it:

- Index 10's `the initial review is not a fix round` — without it, the first review
  could be read as a round that consumes the operator authorization.
- Index 10's `by stable blocker identity` — the whole narrowing rule turns on
  identity, and `a renamed blocker` and `a split blocker` are meaningless without it.
- Index 11's `the accepted scope` and `the evidence` in the `unknown` resolution —
  the three inputs are the adjudication's whole force.
- Index 12's `or missing verification` — the item class is wider than a defect.
- Index 12's `as if it were active` — without it, a post-archive review could be
  read as permitted.
- Index 13's `recorded verbatim` and `rather than add to it` — replacement and the
  `none` clearing are only distinguishable because of them.
- Index 13's `including a second slug` — the standalone case exists to refuse a
  gate list that names more than the one owned change.
- Index 14's `including for a record-only update` — the commonest writer dispatch
  is the one this clause forbids.
- Index 14's `plus each claim's status and classification` — the packet's force is
  per-claim, not aggregate.
- Index 15's ``the auditor can read from `HEAD` `` — the hard-check clause is
  scoped by who can read it and from where.
- Index 17's `confirmed by the harness or the operator` — the interruption rule is
  fail-closed on confirmation.
- Index 19's `own` in `an accepted plan's own text`, and all seven items of the
  no-loosening list.
- Every count word: `six` (ledger fields), `three` (finding classes and the
  operator-statement prohibitions), `eight` (carry-forward record fields), `seven`
  (no-loosening items), `four` (interruption conditions).

### D4. Eight rewritten requirements, 27 deltas, and why that is not overfill

The one-change budget is **at most 10 rewritten requirements**. This change
rewrites exactly eight — indices 10, 11, 12, 13, 14, 15, 17 and 19 — and adds 19,
for 27 deltas. The budget that matters is the rewritten-requirement count (8 ≤ 10)
and the reviewability of the result; delta count is measured and reported, not used
as the budget. Batches 1–9 shipped 15, 22, 25, 20, 22, 43, 22, 48 and 43 deltas; 27
is inside that range, and it is concentrated in one capability.

Per-requirement size, live sum against delta-group sum, so the arithmetic can be
checked rather than trusted:

| Index | Live | Delta bodies | Delta sum | Change |
|---|---|---|---|---|
| 10 | 1539 | 6 | 1615 | +76 |
| 11 | 1231 | 4 | 1213 | −18 |
| 12 | 668 | 2 | 667 | −1 |
| 13 | 1575 | 5 | 1534 | −41 |
| 14 | 992 | 3 | 984 | −8 |
| 15 | 623 | 2 | 622 | −1 |
| 17 | 835 | 3 | 768 | −67 |
| 19 | 602 | 2 | 605 | +3 |
| **Total** | **8065** | **27** | **8008** | **−57** |

The delta-body column sums to 27, the live column to 8,065, and the delta column to
8,008; the change column sums to −57, which is 8,008 − 8,065.

Two groups grew: index 10 (+76) because its five split-off bodies each frame one
decision with its own sentence, and index 19 (+3) because `and a provision that
would loosen the floor SHALL be void` joins two live sentences with a conjunction.
Neither growth adds an obligation; D6 accounts for the four modal additions in
index 10 and for the fact that index 19's modal profile is unchanged.

### D4a. Over-fragmentation review of the 19 ADDED requirements

Batches 3, 4, 6, 7, 8 and 9 were each reviewed for ADDED requirements that state
less than one complete behaviour. Each of the 19 is checked here against the whole
live clause it carries, including the two smallest (165 and 185 characters):

| Added requirement | Whole live clause it carries | Alone? |
|---|---|---|
| *A proper-subset shrink continues only with closure evidence* | the `proper subset with closure evidence` outcome and its three conditions | yes — one continue rule with its proof |
| *A non-shrinking or reshaped blocker stops the run* | the `no shrink …` and `no longer acceptable` outcomes | yes — one stop rule with its report |
| *More fix rounds need an authorization recorded once per change* | the `MAY authorize` sentence and the per-change recording sentence | yes — one grant and its boundary |
| *No cap override, numeric cap, unchanged-diff rule, or inherited budget exists* | the no-cap list and the six-dispatch profile sentence | yes — one prohibition, one object |
| *Only a genuine wall-clock limit stops the run* | the runaway-guard sentence and the exceeded-limit sentence | yes — one guard with its stop |
| *The classification is derived from two reviewer-supplied fields* | the two-fields sentence and the three-step precedence | yes — one derivation |
| *An unknown classification is resolved before a fix* | the `unknown SHALL NOT earn a fix` and adjudication sentences | yes — one adjudication rule |
| *Each classification has one disposition* | the three disposition sentences | yes — one outcome per class |
| *A carry-forward item never reopens the archived change* | the four-object prohibition and the later-change sentence | yes — one prohibition with its consequence |
| *A resolved gate is validated against the run’s owned slugs* | the validation sentence and its two owned-set definitions | yes — one validation and its domain |
| *An unmatched gate slug is a fail-closed preflight error* | the preflight sentence and the standalone extension | yes — one exit |
| *A gated change is not worked and its dependents wait* | the operator-gated sentences and the dependent sentence | yes — one gated unit |
| *A gate is never bypassed and no plan or tier lowers it* | the no-bypass list and the protected-floor sentence | yes — one floor |
| *The six-field row is written in the stage reply* | the stage-reply, no-writer, no-batch and no-write sentences | yes — one write discipline |
| *The evidence packet carries git identity, not a bare hash* | the packet inventory and the hash-scope sentence, 220 characters | yes — one packet contract |
| *An operator statement converts no repository fact and widens no scope* | the three prohibitions and the conflict sentence | yes — one non-conversion rule |
| *A live child’s stage is never logged as stale or re-dispatched* | the logging prohibition and the four actions, 193 characters | yes — one set of actions on a live child |
| *A stage is interrupted only on a confirmed absence* | the four conditions and the reconcile sentence | yes — one interruption test |
| *A plan may tighten the floor and plan silence changes nothing* | the `MAY` sentence and the silence sentence, 168 characters | yes — one permission with its default |

The two smallest bodies are accepted rather than folded for the reason in D2: the
grant of more rounds is not a cap, and an `unknown` value's bar is not a
disposition. Each names its own subject and states one complete behaviour.

### D5. The 10-delta advisory is recorded, not used as the budget

`MAX_DELTAS_PER_CHANGE = 10` lives in `ChangeSchema`, which `openspec validate`
never constructs, so `openspec validate <slug> --strict` does not mention it.
`openspec archive` does, and will print `Proposal warnings in proposal.md
(non-blocking): ⚠ Consider splitting changes with more than 10 deltas`. Batches 1–9
recorded the same advisory with the reasoning this change inherits: a delta is one
requirement, so a split adds a delta that is not a new review unit, and the unit a
reviewer inspects is the requirement. The archiver records the warning once with
this decision as its disposition, as an accepted advisory and not as a finding.
This change carries 27 deltas for eight rewritten requirements because the
capability's remaining bodies are enumerated content: the alternative to a split is
a lost obligation, which rule 3 forbids.

### D6. Modal force: four recorded conversions, no re-anchoring, no narrowed subject

**No `SHALL` is re-anchored onto a different predicate, and no subject is
narrowed.** Every live `SHALL`/`SHALL NOT`/`MUST` keeps its subject and its
predicate; the only additions are four indicative-to-`SHALL` conversions in two
split-off ADDED requirements, which plan rule 4 permits and requires this change to
record:

- **Index 10, `A proper-subset shrink continues only with closure evidence` (+1).**
  Live: `proper subset with closure evidence — … : continue with another scoped
  fix`. The imperative `continue` becomes `SHALL continue`. Subject (the run that
  holds the set) and predicate (continue with another scoped fix) are unchanged; the
  modal states the mood the other ADDED bodies carry.
- **Index 10, `A non-shrinking or reshaped blocker stops the run` (+3).** Live:
  `no shrink, … — stop and report the residual blockers, their evidence, and the
  operator options;` and `no longer acceptable — stop rather than widen scope.`
  Both imperatives become modal: `SHALL stop the run, which SHALL report …` and
  `SHALL stop rather than widen scope`. Three `SHALL`s, no new object and no new
  condition.

No other body changes force: `SHALL NOT` total is 16 in both directions, `MUST` and
`MUST NOT` are 0 in both, and `MAY` is 2 in both. The empty-set outcome keeps the
live imperative mood (`archives`), index 15's shared subject and index 13's `it`
antecedent are as described in D3, and index 10's `MAY` is carried verbatim.

**Modal profile per rewritten requirement**, in the order `SHALL` (including
`SHALL NOT`), the `SHALL NOT` subset, `MUST` (including `MUST NOT`), the `MUST NOT`
subset, `MAY`, counted over whitespace-normalised body text so line wrapping cannot
change a count:

| Index | Requirement | Live | Delta group |
|---|---|---|---|
| 10 | *Review convergence is fix while narrowing* | (7, 0, 0, 0, 1) | (11, 0, 0, 0, 1) |
| 11 | *Findings are classified before another fix* | (11, 3, 0, 0, 0) | (11, 3, 0, 0, 0) |
| 12 | *Post-archive findings are carried forward, not reopened* | (3, 1, 0, 0, 0) | (3, 1, 0, 0, 0) |
| 13 | *Human gates are resolved and enforced* | (12, 3, 0, 0, 0) | (12, 3, 0, 0, 0) |
| 14 | *Bookkeeping is bounded and six fields per row* | (8, 3, 0, 0, 0) | (8, 3, 0, 0, 0) |
| 15 | *Operator statements are quoted once* | (6, 3, 0, 0, 0) | (6, 3, 0, 0, 0) |
| 17 | *A liveness check does not interrupt a live child* | (4, 2, 0, 0, 0) | (4, 2, 0, 0, 0) |
| 19 | *Controller specs set the floor and a plan may only tighten them* | (5, 1, 0, 0, 1) | (5, 1, 0, 0, 1) |
| **Total** | | **(56, 16, 0, 0, 2)** | **(60, 16, 0, 0, 2)** |

The capability's 53 live requirements normalise to `(154, 37, 0, 0, 2)`; the eight
rewritten requirements are 56 of those `SHALL`s and this delta is 60. No `MUST`
appears on either side. The only `SHALL` difference is the four conversions above.

### D7. Alternatives considered and rejected

- **Condense the eight in place, one delta each.** Rejected: at 602–1,575
  characters the deletions needed to reach 500 would remove enumerated
  obligations — the eight carry-forward fields, the three-leg ladder, the six ledger
  fields, the three prohibitions, the four interruption conditions — which rule 3
  forbids. No in-place rewrite exists in this batch.
- **Move an enumeration into a scenario.** Rejected: a reader of the record
  requirement must see which fields the record carries; a scenario is evidence, not
  scope. No instance list is moved into a scenario in this change.
- **Delete the carry-forward field list as restatement of `the record`.** Rejected:
  the plan's rule 3 protects a named evidence field, and the field list is the
  whole content of the record.
- **Merge the two index-17 prohibitions into the interruption rule.** Rejected on
  rule 2's two-subject ground (D2), not on length: 451 fits.
- **Keep one "fail-closed" requirement for index 13.** Rejected: the owned-slug
  domain, the preflight exit, and the gated-change rule fail independently, and a
  preflight rule detached from the domain it validates is the antecedent failure
  batches 3–9 were each flagged for.
- **Merge index 10's no-cap prohibition into the wall-clock guard.** Rejected on
  behaviour ground (D2), not length: 460 fits.
- **Repair the live defects this batch read** (Observations). Rejected: the plan
  forbids a semantic change, and the defects predate this change.
- **Restate batch 9's 43 deltas to fix its proposal table.** Rejected: that change
  is archived, and post-archive findings are carry-forward items, never edits.

### D8. The two inventories the plan's Scope names

The plan's Scope requires the coverage tables to map "each handoff-record field and
each gate obligation". They are two cross-sections of the same eight tables.

**Handoff-record field inventory.** Every field the eight live requirements name, in
live order, with the locus that now carries it. A field that appears in two
requirements appears twice because two requirements state a duty about it.

| Field | Stated at | Locus |
|---|---|---|
| `introduced_by_diff` | index 11 ¶2 s1 | A *The classification is derived from two reviewer-supplied fields* s1 |
| `adjacent_scope` | index 11 ¶2 s1 | A *The classification is derived from two reviewer-supplied fields* s1 |
| `unknown` (a value of `introduced_by_diff`) | index 11 ¶2 s2 | A *An unknown classification is resolved before a fix* s1–s2 |
| `introduced_by_diff` (a class) | index 11 ¶1, ¶2 s2 | M s1; A *Each classification has one disposition* s1 |
| `adjacent_scope` (a class) | index 11 ¶1, ¶2 s2 | M s1; A *Each classification has one disposition* s2 |
| `pre_existing` (a class) | index 11 ¶1, ¶2 s2 | M s1; A *Each classification has one disposition* s3 |
| `cap_override` | index 10 ¶3 s1 | A *No cap override, numeric cap, unchanged-diff rule, or inherited budget exists* s1 |
| `BUDGET` | index 10 ¶3 s2 | A *Only a genuine wall-clock limit stops the run* s1 |
| the six-dispatch / two-cycle profile | index 10 ¶3 s3 | A *No cap override, numeric cap, unchanged-diff rule, or inherited budget exists* s1 |
| the originating archived change | index 12 ¶1 s2 | M s2 |
| the current change | index 12 ¶1 s2 | M s2 |
| the locus (`path[:symbol]`) | index 12 ¶1 s2 | M s2 |
| observed and required behavior | index 12 ¶1 s2 | M s2 |
| evidence (of a carry-forward item) | index 12 ¶1 s2 | M s2 |
| impact | index 12 ¶1 s2 | M s2 |
| whether the item affects a later planned change | index 12 ¶1 s2 | M s2 |
| `HUMAN_GATES` | index 13 ¶1 s1 and ¶2 | M s1–s2 |
| `human_gates` (plan frontmatter) | index 13 ¶1 s1 | M s1 |
| `HUMAN_GATES: none` | index 13 ¶2 s2 | M s2 |
| `START_CHANGE` | index 13 ¶3 s2 | A *A resolved gate is validated against the run’s owned slugs* s1 |
| `CHANGE` | index 13 ¶3 s2 | A *A resolved gate is validated against the run’s owned slugs* s1 |
| `PLAN` | index 13 ¶3 s2 | A *A resolved gate is validated against the run’s owned slugs* s1 |
| the resume instruction | index 13 ¶4 s2 | A *A gated change is not worked and its dependents wait* s1 |
| `change` (ledger row) | index 14 ¶1 s1 | M s1 |
| `stage` (ledger row) | index 14 ¶1 s1 | M s1 |
| `dispatch` (ledger row) | index 14 ¶1 s1 | M s1 |
| `gate result` (ledger row) | index 14 ¶1 s1 | M s1 |
| `evidence path` (ledger row) | index 14 ¶1 s1 | M s1 |
| `next action` (ledger row) | index 14 ¶1 s1 | M s1 |
| `coverage[]` | index 14 ¶1 s2 | M s2 |
| paths (evidence packet) | index 14 ¶3 s1 | A *The evidence packet carries git identity, not a bare hash* s1 |
| git object / `HEAD` identity | index 14 ¶3 s1 | A *The evidence packet carries git identity, not a bare hash* s1 |
| commands | index 14 ¶3 s1 | A *The evidence packet carries git identity, not a bare hash* s1 |
| exit codes | index 14 ¶3 s1 | A *The evidence packet carries git identity, not a bare hash* s1 |
| counts | index 14 ¶3 s1 | A *The evidence packet carries git identity, not a bare hash* s1 |
| each claim’s status and classification | index 14 ¶3 s1 | A *The evidence packet carries git identity, not a bare hash* s1 |
| a hash (out-of-git or cross-host proof only) | index 14 ¶3 s2 | A *The evidence packet carries git identity, not a bare hash* s2 |
| the attestation schema and record shape (absent by rule) | index 15 ¶1 s3 | M s3 |
| `HEAD` as the auditor’s readable ground | index 15 ¶2 s2 | A *An operator statement converts no repository fact and widens no scope* s1 |
| the change’s accepted scope | index 15 ¶2 s2 | A *An operator statement converts no repository fact and widens no scope* s1 |
| a stale-idle marker | index 17 ¶1 s3 | A *A live child’s stage is never logged as stale or re-dispatched* s1 |
| a terminal result | index 17 ¶2 s1 | A *A stage is interrupted only on a confirmed absence* s1 |
| plan drift | index 19 ¶2 s3 | M s3 |

That table has 43 rows and covers every backticked name and every named record
element in the eight live bodies. No new field is introduced: each row's name
appears in the live body at the `Stated at` column. Two of the fields are
enumerated values, and the enumeration is the live text's: `introduced_by_diff` is
supplied as `yes|no|unknown` and `adjacent_scope` as `true|false`.

**Gate-obligation inventory.** Each obligation the eight requirements place on the
handoff, grouped by what it does, each with a locus.

| Gate obligation | Locus |
|---|---|
| *Blocks — the run, the gate, or the change stops* | |
| a shrink that is not a proper subset, or lacks named closure evidence | A *A proper-subset shrink continues only with closure evidence* s1 |
| a blocking set with no shrink, a new, renamed, split, or downgraded blocker | A *A non-shrinking or reshaped blocker stops the run* s1 |
| a round that is no longer acceptable | A *A non-shrinking or reshaped blocker stops the run* s2 |
| a fix dispatched on an `unknown` classification | A *An unknown classification is resolved before a fix* s1 |
| a carried-forward item used as a reopening of the archived change | A *A carry-forward item never reopens the archived change* s1 |
| a resolved gate entry that is not an exact owned slug | A *An unmatched gate slug is a fail-closed preflight error* s1–s2 |
| any work for a gated change | A *A gated change is not worked and its dependents wait* s1 |
| a change depending on a gated change, until the gate clears | A *A gated change is not worked and its dependents wait* s2 |
| an operator statement offered for a hard content check | A *An operator statement converts no repository fact and widens no scope* s1–s2 |
| an exceeded wall-clock budget | A *Only a genuine wall-clock limit stops the run* s2 |
| *Does not block* | |
| an empty blocking set (archives) | M s3 |
| a proper-subset shrink with closure evidence (continues) | A *A proper-subset shrink continues only with closure evidence* s1 |
| an operator-authorized further round | A *More fix rounds need an authorization recorded once per change* s1–s2 |
| a clean node’s six-dispatch / two-cycle profile | A *No cap override, numeric cap, unchanged-diff rule, or inherited budget exists* s1 |
| an `adjacent_scope` finding | A *Each classification has one disposition* s2 |
| a `pre_existing` finding (carried forward) | A *Each classification has one disposition* s3 |
| a carry-forward item (recorded, not acted on in this change) | A *A carry-forward item never reopens the archived change* s2 |
| a record-only or no-change stage (no writer, no separate write) | A *The six-field row is written in the stage reply* s1–s3 |
| an idle marker while a live child is in flight | M s2; A *A live child’s stage is never logged as stale or re-dispatched* s1 |
| plan silence about the controller floor | A *A plan may tighten the floor and plan silence changes nothing* s2 |
| *Is recorded* | |
| the six-field row and the decision prose, in the stage reply | M s1; A *The six-field row is written in the stage reply* s1 |
| the evidence packet with identities, commands, exit codes, counts, and claim status | A *The evidence packet carries git identity, not a bare hash* s1–s2 |
| the carry-forward item and its eight fields | M s1–s2 |
| the residual blockers, their evidence, and the operator options | A *A non-shrinking or reshaped blocker stops the run* s1 |
| the operator authorization, once, per change | A *More fix rounds need an authorization recorded once per change* s2 |
| the classification and its basis for a resolved `unknown` | A *An unknown classification is resolved before a fix* s2 |
| the verbatim `HUMAN_GATES: none` | M s2 |
| the unmatched slug at preflight | A *An unmatched gate slug is a fail-closed preflight error* s1 |
| the gate and the resume instruction | A *A gated change is not worked and its dependents wait* s1 |
| the conflict with a hard repository fact | A *An operator statement converts no repository fact and widens no scope* s2 |
| the loosening provision as plan drift | M s3 |
| *Is derived or validated* | |
| every finding's class, from two supplied fields and one precedence | A *The classification is derived from two reviewer-supplied fields* s1–s2 |
| the human-gate set, from three legs | M s1 |
| the owned-slug domain the gates are validated against | A *A resolved gate is validated against the run’s owned slugs* s1 |
| the tighter rule where plan and controller spec differ | M s2 |

That table has 35 rows: 10 block, 10 do not block, 11 are recorded, 4 are derived
or validated.

## Obligation coverage

Loci: `M sN` is sentence N of that requirement's MODIFIED body; `A "<name>" sN` is
sentence N of the named ADDED requirement. No row below points at a scenario as the
carrier of a clause, because no clause was demoted into one; scenario rows record
preservation only. Scenario preservation is proved separately in *Scenario
preservation*.

### Coverage: requirement 10 — *Review convergence is fix while narrowing* (1539 → 405, 8 scenarios)

| id | Live clause | Locus |
|---|---|---|
| C1 | a fix round is one scoped corrective implementation dispatch followed by the fresh review that verifies it | M s1 |
| C2 | the initial review is not a fix round | M s1 |
| C3 | the orchestrator SHALL fix only blocking `introduced_by_diff` findings | M s2 |
| C4 | after the fix and its fresh review it SHALL compare the new blocking set with the previous one by stable blocker identity | M s2 |
| C5 | an empty set — no blocking finding remains — archives | M s3 |
| C6 | a proper subset with closure evidence continues with another scoped fix | A "A proper-subset shrink continues only with closure evidence" s1 |
| C7 | every current blocker identity was in the previous set | A "A proper-subset shrink continues only with closure evidence" s1 |
| C8 | the previous set has at least one identity the current set no longer has | A "A proper-subset shrink continues only with closure evidence" s1 |
| C9 | the evidence names how each closed identity was proved closed | A "A proper-subset shrink continues only with closure evidence" s1 |
| C10 | no shrink, a new blocker, a renamed blocker, a split blocker, or a downgraded blocker stops the run | A "A non-shrinking or reshaped blocker stops the run" s1 |
| C11 | the stop reports the residual blockers, their evidence, and the operator options | A "A non-shrinking or reshaped blocker stops the run" s1 |
| C12 | a round that is no longer acceptable stops rather than widens scope | A "A non-shrinking or reshaped blocker stops the run" s2 |
| C13 | an operator MAY explicitly authorize more fix rounds for one change | A "More fix rounds need an authorization recorded once per change" s1 |
| C14 | the authorization is per change, recorded once, and never inherited by a different change | A "More fix rounds need an authorization recorded once per change" s2 |
| C15 | there SHALL be no `cap_override`, no numeric review or dispatch cap, no unchanged-diff rule, and no corrective-budget inheritance | A "No cap override, numeric cap, unchanged-diff rule, or inherited budget exists" s1 |
| C16 | a clean node's six-dispatch / two-cycle profile is reported as an observation, never as a gate | A "No cap override, numeric cap, unchanged-diff rule, or inherited budget exists" s1 |
| C17 | the only runaway guard is a genuine wall-clock limit — the optional `BUDGET` value, or a plan budget when it names one | A "Only a genuine wall-clock limit stops the run" s1 |
| C18 | when that limit is exceeded the run stops and reports the residual work and the operator options | A "Only a genuine wall-clock limit stops the run" s2 |
| S1 | `No unchanged-diff guard exists` | kept byte-identically in M |
| S2 | `Empty accepted set archives` | kept byte-identically in M |
| S3 | `A strict-subset shrink continues` | kept byte-identically in M |
| S4 | `No shrink stops with options` | kept byte-identically in M |
| S5 | `A renamed or split blocker is not closure` | kept byte-identically in M |
| S6 | `A downgraded blocker is not closure` | kept byte-identically in M |
| S7 | `Operator authorizes more rounds` | kept byte-identically in M |
| S8 | `No cap override exists` | kept byte-identically in M |

26 rows: 18 clauses + 8 scenarios.

### Coverage: requirement 11 — *Findings are classified before another fix* (1231 → 414, 4 scenarios)

| id | Live clause | Locus |
|---|---|---|
| C1 | before the orchestrator dispatches another fix, every finding SHALL be classified as exactly one of the three classes | M s1 |
| C2 | `introduced_by_diff` — the reviewed diff introduced the observed failure, or newly exposed or worsened an existing path | M s1 |
| C3 | `adjacent_scope` — the behavior is real but outside the change's accepted success parameters | M s1 |
| C4 | `pre_existing` — the defect predates the reviewed diff and is not newly exposed or worsened by it | M s1 |
| C5 | the reviewer SHALL supply `introduced_by_diff` (`yes\|no\|unknown`) on every finding | A "The classification is derived from two reviewer-supplied fields" s1 |
| C6 | the reviewer SHALL supply `adjacent_scope` (`true\|false`) on every finding | A "The classification is derived from two reviewer-supplied fields" s1 |
| C7 | precedence 1: `adjacent_scope: true` → `adjacent_scope` | A "The classification is derived from two reviewer-supplied fields" s2 |
| C8 | precedence 2: else `introduced_by_diff: yes` → `introduced_by_diff` | A "The classification is derived from two reviewer-supplied fields" s2 |
| C9 | precedence 3: else `pre_existing` | A "The classification is derived from two reviewer-supplied fields" s2 |
| C10 | `unknown` SHALL NOT earn a fix | A "An unknown classification is resolved before a fix" s1 |
| C11 | the orchestrator SHALL resolve it from the diff, the accepted scope, and the evidence first | A "An unknown classification is resolved before a fix" s2 |
| C12 | it SHALL record the resulting classification and its basis | A "An unknown classification is resolved before a fix" s2 |
| C13 | only a blocking `introduced_by_diff` finding SHALL earn a scoped fix | A "Each classification has one disposition" s1 |
| C14 | `adjacent_scope` findings SHALL be recorded as a new slice or follow-up | A "Each classification has one disposition" s2 |
| C15 | `adjacent_scope` findings SHALL NOT be fixed in the current change or block it | A "Each classification has one disposition" s2 |
| C16 | `pre_existing` findings SHALL be recorded as carry-forward items | A "Each classification has one disposition" s3 |
| C17 | `pre_existing` findings SHALL NOT reopen an archived change | A "Each classification has one disposition" s3 |
| S1 | `An adjacent-scope finding does not earn a fix` | kept byte-identically in M |
| S2 | `A pre-existing defect is carried forward` | kept byte-identically in M |
| S3 | `An introduced defect earns the fix` | kept byte-identically in M |
| S4 | `An unknown classification is resolved before a fix` | kept byte-identically in M |

21 rows: 17 clauses + 4 scenarios.

### Coverage: requirement 12 — *Post-archive findings are carried forward, not reopened* (668 → 348, 2 scenarios)

| id | Live clause | Locus |
|---|---|---|
| C1 | a defect, risk, or missing verification discovered after a change is archived SHALL be recorded as a carry-forward item in the run ledger | M s1 |
| C2 | the record SHALL include the originating archived change | M s2 |
| C3 | the current change | M s2 |
| C4 | the locus (`path[:symbol]`) | M s2 |
| C5 | the observed behavior | M s2 |
| C6 | the required behavior | M s2 |
| C7 | the evidence | M s2 |
| C8 | the impact | M s2 |
| C9 | whether the item affects a later planned change | M s2 |
| C10 | the orchestrator SHALL NOT reopen the archived change | A "A carry-forward item never reopens the archived change" s1 |
| C11 | SHALL NOT edit its archived delta | A "A carry-forward item never reopens the archived change" s1 |
| C12 | SHALL NOT re-run its review as if it were active | A "A carry-forward item never reopens the archived change" s1 |
| C13 | SHALL NOT insert an unplanned follow-up change into the plan | A "A carry-forward item never reopens the archived change" s1 |
| C14 | if the item makes a later change's dependency or accepted behavior impossible, that later change blocks or fails on its own acceptance criteria | A "A carry-forward item never reopens the archived change" s2 |
| S1 | `A defect in change one is found while starting change two` | kept byte-identically in M |
| S2 | `An archived delta is not edited` | kept byte-identically in M |

16 rows: 14 clauses + 2 scenarios.

### Coverage: requirement 13 — *Human gates are resolved and enforced* (1575 → 378, 5 scenarios)

| id | Live clause | Locus |
|---|---|---|
| C1 | resolution leg 1: an explicit `HUMAN_GATES` invocation value, when present | M s1 |
| C2 | leg 2: the plan frontmatter's `human_gates` list, when a plan is named | M s1 |
| C3 | leg 3: the empty list | M s1 |
| C4 | an explicit value SHALL replace the frontmatter list rather than add to it | M s2 |
| C5 | an explicit `HUMAN_GATES: none` SHALL clear the plan's gates for that run | M s2 |
| C6 | the clearing SHALL be recorded verbatim | M s2 |
| C7 | every resolved entry SHALL be validated against the change slugs the run owns | A "A resolved gate is validated against the run’s owned slugs" s1 |
| C8 | in a named-plan run the owned slugs are the plan's exact change slugs | A "A resolved gate is validated against the run’s owned slugs" s1 |
| C9 | in a no-plan standalone run (`START_CHANGE`, or `CHANGE` with no `PLAN`) the owned slug is the one already-authored slug the run selected | A "A resolved gate is validated against the run’s owned slugs" s1 |
| C10 | a resolved entry that is not an exact owned slug SHALL be a fail-closed preflight error | A "An unmatched gate slug is a fail-closed preflight error" s1 |
| C11 | the orchestrator SHALL stop before dispatching any worker and report the unmatched slug | A "An unmatched gate slug is a fail-closed preflight error" s1 |
| C12 | in a standalone run an entry naming any other slug — including a second slug — SHALL fail closed the same way | A "An unmatched gate slug is a fail-closed preflight error" s2 |
| C13 | a change in the resolved human-gate set SHALL be operator-gated | A "A gated change is not worked and its dependents wait" s1 |
| C14 | the orchestrator SHALL NOT author, implement, review, archive, or dispatch any work for it | A "A gated change is not worked and its dependents wait" s1 |
| C15 | it SHALL stop before starting the gated change and report the gate and the resume instruction | A "A gated change is not worked and its dependents wait" s1 |
| C16 | a later change that depends on a gated change SHALL NOT start until the gate is cleared and the dependency is complete | A "A gated change is not worked and its dependents wait" s2 |
| C17 | the orchestrator SHALL NOT infer a gate bypass, read an unmatched gate as cleared, fall back to another plan or change, or silently drop a resolved entry to keep moving | A "A gate is never bypassed and no plan or tier lowers it" s1 |
| C18 | human gates are protected: no plan, tier, split, or operator convenience lowers them | A "A gate is never bypassed and no plan or tier lowers it" s2 |
| S1 | `Plan frontmatter declares the gate` | kept byte-identically in M |
| S2 | `Explicit input overrides the plan` | kept byte-identically in M |
| S3 | `Unknown gate slug fails preflight` | kept byte-identically in M |
| S4 | `Standalone gate names the selected change` | kept byte-identically in M |
| S5 | `Standalone gate on any other slug fails preflight` | kept byte-identically in M |

23 rows: 18 clauses + 5 scenarios.

### Coverage: requirement 14 — *Bookkeeping is bounded and six fields per row* (992 → 462, 3 scenarios)

| id | Live clause | Locus |
|---|---|---|
| C1 | the orchestrator SHALL record six fields for each ledger row: `change`, `stage`, `dispatch`, `gate result`, `evidence path`, and `next action` | M s1 |
| C2 | it SHALL record prose for a decision and its basis | M s1 |
| C3 | it SHALL NOT duplicate a second mandatory record schema | M s2 |
| C4 | it SHALL NOT duplicate a mandatory array | M s2 |
| C5 | it SHALL NOT duplicate a reviewer-returned array such as `coverage[]` | M s2 |
| C6 | the reviewer's report remains the single coverage record and is referenced by path and verdict | M s2 |
| C7 | the report is never copied or re-stated in the ledger or the final report | M s2 |
| C8 | the six-field row SHALL be recorded in the stage reply itself | A "The six-field row is written in the stage reply" s1 |
| C9 | the orchestrator SHALL NOT dispatch a ledger writer, including for a record-only update | A "The six-field row is written in the stage reply" s2 |
| C10 | it SHALL NOT batch record-only events into a separate write | A "The six-field row is written in the stage reply" s2 |
| C11 | a stage with no decision change and no new evidence SHALL need no separate write at all | A "The six-field row is written in the stage reply" s3 |
| C12 | the evidence packet SHALL carry paths, git object/`HEAD` identities, commands, exit codes, and counts | A "The evidence packet carries git identity, not a bare hash" s1 |
| C13 | it SHALL carry each claim's status and classification | A "The evidence packet carries git identity, not a bare hash" s1 |
| C14 | a hash SHALL appear only where the proof is out of git or crosses hosts | A "The evidence packet carries git identity, not a bare hash" s2 |
| S1 | `A record-only update needs no writer` | kept byte-identically in M |
| S2 | `A no-change stage needs no write` | kept byte-identically in M |
| S3 | `Evidence packet uses git identity` | kept byte-identically in M |

17 rows: 14 clauses + 3 scenarios.

### Coverage: requirement 15 — *Operator statements are quoted once* (623 → 300, 2 scenarios)

| id | Live clause | Locus |
|---|---|---|
| C1 | an operator statement is an explicit statement in the invocation, a dispatch reply, or a recorded message | M s1 |
| C2 | when it affects a decision, the orchestrator and auditor SHALL quote it once | M s2 |
| C3 | they SHALL use it for the subject it names | M s2 |
| C4 | there SHALL be no attestation schema | M s3 |
| C5 | there SHALL be no mandatory attestation record shape | M s3 |
| C6 | an operator statement SHALL NOT make a false repository claim true | A "An operator statement converts no repository fact and widens no scope" s1 |
| C7 | it SHALL NOT substitute for a hard content check the auditor can read from `HEAD` | A "An operator statement converts no repository fact and widens no scope" s1 |
| C8 | it SHALL NOT widen the change's accepted scope | A "An operator statement converts no repository fact and widens no scope" s1 |
| C9 | when it conflicts with a hard repository fact, the orchestrator SHALL record the conflict | A "An operator statement converts no repository fact and widens no scope" s2 |
| C10 | it SHALL stop for a human-only decision | A "An operator statement converts no repository fact and widens no scope" s2 |
| S1 | `Authority statement authorizes the named commit` | kept byte-identically in M |
| S2 | `Statement cannot waive a hard content check` | kept byte-identically in M |

12 rows: 10 clauses + 2 scenarios.

### Coverage: requirement 17 — *A liveness check does not interrupt a live child* (835 → 317, 2 scenarios)

| id | Live clause | Locus |
|---|---|---|
| C1 | an idle session marker is an observation, not an interruption | M s1 |
| C2 | the wait condition includes the ledger recording the stage in flight and a live child session existing for it | M s2 |
| C3 | and the child has produced progress more recently than the marker | M s2 |
| C4 | or the marker is contradicted by the child's in-flight state | M s2 |
| C5 | the orchestrator SHALL continue waiting | M s2 |
| C6 | it SHALL NOT log a stale-idle marker as a ledger record | A "A live child’s stage is never logged as stale or re-dispatched" s1 |
| C7 | it SHALL NOT log one as a stage event | A "A live child’s stage is never logged as stale or re-dispatched" s1 |
| C8 | it SHALL NOT re-dispatch the stage, cancel the child, open a duplicate session, or start the next stage | A "A live child’s stage is never logged as stale or re-dispatched" s1 |
| C9 | a stage is interrupted only when no live child exists | A "A stage is interrupted only on a confirmed absence" s1 |
| C10 | no terminal result is available | A "A stage is interrupted only on a confirmed absence" s1 |
| C11 | the ledger records it in flight | A "A stage is interrupted only on a confirmed absence" s1 |
| C12 | the absence is confirmed by the harness or the operator | A "A stage is interrupted only on a confirmed absence" s1 |
| C13 | the orchestrator SHALL reconcile once from the ledger before re-dispatching | A "A stage is interrupted only on a confirmed absence" s2 |
| S1 | `Idle marker with a live child waits` | kept byte-identically in M |
| S2 | `A missing child is reconciled before re-dispatch` | kept byte-identically in M |

15 rows: 13 clauses + 2 scenarios.

### Coverage: requirement 19 — *Controller specs set the floor and a plan may only tighten them* (602 → 437, 2 scenarios)

| id | Live clause | Locus |
|---|---|---|
| C1 | a controller capability spec SHALL set the floor for a plan-level run | M s1 |
| C2 | where an accepted plan's own text and a controller spec prescribe different behavior for the same situation, the tighter rule SHALL govern | M s2 |
| C3 | a plan SHALL NOT loosen a controller policy, safety floor, gate, acceptance tier, scope, stop condition, or hard handoff check | M s3 |
| C4 | a provision that would loosen the floor SHALL be void for that run | M s3 |
| C5 | it SHALL be recorded as plan drift | M s3 |
| C6 | an accepted plan MAY tighten the floor | A "A plan may tighten the floor and plan silence changes nothing" s1 |
| C7 | tightening means adding a gate, narrowing a change's scope, or raising an evidence bar | A "A plan may tighten the floor and plan silence changes nothing" s1 |
| C8 | plan silence SHALL leave the controller rule unchanged | A "A plan may tighten the floor and plan silence changes nothing" s2 |
| S1 | `A plan's lowered gate is void` | kept byte-identically in M |
| S2 | `Plan silence does not relax the controller rule` | kept byte-identically in M |

10 rows: 8 clauses + 2 scenarios.

Row counts, so the tables can be checked rather than trusted: requirement 10 has 26
rows (18 + 8), 11 has 21 (17 + 4), 12 has 16 (14 + 2), 13 has 23 (18 + 5), 14 has
17 (14 + 3), 15 has 12 (10 + 2), 17 has 15 (13 + 2), and 19 has 10 (8 + 2). The
total is **140 rows**, of which **112 are live clauses** and **28 are the scenarios
of the eight rewritten requirements**. The 45 untouched requirements have no table:
their 74 scenarios are not in the delta and are proved absent by task 4.2.

## Joint confirmation: the two changes account for the original eighteen

The plan's node for this change requires "the confirmation that the first ten deltas
and these eight together account for every clause in the original eighteen". The
original eighteen-requirement text is the `plan-handoff-gate` requirement set at the
series baseline `f9424a9`, which carried 18 length findings at indices 0–15, 17 and
19. The first ten of those were rewritten by
`condense-plan-handoff-gate-specs-first` (archived at `6204397`); the last eight are
this change's. The eight live bodies this change rewrites are byte-identical to
their `f9424a9` text (verified by diffing the twenty requirement blocks of
`git show f9424a9:openspec/specs/plan-handoff-gate/spec.md` against the live file:
the ten first-change blocks differ, and the eight second-change blocks are the same,
as are indices 16 and 18).

Every original clause is carried by exactly one of the two changes, and the two
coverage-table sets are the proof. The first change's tables are in
`openspec/changes/archive/2026-12-10-condense-plan-handoff-gate-specs-first/design.md`
under *Obligation coverage* (160 rows: 122 clauses + 38 scenarios); this change's
are the eight tables above (140 rows: 112 clauses + 28 scenarios).

| Original index | Original requirement | Chars at `f9424a9` | Carried by | Deltas | Clauses | Scenarios | Delta chars |
|---|---|---|---|---|---|---|---|
| 0 | *A change is not complete until the handoff is verified* | 600 | first | 1 | 6 | 2 | 397 |
| 1 | *The contract covers the approved model-level standalone route* | 1144 | first | 3 | 9 | 4 | 1135 |
| 2 | *`poc` and `phase` use the archiver clean-HEAD record* | 3360 | first | 9 | 31 | 7 | 3204 |
| 3 | *`release` uses a fresh independent audit* | 2108 | first | 7 | 17 | 3 | 2104 |
| 4 | *The handoff verifies a reproducible HEAD* | 1797 | first | 9 | 19 | 10 | 1997 |
| 5 | *Evidence manifests are read from HEAD* | 588 | first | 2 | 6 | 3 | 611 |
| 6 | *Handoff repair is scoped and re-audited at release* | 1065 | first | 4 | 12 | 3 | 1096 |
| 7 | *Archive-only completion blocks the next change* | 651 | first | 3 | 8 | 2 | 657 |
| 8 | *Orchestrator-owned changes continue autonomously* | 887 | first | 3 | 8 | 2 | 882 |
| 9 | *Commits and amendments are local to the run* | 536 | first | 2 | 6 | 2 | 568 |
| 10 | *Review convergence is fix while narrowing* | 1539 | second | 6 | 18 | 8 | 1615 |
| 11 | *Findings are classified before another fix* | 1231 | second | 4 | 17 | 4 | 1213 |
| 12 | *Post-archive findings are carried forward, not reopened* | 668 | second | 2 | 14 | 2 | 667 |
| 13 | *Human gates are resolved and enforced* | 1575 | second | 5 | 18 | 5 | 1534 |
| 14 | *Bookkeeping is bounded and six fields per row* | 992 | second | 3 | 14 | 3 | 984 |
| 15 | *Operator statements are quoted once* | 623 | second | 2 | 10 | 2 | 622 |
| 17 | *A liveness check does not interrupt a live child* | 835 | second | 3 | 13 | 2 | 768 |
| 19 | *Controller specs set the floor and a plan may only tighten them* | 602 | second | 2 | 8 | 2 | 605 |
| **Total** | | **20,801** | | **70** | **234** | **66** | **20,659** |

The column totals are reproducible from the per-index values: chars 12,736 (first
ten) + 8,065 (second eight) = 20,801; deltas 43 + 27 = 70; clauses 122 + 112 = 234;
scenarios 38 + 28 = 66; delta chars 12,651 + 8,008 = 20,659, a net −142 against the
original text. Every one of the 18 rows names a change and a coverage table; there is
no nineteenth row, and no original clause has two carriers because the two MODIFIED
name sets are disjoint (first: indices 0–9; second: 10, 11, 12, 13, 14, 15, 17, 19).

Two facts make the mapping exhaustive rather than merely plausible:

- **The clause counts are per-body enumerations, not estimates.** The first change's
  122 clauses are its coverage tables' `C` rows, one per live normative clause, and
  this change's 112 are the `C` rows in the eight tables above. Each `C` row names a
  live clause, and every live clause of the eighteen appears in exactly one row.
- **The scenario counts are the live blocks.** The original eighteen carried 66
  scenario blocks (38 + 28). The capability's two remaining baseline requirements —
  indices 16 (*Usage accounting is optional*) and 18 (*Handoff evidence is
  proportional*) — carried the other 3, and those requirements carried no finding and
  were rewritten by neither change, so they stay live and out of both deltas.

The one arithmetic defect found in the first change's artifacts while building this
table is recorded in Observations: its `proposal.md` per-index delta column states 8
for index 2, while its own delta file and design table carry 9 (1 MODIFIED + 8
ADDED). The table above uses 9, which is what the archived delta and its
`deltaCount 43` require; the archived change is not edited.

## Scenario preservation

Every `#### Scenario:` block that belongs to the eight rewritten requirements is
present in the delta file with a byte-identical block, line wrapping included
(verified by task 4.2 and by the CLI's `MODIFIED` scenario-loss ERROR). "Byte
identical" here means the block from its `#### Scenario:` header through its last
bullet line, compared after stripping the trailing blank lines the file format puts
between blocks; 28 of 28 compare equal on that basis.

| Requirement | Existing scenarios | Present verbatim |
|---|---|---|
| *Review convergence is fix while narrowing* | `No unchanged-diff guard exists`; `Empty accepted set archives`; `A strict-subset shrink continues`; `No shrink stops with options`; `A renamed or split blocker is not closure`; `A downgraded blocker is not closure`; `Operator authorizes more rounds`; `No cap override exists` | 8 / 8 yes |
| *Findings are classified before another fix* | `An adjacent-scope finding does not earn a fix`; `A pre-existing defect is carried forward`; `An introduced defect earns the fix`; `An unknown classification is resolved before a fix` | 4 / 4 yes |
| *Post-archive findings are carried forward, not reopened* | `A defect in change one is found while starting change two`; `An archived delta is not edited` | 2 / 2 yes |
| *Human gates are resolved and enforced* | `Plan frontmatter declares the gate`; `Explicit input overrides the plan`; `Unknown gate slug fails preflight`; `Standalone gate names the selected change`; `Standalone gate on any other slug fails preflight` | 5 / 5 yes |
| *Bookkeeping is bounded and six fields per row* | `A record-only update needs no writer`; `A no-change stage needs no write`; `Evidence packet uses git identity` | 3 / 3 yes |
| *Operator statements are quoted once* | `Authority statement authorizes the named commit`; `Statement cannot waive a hard content check` | 2 / 2 yes |
| *A liveness check does not interrupt a live child* | `Idle marker with a live child waits`; `A missing child is reconciled before re-dispatch` | 2 / 2 yes |
| *Controller specs set the floor and a plan may only tighten them* | `A plan's lowered gate is void`; `Plan silence does not relax the controller rule` | 2 / 2 yes |

Totals: 102 live scenario blocks in the capability, 28 belonging to the eight
rewritten requirements and preserved byte-identically, 74 belonging to the 45
untouched requirements and absent from the delta, 19 added (one per ADDED
requirement), 47 in the delta file. No live scenario is altered, renamed, or
dropped, and no delta scenario name repeats another.

## Cross-capability consistency

This batch must not contradict the capabilities earlier batches already rewrote,
and it must not assume the wording of the one that has not been rewritten.

- **`plan-authoring-guidance` (batch 8) documents the same convergence rules this
  contract states.** Its *The reference documents fix while narrowing and no round
  caps* requires the reference to "document fix-while-narrowing: fix only blocking
  `introduced_by_diff` findings; after the fix and a fresh review, continue only
  when the current blocking set is a proper subset of the previous set with named
  closure evidence; an empty set archives." This change's M (index 10) and A *A
  proper-subset shrink continues only with closure evidence* state the same three
  rules for the run itself, in the live contract's own words. Its *No cap or
  unchanged-diff rule exists and counts are never gates* requires the reference to
  document "no `cap_override`, no numeric review or dispatch cap, no unchanged-diff
  rule, and no corrective-budget inheritance", with "the six-dispatch / two-cycle
  clean-node profile … reported as an observation, never as a gate." A *No cap
  override, numeric cap, unchanged-diff rule, or inherited budget exists* says the
  same thing on the contract side; the two are a documentation obligation and the
  rule it documents, and neither tightens the other. Its *The only runaway guard is
  an elapsed wall-clock deadline* and *An exceeded deadline stops the run and
  imposes no cap* add the elapsed-execution semantics and the human-wait exclusion,
  which this change does not restate and does not contradict; A *Only a genuine
  wall-clock limit stops the run* keeps the live contract's shorter phrase.
- **`plan-authoring-guidance` (batch 8) owns the plan-side gate contract.** Its
  *Plan frontmatter declares human gates* says the listed changes "are operator-gated
  for a model-level plan run and are not started by `opsx-orchestrator` without new
  operator authority" and that "an absent or empty field SHALL mean no human gates".
  M's third leg (the empty list) and A *A gated change is not worked and its
  dependents wait* agree; its *The validator requires human gate entries to resolve*
  is an authoring-time check on `### Change:` headings, while A *A resolved gate is
  validated against the run's owned slugs* is the run's preflight over the same
  slugs. Two stages, one field, no conflict.
- **`adaptive-plan-splitting` (batch 3) owns split eligibility.** Its *Split
  eligibility preserves tier, gates, human boundary, and history* requires that "the
  plan's `acceptance`, phase tier, gates, `human_gates`, trust or privacy posture,
  and acceptance policy are unchanged" and that a split not change a gate or tier. A
  *A gate is never bypassed and no plan or tier lowers it* states the same floor from
  the run's side ("no plan, tier, split, or operator convenience lowers them"); the
  split capability says a split may not change them, and this change says nothing
  may. No clause here makes a split into gate authority.
- **`archive-commit-hygiene` (batch 4) owns archive completion.** Its *An
  archive-only commit is not completion* requires the orchestrator to treat a zero
  `implementation_paths` archive as "not handoff-ready" and to "SHALL NOT report
  'no open blockers' unless the operator explicitly waives continuation and the
  waiver is recorded." A *An operator statement converts no repository fact and
  widens no scope* constrains what such a waiver can be used for and does not
  convert it into delivery; A *A carry-forward item never reopens the archived
  change* keeps post-archive discovery out of the archived delta, which is that
  capability's subject too. Neither body claims a disposition the hygiene rules
  contradict.
- **`conductor-delegation-contract` (batch 5) owns delegation and gate clearing.**
  Its *A conductor never substitutes a wider-permission agent for a gate* says a
  gate that requires a specific read-only worker "MUST be cleared only by a fresh
  dispatch of that worker. A delegate without that read-only configuration MUST NOT
  clear the gate". A *A gate is never bypassed and no plan or tier lowers it* and A
  *A gated change is not worked and its dependents wait* forbid the adjacent act of
  dispatching any worker at all for a gated change; neither states who may clear a
  review gate, which is that contract's subject.
- **`phase-agent-generation` (batch 7) and `adapter-model-configuration` (batch 2)
  are untouched by this change.** No body here names a role file, a template, a
  generator, a model id, a configuration rung, or either exit code, so neither can be
  contradicted.
- **`reviewer-corrective-handoff` is not yet rewritten and is not assumed.** The
  live index-11 body names the reviewer's two supplied fields (`introduced_by_diff`,
  `adjacent_scope`), and this change keeps them exactly as the live text states them;
  it does not anticipate that capability's future wording, and the two fields are the
  live reviewer-return interface, not this change's invention.
- **This capability's own untouched requirements.** Index 9 (*Commits and
  amendments are local to the run*) owns push and amendment limits; indices 20–52
  own the record, the checks, the audit report, the hygiene writer, the waiver, and
  the stop list. Index 14's M says "with prose for a decision and its basis" and
  index 10's stop bodies say "the operator options" without restating index 51's
  stop list; index 12's A says "that later change blocks or fails on its own
  acceptance criteria" without restating index 41's readiness check. Each defers to
  those requirements and restates none of their rules.

No quoted clause of those capabilities or requirements is contradicted by any body
in this change, and no body here adds a rule they would have to honour differently.

## Observations recorded while authoring

- **The plan's framing of this node as "the remaining eight" is exact.** The eight
  over-length indices are 10, 11, 12, 13, 14, 15, 17 and 19 — not contiguous,
  because indices 16 (203) and 18 (498) are already under the limit. The boundary
  between the two changes is by finding, not by position: the first change's ten are
  the contiguous 0–9 it had already been assigned.
- **The first change's `proposal.md` per-index delta column is one short.** It
  states 8 deltas for index 2; its delta file carries 9 (1 MODIFIED + 8 ADDED:
  *The implementation set is explicit and proved per path*, *The implementation-path
  proof fails closed on a source defect*, *The archiver dispatch passes an explicit
  `PLAN_PATH` and `ACCEPTED_PLAN`*, *The plan proof records and compares the accepted
  plan entry at `HEAD`*, *The orchestrator verifies the returned proof, not a claim*,
  *Ancestor-committed source is accepted without a re-commit*, *A frozen uncommitted
  candidate is accepted through its snapshot identity*, *The record is measured at one
  verified final `HEAD`*), and its own `design.md` D4 table and index-2 coverage table
  both say 9. Its column therefore sums to 42 against its declared `deltaCount 43`.
  This is a documentation defect in an archived change: it is recorded here as a
  carry-forward item, not repaired, and the joint table above uses the measured 9.
- **`SHALL not` and `SHALL NOT` both appear in the live text of this batch's
  neighbours** (index 0 `It SHALL not mark`, index 3 `SHALL not be spawned`). None of
  the eight bodies this change rewrites contains a lowercase `SHALL not`, so no case
  question arises here; the delta uses `SHALL NOT` throughout.
- **Index 10's `no longer acceptable` outcome has no bullet label of its own.** It
  is the fourth bullet's trailing clause (`**no longer acceptable** — stop rather
  than widen scope.`), and it is a distinct outcome: the first three are about set
  arithmetic, this one about the *kind* of work. A *A non-shrinking or reshaped
  blocker stops the run* keeps it as its second sentence rather than folding it into
  the arithmetic list, so the split does not suggest it is a set relation.
- **Index 13's live text says "Every resolved entry SHALL be validated against the
  change slugs the run owns" and then names two domains in one paragraph.** The two
  domains (a named plan's exact slugs; a standalone run's one slug) are the
  validation's argument, so they stay in one body with it; the *exit* they trigger is
  a separate body because it is a separate act (stop before dispatch, report).
- **Index 14's live text says the reviewer's report "remains the single coverage
  record and is referenced by path and verdict".** This is the live text's own
  cross-reference to `reviewer-corrective-handoff`'s return shape, stated without
  naming that capability's requirements. This change preserves the cross-reference
  and adds nothing to it.
- **Index 17's live scenario `A missing child is reconciled before re-dispatch`
  omits the body's confirmation condition.** The scenario's `WHEN` names no live
  child, no terminal result, and the ledger in flight, but not `confirmed by the
  harness or the operator`. The body is authoritative and requires confirmation; the
  scenario is preserved byte-identically because it is live evidence, and this change
  neither corrects nor widens it. Recorded as a pre-existing live inconsistency, not
  a defect this change may repair.
- **Index 19's `own` is load-bearing.** `an accepted plan's own text` distinguishes
  the plan document from the controller specs it may not loosen; dropping it would
  make the tighter-rule sentence self-referential. It is kept.
- **The capability has a machine-checked mention budget.**
  `tests/adapters/test_retired_ship_surfaces.py::HistoryPreservationTests::test_plan_handoff_gate_keeps_its_two_route_exclusions`
  asserts that the merged spec mentions `opsx-ship` exactly twice, and that the
  retired `it routes no work to /opsx-ship` clause is absent. The live text is at two
  (the `## Purpose` and index 1's prohibition) and this delta contains **zero**
  mentions, so the merged count stays two. No body or scenario in this change names a
  retired executable. Task 7.3 re-runs that test.
- **Index 10's four conversions are the batch's only modal change.** Two live bullets
  in the convergence decision list are imperative (`continue with another scoped
  fix`, `stop and report …`) and a third clause is imperative (`stop rather than
  widen scope`). Making them `SHALL` is the plan's permitted exception for a
  split-off ADDED requirement; the alternative — an ADDED requirement with no
  normative modal at all — would read as advice rather than obligation.

## Series allocation (batch 10 of 12)

Batch 10, Phase 4 (authoring guidance and the handoff gate), the second and last
change of the pair that shares `plan-handoff-gate`. Its dependency,
`condense-plan-handoff-gate-specs-first`, is archived at this HEAD, so the pairing
condition is satisfied and this change's joint confirmation is checkable rather than
promised. After this change archives, `plan-handoff-gate` has zero length findings and
the capability is complete under this plan: no further batch touches it, and the
remaining corpus work is `plan-run-observability` (9 findings, 1 placeholder) and
`reviewer-corrective-handoff` (10 findings). The series archives before
`adopt-openspec-2-compatibility`, per the plan's ordering constraint.

## Authoring-time verification record

All commands run from the repository root at `6204397`.

| Check | Command | Result |
|---|---|---|
| Corpus baseline | `openspec validate --all --strict --json` (aggregated) | 27 length findings, 3 capabilities, 1 placeholder, 26 passed / 3 failed / 29 items |
| Capability findings | `openspec validate plan-handoff-gate --type spec --json` | 8 × `very long` at `requirements[10]`, `[11]`, `[12]`, `[13]`, `[14]`, `[15]`, `[17]`, `[19]`, 0 placeholder |
| Live bodies | extraction above | `1539 1231 668 1575 992 623 835 602`, total 8,065 |
| Baseline identity | `git show f9424a9:openspec/specs/plan-handoff-gate/spec.md` block diff | the eight rewritten blocks and indices 16 and 18 byte-identical to live; the ten first-change blocks differed |
| Delta bodies | task 4.1 script | 27 bodies, sum 8,008, longest 462, every MODIFIED shorter than live, every body has `SHALL`/`MUST` and ≥1 scenario, 0 fenced blocks |
| Scenario preservation | task 4.2 script | live 102, delta 47, preserved 28, altered 0, added 19, missing 74 (all in the 45 untouched requirements), no duplicate names |
| Coverage | task 4.3 script | 140 rows = 112 clauses + 28 scenarios; per requirement 26/21/16/23/17/12/15/10; 0 loci naming a missing requirement or sentence |
| Joint-18 | task 5.2 script | 18 rows, 70 deltas, 234 clauses, 66 scenarios, 20,801 original characters, 20,659 delta characters |
| Modals | task 4.4 script | live (56, 16, 0, 0, 2), delta (60, 16, 0, 0, 2); four conversions itemised in D6 |
| `opsx-ship` budget | task 4.5 script | live 2, delta 0, merged 2 |
| Delta count | `openspec show … --deltas-only` | deltaCount 27, 8 MODIFIED + 19 ADDED |
| Change strict | `openspec validate condense-plan-handoff-gate-specs-second --strict` | exit 0 |
| Corpus unchanged | `openspec validate --all --strict --json` | 27 / 1 / 3, `plan-handoff-gate` still 8 |
| Tests | `python3 -m unittest discover -t . -s tests` | exit 0 |
| Mention test | `python3 -m unittest tests.adapters.test_retired_ship_surfaces` | exit 0 |
| Generator drift | `python3 scripts/generate-phase-agents.py --check` | exit 0, 8 files up to date |
