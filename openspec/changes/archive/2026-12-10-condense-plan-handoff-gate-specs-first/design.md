# Design: condense-plan-handoff-gate-specs-first

## Context

Finding F1 of `reconcile-agent-first-documentation-and-verify-execution` records
that `openspec validate --all --strict` fails across pre-existing specs after the
CLI moved from 1.9.0 to 2.3.0, with `openspec/specs/` untouched, and defers the
repair to a follow-up series. `condense-single-long-requirement-specs` (batch 1)
established the procedure and the direct-`## Purpose`-edit pattern,
`condense-adapter-model-configuration-specs` (batch 2) refined the coverage-table
form, `condense-adaptive-plan-splitting-specs` (batch 3) refined the split
discipline after review, `condense-archive-commit-hygiene-specs` (batch 4)
refined the compression record, `condense-authoring-contract-specs` (batch 5)
refined the multi-capability batch, `condense-adapter-and-installer-specs`
(batch 6) refined the arity-driven split record,
`condense-phase-agent-generation-specs` (batch 7) refined the per-file inventory
and the modal account, and `condense-plan-authoring-guidance-specs` (batch 8)
refined the over-fragmentation review and the re-measurement discipline. This
change follows all eight. It is batch 9 of 12, and the first of the two changes
that share one capability.

Facts established while authoring this change at `4d94cba`, all reproduced by the
commands recorded under *Authoring-time verification record* below:

- **The CLI is 2.3.0**, the version that made requirement length a strict-mode
  failure, and the threshold is a constant (`500`), not project configuration.
- **The capability carries eighteen of the corpus' 37 remaining length
  findings.** `openspec validate plan-handoff-gate --type spec --json` reports
  `Requirement text is very long` at `requirements[0]`–`[15]`, `[17]` and `[19]`.
  It carries no placeholder `Purpose`.
- **This change owns indices 0–9 and nothing else.** The companion
  `condense-plan-handoff-gate-specs-second` owns 10, 11, 12, 13, 14, 15, 17 and
  19 — eight findings — and indices 16 and 18 carry no finding and are not
  rewritten by either change.
- **The ten live bodies, measured with the validator's own extraction:**
  `600 1144 3360 2108 1797 588 1065 651 887 536` — 12,736 characters in total,
  1.07× to 6.72× the limit.
- **The extraction basis.** "Requirement text" is the prose after
  `### Requirement: <name>` up to the first `#{1,6}` header, with blank lines and
  `**Metadata**:`-style lines skipped, each remaining line trimmed and joined with
  `\n`, so **each line break counts as one character**. Wrapping at 78 columns is
  therefore part of the measured length and re-wrapping alone changes it. Every
  length in this document is that extraction's answer, not a count of the
  unwrapped prose. It reproduces the CLI's own reading exactly: it yields the ten
  over-500 lengths for the ten reported indices and keeps indices 16 (203) and 18
  (498) under 500, so the ten findings this change owns and the ten over-500
  measurements are the same set.
- **No body in this change contains a fenced code block**, so no fence line is
  included in any count and the fence-inclusive and fence-exclusive sums coincide
  here.
- **A delta is one requirement, not one capability section**, so this change's
  delta count is its MODIFIED+ADDED requirement count: 43.
- **A MODIFIED block that drops a scenario the main spec still has is an ERROR**,
  and a MODIFIED body over 500 characters is only warned about when it is
  *longer* than the live body. Neither check would catch a 460-character body that
  lost a clause, so this change measures both properties itself.
- **The corpus baseline at `4d94cba`, before this change's directory existed:**
  `openspec validate --all --strict --json` reports **37** requirement-length
  findings across **3** capabilities (`plan-handoff-gate` 18,
  `plan-run-observability` 9, `reviewer-corrective-handoff` 10) and **1**
  placeholder-`Purpose` finding (`plan-run-observability`), `26 passed` and
  `3 failed` out of 29 items.
- **Scenario inventory:** 69 `#### Scenario:` blocks in the capability. The ten
  rewritten requirements hold 38 of them (2 + 4 + 7 + 3 + 10 + 3 + 3 + 2 + 2 + 2);
  all 38 stay in their MODIFIED block. The other 31 belong to the eight
  companion-owned requirements (8 + 4 + 2 + 5 + 3 + 2 + 2 + 2 = 28) and to the two
  under-limit requirements (1 + 2 = 3), and are absent from this delta.
- **Size shape:** 12,736 live characters become 12,651 delta characters across 43
  bodies (294.2 per body, longest 469). The 85-character net *decrease* is
  measured under the CLI's own extraction, which counts line breaks: the split
  added 33 bodies and, in index 4, framed eight restatements of a governing
  `SHALL` that the live text states once in a lead sentence, while condensation
  removed more than those restatements added. Index 4 is the one group that grows
  materially (+200); the per-requirement sums are in D4.
- **The named paths and fields this change writes about exist in the live text:**
  `PLAN_PATH`, `ACCEPTED_PLAN`, `implementation_paths`, `repair.owner`,
  `resolve-slug-collision`, `operator-decision`, `BASE_REV + DIFF_ID`, and the
  nine check names. This change introduces no new path, field, environment
  variable, or wire value (D8, `FIELD_INVENTORY`).

## Goals / Non-Goals

**Goals:**

- Make the ten owned over-length requirement bodies readable to 2.3.0 at ≤500
  characters each, with no obligation, enumerated item, named field, scope
  qualifier, or scenario lost.
- Prove clause by clause that every obligation survives across the ten rewritten
  requirements and the 33 requirements split out of them, including a complete
  inventory of the clean-`HEAD` record fields and of the gate obligations.
- Leave the capability's finding count strictly monotone and the ownership
  boundary exact: exactly ten of the eighteen finding indices addressed, eight
  left for the companion change, and no other capability's text touched.

**Non-Goals:**

- Making `plan-handoff-gate` validate strictly. Eight findings remain by plan.
- Touching indices 10–19, which belong to the companion change or are already
  under the limit.
- Changing the handoff contract, any handoff-record field, or any orchestrator,
  archiver, auditor, or hygiene-writer behaviour. The plan puts all of them out of
  scope, and task 8.1 proves no non-artifact path moved.
- Re-litigating what the requirements say. Where a clause is verbose but sound, it
  is preserved rather than clarified (D7).

## Decisions

### D1. Condense first; split only at a behaviour boundary

