# Design: condense-reviewer-corrective-handoff-specs

## Context

Finding F1 of `reconcile-agent-first-documentation-and-verify-execution` records
that `openspec validate --all --strict` fails across pre-existing specs after the
CLI moved from 1.9.0 to 2.3.0, with `openspec/specs/` untouched, and defers the
repair to a follow-up series. Batches 1–11 established the procedure this change
follows: `condense-single-long-requirement-specs` (1) the length gate,
`condense-adapter-model-configuration-specs` (2) the coverage-table form,
`condense-adaptive-plan-splitting-specs` (3) the split discipline after review,
`condense-archive-commit-hygiene-specs` (4) the compression record,
`condense-authoring-contract-specs` (5) the multi-capability batch,
`condense-adapter-and-installer-specs` (6) the arity-driven split record,
`condense-phase-agent-generation-specs` (7) the per-file inventory,
`condense-plan-authoring-guidance-specs` (8) the over-fragmentation review and the
re-measurement discipline, `condense-plan-handoff-gate-specs-first` (9) and
`condense-plan-handoff-gate-specs-second` (10) the two-change capability and the
closure-record tables, and `condense-plan-run-observability-specs` (11) the last
placeholder `Purpose`. This change is batch 12 of 12 and the last one: it carries
the corpus' final findings, and its post-archive task is the series exit gate.

Facts established while authoring this change at
`34025125335776e444377b79860325aff13913e6`, all reproduced by the commands
recorded under *Authoring-time verification record* below and by the combined
script in `tasks.md` section 5:

- **The CLI is 2.3.0**, the version that made requirement length a strict-mode
  failure, and the threshold is a constant (`500`), not project configuration.
- **At authoring start the capability carried all 10 of the corpus' remaining
  length findings and no placeholder.** `openspec validate
  reviewer-corrective-handoff --type spec --json` reports `Requirement text is
  very long` at `requirements[0]` through `requirements[9]` — ten of ten — and no
  other issue, so no `openspec/specs/` edit belongs to this change.
- **This change owns those ten indices and nothing else in the capability.**
  Every requirement in it is one of them; there is no untouched requirement to
  exclude, which is the difference between this batch and batches 1–11.
- **The ten live bodies, measured with the validator's own extraction:**
  `3569 846 1287 758 1537 1692 2261 1474 1027 979` — 15,430 characters in total,
  1.52× to 7.14× the limit. The smallest, index 3 at 758, still states a
  three-term result domain, a conditional blocking obligation, and a
  single-record contract, so no requirement condenses in place (D3).
- **The extraction basis.** "Requirement text" is the prose after
  `### Requirement: <name>` up to the first `#{1,6}` header, with blank lines and
  `**X**:`-style lines skipped, each remaining line trimmed and joined with `\n`,
  so **each line break counts as one character**. Wrapping is therefore part of
  the measured length. Every length in this document is that extraction's answer,
  and it reproduces the CLI's own reading: ten bodies over 500 at the ten reported
  indices.
- **No body in this change contains a fenced code block**, so no fence line is
  included in any count and the fence-inclusive and fence-exclusive sums coincide
  here.
- **A delta is one requirement, not one capability section**, so this change's
  delta count is its MODIFIED+ADDED requirement count: 65.
- **A MODIFIED block that drops a scenario the main spec still has is an ERROR**,
  and a MODIFIED body over 500 characters is only warned about when it is
  *longer* than the live body. Neither check would catch a 470-character body that
  lost a clause, so this change measures both properties itself.
- **The corpus baseline at `34025125`, before this change's directory existed:**
  `openspec validate --all --strict --json` reports **10** requirement-length
  findings in **1** capability (`reviewer-corrective-handoff`), **0**
  placeholder-`Purpose` findings, `28 passed` and `1 failed` out of 29 items. With
  this change's delta present the same command reports 30 items with `29 passed`
  and `1 failed`; the only movement is this change's own item, and the corpus
  failure count is 1 until this change archives.
- **Scenario inventory:** 54 `#### Scenario:` blocks in the capability, held by
  the ten rewritten requirements as 10 + 3 + 5 + 3 + 4 + 6 + 8 + 4 + 5 + 6. All
  54 stay in their MODIFIED block, byte-identically; 55 new scenarios accompany
  the 55 ADDED requirements.
- **Size shape:** 15,430 live characters become 15,509 delta characters across 65
  bodies (238.60 per body, longest 484): 3,045 in the ten MODIFIED blocks and
  12,464 in the 55 ADDED blocks (226.6 per ADDED body). The 79-character net
  *increase* is measured under the CLI's own extraction; the per-requirement sums
  are in D5 and the disposition table.
- **The fields and paths this change writes about already exist in the live
  text:** `fix_prompt`, `CHANGE`, `FINDINGS`, `CORRECTIVE GUIDANCE`, `VERIFY`,
  `findings`, `out_of_scope[]`, `coverage[]`, `field_inventory[]`,
  `FIELD_INVENTORY`, `LATEST_FIX_PROMPT`, `PRIOR_FINDINGS`, `REVIEWED_REVISION`,
  `blocker_id`, `severity`, `severity_before`, `severity_now`, `locus`,
  `statement`, `introduced_by_diff`, `adjacent_scope`, `classification`, `state`,
  `closure_evidence`, `superseded_by`, `blocking_count`, `scope`, `result`,
  `evidence`, `note`, `core/phase-agents/review.md`,
  `core/phase-agents/reviewer.md`, and `scripts/generate-phase-agents.py`. This
  change introduces no new path, field, environment variable, or wire value (D8,
  `FIELD_INVENTORY`).

### Acceptance surface enumerated before writing

This change is prose, so its acceptance surface is the shape of the delta and the
obligations it must preserve, not a runtime contract. The enumeration, with the
case that would fail it:

| Surface | Cases | Where it is checked |
|---|---|---|
| CLI diagnostics | a body over 500 characters; a body without `SHALL`/`MUST`; a requirement without a scenario; a MODIFIED block that loses a scenario; a delta whose capability does not exist; a delta block with no operation | tasks 5.1, 6.1, 6.2 |
| Scope and registry | the capability exists; the ten owned indices are the whole capability; the delta addresses each of the ten; no eleventh live index is touched; no new capability is declared | tasks 1.2, 5.1, 8.1 |
| Cache invariants | not applicable — no runtime, no cache, no key composition, no invalidation, no single-flight, and no subprocess in a spec delta | recorded here as not applicable |
| Parity | `SHALL`/`SHALL NOT`/`MAY` profile per requirement; the three closure surfaces (index 7's `prior_blockers[]`, index 1's reviewer closure duty, index 6's prior-finding status); the two coverage surfaces (index 3's report, index 9's `coverage[]` entries); carry-forward fields against `plan-handoff-gate` | tasks 5.1 (modals), D6, D7, *Cross-capability consistency* |
| Guards (unowned surface) | authentication, authorization, tenant, limit: not applicable — a spec delta has no principal, tenant, or quota; the only guards are the untouched-path list of task 8.1 | task 8.1 |
| Preserved-scope guards | `opsx-change-writer`, `opsx-implementer`, `poc`/`phase`/`release` severities, `path[:symbol]`, repository-root-relative loci | D2, D6, `Obligation coverage` |

## Goals / Non-Goals

**Goals:**

- Make the ten over-length requirement bodies readable to 2.3.0 at ≤500 characters
  each, with no obligation, enumerated item, named field, scope qualifier, or
  scenario lost.
- Prove clause by clause that every obligation survives across the ten rewritten
  requirements and the 55 requirements split out of them, including the plan's
  three named groups: finding-classification rules, closure-evidence obligations,
  and round-budget rules.
- Leave the ownership boundary exact (ten indices addressed, all ten of the
  capability) and no other capability's text touched.
- Take the corpus gate to zero failures, and leave that proof to the post-archive
  task rather than claiming it before the deltas merge.

**Non-Goals:**

- Editing `openspec/specs/` at all. The capability's `## Purpose` is written
  prose, not the archive placeholder, so there is nothing to repair there.
- Changing review semantics, finding classification, or the convergence policy.
  The plan puts all three out of scope.
- Re-litigating what the requirements say. Where a clause is verbose but sound, it
  is preserved rather than clarified (D4, D9).
- Repairing the live defects this batch reads (Observations). The plan's Explicit
  Non-Goals reserve unrelated repairs to separate changes, and rule 4 forbids a
  semantic change.

## Decisions

### D1. Condense first; split only at a behaviour boundary

Per requirement, in this order (the plan's Rewrite Discipline rules 1 and 2):

1. **Condense.** Delete restatement, duplicated rationale, and words carrying no
   obligation. Every enumerated obligation stays in requirement prose: the four
   handoff sections and their contents, the four `FINDINGS` elements per finding,
   the two classification fields and the three-step precedence, the six structured
   entry fields, the three prohibited locus forms, the five matrix case classes,
   the three coverage results, the six inventory row values, the four row
   adjudication states with their tier severities, the eight carry-forward record
   fields, the seven artifacts the first review reads, the six closure-record
   fields, and every `SHALL NOT`.
2. **Split.** If the condensed form still exceeds 500 characters because it states
   two or more independent behaviours, split at the behaviour boundary: the
   MODIFIED requirement keeps its original name, its first behaviour, and **all**
   of its existing scenarios; each additional behaviour becomes an ADDED
   requirement with its own name and one new scenario.

Applied here, no requirement condenses under the limit without a split. The
boundaries chosen, and why each is a behaviour rather than a paragraph:

| Requirement (live index) | Behaviour kept in MODIFIED | Behaviours split out |
|---|---|---|
| *Failed reviews produce a self-contained corrective handoff* (0) | the handoff's existence, its four labeled sections, and the empty-only-on-pass rule | thirteen: section duties; failing-case proof; the reviewer's own inspection; deferral disclosure; deferral non-waiver; classification and precedence; handoff admission; out-of-scope routing; the structured array; the stable identity; locus grammar; array presence; the prose handoff's precedence |
| *Retry implementers execute the reviewer corrective handoff* (1) | the retry implementer's highest-priority scope duty | three: the blocked-result rule; root-cause correction with recurrence reassessment; the reviewer's closure verification |
| *Plan-level reviews use an adversarial coverage matrix the reviewer derives* (2) | the review's duty to test implied case classes and report each, plus the derivation source | six: the orchestrator's supply-only role; read-error cases; parameter and cache-key cases; maximum-size cases; cache and concurrency cases; next-phase cases |
| *Reviewers report coverage for every required case* (3) | the three-term result with evidence per case | three: the uncovered-case disposition; the anti-rerun rule; the single-record rule |
| *The reviewer adjudicates the persisted-field inventory* (4) | the reviewer's adjudication of every row and the forward-pass of `field_inventory[]` | six: the implementer's row; the orchestrator's non-regeneration; redaction; the missing-row severity; the unverified-row disposition; the outside-scope omission |
| *Post-archive findings are carry-forward items, not reopened changes* (5) | the carry-forward trigger and its eight record fields | six: the emitting-surface field duty; the no-reopen prohibition; the no-fix-verdict prohibition; the newly-exposed rule; the later-worker non-repair rule; the unchanged coverage duty |
| *The first review is full-scope and every re-review covers the regression surface* (6) | the full-scope reading set and the enumerate-everything duty | seven: fresh independent reviewer; frozen diff; the native body's source; the re-review's regression reading; scoped escalation; the late-finding rule; severity stability |
| *Prior blockers close only through a stable identity and structured evidence* (7) | the stable `blocker_id` and its derivation | four: the empty first-review array; the per-blocker closure record; what is not closure; the fail-closed consumption |
| *Reviewers judge the slice's accepted success parameters* (8) | the judge-only duty and the no-expansion prohibition | four: outside-scope behavior with its blocking mirror; the evidence-format preference; the equivalent proof; faithfulness |
| *The reviewer owns coverage and separates current-slice failures from adjacent scope* (9) | the derivation duty and the orchestrator's two prohibitions | three: the scoped entry per case; the gap dispositions; the no-promotion rule |

Four properties of the split matter and are checked in the coverage tables:

- **No compound obligation is fragmented.** "X only when C" forms stay whole: the
  empty-`fix_prompt` rule keeps "only for a passing verdict" and "with no
  `introduced_by_diff` blocking findings" in `M0`; the escalation rule keeps
  "only when the corrective diff changed the accepted surface" in `A6e`; the
  per-token-style conditional "SHALL NOT ... when the same evidence was available
  ... and the diff has not changed" stays in `A6f` with its three justifying
  conditions; the missing-row severity keeps "in the dispatched tier's own terms"
  with both tier values in `A4d`.
- **The first behaviour stays in the MODIFIED block.** The MODIFIED body is the
  live body's opening statement in every case, never a later paragraph.
- **No ADDED requirement depends on an antecedent that lives only in a sibling.**
  Every ADDED body names its own actor or artifact in its first words — `CHANGE`,
  `Each blocking finding`, `Reviewers`, `An implementer`, `A retry implementer`,
  `The reviewer`, `The orchestrator`, `The matrix`, `A review worker`, `Every
  `locus` entry`, `For every persisted field … the implementer`, `A `missing`
  row`, `An `unverified` row`, `Every surface that emits a carry-forward item`,
  `A carry-forward item`, `Every review`, `Every re-review`, `A re-review`, `A
  reviewer`, `Severity`, `The first review`, `A real behavior`, `An evidence-format
  preference`, `A missing preferred artifact`, `A false claim`, `A current-slice
  case`, `A coverage entry` — and none opens with a pronoun whose referent lives in
  a sibling.
- **No `SHALL` is re-anchored onto a different predicate.** Each delta body's
  modal governs the same predicate the live sentence governs; the only additions
  are governing-lead restatements of `The matrix SHALL include, where applicable`
  across five split case-class bodies (D6).

### D2. The 3,569-character body: inventory, split plan, and boundary rationale

Index 0 is the corpus' second-longest live body after batch 8's 4,547, and it is
eleven paragraphs plus ten scenarios. Its **47 normative rules** (numbered O1–O47
in live order) fall into **fourteen behaviour clusters**, one of which is the
MODIFIED requirement. Every rule is placed in exactly one new requirement; the
per-rule placement is the coverage table for index 0 under *Obligation coverage*.

| # | Cluster | Clause ids | Destination | Body length |
|---|---|---|---|---|
| 1 | the handoff exists, has four labeled sections, and is empty only on a clean pass | O1–O2, O11 | MODIFIED *Failed reviews produce a self-contained corrective handoff* | 313 |
| 2 | what each labeled section carries | O3–O10 | A *Each handoff section carries its stated duty* | 417 |
| 3 | a finding cites its requirement and a concrete failing case | O12–O14 | A *A blocking finding names its requirement and a concrete failing case* | 250 |
| 4 | the reviewer inspects the producer behind the finding | O15–O16 | A *The reviewer inspects the execution path behind a finding* | 186 |
| 5 | where an accepted deferral is disclosed | O17–O18 | A *Accepted deferrals are disclosed outside the corrective handoff* | 250 |
| 6 | what a deferral label cannot waive | O19–O21 | A *A deferral label waives no accepted obligation* | 140 |
| 7 | the two classification fields and the precedence | O22–O26 | A *Every finding is classified from two supplied fields* | 288 |
| 8 | what may enter the handoff, and the unknown value | O27–O29 | A *Only introduced-by-diff findings enter the corrective handoff* | 288 |
| 9 | where the other two classifications are returned | O30–O33 | A *Other classifications are returned in the out-of-scope array* | 282 |
| 10 | the structured array and its six entry fields | O34–O35 | A *The findings array mirrors the prose handoff* | 324 |
| 11 | the identity rule for `blocker_id` | O36–O37 | A *A blocker id is a stable identity for the defect* | 155 |
| 12 | the locus grammar and its three prohibitions | O38–O42 | A *Locus entries are repository-root-relative paths* | 293 |
| 13 | presence and emptiness of the two arrays | O43–O45 | A *A passing verdict returns an empty findings array* | 203 |
| 14 | the prose handoff outranks the array | O46–O47 | A *The prose handoff remains the implementer's corrective input* | 150 |

Clause counts: 3 + 8 + 3 + 2 + 2 + 3 + 5 + 3 + 4 + 2 + 2 + 5 + 3 + 2 = 47, and
each id appears in exactly one cluster and exactly one coverage row.

**Split-boundary rationale**, checkable against rule 2's "behaviour, not
paragraph":

- **Cluster 1 is the first behaviour** — the artifact's existence and shape. Rule
  2 gives it to MODIFIED, and it is the only cluster that says what the handoff
  *is* rather than what it *contains*. The empty-only-on-pass rule joins it there
  because the whole paragraph turns on whether a `fix_prompt` exists at all.
- **Cluster 2 is the content of cluster 1's four sections.** It could not stay in
  the MODIFIED body: 313 + 417 = 730 characters before framing, which is 1.46× the
  limit, and the only deletion that fits is one of the four section names. It is
  one behaviour — "each labeled section carries its stated duty" — because a
  handoff is incomplete in exactly one way when any section's content is missing,
  and the four duties are read once as one contract by the implementer who
  consumes it.
- **Clusters 3 and 4 are a finding's content and a reviewer's conduct.** O12–O14
  say what the finding must state; O15–O16 say what the reviewer must inspect to
  establish it. A finding can be well-formed and still not independently
  established, and a reviewer can inspect without citing the failing case; the two
  fail independently, and their measured bodies are 250 and 186.
- **Clusters 5 and 6 are one subject in two duties** — a deferral label — but they
  are split rather than merged. Disclosure is a channel rule (the deferral belongs
  in the summary, not the handoff); non-waiver is a force rule (the label cannot
  excuse a missing behavior or an unchecked task). Merged, they measure about 390;
  they are kept apart because the calibration forbids merging two independent
  rules to save a delta, and because an ADDED body must be readable alone.
- **Cluster 7 is one derivation, not six rules.** O22–O23 name the two fields,
  O24–O26 are the three-step precedence that reads those same fields. Prose and
  precedence cannot be separated without leaving the precedence with no fields.
- **Cluster 8 is admission and cluster 9 is disposition.** What may appear in the
  handoff (O27–O29, including the `unknown` value the orchestrator must resolve
  first) is a different question from where the two non-corrective
  classifications are returned (O30–O33, `out_of_scope[]` with its
  `classification` value). A wrong admission drops a real blocker; a wrong
  disposition blocks on a defect the change never accepted.
- **Clusters 10 and 11 are the array and the identity.** O34–O35 are the
  structured mirror and its six fields; O36–O37 are the identity rule that makes
  "the same defect" meaningful across rounds. The identity rule is also stated by
  index 7 (O1) and both statements are preserved — merging them would move a
  clause across a requirement boundary, which rule 3 forbids.
- **Cluster 12 is a grammar with three prohibitions.** A locus is one value with
  one accepted form; O40–O42 name the three forms the same field may not take.
  Splitting the prohibitions from the grammar would leave each prohibition without
  its subject.
- **Clusters 13 and 14 are presence and precedence.** O43–O45 state when each
  array exists and when it is empty; O46–O47 state that the array never displaces
  the prose. They fail independently: an array can be correctly empty while an
  implementer still reads scope from it instead of the handoff.

Fourteen bodies replace 3,569 characters and total 3,539 — a mean of 252.8 per
body and a measured maximum of 417 in this group. The split is arity-driven, not
threshold-driven: each cluster is the set of rules that share one object and one
failure class.

### D3. Why no requirement condenses in place

Index 3 is the smallest live body at 758 and the best candidate. Its obligations
are the three-term result domain (`covered`, `not-applicable`, `not-covered`), the
evidence for a `covered` case, the conditional disposition of a `not-covered`
case, the anti-rerun rule, the single-record rule, and the orchestrator's three
prohibitions plus its ledger-reference duty. A single body stating all of them,
with the domain terms backticked and the conditions spelled out, measures over
500; reaching 500 requires deleting either the ledger-reference duty or the
three-term domain, and both are obligations rule 3 protects. Every larger body has
more of the same enumerated content — the thirteen index-0 clusters above, the
five matrix case classes, the six closure-record fields — so **ten splits and zero
in-place condensations** is the arity outcome, not a preference.

### D4. What is deleted

Deletions are limited to restatement, sentence-splicing, and pronouns replaced by
their noun so a split body names its own subject. The complete list, with the
live locus it came from:

| Deleted fragment | From | Why it is not a lost obligation |
|---|---|---|
| `and, for each,` | index 0 ¶2 | sentence plumbing; `A0a` states "with its severity" for each finding |
| `It` / `The matrix` pronouns replaced by their noun | index 0 ¶10, index 2 ¶5, index 7 ¶3, index 9 ¶1 | a split body must name its own subject; no referent changes |
| `which is the instruction body for the controller-round reviewer role` compression in `A6c` | index 6 ¶3 | kept as `which is the instruction body for the controller-round reviewer role`; only word order changed |
| `This clause records where the native reviewer body lives; it changes no review requirement of this capability.` | index 6 ¶3 | a self-description with no duty: its own sentence says it changes no requirement, and the location duty it disclaims is carried by `A6c`. Recorded in *Clauses deliberately not carried* |
| `so it` in `so it is a carry-forward item` | index 5 ¶2 | connective; `A0h` states `is a carry-forward item, not corrective scope` |
| `and is a carry-forward item, not corrective scope` compression in `A0h` | index 0 ¶7 | the two predicates are kept verbatim, in one clause |

Nothing else is deleted: no normative clause, enumerated item, named field, scope
qualifier, code identifier, path, or scenario count changed. Clause-by-clause
placement is in *Obligation coverage*; each row names one live clause and the
single locus that carries it.

### D5. Sixty-five deltas, and why that is not overfill

One requirement is one review unit; the delta count follows from the behaviour
count. Per index, the live length, the MODIFIED body, the ADDED bodies, the delta
count, and the retained/new scenario counts:

| Index | Live | MODIFIED | ADDED bodies | Deltas | Delta chars | Change |
|---|---|---|---|---|---|---|
| 0 | 3569 | 313 | 417, 250, 186, 250, 140, 288, 288, 282, 324, 155, 293, 203, 150 | 14 | 3539 | −30 |
| 1 | 846 | 201 | 214, 278, 150 | 4 | 843 | −3 |
| 2 | 1287 | 427 | 232, 205, 194, 113, 144, 107 | 7 | 1422 | +135 |
| 3 | 758 | 210 | 160, 107, 296 | 4 | 773 | +15 |
| 4 | 1537 | 430 | 221, 102, 124, 385, 176, 117 | 7 | 1555 | +18 |
| 5 | 1692 | 433 | 324, 166, 115, 209, 342, 213 | 7 | 1802 | +110 |
| 6 | 2261 | 312 | 127, 255, 447, 280, 133, 421, 166 | 8 | 2141 | −120 |
| 7 | 1474 | 267 | 100, 484, 219, 349 | 5 | 1419 | −55 |
| 8 | 1027 | 241 | 230, 254, 152, 145 | 5 | 1022 | −5 |
| 9 | 979 | 211 | 280, 349, 153 | 4 | 993 | +14 |
| **Total** | **15,430** | **3,045** | **55 bodies, 12,464** | **65** | **15,509** | **+79** |

The per-index delta counts are `14, 4, 7, 4, 7, 7, 8, 5, 5, 4` and they sum to
65. The ten MODIFIED bodies average 304.5 characters; the 55 ADDED bodies average
226.6; the longest body in the change is 484 and the shortest is 100.

### D5a. Over-fragmentation review of the 55 ADDED requirements

The risk of a 55-body split is that some bodies are too thin to be requirements.
Twenty-four ADDED bodies measure under 200 characters; each was reviewed for whether
it states a complete behaviour with its own subject:

| Body | Chars | Subject | Separate rule? |
|---|---|---|---|
| *The first review has no prior blockers to close* | 100 | the first review's `prior_blockers[]` | yes — it is the baseline the fail-closed rule compares against, and index 7's O8 is its own sentence |
| *The orchestrator passes the inventory without regenerating it* | 102 | the orchestrator's handover | yes — it is a distinct actor's duty from the implementer's row (`A4a`) and the reviewer's adjudication (`M4`) |
| *Next-phase compatibility is a required matrix case* | 107 | one case class | yes — one of five independent case classes, each with its own instance list |
| *Re-running the writer's tests is not coverage* | 107 | the anti-rerun prohibition | yes — a prohibition with no other carrier |
| *The maximum allowed size is a required case* | 113 | one case class | yes — as above |
| *No corrective verdict targets an archived change* | 115 | the reviewer's verdict | yes — `A5b` is the item's effect; this is the reviewer's output |
| *A missing row outside accepted parameters is adjacent scope* | 117 | the outside-scope row | yes — `A4d` covers accepted surfaces only; this is the other arm of the classification |
| *Every review uses a fresh independent reviewer* | 127 | the reviewer session | yes — index 6's O11–O13 |
| *The reviewer redacts a value it may not echo* | 124 | secret handling | yes — a prohibition on the reviewer's own output |
| *Escalation to full scope needs a changed accepted surface* | 133 | the escalation condition | yes — the compound "only when" is its whole content |
| *A deferral label waives no accepted obligation* | 140 | the label's force | yes — `A0d` is the channel; this is the force |
| *Cache and concurrency invariants are required cases* | 144 | one case class | yes — as above |
| *Faithfulness still blocks regardless of ceremony* | 145 | the two blocking classes | yes — index 8's O13–O15 |
| *The prose handoff remains the implementer's corrective input* | 150 | the prose/array precedence | yes — a prohibition on substitution |
| *The reviewer verifies closure of the retried correction* | 150 | the reviewer's closure duty | yes — index 1's O10–O12 |
| *An equivalent proof replaces a missing preferred artifact* | 152 | the substitution rule | yes — `A8c` is the preference rule; this is the substitution |
| *A coverage gap is never promoted by a later slice* | 153 | the no-promotion rule | yes — index 9's O11–O12 |
| *A blocker id is a stable identity for the defect* | 155 | identity | yes — index 0's O36–O37, which index 7 restates |
| *An uncovered required case is blocking or a follow-up* | 160 | the gap disposition | yes — `M3` is the report; this is the disposition |
| *The reviewer inspects the execution path behind a finding* | 186 | the reviewer's inspection | yes — index 0's O15–O16, which no other body states |
| *Invalid parameters and cache-key collisions are required cases* | 194 | one case class | yes — as above |
| *A carry-forward item reopens nothing* | 166 | the item's effect | yes — `A5c` is the reviewer's verdict, `A5e` the later worker's conduct |
| *An unverified row is blocking or an advisory, never a pass* | 176 | the unverified disposition | yes — `A4d` covers `missing` rows only |
| *Severity is stable for a defect class across rounds* | 166 | severity stability | yes — index 6's O36–O37 |

No pair of these shares a subject or a failure mode, and none was created by
splitting one live sentence: each carries a live sentence that stands alone (or,
for `A4f`, the other arm of a classification whose first arm is `A4d`). The two
merged bodies in this change are documented in D2 (`A0f`, `A6f`): each merges
clauses that govern one predicate — a precedence over two fields, and a
prohibition over three justifying conditions.

### D6. Modal force: no conversion, four lead restatements, no narrowed subject

This change makes **no modal conversion**: every delta body reuses the live
sentence's own modal verb, including every indicative form (index 0's "the
orchestrator resolves it", index 0's "not in the corrective handoff", index 6's
"neither body SHALL be substituted", index 8's "this requirement lowers ceremony")
rather than promoting it to `SHALL`. Live versus delta:

| | SHALL | SHALL NOT | MUST | MUST NOT | MAY |
|---|---|---|---|---|---|
| live (10 requirements) | 89 | 33 | 0 | 0 | 2 |
| delta (65 bodies) | 93 | 33 | 0 | 0 | 2 |

`SHALL NOT`, `MUST`, `MUST NOT` and `MAY` are equal. The only difference is
accounted for in full:

- **+4 `SHALL` — governing-lead restatements, no new duty.** Live index 2 states
  one `The matrix SHALL include, where applicable:` lead governing five case-class
  bullets. Each of `A2b`–`A2f` restates that lead for its own case class, so five
  bodies carry the lead where one sentence did: +4. Each restatement governs a
  disjoint subset of the same predicate, and none introduces a predicate the live
  text did not state.

Per-requirement modal profile (live → the sum of that requirement's delta bodies):

| Index | SHALL | SHALL NOT | MUST | MAY |
|---|---|---|---|---|
| 0 | 22 → 22 | 5 → 5 | 0 → 0 | 1 → 1 |
| 1 | 5 → 5 | 0 → 0 | 0 → 0 | 0 → 0 |
| 2 | 5 → 9 | 4 → 4 | 0 → 0 | 0 → 0 |
| 3 | 6 → 6 | 2 → 2 | 0 → 0 | 0 → 0 |
| 4 | 9 → 9 | 4 → 4 | 0 → 0 | 0 → 0 |
| 5 | 6 → 6 | 3 → 3 | 0 → 0 | 0 → 0 |
| 6 | 14 → 14 | 5 → 5 | 0 → 0 | 1 → 1 |
| 7 | 9 → 9 | 3 → 3 | 0 → 0 | 0 → 0 |
| 8 | 6 → 6 | 4 → 4 | 0 → 0 | 0 → 0 |
| 9 | 7 → 7 | 3 → 3 | 0 → 0 | 0 → 0 |

**No subject is narrowed.** Each MODIFIED body keeps its live subject (`its
`fix_prompt``, `An implementer receiving a non-empty `LATEST_FIX_PROMPT``, `A
plan-level change review` / `The reviewer`, `The plan-level reviewer`, `The
reviewer`, `the finding`/`the record`, `The first review of a change`, `Every
blocking finding`, `The reviewer`, `The reviewer`). Each ADDED body either
restates that subject or names the artifact the live sentence names. No `SHALL` is
re-anchored onto a different predicate.

**No qualifier is dropped.** The list this batch preserves verbatim, each with its
own coverage row: `only for a passing verdict with no `introduced_by_diff`
blocking findings`; `every blocking`; `not merely task labels or implementer
claims`; `including as a `note``; `including changes 2 and 3`; `unless that later
change's own accepted scope independently requires the behavior`; `exactly one
entry per prior blocking `blocker_id``; `only when the corrective diff changed the
accepted surface`; `not only the default size`; `not only findings visible in the
stated diff`; `not only the last correction`; `never by the writer and never by a
session the writer spawned`; `SHALL NOT by itself extend the fix cycle`; `in the
dispatched tier's own terms`; `at `poc` and `phase``; `the tier's blocking
severity at `release``; `repository-root-relative`; `optionally suffixed with
`:<symbol>``; `where applicable`; `current-slice`; `adjacent`.

### D7. The three groups the plan names

The plan's Scope requires the coverage table to map each finding-classification
rule, each closure-evidence obligation, and each round-budget rule. The plan's
group names are the controller's; this table is the index from each name to the
live clauses that carry it and the delta locus that now carries them.

| Group | Live clauses | Delta loci |
|---|---|---|
| each finding-classification rule | index 0 O22–O26 (fields and precedence), O27–O29 (admission, unknown), O30–O33 (dispositions); index 4 O24–O29 (a `missing` row's classification and tier severity), O33–O34 (outside-scope omission); index 5 O1–O2 (the carry-forward trigger); index 8 O6–O9 (adjacent versus accepted) | `A0f`, `A0g`, `A0h`, `A4d`, `A4f`, `M5`, `A8a` |
| each closure-evidence obligation | index 7 O1–O17 (identity and the six record fields), O18–O20 (what is not closure), O21–O25 (consume and fail closed); index 1 O10–O12 (the reviewer's closure duty); index 6 O28 (prior-finding status) | `M7`, `A7a`, `A7b`, `A7c`, `A7d`, `A1c`, `A6d` |
| each round-budget rule | index 6 O29 (escalate only on a changed accepted surface), O30–O32 (no late finding from unchanged evidence; no fix-cycle extension), O33–O35 (what MAY justify a later finding), O36–O37 (severity stability); index 1 O9 (a recurrence is reassessed before another patch) | `A6e`, `A6f`, `A6g`, `A1b` |

Three properties of these groups are worth stating, because the same ground is
owned by `plan-handoff-gate` (batches 9–10):

- **This capability names the reviewer's own duties; `plan-handoff-gate` names the
  orchestrator's decision.** The classification precedence appears in both and is
  identical; the closure record's fields appear in `plan-handoff-gate` as *A
  proper-subset shrink continues only with closure evidence*; the round rules
  appear there as *More fix rounds need an authorization recorded once per change*
  and *No cap override, numeric cap, unchanged-diff rule, or inherited budget
  exists*. This change restates none of those orchestrator decisions and invents
  no budget.
- **No round budget is created, narrowed, or implied.** `A6f`'s "SHALL NOT by
  itself extend the fix cycle" is the live reviewer-side rule; it forbids a
  *reviewer* from earning a round on stale evidence, which is consistent with
  there being no numeric cap and with an operator authorization being recorded
  once per change.
- **The fail-closed direction is single.** `A7d` says the orchestrator SHALL NOT
  archive and SHALL report residual blockers with their evidence; `plan-handoff-
  gate` says the run stops and reports residual blockers, evidence, and operator
  options. Both refuse to archive; neither grants an extra round.

### D8. The fields this change writes about (plan-required inventory)

The plan requires the coverage tables to account for every finding-classification
rule, closure-evidence obligation and round-budget rule (D7). The persisted fields
those rules name are inventoried in `FIELD_INVENTORY` below. The rewrite adds no
field, moves no definition, and renames nothing: every field in the inventory
appears in the live text at the locus the table names.

### D9. Residual risk: a rewrite can change meaning, and the diff is reviewed for it

The residual risk is unchanged from batches 1–11 and is managed the same way:
every live clause appears in a coverage row with one locus; every deleted fragment
appears in D4's table; a reviewer can compare each delta body against its live
counterpart and its row set. The specific drift this batch could introduce, and
the check that catches it:

- a field name dropped from an enumeration → the coverage rows name each field
  individually (47 rows for index 0 alone), and the combined script counts the six
  structured entry fields, the six closure-record fields, and the eight
  carry-forward fields;
- a count word that a body's own list contradicts → every count in this design is
  computed by the tasks' script, and the per-index delta counts are summed there
  against `deltaCount`;
- a qualifier lost in condensation → each has its own coverage row and appears in
  D6's qualifier list;
- a false series figure → the series history in *Series allocation* reuses the
  recorded batch counts and recomputes the total (314) rather than citing a
  remembered sum.

### D10. Completion and claim discipline

This change may claim exactly five things before archive: its own `openspec
validate <slug> --strict` is `0`; every one of its 65 bodies is ≤500 characters by
the validator's own extraction and every MODIFIED body is shorter than the body it
replaces; the 54-scenario set is preserved byte-identically with 55 additions; the
`SHALL NOT`/`MUST`/`MAY` profile is unchanged; and the Python suite plus the
phase-agent drift check still pass.

It may **not** claim that the capability or the corpus is green before archive.
The ten over-length bodies are still live until the deltas merge, so `openspec
validate reviewer-corrective-handoff --type spec --strict` still exits `1` with
ten warnings and `openspec validate --all --strict` still reports 10 findings and
1 failed item until the archive commit exists. The corpus' zero-failure exit is
**this change's** post-archive gate — the series' exit condition — and it is
carried as an unchecked task (`tasks.md` 9.1) with the archiver as its owner,
which records the exact output rather than a prediction.

## Batch 12 dispositions

Lengths are the validator's extraction. "Existing scenarios" counts the scenarios
inside that requirement in the live spec; all of them stay in the MODIFIED block.

| Requirement (live index) | Idx | Live | Disposition | New bodies | Deltas | Existing scenarios kept + new |
|---|---|---|---|---|---|---|
| *Failed reviews produce a self-contained corrective handoff* | 0 | 3569 | split, 13 out | 313 + 417 + 250 + 186 + 250 + 140 + 288 + 288 + 282 + 324 + 155 + 293 + 203 + 150 | 14 | 10 + 13 |
| *Retry implementers execute the reviewer corrective handoff* | 1 | 846 | split, 3 out | 201 + 214 + 278 + 150 | 4 | 3 + 3 |
| *Plan-level reviews use an adversarial coverage matrix the reviewer derives* | 2 | 1287 | split, 6 out | 427 + 232 + 205 + 194 + 113 + 144 + 107 | 7 | 5 + 6 |
| *Reviewers report coverage for every required case* | 3 | 758 | split, 3 out | 210 + 160 + 107 + 296 | 4 | 3 + 3 |
| *The reviewer adjudicates the persisted-field inventory* | 4 | 1537 | split, 6 out | 430 + 221 + 102 + 124 + 385 + 176 + 117 | 7 | 4 + 6 |
| *Post-archive findings are carry-forward items, not reopened changes* | 5 | 1692 | split, 6 out | 433 + 324 + 166 + 115 + 209 + 342 + 213 | 7 | 6 + 6 |
| *The first review is full-scope and every re-review covers the regression surface* | 6 | 2261 | split, 7 out | 312 + 127 + 255 + 447 + 280 + 133 + 421 + 166 | 8 | 8 + 7 |
| *Prior blockers close only through a stable identity and structured evidence* | 7 | 1474 | split, 4 out | 267 + 100 + 484 + 219 + 349 | 5 | 4 + 4 |
| *Reviewers judge the slice's accepted success parameters* | 8 | 1027 | split, 4 out | 241 + 230 + 254 + 152 + 145 | 5 | 5 + 4 |
| *The reviewer owns coverage and separates current-slice failures from adjacent scope* | 9 | 979 | split, 3 out | 211 + 280 + 349 + 153 | 4 | 6 + 3 |
| **Total** | **10** | **15,430** | 10 split | **65 bodies, longest 484, 15,509 characters, 238.60 per body** | **65** | **54 kept + 55 new** |

Post-archive requirement and scenario counts, derived from the live counts:

- 10 live requirements − 10 replaced + 10 MODIFIED + 55 ADDED = **65**.
- 54 live scenarios − 54 replaced-with-themselves + 54 retained + 55 new = **109**.
- The 54 retained blocks are byte-identical; the delta file therefore holds 109
  `#### Scenario:` blocks, one per delta requirement plus the retained set.

## Obligation coverage

Each row is one normative clause of the main-spec requirement at `34025125`, or
one enumerated item inside such a clause, and the locus that now carries it.
`M<n>` is the MODIFIED requirement for live index `<n>`; `A<n><letter>` is the
ADDED requirement split out of it, lettered in the order it appears in the delta
file. `S:` is the retained scenario set of the MODIFIED block. There are 251
clause rows: 47 + 12 + 30 + 15 + 34 + 24 + 37 + 25 + 15 + 12.

### Coverage: requirement 0 — *Failed reviews produce a self-contained corrective handoff* (3569 → 14 delta bodies, 10 scenarios)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the failing review's `fix_prompt` SHALL be a self-contained corrective handoff | `M0` ¶1 |
| O2 | the handoff has labeled `CHANGE`, `FINDINGS`, `CORRECTIVE GUIDANCE`, and `VERIFY` sections | `M0` ¶1 |
| O3 | the `CHANGE` section SHALL identify the active change | `A0a` ¶1 |
| O4 | the `FINDINGS` section SHALL include every blocking `introduced_by_diff` finding | `A0a` ¶1 |
| O5 | for each, its severity | `A0a` ¶1 |
| O6 | its relevant file or symbol | `A0a` ¶1 |
| O7 | its observed behavior | `A0a` ¶1 |
| O8 | its required behavior | `A0a` ¶1 |
| O9 | `CORRECTIVE GUIDANCE` SHALL prescribe the approach or invariants that correct the findings | `A0a` ¶1 |
| O10 | `VERIFY` SHALL name the focused regressions and validation commands | `A0a` ¶1 |
| O11 | an empty `fix_prompt` only for a passing verdict with no `introduced_by_diff` blocking findings | `M0` ¶1 |
| O12 | each blocking finding SHALL cite the violated accepted requirement | `A0b` ¶1 |
| O13 | and a concrete failing case with expected versus observed behavior | `A0b` ¶1 |
| O14 | verification requirements address the failure mechanism, not task labels or implementer claims | `A0b` ¶1 |
| O15 | reviewers SHALL independently inspect the required execution path and observation producer | `A0c` ¶1 |
| O16 | synthetic fixtures and test doubles are limited to the evidence scope they exercise | `A0c` ¶1 |
| O17 | accepted nonessential deferrals SHALL be disclosed in the summary or artifact references | `A0d` ¶1 |
| O18 | not in the corrective handoff, `findings`, or finding counts, including as `note` | `A0d` ¶1 |
| O19 | a deferral label SHALL NOT waive essential accepted-scope behavior | `A0e` ¶1 |
| O20 | unsupported required guarantees | `A0e` ¶1 |
| O21 | active unchecked tasks | `A0e` ¶1 |
| O22 | every finding SHALL carry `introduced_by_diff` (`yes`, `no`, `unknown`) | `A0f` ¶1 |
| O23 | and `adjacent_scope` (`true`, `false`) | `A0f` ¶1 |
| O24 | precedence 1: `adjacent_scope: true` → `adjacent_scope` | `A0f` ¶1 |
| O25 | precedence 2: else `introduced_by_diff: yes` → `introduced_by_diff` | `A0f` ¶1 |
| O26 | precedence 3: else `pre_existing` | `A0f` ¶1 |
| O27 | only `introduced_by_diff` findings appear in `FINDINGS`, `fix_prompt`, or `findings` | `A0g` ¶1 |
| O28 | `introduced_by_diff: unknown` SHALL NOT enter the corrective handoff | `A0g` ¶1 |
| O29 | the orchestrator resolves the unknown from the diff and evidence before another round | `A0g` ¶1 |
| O30 | an `adjacent_scope` finding is returned in `out_of_scope[]` with `classification` | `A0h` ¶1 |
| O31 | and SHALL NOT block the active change | `A0h` ¶1 |
| O32 | a `pre_existing` finding is returned in `out_of_scope[]` with `classification` | `A0h` ¶1 |
| O33 | and is a carry-forward item, not corrective scope | `A0h` ¶1 |
| O34 | the `findings` array carries the same current-slice findings the prose describes | `A0i` ¶1 |
| O35 | each entry provides `blocker_id`, `severity`, a `locus` array, `statement`, `introduced_by_diff`, `adjacent_scope` | `A0i` ¶1 |
| O36 | `blocker_id` is a stable identity derived from requirement and locus | `A0j` ¶1 |
| O37 | never from severity, wording, or round | `A0j` ¶1 |
| O38 | every `locus` entry is a repository-root-relative path | `A0k` ¶1 |
| O39 | optionally suffixed with `:<symbol>` naming the function, class, or constant | `A0k` ¶1 |
| O40 | a locus SHALL NOT be an absolute path | `A0k` ¶1 |
| O41 | not a bare symbol without its file | `A0k` ¶1 |
| O42 | not a path relative to a repository subdirectory | `A0k` ¶1 |
| O43 | the `findings` array is present and empty for a passing verdict | `A0l` ¶1 |
| O44 | `out_of_scope[]` is empty when every finding is current-slice scope | `A0l` ¶1 |
| O45 | a passing verdict MAY carry `out_of_scope[]` entries | `A0l` ¶1 |
| O46 | the prose `fix_prompt` remains the implementer's corrective input | `A0m` ¶1 |
| O47 | the `findings` array SHALL NOT replace it or change its required sections | `A0m` ¶1 |
| S1–S10 | all 10 live scenario blocks of this requirement | `M0`, retained byte-identically |

### Coverage: requirement 1 — *Retry implementers execute the reviewer corrective handoff* (846 → 4 delta bodies, 3 scenarios)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | an implementer receiving a non-empty `LATEST_FIX_PROMPT` treats every finding as highest-priority scope for the retry round | `M1` ¶1 |
| O2 | every corrective guideline | `M1` ¶1 |
| O3 | every verification requirement | `M1` ¶1 |
| O4 | a contradictory or unsafe correction returns the existing blocked result | `A1a` ¶1 |
| O5 | instead of inventing an alternative requirement | `A1a` ¶1 |
| O6 | a retry implementer SHALL correct the root cause | `A1b` ¶1 |
| O7 | and use appropriate focused verification | `A1b` ¶1 |
| O8 | including a meaningful false-green regression where applicable | `A1b` ¶1 |
| O9 | a recurring critical triggers reassessment of why the earlier fix failed before another patch | `A1b` ¶1 |
| O10 | the reviewer SHALL independently verify closure | `A1c` ¶1 |
| O11 | and retain the same locus for the same defect | `A1c` ¶1 |
| O12 | explaining why the earlier correction was insufficient | `A1c` ¶1 |
| S1–S3 | all 3 live scenario blocks of this requirement | `M1`, retained byte-identically |

### Coverage: requirement 2 — *Plan-level reviews use an adversarial coverage matrix the reviewer derives* (1287 → 7 delta bodies, 5 scenarios)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | a plan-level change review SHALL test the case classes the change's surfaces imply | `M2` ¶1 |
| O2 | and report a result for every one | `M2` ¶1 |
| O3 | the orchestrator SHALL supply the accepted success parameters | `A2a` ¶1 |
| O4 | and the slice surfaces | `A2a` ¶1 |
| O5 | it SHALL NOT generate the matrix | `A2a` ¶1 |
| O6 | derive the matrix | `A2a` ¶1 |
| O7 | impose the matrix | `A2a` ¶1 |
| O8 | the reviewer SHALL derive the matrix from the accepted spec | `M2` ¶1 |
| O9 | the design | `M2` ¶1 |
| O10 | the changed surfaces | `M2` ¶1 |
| O11 | a missing matrix in the dispatch SHALL NOT be permission to skip cases | `M2` ¶1 |
| O12 | read error: permission denied | `A2b` ¶1 |
| O13 | read error: unreadable file | `A2b` ¶1 |
| O14 | read error: malformed persisted state | `A2b` ¶1 |
| O15 | read error: missing state | `A2b` ¶1 |
| O16 | read error: the required success, unavailable, or error envelope | `A2b` ¶1 |
| O17 | invalid parameters | `A2c` ¶1 |
| O18 | cache-key collisions | `A2c` ¶1 |
| O19 | including a valid default request followed by an invalid value sharing the key | `A2c` ¶1 |
| O20 | the maximum allowed response or page size, not only the default size | `A2d` ¶1 |
| O21 | the concurrent cache invariant | `A2e` ¶1 |
| O22 | single-flight | `A2e` ¶1 |
| O23 | stale-while-revalidate | `A2e` ¶1 |
| O24 | no-write | `A2e` ¶1 |
| O25 | no-subprocess | `A2e` ¶1 |
| O26 | next-phase compatibility: the files and contracts the next change relies on or modifies | `A2f` ¶1 |
| O27 | the matrix SHALL be derived from the accepted spec, design, and changed surfaces | `M2` ¶2 |
| O28 | it SHALL NOT be a generic checklist unrelated to the change | `M2` ¶2 |
| O29 | the orchestrator SHALL NOT supply a substitute matrix | `A2a` ¶1 |
| O30 | nor reject a review for deriving its own matrix | `A2a` ¶1 |
| S1–S5 | all 5 live scenario blocks of this requirement | `M2`, retained byte-identically |

### Coverage: requirement 3 — *Reviewers report coverage for every required case* (758 → 4 delta bodies, 3 scenarios)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the plan-level reviewer reports each required matrix case as `covered` | `M3` ¶1 |
| O2 | `not-applicable` | `M3` ¶1 |
| O3 | `not-covered` | `M3` ¶1 |
| O4 | with evidence | `M3` ¶1 |
| O5 | a `covered` case cites the actual test | `M3` ¶1 |
| O6 | the command | `M3` ¶1 |
| O7 | or observed behavior | `M3` ¶1 |
| O8 | a `not-covered` case is blocking when it concerns accepted behavior or a required invariant | `A3a` ¶1 |
| O9 | otherwise it is an explicit follow-up | `A3a` ¶1 |
| O10 | a review that only re-runs the writer's tests SHALL NOT satisfy the coverage obligation | `A3b` ¶1 |
| O11 | the reviewer's report is the single coverage record for the change | `A3c` ¶1 |
| O12 | the orchestrator references the report path and verdict in the ledger and final report | `A3c` ¶1 |
| O13 | and SHALL NOT generate a matrix | `A3c` ¶1 |
| O14 | copy or re-state the `coverage[]` array | `A3c` ¶1 |
| O15 | or keep a second coverage record beside the report | `A3c` ¶1 |
| S1–S3 | all 3 live scenario blocks of this requirement | `M3`, retained byte-identically |

### Coverage: requirement 4 — *The reviewer adjudicates the persisted-field inventory* (1537 → 7 delta bodies, 4 scenarios)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | every persisted field flowing into a rendered surface | `A4a` ¶1 |
| O2 | a templated surface | `A4a` ¶1 |
| O3 | a wire surface | `A4a` ¶1 |
| O4 | the implementer returns an inventory row | `A4a` ¶1 |
| O5 | field | `A4a` ¶1 |
| O6 | source | `A4a` ¶1 |
| O7 | trust class | `A4a` ¶1 |
| O8 | boundary | `A4a` ¶1 |
| O9 | control | `A4a` ¶1 |
| O10 | regression | `A4a` ¶1 |
| O11 | the orchestrator passes the inventory to the fresh reviewer without regenerating it | `A4b` ¶1 |
| O12 | the reviewer independently inspects the actual diff and artifacts | `M4` ¶1 |
| O13 | validates or corrects every supplied row | `M4` ¶1 |
| O14 | discovers rows the implementer omitted | `M4` ¶1 |
| O15 | adjudicates a row `validated` | `M4` ¶1 |
| O16 | `corrected` | `M4` ¶1 |
| O17 | `missing` | `M4` ¶1 |
| O18 | `unverified` | `M4` ¶1 |
| O19 | with the evidence it checked | `M4` ¶1 |
| O20 | returns the adjudicated rows in `field_inventory[]` | `M4` ¶1 |
| O21 | that array is the inventory passed forward as the next round's `FIELD_INVENTORY` | `M4` ¶1 |
| O22 | the reviewer SHALL NOT echo a secret value, token, or credential | `A4c` ¶1 |
| O23 | it redacts the value and reports the field and locus only | `A4c` ¶1 |
| O24 | a `missing` row on an accepted surface is a gate-producing blocking finding in the tier's own terms | `A4d` ¶1 |
| O25 | `critical` at `poc` and `phase` | `A4d` ¶1 |
| O26 | the tier's blocking severity at `release` | `A4d` ¶1 |
| O27 | with `introduced_by_diff` and `adjacent_scope` set | `A4d` ¶1 |
| O28 | counted toward `blocking_count` and the verdict | `A4d` ¶1 |
| O29 | it SHALL NOT be recorded as an advisory | `A4d` ¶1 |
| O30 | an `unverified` row SHALL NOT be a pass | `A4e` ¶1 |
| O31 | blocking when the accepted success parameters depend on that field | `A4e` ¶1 |
| O32 | otherwise an advisory naming what would qualify it | `A4e` ¶1 |
| O33 | a `missing` row outside the accepted success parameters is `adjacent_scope` | `A4f` ¶1 |
| O34 | and SHALL NOT block | `A4f` ¶1 |
| S1–S4 | all 4 live scenario blocks of this requirement | `M4`, retained byte-identically |

### Coverage: requirement 5 — *Post-archive findings are carry-forward items, not reopened changes* (1692 → 7 delta bodies, 6 scenarios)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | trigger: a reviewer, implementer, or auditor finds a defect or missing verification in an archived change while a later change is active | `M5` ¶1 |
| O2 | recorded as a carry-forward item, not a finding against the active change | `M5` ¶1 |
| O3 | names the archived change | `M5` ¶1 |
| O4 | the active change | `M5` ¶1 |
| O5 | the locus (`path[:symbol]`) | `M5` ¶1 |
| O6 | observed behavior | `M5` ¶1 |
| O7 | required behavior | `M5` ¶1 |
| O8 | evidence | `M5` ¶1 |
| O9 | impact | `M5` ¶1 |
| O10 | whether it affects a later planned change | `M5` ¶1 |
| O11 | every emitting surface, including `opsx-change-writer` and the plan mode of `opsx-implementer`, carries those fields | `A5a` ¶1 |
| O12 | a contract that omits `observed` or `required` is incomplete | `A5a` ¶1 |
| O13 | an item SHALL NOT reopen the archived change | `A5b` ¶1 |
| O14 | SHALL NOT edit its archived delta | `A5b` ¶1 |
| O15 | SHALL NOT insert an unplanned change into the running plan | `A5b` ¶1 |
| O16 | the reviewer SHALL NOT return a `fix` verdict or a non-empty handoff scoped to the archived change | `A5c` ¶1 |
| O17 | a defect newly exposed or worsened by the active diff is reported against the active change | `A5d` ¶1 |
| O18 | with the active locus and the archived origin named | `A5d` ¶1 |
| O19 | `opsx-change-writer` and `opsx-implementer` SHALL NOT repair prior archived findings in a later change | `A5e` ¶1 |
| O20 | including changes 2 and 3 | `A5e` ¶1 |
| O21 | unless the later change's own accepted scope independently requires the behavior | `A5e` ¶1 |
| O22 | they report the finding as out of scope and leave it to the carry-forward record | `A5e` ¶1 |
| O23 | the reviewer keeps the adversarial coverage matrix and `coverage[]` contract for the active change | `A5f` ¶1 |
| O24 | carry-forward classification changes which change owns a finding, not the required coverage | `A5f` ¶1 |
| S1–S6 | all 6 live scenario blocks of this requirement | `M5`, retained byte-identically |

### Coverage: requirement 6 — *The first review is full-scope and every re-review covers the regression surface* (2261 → 8 delta bodies, 8 scenarios)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the first review SHALL be full-scope | `M6` ¶1 |
| O2 | it reads the accepted success parameters | `M6` ¶1 |
| O3 | the proposal | `M6` ¶1 |
| O4 | the design | `M6` ¶1 |
| O5 | the tasks | `M6` ¶1 |
| O6 | the spec deltas | `M6` ¶1 |
| O7 | the actual diff | `M6` ¶1 |
| O8 | the evidence packet | `M6` ¶1 |
| O9 | it enumerates every blocking finding it can establish from that scope | `M6` ¶1 |
| O10 | not only findings visible in the stated diff | `M6` ¶1 |
| O11 | every review SHALL be performed by a fresh independent reviewer | `A6a` ¶1 |
| O12 | never by the writer | `A6a` ¶1 |
| O13 | never by a session the writer spawned | `A6a` ¶1 |
| O14 | the reviewer reviews a frozen diff bound to `REVIEWED_REVISION` | `A6b` ¶1 |
| O15 | or to an immutable accepted candidate | `A6b` ¶1 |
| O16 | a diff that changes during review is reported as a moving target | `A6b` ¶1 |
| O17 | and SHALL NOT be reviewed as a mixed revision | `A6b` ¶1 |
| O18 | the native reviewer body is authored once, client-neutrally, at `core/phase-agents/review.md` | `A6c` ¶1 |
| O19 | rendered to the OpenCode reviewer agent by `scripts/generate-phase-agents.py` | `A6c` ¶1 |
| O20 | distinct from `core/phase-agents/reviewer.md`, the controller-round role body | `A6c` ¶1 |
| O21 | neither body SHALL be substituted for the other | `A6c` ¶1 |
| O22 | the reviewer agent file SHALL NOT be authored or edited by hand | `A6c` ¶1 |
| O23 | the clause records where the body lives and changes no review requirement | not carried (D4) |
| O24 | a re-review reads the corrective diff | `A6d` ¶1 |
| O25 | the prior findings | `A6d` ¶1 |
| O26 | the regression surface the findings could plausibly affect | `A6d` ¶1 |
| O27 | it SHALL NOT review only the last correction | `A6d` ¶1 |
| O28 | it reports each prior finding as closed, still open, or superseded | `A6d` ¶1 |
| O29 | a re-review escalates to full scope only when the corrective diff changed the accepted surface | `A6e` ¶1 |
| O30 | a reviewer SHALL NOT introduce a later current-slice finding when the same evidence was available and the diff has not exposed it | `A6f` ¶1 |
| O31 | such a finding is recorded as a reviewer process defect | `A6f` ¶1 |
| O32 | and SHALL NOT by itself extend the fix cycle | `A6f` ¶1 |
| O33 | new evidence MAY justify a later finding | `A6f` ¶2 |
| O34 | a changed diff MAY justify a later finding | `A6f` ¶2 |
| O35 | a prior finding not actually closed MAY justify a later finding | `A6f` ¶2 |
| O36 | severity SHALL remain stable for the same defect class across rounds | `A6g` ¶1 |
| O37 | a class changes severity only with an explicit adjudication note naming the new evidence | `A6g` ¶1 |
| S1–S8 | all 8 live scenario blocks of this requirement | `M6`, retained byte-identically |

### Coverage: requirement 7 — *Prior blockers close only through a stable identity and structured evidence* (1474 → 5 delta bodies, 4 scenarios)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | every blocking finding carries a stable `blocker_id` derived from its requirement and locus | `M7` ¶1 |
| O2 | never from its severity | `M7` ¶1 |
| O3 | its wording | `M7` ¶1 |
| O4 | its round | `M7` ¶1 |
| O5 | the same defect keeps the same id across rounds | `M7` ¶1 |
| O6 | a renamed or split defect is a new id | `M7` ¶1 |
| O7 | and therefore a new blocker | `M7` ¶1 |
| O8 | the first review returns an empty `prior_blockers[]` | `A7a` ¶1 |
| O9 | a re-review returns a machine-readable `prior_blockers[]` | `A7b` ¶1 |
| O10 | with exactly one entry per prior blocking `blocker_id` from `PRIOR_FINDINGS` | `A7b` ¶1 |
| O11 | `blocker_id`: the stable identity | `A7b` ¶1 |
| O12 | `state`: `closed`, `still_open`, or `superseded` | `A7b` ¶1 |
| O13 | `closure_evidence`: a verifiable path, git object, command, exit code, or count | `A7b` ¶1 |
| O14 | or `none` when it is not closed | `A7b` ¶1 |
| O15 | `superseded_by`: the new `blocker_id` when superseded, or `none` | `A7b` ¶1 |
| O16 | `severity_before` | `A7b` ¶1 |
| O17 | `severity_now` | `A7b` ¶1 |
| O18 | a `closed` entry without verifiable `closure_evidence` is treated as `still_open` | `A7c` ¶1 |
| O19 | a severity downgrade SHALL NOT count as closure | `A7c` ¶1 |
| O20 | a renamed or split defect SHALL NOT count as closure of the original blocker | `A7c` ¶1 |
| O21 | the orchestrator consumes `prior_blockers[]` rather than reconstructing closure from prose | `A7d` ¶1 |
| O22 | an empty or incomplete array after prior blockers fails closed | `A7d` ¶1 |
| O23 | a `closed` entry without verifiable evidence fails closed | `A7d` ¶1 |
| O24 | it SHALL NOT archive | `A7d` ¶1 |
| O25 | and SHALL report the residual blockers with their evidence | `A7d` ¶1 |
| S1–S4 | all 4 live scenario blocks of this requirement | `M7`, retained byte-identically |

### Coverage: requirement 8 — *Reviewers judge the slice's accepted success parameters* (1027 → 5 delta bodies, 5 scenarios)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the reviewer judges only the change's accepted success parameters | `M8` ¶1 |
| O2 | and the coverage matrix derived from them | `M8` ¶1 |
| O3 | it SHALL NOT expand into the next slice's concerns | `M8` ¶1 |
| O4 | hardening the plan did not accept | `M8` ¶1 |
| O5 | or a preferred future design | `M8` ¶1 |
| O6 | a real behavior outside the accepted parameters is recorded as `adjacent_scope` | `A8a` ¶1 |
| O7 | and proposed as a new slice | `A8a` ¶1 |
| O8 | and SHALL NOT block the active change | `A8a` ¶1 |
| O9 | a real defect the accepted scope requires SHALL block | `A8a` ¶1 |
| O10 | an evidence-format preference — log shape, transcript style, artifact type, field ordering, or command spelling — SHALL NOT block when the behavior is otherwise proved | `A8b` ¶1 |
| O11 | a missing preferred artifact SHALL NOT block when an equivalent proof is named | `A8c` ¶1 |
| O12 | the reviewer records the substitution as a note, not a finding | `A8c` ¶1 |
| O13 | a false claim SHALL remain blocking | `A8d` ¶1 |
| O14 | a defect in accepted behavior SHALL remain blocking | `A8d` ¶1 |
| O15 | this requirement lowers ceremony, not truthfulness | `A8d` ¶1 |
| S1–S5 | all 5 live scenario blocks of this requirement | `M8`, retained byte-identically |

### Coverage: requirement 9 — *The reviewer owns coverage and separates current-slice failures from adjacent scope* (979 → 4 delta bodies, 6 scenarios)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the reviewer derives the matrix from the accepted spec, design, and changed surfaces | `M9` ¶1 |
| O2 | the orchestrator SHALL NOT impose a separate matrix | `M9` ¶1 |
| O3 | nor make a missing matrix permission to skip cases | `M9` ¶1 |
| O4 | one `coverage[]` entry per case derived | `A9a` ¶1 |
| O5 | `scope`: `current-slice` or `adjacent` | `A9a` ¶1 |
| O6 | `result`: `covered`, `not-applicable`, or `not-covered` | `A9a` ¶1 |
| O7 | `evidence`: the test, command, or observed reproduction and its result | `A9a` ¶1 |
| O8 | a `not-covered` current-slice case on accepted behavior or a required invariant is blocking | `A9b` ¶1 |
| O9 | a `not-covered` adjacent case is recorded and SHALL NOT block | `A9b` ¶1 |
| O10 | a next-phase case is `adjacent` unless the accepted parameters require the next slice's behavior now | `A9b` ¶1 |
| O11 | an entry that omits `scope` is incomplete | `A9c` ¶1 |
| O12 | a `not-covered` case is not promoted because a later slice will cover it | `A9c` ¶1 |
| S1–S6 | all 6 live scenario blocks of this requirement | `M9`, retained byte-identically |

## Clauses deliberately not carried

One clause is deliberately not carried: index 6's `This clause records where the
native reviewer body lives; it changes no review requirement of this capability`
(O23). It is a self-description, not a duty: its own sentence says it changes no
requirement, and the location duty it disclaims is carried by `A6c`, which states
where the body lives and that it is rendered by
`scripts/generate-phase-agents.py`. Nothing normative is lost. The other deletions
are the pronouns and connectives enumerated in D4. No normative clause, enumerated
item, scope qualifier, or named field has any locus outside this change.

## Scenario preservation

Every `#### Scenario:` block that belongs to the ten rewritten requirements is
present in the delta file with a byte-identical body, line wrapping and blank
lines included (verified by task 5.1's `t3` block and by the CLI's `MODIFIED`
scenario-loss ERROR). There is no untouched requirement in this capability, so the
delta covers the whole live scenario set.

| Requirement (index) | Existing scenarios | Present verbatim |
|---|---|---|
| *Failed reviews produce a self-contained corrective handoff* (0) | Review failure includes actionable findings; Clean review has no corrective handoff; Structured findings accompany the prose handoff; Loci are repository-root-relative; Structured findings do not displace the prose handoff; A blocking finding carries a concrete failure mechanism; An adjacent finding stays out of the corrective handoff; A pre-existing finding is a carry-forward, not a correction; A pass may still report out-of-scope items; A finding without classification is incomplete | 10 / 10 yes |
| *Retry implementers execute the reviewer corrective handoff* (1) | Fresh implementer receives a failed review handoff; Handoff contradicts current change artifacts; A recurring critical requires root-cause reassessment | 3 / 3 yes |
| *Plan-level reviews use an adversarial coverage matrix the reviewer derives* (2) | The reviewer, not the orchestrator, derives the matrix; Error-path cases are required; Cache-collision case is required; Maximum-size case is required; Next-phase compatibility is required | 5 / 5 yes |
| *Reviewers report coverage for every required case* (3) | Uncovered required case blocks acceptance; Not-applicable case is justified; Coverage is machine-readable | 3 / 3 yes |
| *The reviewer adjudicates the persisted-field inventory* (4) | An omitted accepted-surface field blocks; The adjudicated inventory is passed forward; An adjacent-scope omission does not block; An unverified row is not a pass | 4 / 4 yes |
| *Post-archive findings are carry-forward items, not reopened changes* (5) | Reviewing change two finds a defect in change one; A newly exposed defect belongs to the active change; Change writer declines prior archived scope; Implementer declines prior archived scope; Carry-forward does not block the next change by itself; Carry-forward that affects a later change blocks that change | 6 / 6 yes |
| *The first review is full-scope and every re-review covers the regression surface* (6) | The first review establishes the whole accepted surface; A fresh reviewer is used every round; A moving diff fails the review; Serial discovery is a process defect; New evidence permits a later finding; A re-review reads the regression surface; Severity is stable across rounds; The native reviewer body has one authored source | 8 / 8 yes |
| *Prior blockers close only through a stable identity and structured evidence* (7) | The first review has no prior blockers to close; Structured closure evidence permits archive; An empty closure record fails closed; A severity downgrade is not closure | 4 / 4 yes |
| *Reviewers judge the slice's accepted success parameters* (8) | The next slice's concern is adjacent; An evidence-format preference does not block; An equivalent proof is enough; A false claim still blocks; Unaccepted hardening is a follow-up | 5 / 5 yes |
| *The reviewer owns coverage and separates current-slice failures from adjacent scope* (9) | The reviewer derives the matrix; A current-slice gap blocks; An adjacent gap does not block; Next-phase compatibility is adjacent by default; Coverage is machine-readable and scoped; A future slice is not current proof | 6 / 6 yes |

Added, one per ADDED requirement (55): *A handoff section states its own content*;
*A finding that names only a task label is incomplete*; *A finding is established
from the producer, not a double*; *An accepted deferral is disclosed, not filed as
a finding*; *A deferral label does not excuse an unchecked task*; *Both
classification fields decide one classification*; *An unknown classification waits
for the orchestrator*; *Each non-corrective classification has its out-of-scope
entry*; *Every prose finding has a structured twin*; *A reworded finding keeps its
identity*; *A subdirectory-relative locus is rejected*; *A pass reports only
out-of-scope entries*; *A changed findings schema leaves the prose sections
intact*; *An unsafe correction is blocked rather than renegotiated*; *A retry
proves the correction with a focused regression*; *A closed blocker keeps its locus
and explains the earlier miss*; *The orchestrator supplies parameters, not cases*;
*The response envelope is a case of its own*; *An invalid value is a case even
beside a valid default*; *A default-only size check is incomplete*; *A cache change
carries its concurrency cases*; *A next-phase contract is a case before it
changes*; *An uncovered invariant blocks, an uncovered preference does not*; *The
writer's own suite is not the coverage record*; *The ledger cites the report and
copies nothing*; *A rendered field arrives with its six row values*; *The inventory
is handed over unchanged*; *A credential field is reported, not repeated*; *The
dispatched tier decides the missing row's severity*; *An unverified row outside
accepted parameters is an advisory*; *An out-of-scope omission is classified, not
dropped*; *A carry-forward record missing a required field is incomplete*; *No
unplanned change enters the plan*; *An archived defect earns no fix verdict*; *A
newly reachable failure is the active change's*; *A later change declines an
archived defect*; *The active change keeps its coverage matrix*; *A review session
is spawned outside the writer's tree*; *The review names the revision it read*;
*The controller-round body is not the native body*; *Each prior finding is reported
closed, open, or superseded*; *A correction inside the accepted surface stays
scoped*; *A prior blocker not actually closed may be reported again*; *A severity
change names its new evidence*; *A first review reports no closure entries*;
*Three prior blockers get three entries*; *A split blocker does not close the
original*; *An incomplete closure record blocks the archive*; *An accepted-scope
defect still blocks*; *A preferred command spelling is not a finding*; *A
substitution is recorded as a note*; *Lower ceremony does not lower truthfulness*;
*One derived case gets one entry*; *A next-phase case required now becomes
current-slice*; *An entry without a scope is incomplete*.

**Totals:** 54 live scenario blocks, all 54 belonging to the ten rewritten
requirements, all 54 present and byte-identical, 0 altered, 0 absent, 55 added,
109 `#### Scenario:` blocks in the delta file.

Some new scenarios share a subject with a retained one — *A review session is
spawned outside the writer's tree* with *A fresh reviewer is used every round*,
*The review names the revision it read* with *A moving diff fails the review*,
*A default-only size check is incomplete* with *Maximum-size case is required*.
That is duplication of *subject*, not of obligation: the live requirement states
each behaviour once and already carries a scenario for it, so a split of that
requirement necessarily gives the split-off body a scenario with the same subject.
Deduplicating them would be a semantic merge, which the plan's non-goal forbids.

## Cross-capability consistency

The rewritten text was compared against the capabilities earlier batches already
rewrote. Two of them own adjacent ground, and neither is contradicted:

- **`plan-handoff-gate` (batches 9–10).** Its *The classification is derived from
  two reviewer-supplied fields* reads: "The reviewer SHALL supply
  `introduced_by_diff` (`yes|no|unknown`) and `adjacent_scope` (`true|false`) on
  every finding. The orchestrator SHALL derive the classification with this
  precedence: `adjacent_scope: true` → `adjacent_scope`; else `introduced_by_diff:
  yes` → `introduced_by_diff`; else `pre_existing`." `A0f` states the same two
  fields and the same three-step precedence with the reviewer as the classifying
  actor, which is what the live reviewer requirement says. Both texts existed
  before this series; this change preserves the division (the reviewer supplies
  and classifies, the orchestrator derives for the run decision) and changes
  neither owner. Its *Each classification has one disposition* ("Only a blocking
  `introduced_by_diff` finding SHALL earn a scoped fix … `adjacent_scope` findings
  SHALL be recorded as a new slice or follow-up and SHALL NOT be fixed in the
  current change or block it") is the same disposition `A0h` and `A8a` state for
  the reviewer's output. Its *An unknown classification is resolved before a fix*
  ("`unknown` SHALL NOT earn a fix. The orchestrator SHALL resolve it from the
  diff, the accepted scope, and the evidence first") matches `A0g`.
- **`plan-handoff-gate`'s paired requirements.** *Post-archive findings are carried
  forward, not reopened* requires the record to "include the originating archived
  change, the current change, the locus (`path[:symbol]`), observed and required
  behavior, evidence, impact, and whether the item affects a later planned
  change". `M5` names the same eight items as "the archived change, the active
  change, the locus (`path[:symbol]`), observed and required behavior, evidence,
  impact, and whether it affects a later planned change". The vocabulary differs
  only in `originating archived`/`archived` and `current`/`active`, which are the
  live reviewer capability's own words; no field is added, dropped, or redefined.
  *A carry-forward item never reopens the archived change* prohibits reopening,
  editing the archived delta, re-running the review as if active, and inserting an
  unplanned follow-up; `A5b` carries the first, second and fourth of those (the
  live reviewer text never states the third, and this change adds no obligation),
  and `A5c` adds the live reviewer text's own prohibition: no `fix` verdict or
  non-empty handoff scoped to the archived change.
- **`plan-handoff-gate`'s closure and round rules.** *A proper-subset shrink
  continues only with closure evidence* and *A non-shrinking or reshaped blocker
  stops the run* decide the round; `A7b`–`A7d` supply the record those decisions
  read, and `A7d`'s "SHALL NOT archive and SHALL report the residual blockers with
  their evidence" is the same direction as "stop the run … report the residual
  blockers, their evidence, and the operator options". *More fix rounds need an
  authorization recorded once per change* and *No cap override, numeric cap,
  unchanged-diff rule, or inherited budget exists* own the budget; `A6f`'s live
  rule that a late finding "SHALL NOT by itself extend the fix cycle" creates no
  cap and removes none, and `A6e`'s "only when the corrective diff changed the
  accepted surface" is the live escalation rule, not a budget.
- **`plan-authoring-guidance` (batch 8).** *Change authoring enumerates the
  acceptance surface before writing* requires the enumeration this design records
  under *Acceptance surface enumerated before writing*, and *Scenarios and tasks
  cover only the enumerated surface* forbids a review correction adding a behavior
  the enumeration lacks — this change adds no behavior the live text does not
  state, which is the same reason it introduces no `SHALL` predicate.
- **`adaptive-plan-splitting` (batch 3).** *The replacement preserves obligations
  and remaps dependencies* requires that "every parent obligation SHALL map to
  exactly one child, and the union of child obligations SHALL equal the parent's
  obligation set with no missing, extra, or duplicated obligation"; the 251
  coverage rows are this change's version of that invariant across requirement
  boundaries. *Splitting is optional and orthogonal-only* states "There SHALL be no
  mandatory split threshold, no split-or-re-scope decision keyed to a corrective-
  round count, and no corrective-round budget or inheritance"; `A6f` states no
  budget either, and this change creates no split and no child change.
- **`archive-commit-hygiene`.** *An archive-only commit is not completion*: this
  change commits and stages nothing; its post-archive task is the archiver's.

## Observations recorded while authoring

These are findings about the live text, not about this change. None of them is
fixed here (plan *Explicit Non-Goals* and this change's Out of scope), and none
requires a change to `openspec/specs/` in this batch:

1. **The blocker-identity rule is stated twice.** Index 0's `blocker_id` sentence
   (O36–O37) and index 7's opening sentence (O1–O4) both derive the identity from
   requirement and locus and exclude severity, wording, and round. Both are
   preserved (`A0j`, `M7`); merging them would move a clause across a requirement
   boundary.
2. **Two arrays can describe the same finding.** Index 0's `findings` array and
   index 9's `coverage[]` are different contracts (findings versus cases), but
   index 9's entries carry `scope` and `result` while index 0's carry
   `introduced_by_diff` and `adjacent_scope`; neither is declared authoritative
   over the other. Preserved as-is.
3. **Three requirements state the same derivation prohibition.** Index 2 (the
   reviewer derives; the orchestrator SHALL NOT generate, derive, or impose),
   index 3 (the orchestrator keeps no second coverage record) and index 9 (the
   reviewer derives; the orchestrator SHALL NOT impose or treat a missing matrix
   as permission) overlap. All three are preserved at their own loci; the
   duplication is the live text's.
4. **Index 0's `out_of_scope[]` rule has a vacuous edge.** "`out_of_scope[]` SHALL
   be empty when every finding is current-slice scope" plus "a passing verdict MAY
   carry `out_of_scope[]` entries" means a pass with no findings satisfies both
   readings. `A0l` keeps both sentences verbatim and does not resolve the edge.
5. **Index 6's third paragraph denies its own force.** "This clause records where
   the native reviewer body lives; it changes no review requirement of this
   capability" sits inside a requirement that does constrain where the body is
   authored. It is a non-normative disclaimer and is the one clause not carried
   (D4); the duty it disclaims is `A6c`'s.
6. **Index 6's scenario and body disagree on who spawns.** The body says "never by
   a session the writer spawned"; the scenario says "a different session that the
   orchestrator spawned". These are consistent, not contradictory, but the
   requirement never states the orchestrator-spawns rule the scenario asserts.
   `A6a` keeps the body's phrasing and the scenario is retained byte-identically;
   the gap is pre-existing and unrepaired.
7. **The plan's group names are the controller's, not the capability's.** The plan
   names "each finding-classification rule, each closure-evidence obligation, and
   each round-budget rule". No live requirement uses those phrases; D7 maps each
   name to the live clauses that carry it. No clause was added to make a plan name
   appear in prose.
8. **The plan's counts match exactly.** Capability Ownership says
   `reviewer-corrective-handoff` has 10 length findings and no placeholder Purpose;
   `openspec validate reviewer-corrective-handoff --type spec --json` reports the
   ten indices and no other issue. No discrepancy to carry forward.
9. **The plan's framing "the last warning block in the corpus" is accurate and the
   only one.** The corpus command reports 10 length findings in exactly one
   capability and 0 placeholders; no other capability carries a finding, so this
   change's success parameter (zero for this capability *and* a zero-failure
   corpus) is one condition, not two.
10. **`out_of_scope[]` and `findings` are index 0's, `field_inventory[]` is index
    4's, `prior_blockers[]` is index 7's.** Four parallel machine-readable arrays
    with four different owners and no shared schema; preserved, not unified.

## Series allocation (batch 12 of 12)

| Batch | Change | Findings | Deltas |
|---|---|---|---|
| 1 | `condense-single-long-requirement-specs` | 8 | 15 |
| 2 | `condense-adapter-model-configuration-specs` | 6 | 22 |
| 3 | `condense-adaptive-plan-splitting-specs` | 7 | 25 |
| 4 | `condense-archive-commit-hygiene-specs` | 8 | 20 |
| 5 | `condense-authoring-contract-specs` | 9 | 22 |
| 6 | `condense-adapter-and-installer-specs` | 8 | 43 |
| 7 | `condense-phase-agent-generation-specs` | 6 | 19 |
| 8 | `condense-plan-authoring-guidance-specs` | 9 | 48 |
| 9 | `condense-plan-handoff-gate-specs-first` | 10 | 43 |
| 10 | `condense-plan-handoff-gate-specs-second` | 8 | 27 |
| 11 | `condense-plan-run-observability-specs` | 9 | 30 |
| 12 | `condense-reviewer-corrective-handoff-specs` (this change) | 10 | 65 |
| **Total** | **22 capabilities, 12 changes** | **98** | **379** |

The eleven archived batches' delta counts are the series' recorded figures
(15, 22, 25, 20, 22, 43, 19, 48, 43, 27, 30); batches 8, 10 and 11 were
re-confirmed from their archived design documents, where 48, 27 and 30 appear as
their own delta totals. The findings column sums to the plan's baseline of 98
across 22 capabilities: 8 + 6 + 7 + 8 + 9 + 8 + 6 + 9 + 10 + 8 + 9 + 10 = 98. The
delta column sums to 314 for batches 1–11 (15 + 22 + 25 + 20 + 22 + 43 + 19 + 48 +
43 + 27 + 30 = 314), and 314 + 65 = 379 for the series. This change's 10 findings
are the last 10 of the 98; after it archives the findings column is fully cleared
and the corpus exits `0`.

## FIELD_INVENTORY

This capability's delta has no runtime surface: it is requirement prose, and no
artifact here is written, rendered, templated, or carried on a wire. Every field
below already exists in the live text, and this change neither adds nor redefines
one. `source` is the live requirement that states the field; `trust` is which input
is authoritative where the live text says so; `boundary` is the record or scope the
field lives in; `control` is the requirement that now enforces it; `regression` is
the scenario that exercises it.

| Field | Source | Trust | Boundary | Control | Regression |
|---|---|---|---|---|---|
| `fix_prompt`, `LATEST_FIX_PROMPT` | index 0 ¶1, index 1 ¶1 | the reviewer's prose handoff is authoritative corrective scope | the review verdict; the retry dispatch | `M0`, `M1` | *Review failure includes actionable findings*; *Structured findings do not displace the prose handoff* |
| `CHANGE`, `FINDINGS`, `CORRECTIVE GUIDANCE`, `VERIFY` | index 0 ¶1–¶2 | the four section labels are fixed | the corrective handoff | `M0`, `A0a` | *A handoff section states its own content* |
| `findings` | index 0 ¶7–¶8 | mirrors the prose handoff; never displaces it | the review verdict | `A0g`, `A0i`, `A0l`, `A0m` | *Every prose finding has a structured twin*; *A pass reports only out-of-scope entries* |
| `blocker_id` | index 0 ¶8, index 7 ¶1 | stable per defect, from requirement and locus | the finding; the closure record | `A0j`, `M7` | *A reworded finding keeps its identity* |
| `severity` | index 0 ¶8 | reviewer-assigned, stable per defect class per round | the finding | `A0i`, `A6g` | *A severity change names its new evidence* |
| `locus` | index 0 ¶8–¶9 | repository-root-relative path with optional `:<symbol>` | the finding | `A0k` | *A subdirectory-relative locus is rejected* |
| `statement` | index 0 ¶8 | observed and required behavior, in one field | the finding | `A0i` | *Every prose finding has a structured twin* |
| `introduced_by_diff` | index 0 ¶6 | `yes`, `no`, or `unknown`; `unknown` is never a handoff value | every finding | `A0f`, `A0g` | *An unknown classification waits for the orchestrator* |
| `adjacent_scope` | index 0 ¶6 | `true` or `false`; wins the precedence | every finding | `A0f` | *Both classification fields decide one classification* |
| `classification` | index 0 ¶7 | `adjacent_scope` or `pre_existing` in `out_of_scope[]` | `out_of_scope[]` entry | `A0h` | *Each non-corrective classification has its out-of-scope entry* |
| `out_of_scope[]` | index 0 ¶7, ¶10 | non-corrective findings; empty when all are current-slice | the review verdict | `A0h`, `A0l` | *A pass reports only out-of-scope entries* |
| `note` | index 0 ¶5 | the deferral and substitution channel, never a finding | the summary or artifact references | `A0d`, `A8c` | *An accepted deferral is disclosed, not filed as a finding* |
| `blocking_count` | index 4 ¶3 | counts gate-producing rows | the verdict | `A4d` | *The dispatched tier decides the missing row's severity* |
| `field_inventory[]`, `FIELD_INVENTORY` | index 4 ¶1, ¶3 | the reviewer's adjudicated rows are authoritative and are passed forward unregenerated | the review verdict; the next round's dispatch | `A4b`, `M4` | *The inventory is handed over unchanged*; *The adjudicated inventory is passed forward* |
| field, source, trust class, boundary, control, regression | index 4 ¶1 | implementer-declared; reviewer-adjudicated | one inventory row | `A4a`, `M4` | *A rendered field arrives with its six row values* |
| row status: `validated`, `corrected`, `missing`, `unverified` | index 4 ¶2–¶4 | reviewer-adjudicated with evidence | one inventory row | `M4`, `A4d`, `A4e`, `A4f` | *An unverified row is not a pass* |
| archived change, active change, locus, observed, required, evidence, impact, later-change effect | index 5 ¶1 | the carry-forward record is authoritative for ownership | the run ledger | `M5`, `A5a` | *A carry-forward record missing a required field is incomplete* |
| `coverage[]` (`case`, `scope`, `result`, `evidence`) | index 3 ¶1, index 9 ¶1–¶3 | the reviewer's report is the single coverage record | the review verdict | `M3`, `A3c`, `A9a` | *Coverage is machine-readable*; *One derived case gets one entry* |
| `REVIEWED_REVISION` | index 6 ¶2 | the frozen diff identity a review read | the review dispatch and verdict | `A6b` | *The review names the revision it read* |
| `prior_blockers[]` (`blocker_id`, `state`, `closure_evidence`, `superseded_by`, `severity_before`, `severity_now`) | index 7 ¶2–¶3 | the orchestrator's only closure source | the re-review verdict | `A7b`, `A7d` | *Three prior blockers get three entries*; *An incomplete closure record blocks the archive* |
| `PRIOR_FINDINGS` | index 7 ¶2 | the prior blocking set the closure record must cover exactly once | the re-review dispatch | `A7b` | *Three prior blockers get three entries* |
| `core/phase-agents/review.md`, `core/phase-agents/reviewer.md` | index 6 ¶3 | the native body is authored once; the two bodies are not interchangeable | the reviewer instruction source | `A6c` | *The native reviewer body has one authored source* |

## Authoring-time verification record

Every figure in this document was produced by a command run at
`34025125335776e444377b79860325aff13913e6`, in this order, after the four
artifacts reached their final state. The totals were re-measured after the last
edit, as batches 9, 10 and 11's calibration requires.

1. `openspec validate reviewer-corrective-handoff --type spec --json` — one item,
   `valid: true`, ten issues, all `WARNING` `Requirement text is very long` at
   `requirements[0]`–`requirements[9]`, and no issue of any other kind. §Context.
2. A local length script over the same extraction rule (`### Requirement:` to the
   first header, blank and `**X**:` lines dropped, lines trimmed and joined with
   `\n`) printed `3569 846 1287 758 1537 1692 2261 1474 1027 979`, `total reqs
   10`, `scenario count 54`, `sum 15430`. §Context, D5.
3. The delta was written with a one-line marker per MODIFIED block and the live
   scenario blocks were spliced in from `openspec/specs/...` by line range rather
   than retyped; the spliced file reports `109` `#### Scenario:` blocks and `65`
   `### Requirement:` blocks. §Scenario preservation.
4. The combined instrument in `tasks.md` section 5 (the same script the implementer
   will run) exited `0` and printed: `t1 summary: bodies 65 max 484 MODIFIED 10
   ADDED 55 deltas 65`; the ten `t1` lines and ten per-index length lists quoted in
   tasks 2.1–2.10 and 3.1–3.10; `t2 summary: every body has SHALL/MUST and a
   scenario; 55 ADDED bodies each have exactly one`; `t3 live 54 delta 109
   preserved 54 missing 0 altered 0 added 55`; `t4 owned names 10 of 10; untouched
   0` and `t4 duplicate requirement names []`; `t5 rows per requirement [47, 12, 30,
   15, 34, 24, 37, 25, 15, 12] total 251 expected [...] total 251` and `t5 distinct
   loci cited 65 unresolved []`; `t6 addressed [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]`,
   `t6 post-archive requirements 65 scenarios 109 bodies over 500 0 remaining
   findings 0`; `t7 live (SHALL, SHALL NOT, MUST, MUST NOT, MAY) (89, 33, 0, 0, 2)
   delta (93, 33, 0, 0, 2)`; `t8` with three empty missing lists and no case body
   without `where applicable`; `t9 fenced blocks 0`; and the closing `ok:` line.
   D5, D5a, D6, D7, §Obligation coverage.
5. `openspec validate condense-reviewer-corrective-handoff-specs --strict` — exit
   `0`, `Change 'condense-reviewer-corrective-handoff-specs' is valid`.
6. `openspec show condense-reviewer-corrective-handoff-specs --json
   --deltas-only` — `deltaCount 65`, `Counter({'ADDED': 55, 'MODIFIED': 10})`, which
   matches the per-index counts' sum (14 + 4 + 7 + 4 + 7 + 7 + 8 + 5 + 5 + 4).
7. `openspec validate --all --strict --json` — `10 1
   {'reviewer-corrective-handoff': 10} 0 {'items': 30, 'passed': 29, 'failed': 1}`:
   the corpus still carries the ten live findings and no placeholder, and the only
   failed item is `reviewer-corrective-handoff`, which stays red until the delta
   merges.
8. `openspec validate reviewer-corrective-handoff --type spec --strict` — exit
   `1`, ten `Requirement text is very long` lines, `0` placeholder lines. Expected
   before archive (D10).
9. `python3 -m unittest discover -t . -s tests` — `Ran 789 tests`, `OK`, exit `0`.
10. `python3 scripts/generate-phase-agents.py --check` — `ok: 8 generated file(s)
    up to date`, exit `0`.
11. `git status --porcelain -uall` — this change's five files are untracked; the
    only other entries are the sibling change's five pre-existing untracked files
    and `.opsx-controller/.gitignore`, which the dispatch lists as untouched. No
    `M` line appears anywhere, so `openspec/specs/` is unmodified;
    `git diff --cached --name-only` is empty, and `git log --oneline -1` still reads
    `3402512 archive(condense-plan-run-observability-specs): archive completed
    OpenSpec change`.

The corpus' zero-failure exit is **not** in this record: it is the post-archive
task 9.1, and it was not run because the archive commit does not exist.