Per requirement, in this order (the plan's Rewrite Discipline rules 1 and 2):

1. **Condense.** Delete restatement, duplicated rationale, and words carrying no
   obligation. Every enumerated obligation stays in requirement prose: the six
   record fields, the eight fail-closed conditions, the nine release checks, the
   nine reproducibility checks, the repair phases, the stop list, and every named
   prohibition — because a reader of a requirement must be able to see its own
   scope.
2. **Split.** If the condensed form still exceeds 500 characters because it states
   two or more independent behaviours, split at the behaviour boundary: the
   MODIFIED requirement keeps its original name, its first behaviour, and **all**
   of its existing scenarios; each additional behaviour becomes an ADDED
   requirement with its own name and one new scenario.

Applied here, only index 0 condenses under the limit without a split. The
boundaries chosen, and why each is a behaviour rather than a paragraph:

| Requirement | Behaviour kept in MODIFIED | Behaviours split out |
|---|---|---|
| *A change is not complete until the handoff is verified* | verify after archive, before the next dispatch; do not complete or start until ready; record the result and no premature all-clear | none — the two tier-composition sentences move to the requirements that own each tier (D3) |
| *The contract covers the approved model-level standalone route* | the two approved forms and the standalone's same-stages/no-manifest/no-split/no-plan rule | single execution authority; tier resolution and the gate floor |
| *`poc` and `phase` use the archiver clean-HEAD record* | no separate verification-only dispatch; the archiver returns the record | seven behaviours — implementation set and per-path proof, its fail-closed conditions, the `PLAN_PATH`/`ACCEPTED_PLAN` dispatch inputs, the plan proof, verification of returned proof, ancestor-committed source, the frozen-candidate snapshot identity, the record's single verified `HEAD` |
| *`release` uses a fresh independent audit* | the dispatch, freshness, independence, and read-only character of the auditor | the auditor's inputs; the nine checks; the report shape; the per-path content proof; qualification evidence binding; the freeze-violation rule |
| *The handoff verifies a reproducible HEAD* | the tracked-worktree check | the other eight checks, one body each |
| *Evidence manifests are read from HEAD* | read from `HEAD`; a missing worktree copy; a worktree-only manifest blocked | the member schema and malformed-manifest classification |
| *Handoff repair is scoped and re-audited at release* | blocker routing by `repair.owner`, the plan-level collision rule, the out-of-plan stop | the repair phases; the writer's conduct; the fresh audit |
| *Archive-only completion blocks the next change* | zero implementation paths is not handoff-ready; archived but not delivered; stop | the operator waiver; no silent rewrite of accepted source |
| *Orchestrator-owned changes continue autonomously* | autonomous drive and no already-answered question | the recorded decision set; the stop list |
| *Commits and amendments are local to the run* | commit authority through the workers; commits contain the accepted scope; no push/PR/upstream | the rewrite and amend limits |

Three properties of the split matter and are checked in the coverage tables:

- **No compound obligation is fragmented.** "X only when C" forms stay whole: the
  dispatch's `PLAN_PATH` form keeps the `none` alternative, the omission rule, and
  the auditor-parity duty in one body because they are one input contract; the
  fail-closed conditions stay attached to the field they guard; the freeze
  violation keeps its reporting duty and its "only a new reviewed change"
  consequence together. A body that states one condition and its closed outcome is
  never split across two bodies.
- **Each named field stays with the duty it serves.** `implementation_paths` stays
  with the per-path proof; `PLAN_PATH` and `ACCEPTED_PLAN` stay with the dispatch
  and the plan proof; `BASE_REV + DIFF_ID` stays with the recorded identity;
  `repair.owner`, `resolve-slug-collision`, and `operator-decision` stay with
  routing; `path` and `sha256` stay with the member schema.
- **Every ADDED requirement is readable on its own.** No added body leans on an
  antecedent that exists only in a sibling: each names the object it constrains
  (`The clean-HEAD record …`, `The implementation-path proof …`, `The
  plan-level archiver dispatch …`, `The handoff SHALL verify …`, `The auditor …`,
  `The hygiene writer …`). Batches 3, 4, 6, 7 and 8 were each flagged for the
  antecedent failure, and D4a re-checks all 33.

### D2. The 3,360-character body: inventory, split plan, and boundary rationale

Index 2 is the change's centre of gravity: one paragraph of provision with a
six-bullet record inventory, one paragraph of dispatch inputs, one paragraph of
verification discipline, one paragraph on committed and frozen candidates, and one
paragraph of fail-closed conditions, plus seven scenarios. Its 31 clauses fall
into eight behaviour clusters. Every clause is placed in exactly one body; the
per-clause placement is the index-2 coverage table.

| # | Cluster | Clauses | Destination | Body |
|---|---|---|---|---|
| 1 | no separate verification-only dispatch; the archiver returns the record | C1–C2 | MODIFIED | 257 |
| 2 | the implementation set and its per-path proof | C4–C5 | A *The implementation set is explicit and proved per path* | 283 |
| 3 | the fail-closed conditions on that proof, and the artifacts-only exception | C24, C26, C27, C31 | A *The implementation-path proof fails closed on a source defect* | 469 |
| 4 | the `PLAN_PATH`/`ACCEPTED_PLAN` dispatch inputs, omission, auditor parity | C9–C11, C13, C25 | A *The archiver dispatch passes an explicit `PLAN_PATH` and `ACCEPTED_PLAN`* | 415 |
| 5 | the plan proof and the plan blockers | C6, C12, C17, C18, C30 | A *The plan proof records and compares the accepted plan entry at `HEAD`* | 450 |
| 6 | verification of the returned proof, its provenance and binding | C14–C16 | A *The orchestrator verifies the returned proof, not a claim* | 343 |
| 7 | ancestor-committed source, and the frozen candidate | C19–C23 | A *Ancestor-committed source is accepted without a re-commit*; A *A frozen uncommitted candidate is accepted through its snapshot identity* | 302; 258 |
| 8 | the record's identity, worktree status, archive commit, and the two state blockers | C3, C7, C8, C28, C29 | A *The record is measured at one verified final `HEAD`* | 427 |

Clause counts: 2 + 2 + 4 + 5 + 5 + 3 + 5 + 5 = 31, and each id appears in exactly
one cluster and exactly one coverage row.

**Split-boundary rationale**, checkable against rule 2's "behaviour, not
paragraph":

- **Cluster 1 is the first behaviour** — the handoff's delivery form at `poc` and
  `phase`, and that one archiver returns one record. Rule 2 gives it to MODIFIED.
- **Clusters 2 and 3 are a positive duty and its closed outcome on one object.**
  They could not be merged inside 500 characters (283 + 469 = 752 before framing),
  and the merge is not attempted: a reviewer checking the per-path proof and a
  reviewer checking the fail-closed exceptions ask different questions. The
  fail-closed conditions stay with the field they guard rather than in a separate
  "fail closed" requirement, because a condition detached from its field is the
  antecedent failure batches 3–8 were each flagged for.
- **Cluster 4 is an input contract, cluster 5 is a record contract.** What the
  dispatch must pass (`PLAN_PATH`, `ACCEPTED_PLAN`, the `none` alternative) is a
  sender's obligation; what the record must prove (the accepted plan tree entry
  compared with `git ls-tree`) is a receiver's obligation. They fail
  independently — a correct dispatch with an unproved plan, and a proved plan with
  an omitted input, are different blockers — and their measured bodies are 415 and
  450, so no merge fits.
- **Cluster 6 is the verification act.** C14–C16 say who verifies, from what, and
  what the proof is bound to. It would be redundant to fold it into cluster 2: the
  record can carry a per-path proof the orchestrator does not verify, which is
  exactly the live `not from a claim, a path's mere existence, or ancestry` clause.
- **Cluster 7 is two candidate forms, and they stay two.** Ancestor-committed
  source and a frozen uncommitted candidate are accepted by different evidence —
  tree entries and lineage in one case, a per-path snapshot identity in the other —
  and the live text separates them by paragraph. Merged, the body is 561 before
  framing and states two acceptance routes with different proofs.
- **Cluster 8 is the record's own identity.** The final `HEAD`, the immutable
  accepted identity, the worktree status at that `HEAD`, and the archive commit are
  one claim — everything else in the record is measured against this one revision —
  and the two state blockers (unclean worktree, out-of-lineage revision) are the
  closed form of that same claim. Splitting the fields from their blockers would
  put one condition's failure in a body that does not state the field.

### D3. What is deleted, and what is relocated

Every normative clause of the ten rewritten requirements has a row in the ten
coverage tables below. No live sentence is deleted outright; one requirement's
content is relocated. The wording changes that are more than re-wrapping are:

1. **Index 0, two sentences relocated.** `At `poc` and `phase` the handoff is the
   archiver's clean-`HEAD` record plus the orchestrator's verification of the exact
   revision` is carried verbatim as the second half of the index-2 MODIFIED body,
   which owns the `poc`/`phase` record; `At `release` it is a fresh, read-only
   `opsx-integration-auditor` report` is carried by the index-3 MODIFIED body,
   which owns the fresh release audit and states it as the dispatch duty the live
   index-3 text already states. Without this, index 0 cannot reach 500 characters
   while keeping its own first, second, third and fourth clauses. Both loci are in
   this same delta, so the two clauses are relocated, not dropped.
2. **Index 2, the plan proof's two `SHALL`s merge into one.** Live: `the proof
   SHALL include the plan's accepted tree entry, and the archiver and auditor SHALL
   compare its mode, type, and blob with the plan at final `HEAD``. Delta: `The
   clean-`HEAD` record SHALL carry the plan proof: … its accepted tree entry …
   compared by the archiver and by the auditor with `git ls-tree HEAD --
   <PLAN_PATH>``. One governing `SHALL` whose complement names both halves. D6
   records it as this change's one elliptical modal merge and gives the reason (the
   two halves are one proof, and the two-`SHALL` form would still fit under 500
   characters, so the merge is chosen for readability, not for length).
3. **Index 2, the six record bullets become seven bodies.** The live bullet list is
   introduced by `SHALL return a clean-`HEAD` record containing:`; each field
   group's body restates the predicate as `SHALL carry`, so the reader of any one
   field body sees the duty that makes it binding. D6 counts the three
   restatements.
4. **Index 2, the fail-closed list is distributed, not deleted.** Its eight
   conditions sit with the field each guards (C24/C26/C27/C31 in the
   implementation body, C25 in the dispatch body, C30 in the plan-proof body,
   C28/C29 in the record-identity body), and each condition is stated with its
   closed outcome. The list's own lead `The record SHALL fail closed when` becomes
   two fail-closed sentences (`The implementation-path proof SHALL fail closed on
   …`, `It SHALL fail closed when …`). D6 counts the +1.
5. **Index 2, the artifact-paths parenthesis.** `(the change directory and synced
   `openspec/specs/` files)` becomes an em-dash apposition with the same two items
   and the same `unless` exception.
6. **Index 4, the lead is restated per check.** `The handoff SHALL verify:` governs
   nine numbered items; the MODIFIED body and the eight ADDED bodies each read
   `The handoff SHALL verify that …`, so each names its own subject. D6 counts the
   +8. The live `The audit SHALL NOT require a remote branch …` sentence joins the
   `local-only-delivery` body, and the live closing paragraph's `A named plan
   absent from final `HEAD` SHALL block` and `A standalone run SHALL never fall
   back to a different plan` join the `plan-at-head` body — the check each one
   decides.
7. **Index 6, the phase list becomes one sentence.** `The hygiene writer SHALL
   repair in phases:` with two numbered items becomes a colon-and-semicolon
   sentence. Both phase names (`safe baseline`, `evidence`) and every listed action
   survive.
8. **Index 8, the decision list becomes one sentence.** The five bullets become the
   complement of `SHALL decide and record at least`, with `its` distributively
   binding each bullet to the orchestrator-owned change. No bullet is dropped.
9. **Re-wrapping.** Every body is wrapped at 78 columns instead of the live
   paragraph-per-line layout. Because the extraction counts line breaks, wrapping
   is part of the measured length, not a wording change.

What is deliberately **not** deleted, though a condensation pass might have
tempted it:

- Index 2's `not from a claim, a path's mere existence, or ancestry` — the three
  named non-proofs are the clause's whole force.
- Index 2's `or intentional deletion` and the fail-closed `an unrecorded
  intentional deletion` — a deletion is an accepted outcome only when recorded.
- Index 4's `or the audit records exactly why that check is unqualified` — without
  it, the fresh-checkout check would be unqualified silently.
- Index 2's `without requiring a pre-commit` and `a reproducible per-path snapshot
  identity` — the frozen-candidate rule exists to avoid a pre-commit without
  accepting an unreproducible snapshot.
- Index 3's `SHALL not be spawned by them` — independence is not implied by
  "different session" alone.
- Index 9's `and SHALL NOT amend a commit that has descendants` — the descendant
  rule is separate from the ownership rule.
- Every count word: `six` (record fields, in this document only), `eight`
  (fail-closed conditions, in this document only), `nine` (two check sets), `five`
  (decisions), `two` (repair phases), `31` (clauses of index 2, in this document
  only).

### D4. Ten rewritten requirements, 43 deltas, and why that is not overfill

The one-change budget is **at most 10 rewritten requirements**. This change
rewrites exactly ten — indices 0–9 — and adds 33, for 43 deltas. The budget that
matters is the rewritten-requirement count (10 ≤ 10) and the reviewability of the
result; delta count is measured and reported, not used as the budget. Batches 1–8
shipped 15, 22, 25, 20, 22, 43, 22 and 48 deltas; 43 is inside that range, and it
is concentrated in one capability.

Per-requirement size, live sum against delta-group sum, so the arithmetic can be
checked rather than trusted:

| Index | Live | Delta bodies | Delta sum | Change |
|---|---|---|---|---|
| 0 | 600 | 1 | 397 | −203 |
| 1 | 1144 | 3 | 1135 | −9 |
| 2 | 3360 | 9 | 3204 | −156 |
| 3 | 2108 | 7 | 2104 | −4 |
| 4 | 1797 | 9 | 1997 | +200 |
| 5 | 588 | 2 | 611 | +23 |
| 6 | 1065 | 4 | 1096 | +31 |
| 7 | 651 | 3 | 657 | +6 |
| 8 | 887 | 3 | 882 | −5 |
| 9 | 536 | 2 | 568 | +32 |
| **Total** | **12,736** | **43** | **12,651** | **−85** |

Five groups grew, each by the framing of its own split and nothing more: index 4
(+200) because the live lead `The handoff SHALL verify:` is restated in each of the
nine check bodies, index 2's three field bodies restate the record lead as `SHALL
carry` and are still net −156, and indices 5 (+23), 6 (+31), 7 (+6) and 9 (+32)
each add the subject clause of a split-off body (`The implementation-path proof
SHALL fail closed …`, `A fresh audit SHALL follow …`, `Post-archive work SHALL not
…`, `Amending is limited to …`). No group grew by a restated obligation that was
not already a `SHALL` on the same predicate in the live text, except the two
restatements and one merge counted in D6.

### D4a. Over-fragmentation review of the 33 ADDED requirements

Batches 3, 4, 6, 7 and 8 were each reviewed for ADDED requirements that state less
than one complete behaviour. Each of the 33 is checked here against the whole live
clause it carries, including the four smallest (68, 104, 104 and 134 characters):

| Added requirement | Whole live clause it carries | Alone? |
|---|---|---|
| *The model-level orchestrator is the contract's only execution authority* | ¶2: authority, the no-alternative-route prohibition, the four deleted names | yes — one authority rule with its evidence |
| *The effective acceptance tier resolves node, invocation, plan, then `poc`* | ¶3: the four-leg resolution and the gate floor | yes — one resolution order |
| *The implementation set is explicit and proved per path* | bullets 2–3: the set and the per-path comparison | yes — one proof |
| *The implementation-path proof fails closed on a source defect* | four source conditions of the fail-closed list and the artifacts-only exception | yes — one field's closed outcomes |
| *The archiver dispatch passes an explicit `PLAN_PATH` and `ACCEPTED_PLAN`* | ¶2 s1–s3: the inputs, the `none` form, omission, auditor parity | yes — one input contract |
| *The plan proof records and compares the accepted plan entry at `HEAD`* | bullet 4, ¶3 s4, and two plan conditions of the fail-closed list | yes — one plan proof |
| *The orchestrator verifies the returned proof, not a claim* | ¶3 s1–s3 | yes |
| *Ancestor-committed source is accepted without a re-commit* | ¶4 s1–s2 | yes |
| *A frozen uncommitted candidate is accepted through its snapshot identity* | ¶4 s3 | yes |
| *The record is measured at one verified final `HEAD`* | bullets 1, 5, 6 and two state conditions | yes — one revision claim |
| *The release auditor reads the accepted source and evidence at `HEAD`* | ¶2 s1–s2 | yes |
| *The release audit reports exactly nine named checks* | ¶2 s3 and its nine items | yes — one enumerated check set |
| *The audit report has exactly four keys and no shadow verdict* | ¶3 | yes |
| *The release proof is per path and by content* | ¶4 | yes |
| *Qualification evidence is bound through the committed manifest* | ¶5 | yes |
| *A post-archive content mismatch is a freeze violation, not a repair* | ¶6 | yes — one reporting rule with its consequence |
| *The `source-manifest-at-head` check proves each accepted path at `HEAD`* | item 2 | yes — one named check |
| *The `plan-at-head` check proves the named plan at `HEAD`* | item 3 plus the closing paragraph | yes — one named check |
| *The `archive-commit-implementation-paths` check proves the source record* | item 4 | yes — one named check |
| *The `run-state-ignored` check keeps run state out of `HEAD`* | item 5 | yes — one named check, 104 characters |
| *The `evidence-at-head` check resolves committed evidence at `HEAD`* | item 6 | yes — one named check, 134 characters |
| *The `next-change-readiness` check admits an unauthored or active next change* | item 7 | yes — one named check |
| *The `local-only-delivery` check requires no remote* | item 8 plus the no-remote prohibition | yes — one named check with its prohibition |
| *The `fresh-checkout-checks` check runs on a fresh checkout* | item 9 | yes — one named check |
| *Every manifest member declares a non-empty path and digest* | the two schema sentences | yes — one member contract |
| *The hygiene writer repairs in phases* | the two phase items | yes — one repair sequence |
| *The hygiene writer's repair conduct is bounded* | ¶3 | yes — one conduct rule |
| *A fresh audit follows every hygiene repair* | ¶4 | yes — one re-audit rule, 68 characters, the smallest |
| *An operator waiver is recorded verbatim and converts nothing* | ¶2 | yes — one waiver rule |
| *Post-archive work never silently rewrites accepted source* | ¶3 | yes — one prohibition, 104 characters |
| *An orchestrator-owned change's decisions are the orchestrator's to record* | the five bullets | yes — one decision set |
| *The orchestrator stops only for a human-only decision* | ¶4 | yes — one stop list |
| *Amending is limited to the worker's own current-round commit* | ¶2 s2–s3 | yes — one amend limit |

The three smallest bodies (68, 104, 104) are accepted rather than folded for the
same reason in each case: folding them into the sibling that carries their
neighbouring paragraph would put two subjects in one requirement — the re-audit is
the orchestrator's act beside the writer's conduct, the post-archive rewrite
prohibition is not part of the waiver rule, and the run-state check is not part of
the tracked-tree check — which the batch calibration forbids. Each names its own
subject and states one complete behaviour, which is the rule that matters.

### D5. The 10-delta advisory is recorded, not used as the budget

`MAX_DELTAS_PER_CHANGE = 10` lives in `ChangeSchema`, which `openspec validate`
never constructs, so `openspec validate <slug> --strict` does not mention it.
`openspec archive` does, and will print `Proposal warnings in proposal.md
(non-blocking): ⚠ Consider splitting changes with more than 10 deltas`. Batches
1–8 recorded the same advisory with the reasoning this change inherits: a delta is
one requirement, so a split adds a delta that is not a new review unit, and the
unit a reviewer inspects is the requirement. The archiver records the warning
once, with this decision as its disposition, as an accepted advisory and not as a
finding. This change carries 43 deltas for 10 rewritten requirements because the
capability's bodies are enumerated content: the alternative to a split is a lost
obligation, which rule 3 forbids.

### D6. Modal force: no conversion, two counted restatements, one elliptical merge

**No indicative-to-`SHALL` conversion.** Every live clause in the ten requirements
was already modal, so strict validation forced no conversion of the kind plan rule
4 permits. No polarity is flipped: every `SHALL NOT`, `SHALL not`, and `never`
keeps its direction.

**One elliptical merge.** Index 2's `the proof SHALL include the plan's accepted
tree entry, and the archiver and auditor SHALL compare its mode, type, and blob
with the plan at final `HEAD`` becomes one `SHALL carry the plan proof` whose
complement names the entry and the comparison. The two live `SHALL`s share one
subject (the proof) and one object (the accepted plan entry); merging them states
the same duty once and costs nothing (the two-`SHALL` form fits at 496). It is
recorded because it is the change's only place where a live `SHALL` does not have
its own `SHALL` in the delta.

**Two counted restatements.**

- **Index 4 (+8).** The live lead `The handoff SHALL verify:` governs nine
  numbered items and is counted once. In the delta it is restated in the MODIFIED
  body and in each of the eight ADDED bodies, so the count is 9 where the live is
  1. Subject (`the handoff`) and predicate (`verify`) are identical in every
  restatement; only the complement differs, and each complement is one live item.
- **Index 2 (+2).** Three field bodies restate the live `The archiver … SHALL
  return a clean-`HEAD` record containing:` as `SHALL carry` — the implementation
  set, the plan proof, and the record identity. One of the three replaces a live
  `SHALL` in place, the plan proof's `the proof SHALL include the plan's accepted
  tree entry`, so it is not a net addition; the other two are +2. The live single
  `The record SHALL fail closed when …` is stated twice in the delta, once for the
  source conditions and once for the state conditions: +1. The elliptical merge
  above absorbs the live `the archiver and auditor SHALL compare its mode, type,
  and blob`: −1. Net +2.

**Modal profile per rewritten requirement**, in the order `SHALL` (including
`SHALL NOT`), the `SHALL NOT` subset, `MUST` (including `MUST NOT`), the `MUST NOT`
subset, `MAY`, counted over whitespace-normalised body text so line wrapping
cannot change a count:

| Index | Requirement | Live | Delta group |
|---|---|---|---|
| 0 | *A change is not complete until the handoff is verified* | (4, 1, 0, 0, 0) | (4, 1, 0, 0, 0) |
| 1 | *The contract covers the approved model-level standalone route* | (8, 2, 0, 0, 0) | (8, 2, 0, 0, 0) |
| 2 | *`poc` and `phase` use the archiver clean-HEAD record* | (17, 1, 0, 0, 0) | (19, 1, 0, 0, 0) |
| 3 | *`release` uses a fresh independent audit* | (17, 1, 0, 0, 0) | (17, 1, 0, 0, 0) |
| 4 | *The handoff verifies a reproducible HEAD* | (4, 1, 0, 0, 0) | (12, 1, 0, 0, 0) |
| 5 | *Evidence manifests are read from HEAD* | (7, 0, 0, 0, 0) | (7, 0, 0, 0, 0) |
| 6 | *Handoff repair is scoped and re-audited at release* | (9, 2, 0, 0, 0) | (9, 2, 0, 0, 0) |
| 7 | *Archive-only completion blocks the next change* | (6, 1, 0, 0, 0) | (6, 1, 0, 0, 0) |
| 8 | *Orchestrator-owned changes continue autonomously* | (4, 1, 0, 0, 0) | (4, 1, 0, 0, 0) |
| 9 | *Commits and amendments are local to the run* | (5, 3, 0, 0, 0) | (5, 3, 0, 0, 0) |
| **Total** | | **(81, 13, 0, 0, 0)** | **(91, 13, 0, 0, 0)** |

Every `SHALL NOT` subset is identical between live and delta, in all ten
requirements, so no prohibition is added, dropped, or weakened: the capability's
`SHALL NOT` total stays 32 across all twenty requirements. No `MUST` appears on
either side. No `MAY` appears in the ten; the capability's two are in indices 10
and 19, which this change does not touch. The only `SHALL` differences are the two
restatements and the one merge recorded above.

### D7. Alternatives considered and rejected

- **Condense all ten in place, one delta each.** Rejected: at 536–3,360 characters
  the deletions needed to reach 500 would remove enumerated obligations — the six
  record fields, the eight fail-closed conditions, the nine checks, the stop list —
  which rule 3 forbids. Index 0 is the only in-place rewrite.
- **Move the enumerations into scenarios.** Rejected: a reader of the record
  requirement must see which fields the record carries; a scenario is evidence,
  not scope. No instance list is moved into a scenario in this change.
- **Delete the fail-closed list as restatement of the positive duties (a 640-body
  saving).** Rejected: each condition names a closed outcome the positive duty does
  not state, and rule 3 protects an enumerated obligation. The list is distributed
  to the fields it guards instead.
- **Keep the fail-closed lead once in a shared requirement and reference it from
  each field body.** Rejected: that is exactly the sibling-only antecedent the
  batch calibration forbids; each field body would be unreadable alone.
- **Merge the two candidate bodies (ancestor-committed and frozen).** Rejected:
  561 characters before framing and two acceptance routes with different proofs.
- **Split index 2's plan proof into `PLAN_PATH` and the comparison.** Rejected:
  one proof, one `SHALL`; splitting would state a field without its evidence.
- **Repair the live defects this batch read** (Observations). Rejected: the plan
  forbids a semantic change, and the defects predate this change.

### D8. The two inventories the plan's Scope names

The plan's Scope requires the coverage table to map "each handoff-record field and
each gate obligation". They are two cross-sections of the same ten tables.

**Handoff-record field inventory.** Every field the ten live requirements name, in
live order, with the locus that now carries it. A field that appears in two
requirements appears twice because two requirements state a duty about it.

| Field | Stated at | Locus |
|---|---|---|
| final `HEAD` | index 2 bullet 1; index 4 item 2 | A *The record is measured at one verified final `HEAD`* s1; A *The `source-manifest-at-head` check …* s1 |
| immutable accepted revision, tree, or `BASE_REV + DIFF_ID` identity | index 2 bullet 1 | A *The record is measured at one verified final `HEAD`* s1 |
| `implementation_paths` (explicit, non-empty) | index 2 bullet 2 | A *The implementation set is explicit and proved per path* s1 |
| per-path `path` | index 2 bullet 3; index 3 ¶4; index 4 item 2 | A *The implementation set …* s1; A *The release proof is per path and by content* s1; A *The `source-manifest-at-head` check …* s1 |
| mode | index 2 bullets 3–4; index 3 ¶4; index 4 items 2–3 | same three bodies |
| type | index 2 bullets 3–4; index 3 ¶4; index 4 items 2–3 | same three bodies |
| blob identity | index 2 bullets 3–4; index 3 ¶4; index 4 item 2 | same three bodies |
| intentional deletion (recorded) | index 2 bullets 3, 5; index 3 ¶4; index 4 item 2 | A *The implementation set …* s1; A *The implementation-path proof fails closed …* s1; A *The release proof …* s1; A *The `source-manifest-at-head` check …* s1 |
| `PLAN_PATH` | index 2 bullet 4 and ¶2 s1–s2; index 3 ¶2 s2 | A *The plan proof …* s1; A *The archiver dispatch …* s1–s2; A *The release auditor reads …* s2 |
| `PLAN_PATH: none` | index 2 ¶2 s1; index 3 ¶2 s2 | A *The archiver dispatch …* s1; A *The release auditor reads …* s2 |
| `ACCEPTED_PLAN` | index 2 ¶2 s1–s3; index 3 ¶2 s2 | A *The archiver dispatch …* s1, s3; A *The release auditor reads …* s2; A *The plan proof …* s2 |
| accepted plan tree entry (path, mode, type, blob) | index 2 bullet 4 and ¶3 s4 | A *The plan proof …* s1 |
| `git ls-tree HEAD -- <PLAN_PATH>` | index 2 bullet 4 | A *The plan proof …* s1 |
| tracked worktree status at the verified `HEAD` | index 2 bullet 5; index 3 ¶4; index 4 item 1 | A *The record is measured …* s1; A *The release proof …* s1; MODIFIED index 4 s1 |
| archive commit and its identity | index 2 bullet 6 | A *The record is measured …* s1 |
| accepted revision in `HEAD` lineage | index 4 item 2; index 2 fail-closed list | A *The `source-manifest-at-head` check …* s1; A *The record is measured …* s2 |
| recorded blob ids plus a diff identity at `BASE`, or a tree object | index 2 ¶4 s3 | A *A frozen uncommitted candidate …* s1 |
| `repair.owner` | index 6 ¶1 s1 | MODIFIED index 6 s1 |
| `resolve-slug-collision` | index 6 ¶1 s2 | MODIFIED index 6 s2 |
| `operator-decision` | index 6 ¶1 s3 | MODIFIED index 6 s3 |
| the nine audit check names | index 3 ¶2 s3 | A *The release audit reports exactly nine named checks* s1 |
| `status`, `checks`, `blockers`, `next_action` | index 3 ¶3 s1 | A *The audit report has exactly four keys …* s1 |
| `path`, `sha256` (manifest member) | index 5 ¶1 s4–s5 | A *Every manifest member declares a non-empty path and digest* s1 |
| `.opsx-run/` ignore entry | index 6 ¶2 item 1 | A *The hygiene writer repairs in phases* s1 |
| `.opsx-run/` as run-local state | index 4 item 5 | A *The `run-state-ignored` check …* s1 |

**Gate-obligation inventory.** Each obligation the ten requirements place on the
handoff, grouped by what it does, each with a locus.

| Gate obligation | Locus |
|---|---|
| *Blocks — the handoff is not ready* | |
| a change is not complete until the handoff verifies | MODIFIED index 0 s1–s2 |
| empty or omitted `implementation_paths` while source differs | A *The implementation-path proof fails closed …* s1 |
| an accepted path missing, uncommitted, or differing in mode, type, or blob | A *The implementation-path proof fails closed …* s1 |
| an unrecorded intentional deletion | A *The implementation-path proof fails closed …* s1 |
| an artifact-paths-only archive without a source record | A *The implementation-path proof fails closed …* s1 |
| an omitted `PLAN_PATH` | A *The archiver dispatch …* s2; A *The release auditor reads …* s2 |
| a named plan absent, differing, or with no accepted entry | A *The plan proof …* s2; A *The `plan-at-head` check …* s1 |
| an unclean tracked worktree at the verified `HEAD` | A *The record is measured …* s2 |
| a commit-accepted revision outside the `HEAD` lineage | A *The record is measured …* s2 |
| a worktree-only evidence manifest | MODIFIED index 5 s3 |
| a malformed manifest member | A *Every manifest member declares …* s1 |
| a post-archive content mismatch | A *A post-archive content mismatch …* s1–s2 |
| an archive with zero implementation paths while source is outside `HEAD` | MODIFIED index 7 s1 |
| a next-change slug, dependency, or artifact defect | A *The `next-change-readiness` check …* s1 |
| *Does not block* | |
| ancestor-committed accepted source | A *Ancestor-committed source …* s1 |
| a frozen candidate with a reproducible snapshot identity | A *A frozen uncommitted candidate …* s1 |
| a genuinely artifacts-only change expressly scoped | A *The implementation-path proof fails closed …* s1; A *The `archive-commit-implementation-paths` check …* s1 |
| a standalone run with no plan | A *The `plan-at-head` check …* s1 |
| a local branch with no upstream | A *The `local-only-delivery` check …* s1 |
| run state that is ignored or outside the repository | A *The `run-state-ignored` check …* s1 |
| an unauthored or already-active next change | A *The `next-change-readiness` check …* s1 |
| a repairable evidence blocker | A *The hygiene writer’s repair conduct is bounded* s1 |
| *Is recorded* | |
| the verified handoff result in the ledger and the final report | MODIFIED index 0 s3 |
| no `no open blockers` claim while the handoff is not ready | MODIFIED index 0 s3 |
| the operator waiver, verbatim | A *An operator waiver is recorded verbatim …* s1 |
| the orchestrator's own decisions | A *An orchestrator-owned change’s decisions are the orchestrator’s to record* s1 |
| the four-key audit report | A *The audit report has exactly four keys …* s1–s2 |
| dead evidence paths as unqualified | A *The `evidence-at-head` check …* s1 |
| the accepted and observed object ids on a freeze violation | A *A post-archive content mismatch …* s2 |
| what remains unqualified after a repair | A *The hygiene writer repairs in phases* s1 |

## Obligation coverage

Loci: `M sN` is sentence N of that requirement's MODIFIED body; `A "<name>" sN` is
sentence N of the named ADDED requirement. No row below points at a scenario as the
carrier of a clause, because no clause was demoted into one; scenario rows record
preservation only. Scenario preservation is proved separately in *Scenario
preservation*.

### Coverage: requirement 0 — *A change is not complete until the handoff is verified* (600 → 397, 2 scenarios)

| id | Live clause | Locus |
|---|---|---|
| C1 | the orchestrator SHALL verify the handoff after each change is archived and before dispatching any work for the next change | M s1 |
| C2 | it SHALL not mark the change complete or start the next change until the handoff is ready | M s2 |
| C3 | at `poc` and `phase` the handoff is the archiver's clean-`HEAD` record plus the orchestrator's verification of the exact revision | relocated to M of requirement 2 s1, verbatim |
| C4 | at `release` the handoff is a fresh, read-only `opsx-integration-auditor` report | relocated to M of requirement 3 s1 |
| C5 | the orchestrator SHALL include the verified handoff result in the run ledger and the final report | M s3 |
| C6 | it SHALL NOT report “no open blockers” while the handoff is not ready | M s3 |
| S1 | `Archived change with an uncommitted implementation does not advance` | kept byte-identically in M |
| S2 | `Handoff-ready change advances` | kept byte-identically in M |

8 rows: 6 clauses + 2 scenarios.

### Coverage: requirement 1 — *The contract covers the approved model-level standalone route* (1144 → 396, 4 scenarios)

| id | Live clause | Locus |
|---|---|---|
| C1 | the contract SHALL apply to a named plan and to a standalone change driven by a configured `opsx-orchestrator` invocation with `START_CHANGE`, or `CHANGE` with no plan | M s1 |
| C2 | a standalone change SHALL run the same stages and handoff, with no compiled manifest, no mandatory split, and no plan-at-`HEAD` requirement | M s2 |
| C3 | the model-level orchestrator SHALL be the only execution authority the contract names | A "The model-level orchestrator is the contract’s only execution authority" s1 |
| C4 | the contract SHALL NOT refer to a deterministic runtime or a separate conductor as an alternative route | A "The model-level orchestrator is the contract’s only execution authority" s2 |
| C5 | `opsx-plan`, `opsx-run`, `opsx-watch-plan`, and `/opsx-ship` are deleted | A "The model-level orchestrator is the contract’s only execution authority" s2 |
| C6 | no requirement SHALL ask for one of them in place of the orchestrator | A "The model-level orchestrator is the contract’s only execution authority" s2 |
| C7 | the effective tier SHALL resolve node override, then invocation value, then plan `acceptance`, then default `poc` | A "The effective acceptance tier resolves node, invocation, plan, then `poc`" s1 |
| C8 | a plan acceptance defaulting to `poc` SHALL NOT remove a mandatory gate | A "The effective acceptance tier resolves node, invocation, plan, then `poc`" s2 |
| C9 | no node override, invocation value, plan, tier, split, or operator convenience SHALL lower a mandatory or human gate | A "The effective acceptance tier resolves node, invocation, plan, then `poc`" s2 |
| S1 | `A standalone change uses the same handoff` | kept byte-identically in M |
| S2 | `Acceptance resolves node, then invocation, then plan, then poc` | kept byte-identically in M |
| S3 | `A lower tier never removes a mandatory gate` | kept byte-identically in M |
| S4 | `No retired route is offered as the standalone path` | kept byte-identically in M |

13 rows: 9 clauses + 4 scenarios.

### Coverage: requirement 2 — *`poc` and `phase` use the archiver clean-HEAD record* (3360 → 257, 7 scenarios)

| id | Live clause | Locus |
|---|---|---|
| C1 | at `poc` and `phase` there SHALL be no separate verification-only dispatch | M s1 |
| C2 | the archiver that made the archive commit SHALL return a clean-`HEAD` record | M s1 |
| C3 | the final `HEAD` and the immutable accepted revision, tree, or `BASE_REV + DIFF_ID` identity | A "The record is measured at one verified final `HEAD`" s1 |
| C4 | the explicit, non-empty `implementation_paths` set the archive carried | A "The implementation set is explicit and proved per path" s1 |
| C5 | for each accepted path, the accepted tree entry — path, mode, type, blob identity, or intentional deletion — compared with the same path at final `HEAD` | A "The implementation set is explicit and proved per path" s1 |
| C6 | the plan proof: the explicit `PLAN_PATH` and, for a named plan, its accepted tree entry compared with `git ls-tree HEAD -- <PLAN_PATH>` | A "The plan proof records and compares the accepted plan entry at `HEAD`" s1 |
| C7 | the tracked worktree status measured at that same verified final `HEAD` | A "The record is measured at one verified final `HEAD`" s1 |
| C8 | the archive commit and its identity | A "The record is measured at one verified final `HEAD`" s1 |
| C9 | the dispatch SHALL pass an explicit `PLAN_PATH`, or exactly `PLAN_PATH: none` for a genuinely standalone run | A "The archiver dispatch passes an explicit `PLAN_PATH` and `ACCEPTED_PLAN`" s1 |
| C10 | together with `ACCEPTED_PLAN` carrying the accepted plan tree entry or `none` | A "The archiver dispatch passes an explicit `PLAN_PATH` and `ACCEPTED_PLAN`" s1 |
| C11 | omitting `PLAN_PATH` SHALL block, and an absent field SHALL NOT be treated as standalone | A "The archiver dispatch passes an explicit `PLAN_PATH` and `ACCEPTED_PLAN`" s2 |
| C12 | a named plan absent at final `HEAD`, or differing in mode, type, or blob from `ACCEPTED_PLAN`, SHALL block | A "The plan proof records and compares the accepted plan entry at `HEAD`" s2 |
| C13 | the release auditor SHALL receive the same explicit `PLAN_PATH` and `ACCEPTED_PLAN` | A "The archiver dispatch passes an explicit `PLAN_PATH` and `ACCEPTED_PLAN`" s3 |
| C14 | the orchestrator SHALL verify the exact revision and the per-path content from the returned proof, not from a claim, existence, or ancestry | A "The orchestrator verifies the returned proof, not a claim" s1 |
| C15 | the accepted per-path proof SHALL be the reviewer’s, derived from the actual reviewed artifacts | A "The orchestrator verifies the returned proof, not a claim" s2 |
| C16 | the proof SHALL be bound to an immutable reviewed revision, tree, or diff identity | A "The orchestrator verifies the returned proof, not a claim" s2 |
| C17 | when a plan is named the proof SHALL include the plan’s accepted tree entry, and the archiver and auditor SHALL compare its mode, type, and blob at final `HEAD` | A "The plan proof records and compares the accepted plan entry at `HEAD`" s1 |
| C18 | a different blob is a content change, not a pass | A "The plan proof records and compares the accepted plan entry at `HEAD`" s1 |
| C19 | already-committed accepted source in an ancestor SHALL be allowed without an amend or a re-commit | A "Ancestor-committed source is accepted without a re-commit" s1 |
| C20 | the requirement is that final `HEAD` contains the reviewed entries and lineage, not that one commit object holds the bytes | A "Ancestor-committed source is accepted without a re-commit" s1 |
| C21 | the accepted paths SHALL still be listed and proved | A "Ancestor-committed source is accepted without a re-commit" s1 |
| C22 | a frozen uncommitted candidate SHALL be accepted through a reproducible per-path snapshot identity without a pre-commit | A "A frozen uncommitted candidate is accepted through its snapshot identity" s1 |
| C23 | any different revision or content SHALL be rejected | A "A frozen uncommitted candidate is accepted through its snapshot identity" s1 |
| C24 | fail closed when `implementation_paths` is omitted or empty while accepted source differs from the archive parent | A "The implementation-path proof fails closed on a source defect" s1 |
| C25 | fail closed when `PLAN_PATH` is omitted from a plan-level dispatch | A "The archiver dispatch passes an explicit `PLAN_PATH` and `ACCEPTED_PLAN`" s2 |
| C26 | fail closed when an accepted path is missing, uncommitted, or differs in mode, type, or blob | A "The implementation-path proof fails closed on a source defect" s1 |
| C27 | fail closed when an intentional deletion was not recorded | A "The implementation-path proof fails closed on a source defect" s1 |
| C28 | fail closed when the tracked worktree is not clean at the verified `HEAD` apart from explicitly allowed paths | A "The record is measured at one verified final `HEAD`" s2 |
| C29 | fail closed when a commit accepted revision is not in the final `HEAD` lineage | A "The record is measured at one verified final `HEAD`" s2 |
| C30 | fail closed when the named plan is absent, differs, or has no accepted entry | A "The plan proof records and compares the accepted plan entry at `HEAD`" s2 |
| C31 | fail closed when the archive names only artifact paths without an explicit source record, unless genuinely artifacts-only and expressly scoped | A "The implementation-path proof fails closed on a source defect" s1 |
| S1 | `Empty implementation record blocks` | kept byte-identically in M |
| S2 | `Committed ancestor is accepted` | kept byte-identically in M |
| S3 | `A path whose content changed blocks` | kept byte-identically in M |
| S4 | `A frozen uncommitted candidate is accepted without a pre-commit` | kept byte-identically in M |
| S5 | `A different revision or content is rejected` | kept byte-identically in M |
| S6 | `An unclean tracked tree at verified HEAD blocks` | kept byte-identically in M |
| S7 | `Artifacts-only change is expressly scoped` | kept byte-identically in M |

38 rows: 31 clauses + 7 scenarios.

### Coverage: requirement 3 — *`release` uses a fresh independent audit* (2108 → 290, 3 scenarios)

| id | Live clause | Locus |
|---|---|---|
| C1 | the orchestrator SHALL dispatch a fresh, read-only `opsx-integration-auditor` after archive | M s1 |
| C2 | the auditor SHALL be a different session from the writer, implementer, reviewer, and archiver | M s2 |
| C3 | the auditor SHALL not be spawned by them, and SHALL not edit, stage, commit, push, or archive | M s2 |
| C4 | the auditor SHALL independently read the accepted source, plan (when named), archive lineage, and qualification evidence at `HEAD` | A "The release auditor reads the accepted source and evidence at `HEAD`" s1 |
| C5 | the dispatch SHALL pass the same `PLAN_PATH` and `ACCEPTED_PLAN`; omission SHALL block; `PLAN_PATH: none` SHALL be the only standalone form | A "The release auditor reads the accepted source and evidence at `HEAD`" s2 |
| C6 | the auditor SHALL verify exactly nine named checks | A "The release audit reports exactly nine named checks" s1 |
| C7 | the auditor SHALL return exactly four top-level keys | A "The audit report has exactly four keys and no shadow verdict" s1 |
| C8 | `status` SHALL be derived from the checks and bound to the verified `HEAD` in each check’s evidence | A "The audit report has exactly four keys and no shadow verdict" s2 |
| C9 | there SHALL be no separate verdict field and no shadow verdict | A "The audit report has exactly four keys and no shadow verdict" s2 |
| C10 | the release proof SHALL be per path and by content, each accepted source path and the named plan compared by tree entry, or a recorded intentional deletion | A "The release proof is per path and by content" s1 |
| C11 | the tracked worktree status SHALL be measured at that same verified `HEAD` | A "The release proof is per path and by content" s1 |
| C12 | a different blob is a content change, not a pass, and ancestry alone never proves content | A "The release proof is per path and by content" s2 |
| C13 | required qualification artifacts SHALL be bound through the committed evidence manifest so `evidence-at-head` proves them at `HEAD` | A "Qualification evidence is bound through the committed manifest" s1 |
| C14 | a qualification claim with no manifest entry resolving at `HEAD` is unqualified, never passed | A "Qualification evidence is bound through the committed manifest" s1 |
| C15 | a content mismatch SHALL NOT be routed to a repair writer as a commit | A "A post-archive content mismatch is a freeze violation, not a repair" s1 |
| C16 | it is a post-archive freeze violation reported with the accepted and observed object ids, not a handoff repair | A "A post-archive content mismatch is a freeze violation, not a repair" s2 |
| C17 | only a new reviewed change may address it | A "A post-archive content mismatch is a freeze violation, not a repair" s2 |
| S1 | `Auditor is fresh and independent` | kept byte-identically in M |
| S2 | `Report has exactly four keys` | kept byte-identically in M |
| S3 | `Nine checks and no perf check` | kept byte-identically in M |

20 rows: 17 clauses + 3 scenarios.

### Coverage: requirement 4 — *The handoff verifies a reproducible HEAD* (1797 → 118, 10 scenarios)

| id | Live clause | Locus |
|---|---|---|
| C1 | item 1: the tracked worktree is clean except for explicitly allowed user-owned or ignored paths | M s1 |
| C2 | item 2: every accepted implementation path present at `HEAD` with its accepted per-path tree entry, or a recorded intentional deletion | A "The `source-manifest-at-head` check proves each accepted path at `HEAD`" s1 |
| C3 | item 2: when the accepted identity is a commit, the accepted revision is in `HEAD`’s lineage | A "The `source-manifest-at-head` check proves each accepted path at `HEAD`" s1 |
| C4 | item 2: path existence or ancestry alone is never proof | A "The `source-manifest-at-head` check proves each accepted path at `HEAD`" s1 |
| C5 | item 3: the plan the next change will read is present at `HEAD` with the accepted plan tree entry when a plan is named | A "The `plan-at-head` check proves the named plan at `HEAD`" s1 |
| C6 | item 3: a plan whose mode, type, or blob differs from the accepted proof blocks | A "The `plan-at-head` check proves the named plan at `HEAD`" s1 |
| C7 | item 3: a standalone run has no plan-at-`HEAD` requirement | A "The `plan-at-head` check proves the named plan at `HEAD`" s1 |
| C8 | item 4: the archive lineage contains the explicit accepted implementation paths, or a genuine artifacts-only change is expressly scoped | A "The `archive-commit-implementation-paths` check proves the source record" s1 |
| C9 | item 5: run-local state such as `.opsx-run/` is ignored or outside the repository | A "The `run-state-ignored` check keeps run state out of `HEAD`" s1 |
| C10 | item 6: committed evidence manifests resolve at `HEAD` | A "The `evidence-at-head` check resolves committed evidence at `HEAD`" s1 |
| C11 | item 6: dead paths are reported as unqualified evidence | A "The `evidence-at-head` check resolves committed evidence at `HEAD`" s1 |
| C12 | item 7: the next change’s slug is free, already holds that same planned change, or carries only an archived directory | A "The `next-change-readiness` check admits an unauthored or active next change" s1 |
| C13 | item 7: every dependency of the next change is archived or recorded as an accepted deferral | A "The `next-change-readiness` check admits an unauthored or active next change" s1 |
| C14 | item 7: the next change’s own artifacts are not required at `HEAD` | A "The `next-change-readiness` check admits an unauthored or active next change" s1 |
| C15 | item 8: delivery is local, committed on the local branch and contained in `HEAD`, with an existing upstream informational only | A "The `local-only-delivery` check requires no remote" s1 |
| C16 | item 9: a fresh checkout can run the focused checks and `openspec validate --all --strict`, or the audit records exactly why that check is unqualified | A "The `fresh-checkout-checks` check runs on a fresh checkout" s1 |
| C17 | the audit SHALL NOT require a remote branch, a configured upstream, a push, or a pull request | A "The `local-only-delivery` check requires no remote" s1 |
| C18 | a named plan absent from final `HEAD` SHALL block | A "The `plan-at-head` check proves the named plan at `HEAD`" s1 |
| C19 | a standalone run SHALL never fall back to a different plan | A "The `plan-at-head` check proves the named plan at `HEAD`" s1 |
| S1 | `An unauthored next change is still handoff-ready` | kept byte-identically in M |
| S2 | `The planned next change is already active` | kept byte-identically in M |
| S3 | `Local branch without an upstream is handoff-ready` | kept byte-identically in M |
| S4 | `A plan-level dispatch omitting PLAN_PATH blocks` | kept byte-identically in M |
| S5 | `Explicit PLAN_PATH none is standalone` | kept byte-identically in M |
| S6 | `A named plan missing at HEAD blocks` | kept byte-identically in M |
| S7 | `A named plan's content differs at HEAD` | kept byte-identically in M |
| S8 | `A standalone run has no plan-at-HEAD requirement` | kept byte-identically in M |
| S9 | `Source content and lineage verify at HEAD` | kept byte-identically in M |
| S10 | `Dead evidence paths are unqualified` | kept byte-identically in M |

29 rows: 19 clauses + 10 scenarios.

### Coverage: requirement 5 — *Evidence manifests are read from HEAD* (588 → 283, 3 scenarios)

| id | Live clause | Locus |
|---|---|---|
| C1 | the manifest SHALL be read from `HEAD`, never from the worktree | M s1 |
| C2 | a committed manifest whose worktree copy is missing SHALL still be read from `HEAD` | M s2 |
| C3 | a worktree-only manifest SHALL be blocked with a scoped repair to commit it, never a pass | M s3 |
| C4 | every indexed member SHALL declare a non-empty string `path` and a non-empty string `sha256` | A "Every manifest member declares a non-empty path and digest" s1 |
| C5 | a missing key, empty string, `null`, or non-string value SHALL be malformed and SHALL never pass | A "Every manifest member declares a non-empty path and digest" s1 |
| C6 | a malformed or unreadable manifest SHALL be a check result, never a crash and never a silent pass | A "Every manifest member declares a non-empty path and digest" s2 |
| S1 | `An unreadable manifest fails without crashing` | kept byte-identically in M |
| S2 | `A worktree-only manifest is blocked` | kept byte-identically in M |
| S3 | `No manifest at all passes` | kept byte-identically in M |

9 rows: 6 clauses + 3 scenarios.

### Coverage: requirement 6 — *Handoff repair is scoped and re-audited at release* (1065 → 451, 3 scenarios)

| id | Live clause | Locus |
|---|---|---|
| C1 | blockers SHALL be split by `repair.owner` and `opsx-repo-hygiene` dispatched only with the repository repairs whose owner it is | M s1 |
| C2 | a plan-reachable `resolve-slug-collision` blocker SHALL be resolved at plan level, with no start or authoring of the colliding change and no repository mutation | M s2 |
| C3 | an out-of-plan occupant SHALL be an `operator-decision` stop | M s3 |
| C4 | phase 1, safe baseline: commit the accepted implementation files, the plan, and the `.opsx-run/` ignore entry | A "The hygiene writer repairs in phases" s1 |
| C5 | phase 2, evidence: add or supersede evidence, update manifests and checksums, record what remains unqualified | A "The hygiene writer repairs in phases" s1 |
| C6 | a repairable evidence blocker SHALL NOT prevent the safe-baseline commit | A "The hygiene writer’s repair conduct is bounded" s1 |
| C7 | the writer SHALL stage explicit pathspecs | A "The hygiene writer’s repair conduct is bounded" s2 |
| C8 | the writer SHALL refuse to invent scope | A "The hygiene writer’s repair conduct is bounded" s2 |
| C9 | the writer SHALL preserve historical originals byte-for-byte | A "The hygiene writer’s repair conduct is bounded" s2 |
| C10 | the writer SHALL never change product behavior | A "The hygiene writer’s repair conduct is bounded" s2 |
| C11 | the writer SHALL amend only a commit it created in the current round while that commit is still `HEAD` | A "The hygiene writer’s repair conduct is bounded" s2 |
| C12 | a fresh audit SHALL follow the repair | A "A fresh audit follows every hygiene repair" s1 |
| S1 | `Baseline commits while evidence remains blocked` | kept byte-identically in M |
| S2 | `A missing artifact is not claimed verified` | kept byte-identically in M |
| S3 | `The writer refuses to invent scope` | kept byte-identically in M |

15 rows: 12 clauses + 3 scenarios.

### Coverage: requirement 7 — *Archive-only completion blocks the next change* (651 → 236, 2 scenarios)

| id | Live clause | Locus |
|---|---|---|
| C1 | an archive commit whose implementation-path set is zero while accepted source remains outside `HEAD` SHALL not be handoff-ready | M s1 |
| C2 | the orchestrator SHALL treat the run as archived but not delivered | M s1 |
| C3 | the orchestrator SHALL stop before the next change | M s1 |
| C4 | an operator waiver to archive without committing source SHALL be recorded verbatim | A "An operator waiver is recorded verbatim and converts nothing" s1 |
| C5 | the waiver SHALL NOT become a claim that the implementation is delivered or that the next change may start | A "An operator waiver is recorded verbatim and converts nothing" s1 |
| C6 | the next change starts only after new authority to commit and a fresh handoff verification | A "An operator waiver is recorded verbatim and converts nothing" s2 |
| C7 | post-archive work SHALL not silently rewrite accepted or prior source | A "Post-archive work never silently rewrites accepted source" s1 |
| C8 | a correction is a new commit | A "Post-archive work never silently rewrites accepted source" s1 |
| S1 | `Operator restricts the archive to archive/spec paths` | kept byte-identically in M |
| S2 | `Artifacts-only archive is valid` | kept byte-identically in M |

10 rows: 8 clauses + 2 scenarios.

### Coverage: requirement 8 — *Orchestrator-owned changes continue autonomously* (887 → 331, 2 scenarios)

| id | Live clause | Locus |
|---|---|---|
| C1 | the orchestrator SHALL drive every change outside the resolved human-gate set end-to-end without asking for internal repository, evidence, commit, or intake decisions | M s1 |
| C2 | it SHALL decide and record authoring or amending the change’s artifacts | A "An orchestrator-owned change’s decisions are the orchestrator’s to record" s1 |
| C3 | it SHALL decide and record implementation and each scoped fix | A "An orchestrator-owned change’s decisions are the orchestrator’s to record" s1 |
| C4 | it SHALL decide and record evidence retention and repair disposition | A "An orchestrator-owned change’s decisions are the orchestrator’s to record" s1 |
| C5 | it SHALL decide and record commit boundaries, including local amendments of its own commits | A "An orchestrator-owned change’s decisions are the orchestrator’s to record" s1 |
| C6 | it SHALL decide and record whether the next change’s authoring may start | A "An orchestrator-owned change’s decisions are the orchestrator’s to record" s1 |
| C7 | it SHALL NOT ask a question whose answer the plan, the artifacts, the audit, or the tier already determines | M s2 |
| C8 | it SHALL stop only for a human gate, an unmet dependency, a plan/artifact contradiction, a safety or credential exposure, a handoff blocker with no scoped repair, or another human-only decision | A "The orchestrator stops only for a human-only decision" s1 |
| S1 | `Internal repair does not become a question` | kept byte-identically in M |
| S2 | `Changes one through three need no internal intake` | kept byte-identically in M |

10 rows: 8 clauses + 2 scenarios.

### Coverage: requirement 9 — *Commits and amendments are local to the run* (536 → 327, 2 scenarios)

| id | Live clause | Locus |
|---|---|---|
| C1 | the orchestrator SHALL exercise commit authority through its archiver and hygiene workers | M s1 |
| C2 | it SHALL ensure local commits contain the accepted archive scope and handoff repairs | M s1 |
| C3 | the orchestrator and its workers SHALL NOT push, create a remote branch, open a pull request, merge a pull request, or require a remote upstream | M s2 |
| C4 | they SHALL NOT rewrite commits they do not own | A "Amending is limited to the worker’s own current-round commit" s1 |
| C5 | they SHALL NOT amend a commit that has descendants | A "Amending is limited to the worker’s own current-round commit" s1 |
| C6 | amending is limited to a commit created by the same worker in the current round while that commit is still `HEAD` | A "Amending is limited to the worker’s own current-round commit" s1 |
| S1 | `Local commit needs no upstream` | kept byte-identically in M |
| S2 | `The orchestrator does not amend another worker’s commit` | kept byte-identically in M |

8 rows: 6 clauses + 2 scenarios.

Row counts, so the tables can be checked rather than trusted: requirement 0 has 8
rows (6 + 2), requirement 1 has 13 (9 + 4), requirement 2 has 38 (31 + 7),
requirement 3 has 20 (17 + 3), requirement 4 has 29 (19 + 10), requirement 5 has 9
(6 + 3), requirement 6 has 15 (12 + 3), requirement 7 has 10 (8 + 2), requirement 8
has 10 (8 + 2), and requirement 9 has 8 (6 + 2). The total is **160 rows**, of which
**122 are live clauses** and **38 are the scenarios of the ten rewritten
requirements**. The eight companion-owned requirements and the two under-limit
requirements have no table: their 31 scenarios are not in the delta and are proved
absent by task 4.2.

## Scenario preservation

Every `#### Scenario:` block that belongs to the ten rewritten requirements is
present in the delta file with a byte-identical block, line wrapping included
(verified by task 4.2 and by the CLI's `MODIFIED` scenario-loss ERROR). "Byte
identical" here means the block from its `#### Scenario:` header through its last
bullet line, compared after stripping the trailing blank lines the file format puts
between blocks; 38 of 38 compare equal on that basis.

| Requirement | Existing scenarios | Present verbatim |
|---|---|---|
| *A change is not complete until the handoff is verified* | `Archived change with an uncommitted implementation does not advance`; `Handoff-ready change advances` | 2 / 2 yes |
| *The contract covers the approved model-level standalone route* | `A standalone change uses the same handoff`; `Acceptance resolves node, then invocation, then plan, then poc`; `A lower tier never removes a mandatory gate`; `No retired route is offered as the standalone path` | 4 / 4 yes |
| *`poc` and `phase` use the archiver clean-HEAD record* | `Empty implementation record blocks`; `Committed ancestor is accepted`; `A path whose content changed blocks`; `A frozen uncommitted candidate is accepted without a pre-commit`; `A different revision or content is rejected`; `An unclean tracked tree at verified HEAD blocks`; `Artifacts-only change is expressly scoped` | 7 / 7 yes |
| *`release` uses a fresh independent audit* | `Auditor is fresh and independent`; `Report has exactly four keys`; `Nine checks and no perf check` | 3 / 3 yes |
| *The handoff verifies a reproducible HEAD* | `An unauthored next change is still handoff-ready`; `The planned next change is already active`; `Local branch without an upstream is handoff-ready`; `A plan-level dispatch omitting PLAN_PATH blocks`; `Explicit PLAN_PATH none is standalone`; `A named plan missing at HEAD blocks`; `A named plan's content differs at HEAD`; `A standalone run has no plan-at-HEAD requirement`; `Source content and lineage verify at HEAD`; `Dead evidence paths are unqualified` | 10 / 10 yes |
| *Evidence manifests are read from HEAD* | `An unreadable manifest fails without crashing`; `A worktree-only manifest is blocked`; `No manifest at all passes` | 3 / 3 yes |
| *Handoff repair is scoped and re-audited at release* | `Baseline commits while evidence remains blocked`; `A missing artifact is not claimed verified`; `The writer refuses to invent scope` | 3 / 3 yes |
| *Archive-only completion blocks the next change* | `Operator restricts the archive to archive/spec paths`; `Artifacts-only archive is valid` | 2 / 2 yes |
| *Orchestrator-owned changes continue autonomously* | `Internal repair does not become a question`; `Changes one through three need no internal intake` | 2 / 2 yes |
| *Commits and amendments are local to the run* | `Local commit needs no upstream`; `The orchestrator does not amend another worker’s commit` | 2 / 2 yes |

Totals: 69 live scenario blocks in the capability, 38 belonging to the ten
rewritten requirements and preserved byte-identically, 31 belonging to the eight
companion-owned and two under-limit requirements and absent from the delta, 33
added (one per ADDED requirement), 71 in the delta file. No live scenario is
altered, renamed, or dropped, and no delta scenario name repeats another.

## Cross-capability consistency

This batch must not contradict the capabilities earlier batches already rewrote,
and it must not assume the wording of the one that has not been rewritten.

- **`adaptive-plan-splitting` (batch 3).** Its *Split authorizations are exact,
  model-level named replacements* requires "an obligation map assigning every
  parent obligation to exactly one child; a non-empty aggregate exit that proves
  the parent's original success parameters after all children archive". This
  change's *The archiver dispatch passes an explicit `PLAN_PATH` and
  `ACCEPTED_PLAN`* and *A change is not complete until the handoff is verified*
  neither add nor relax a split rule: the split gate is index 7's operator authority
  and index 8's autonomy, both untouched in substance. Its *A validator pass is not
  authority over obligation completeness* and *The materializer is the sole
  executor of a split* are about split authority, not handoff readiness, and no
  body here makes a validator pass or an audit pass into split authority. Its
  *Splitting is optional and orthogonal-only* ("There SHALL be no mandatory split
  threshold") agrees with this change's index-1 MODIFIED body, which keeps `no
  mandatory split` for the standalone route.
- **`archive-commit-hygiene` (batch 4).** Its *Plan-level archive runs require an
  implementation scope* requires the orchestrator to "pass the explicit
  implementation file set in the archive scope" and its *The archiver fails closed
  on an archive-only scope with pending source* requires blocked JSON naming "the
  missing implementation scope and the pending source paths". This change's
  *The implementation set is explicit and proved per path* and *The
  implementation-path proof fails closed on a source defect* are the receiving
  half of that contract: the archive carries the set, and the clean-`HEAD` record
  proves it. Its *An archive-only commit is not completion* is index 7's subject
  and still reads "SHALL treat an archive commit whose `implementation_paths` is
  zero … as not handoff-ready" — the same polarity this change's index-7 MODIFIED
  body keeps. Its *The dated archive directory is staged and committed with the
  archive commit* governs how this change lands; this delta names no archive path,
  no staging command, and no commit scope, and task 9.1 leaves the post-archive
  proof to the archiver under those rules.
- **`plan-authoring-guidance` (batch 8).** Its *Plan acceptance defaults to poc and
  a node may override its tier* states "Plan acceptance SHALL default to `poc`. A
  `### Change:` node MAY declare an optional `**Acceptance:**` override … and the
  override SHALL NOT lower a mandatory gate." This change's *The effective
  acceptance tier resolves node, invocation, plan, then `poc`* adds the invocation
  leg the live `plan-handoff-gate` text already states and keeps the same default
  and the same floor; the two are consistent, and this change does not restate the
  authoring rule. Its *The reference documents per-node tiers and stage parity*
  says "`poc` and `phase` run the same stages and archive handoff" — the same claim
  this change's index-1 MODIFIED body makes for the standalone route. Its *The
  reference names the required plan section set* and *The validator requires the
  documented plan section set* are about the plan document, not the handoff, and no
  body here states a plan-document rule.
- **`reviewer-corrective-handoff` is not yet rewritten and is not assumed.** The
  live index-8 and index-9 bodies name no reviewer-returned field; index 3's
  `status`/`checks`/`blockers`/`next_action` keys are the auditor's, not the
  reviewer's. Nothing in this delta anticipates that capability's future wording.
- **This capability's own untouched requirements.** Index 10 (*Review convergence
  is fix while narrowing*) owns the fix-round rule, index 13 (*Human gates are
  resolved and enforced*) owns the gate set and its fail-closed resolution, and
  index 14 (*Bookkeeping is bounded and six fields per row*) owns the six ledger
  fields. This change's index-8 body says "not in the resolved human-gate set" and
  "decide and record", and index 0 says "include the verified handoff result in the
  run ledger and the final report": each defers to those requirements and restates
  none of their rules.

No quoted clause of those capabilities or requirements is contradicted by any body
in this change, and no body in this change adds a rule they would have to honour
differently.

## Observations recorded while authoring

- **Index 0's third and fourth clauses are summaries of indices 2 and 3.** The live
  text states the `poc`/`phase` handoff composition in both index 0 and index 2,
  and the `release` composition in both index 0 and index 3. Index 0 cannot reach
  500 characters while carrying both summaries, so they are relocated to the two
  requirements that own the tiers (D3 item 1). This is a relocation, not a
  deletion: both texts are in this delta, and index 0's four other clauses stay.
- **The live index-2 fail-closed list repeats its own field duties in negative
  form.** It is preserved, distributed to the fields it guards, rather than
  deduplicated (D7). A reader of this change who expects "one fail-closed
  requirement" will instead find each condition beside the field whose absence
  triggers it, which is the calibration's preferred shape.
- **`SHALL not` and `SHALL NOT` both appear in the live text** (index 0 `It SHALL
  not mark`, index 3 `SHALL not be spawned`, index 7 `SHALL not be handoff-ready`,
  index 9 `SHALL not silently rewrite`). The case is preserved verbatim rather than
  normalised, so the modal counts are comparable and a case change is not mistaken
  for a force change.
- **Index 4's nine numbered items are the same nine checks index 3 names.** The
  live text lists check names in index 3 and check content in index 4, in the same
  order. Both are preserved: index 3 is the auditor's report contract, index 4 is
  the handoff's verification content. The duplication is the live text's, and
  deleting either would drop a live clause.
- **Index 2 says `a commit accepted revision`** — a typographical defect in the
  live text ("a commit-accepted revision"). Preserved verbatim in *The record is
  measured at one verified final `HEAD`* s2; the plan's Explicit Non-Goals reserve
  unrelated repairs to separate changes.
- **Index 6 mixes three subjects in one paragraph** — owner routing, the plan-level
  collision rule, and the out-of-plan stop. The MODIFIED body keeps all three
  because they are one routing contract evaluated in one pass over the blocker list,
  and it measures 451 characters. A further split would separate a blocker class
  from the disposition that class receives.
- **Index 8's `at least` is a floor, not a cap.** The live list is introduced by
  `SHALL decide and record at least:`, and the delta keeps `at least`, so the five
  items are a minimum set. Dropping it would have made the list exhaustive and
  narrowed orchestrator autonomy.
- **The plan's framing of this node as "the first ten" is exact.** The ten
  over-length indices this change owns are 0–9 inclusive, contiguous, and the
  companion's eight are 10–15, 17 and 19. Indices 16 (203) and 18 (498) are below
  the limit and are not rewritten by either change — a fact worth stating because a
  "first ten" framing could otherwise be read as "the ten smallest" or "the ten
  longest"; it is neither, and the index list is in proposal.md and task 2.
- **The capability has a machine-checked mention budget.**
  `tests/adapters/test_retired_ship_surfaces.py::test_plan_handoff_gate_keeps_its_two_route_exclusions`
  asserts that the merged spec mentions `opsx-ship` exactly twice — once in the
  `## Purpose`, once in the index-1 prohibition — unless the retired
  `it routes no work to `/opsx-ship`` clause is present. The live text is at two, and
  this delta keeps it at two: the prohibition's single mention stays in
  A *The model-level orchestrator is the contract’s only execution authority*, and the
  new scenario for that requirement names no retired executable, so a third mention
  is not introduced. Task 9.1 re-runs that test after archive.
- **Index 2's 3,360 characters is not the corpus maximum.** After batch 8 archived,
  `reviewer-corrective-handoff` index 0 exceeds it; this change claims only that
  index 2 is the longest body it rewrites.

## Series allocation (batch 9 of 12)

Batch 9, Phase 4 (authoring guidance and the handoff gate), the first of the two
changes in that phase. It is the only change in the series with a dependency:
`condense-plan-handoff-gate-specs-second` depends on this one, and its coverage
table must confirm that the two delta sets together account for every clause of the
original eighteen. This change therefore names its own boundary explicitly: indices
0–9 here, 10–15, 17 and 19 there, 16 and 18 nowhere. The series archives before
`adopt-openspec-2-compatibility`, per the plan's ordering constraint.

## Authoring-time verification record

All commands run from the repository root at `4d94cba`.

| Check | Command | Result |
|---|---|---|
| Corpus baseline | `openspec validate --all --strict --json` (aggregated) | 37 length findings, 3 capabilities, 1 placeholder, 26 passed / 3 failed / 29 items |
| Capability findings | `openspec validate plan-handoff-gate --type spec --json` | 18 × `very long` at `requirements[0]`–`[15]`, `[17]`, `[19]`, 0 placeholder |
| Live bodies | extraction above | `600 1144 3360 2108 1797 588 1065 651 887 536`, total 12,736; indices 16/18 = 203/498 |
| Delta bodies | task 4.1 script | 43 bodies, sum 12,651, longest 469, every MODIFIED shorter than live, every body has `SHALL`/`MUST` and ≥1 scenario, 0 fenced blocks |
| Scenario preservation | task 4.2 script | live 69, delta 71, preserved 38, altered 0, missing 31 (all in the eight companion-owned and two under-limit requirements), added 33, no duplicate names |
| Coverage | task 4.3 script | 160 rows = 122 clauses + 38 scenarios; per requirement 8/13/38/20/29/9/15/10/10/8; 0 loci naming a missing requirement or sentence |
| Modals | task 4.4 script | live (81, 13, 0, 0, 0), delta (91, 13, 0, 0, 0); differences itemised in D6 |
| Delta count | `openspec show … --deltas-only` | deltaCount 43, 10 MODIFIED + 33 ADDED |
| Change strict | `openspec validate condense-plan-handoff-gate-specs-first --strict` | exit 0 |
| Tests | `python3 -m unittest discover -t . -s tests` | exit 0 |
| Generator drift | `python3 scripts/generate-phase-agents.py --check` | exit 0, 8 files up to date |
