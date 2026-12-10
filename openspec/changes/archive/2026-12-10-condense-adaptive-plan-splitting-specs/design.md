# Design: condense-adaptive-plan-splitting-specs

## Context

Finding F1 of `reconcile-agent-first-documentation-and-verify-execution` records that
`openspec validate --all --strict` fails across pre-existing specs after the CLI moved
from 1.9.0 to 2.3.0, with `openspec/specs/` untouched, and defers the repair to a
follow-up series. `condense-single-long-requirement-specs` (batch 1) established the
procedure and `condense-adapter-model-configuration-specs` (batch 2) refined its
coverage-table form; this change follows both. This is batch 3 of 12, for
`adaptive-plan-splitting` — the capability that states when a planned change is the
wrong unit of work and how a preauthorized, exact child set replaces it.

Facts established while authoring this change, at `4d970ab`, all reproduced by the
commands recorded under *Authoring-time verification record* below:

- **The CLI is 2.3.0**, the version that made requirement length a strict-mode failure,
  and the threshold is a constant (`MAX_REQUIREMENT_TEXT_LENGTH = 500`), not project
  configuration.
- **The capability carries seven of the corpus' 84 remaining length findings, and every
  one of its requirements is over the limit.** `openspec validate
  adaptive-plan-splitting --type spec --strict` → exit `1`, with `Requirement text is
  very long` at `requirements[0]` through `requirements[6]`. There is no under-limit
  requirement to leave alone: index 0 *Changes record an advisory sizing observation*,
  1 *Split authorizations are exact, model-level named replacements*, 2 *Split
  eligibility preserves tier, gates, human boundary, and history*, 3 *The replacement
  preserves obligations and remaps dependencies*, 4 *Materialization freezes the donor
  and binds a clean revision before child dispatch*, 5 *Selection, ledger state, resume,
  and idempotence fail closed*, 6 *Splitting is optional and orthogonal-only*.
- **The seven over-length bodies, measured with the validator's own extraction:** 642,
  2500, 801, 709, 1427, 1040, 1750 characters — 8,869 in total, 1.3× to 5.0× the limit.
- **"Requirement text" is the prose before the first `####` header.** It is the
  newline-joined, individually stripped, non-empty body lines, with `**Metadata**:`-style
  lines dropped when other body text remains. Moving detail into a scenario lowers the
  measured length; re-wrapping does not. Line breaks count one character each, which is
  why every rewritten body below is wrapped at roughly 85–90 columns rather than one
  paragraph per line.
- **A delta is one requirement, not one capability section** (batch 1, measured), so this
  change's delta count is its MODIFIED+ADDED requirement count: 25.
- **A MODIFIED block that drops a scenario the main spec still has is an ERROR**, and a
  MODIFIED body over 500 characters is only warned about when it is *longer* than the
  live body. Neither check would catch a 486-character body that lost a clause, so this
  change measures both properties itself.
- **The corpus baseline moved by batches 1 and 2, not by this change.**
  `openspec validate --all --strict --json` reports **84** requirement-length findings
  across 13 capabilities and **3** placeholder-`Purpose` findings, `17 passed, 13 failed`
  out of 30 items. This capability contributes its 7 and no placeholder Purpose.
- **Scenario inventory:** 39 `#### Scenario:` blocks in the capability, 3 to 6 inside
  each of the seven requirements. All 39 stay in their MODIFIED block.
- **Size ratio against batch 2:** batch 2 rewrote 9,129 characters into 22 deltas (415
  characters per delta); this change rewrites 8,869 into 25 deltas (346 per delta). The
  density is higher because this capability's bodies are almost entirely enumerated
  obligations — backticked field names, six eligibility conditions, nine validator
  checks, twelve ledger fields, five prohibitions — with very little restatement to
  delete (design D4).

Overlap with `adopt-openspec-2-compatibility`: the operator ruled on 2026-12-10 that this
series supersedes that change's spec-rewrite tasks 5.1–5.22 in full, and that this series
archives first. That change is another owner's untracked work; nothing here edits it, and
this batch's MODIFIED blocks are written against the live text at `4d970ab`.

## Goals / Non-Goals

**Goals:**

- Make all seven requirement bodies of `adaptive-plan-splitting` readable to 2.3.0 at
  ≤500 characters each, with no obligation, enumerated item, named evidence field, scope
  qualifier, or scenario name lost.
- Prove clause by clause that the exact-authorization rule, the child-dependency rule,
  the obligation map, the aggregate-exit rule, and the no-implicit-authority rule survive
  intact.
- Leave the corpus strictly monotone: after this change archives, this capability
  contributes zero length findings, and no other capability changes.

**Non-Goals:**

- Turning `openspec validate --all --strict` green. That is the series exit condition,
  reachable only after the last batch.
- Changing split-authority semantics, the `split_authorizations` syntax, or the
  controller's split floor.
- Re-litigating what the requirements say. Where a clause is ambiguous or verbose but
  sound, it is preserved rather than clarified (D8).
- Fixing a defect noticed while reading: nothing in this capability's text was found
  defective, so nothing is carried forward on that account.

## Decisions

### D1. Condense first; split only at a behaviour boundary

Per requirement, in this order (the plan's Rewrite Discipline rules 1 and 2):

1. **Condense.** Rewrite to ≤500 characters by deleting restatement, duplicated
   rationale, and words that carry no obligation. No enumerated obligation is demoted
   into a scenario: the six entry fields, the six eligibility conditions, the nine
   validator checks, the twelve ledger fields, and every named prohibition stay in
   requirement prose, because a reader of a requirement must be able to see its own
   scope.
2. **Split.** If the condensed form still exceeds 500 characters because it states two or
   more independent behaviours, split at the behaviour boundary: the MODIFIED requirement
   keeps its original name, its first behaviour, and **all** of its existing scenarios
   (the CLI forbids otherwise); each additional behaviour becomes an ADDED requirement
   with its own name and one new scenario.

Applied here, condensation alone sufficed for exactly one requirement (*Changes record an
advisory sizing observation*, 642 → 465). The other six are 1.4× to 5.0× the limit and
each states between two and six behaviours. The boundaries chosen, and why each is a
behaviour rather than a paragraph:

| Requirement | Behaviour kept in MODIFIED | Behaviours split out |
|---|---|---|
| *Split authorizations are exact, model-level named replacements* | the `split_authorizations` frontmatter list and the six fields each entry must name | model-level-only status and its readers; the plan revision a selection leaves; the validator's slug and parent checks; its dependency checks; its obligation-partition and aggregate-exit checks; the boundary of the validator's proof |
| *Split eligibility preserves tier, gates, human boundary, and history* | the six-condition eligibility predicate, whole | archiving the parent and substituting authority |
| *The replacement preserves obligations and remaps dependencies* | the obligation partition and the aggregate exit | the dependency remap and its rejections |
| *Materialization freezes the donor and binds a clean revision before child dispatch* | the restorable freeze and its blocking rule | who writes and how many writers; the materializer's action set and prohibitions; the read-only verification and remap comparison; the child-dispatch gate |
| *Selection, ledger state, resume, and idempotence fail closed* | the twelve-field ledger record, the state progression, the second-selection refusal | resume semantics; the four fail-closed collision and staleness cases |
| *Splitting is optional and orthogonal-only* | the orthogonal-only rule, the three "no threshold/no round key" clauses, the child's no-inheritance rule, fix-while-narrowing | the sole executor and exact-entry selection; the plan-permitted unpreauthorized path; the plan-reserved approval; the proposed re-scope decision artifact |

Three properties of the split matter and are checked in the coverage tables:

- **No compound obligation is fragmented.** "X only when C" forms stay whole: the six
  eligibility conditions stay in one `eligible only when` predicate, because splitting an
  `and`-conjunction of conditions across requirements would leave each piece an
  incomplete predicate; `permitted only where the plan's own split rules or plan text
  permit it` stays with the change-writer's authoring duty it governs; `SHALL be
  considered only for genuinely orthogonal work or independent deploy/rollback units`
  stays whole; and the materializer's `only exact authorized paths`, `only one writer
  SHALL mutate`, and `SHALL NOT produce, load, or require a compiled manifest` each stay
  with their governing clause.
- **The validator's nine checks are split by subject, not by clause.** One live sentence
  ("The validator SHALL prove the entry's document-checkable exactness: …") enumerates
  checks over three different subjects — the entry set and its slugs, the dependency
  graph, and the obligation partition with the aggregate exit. Each subject becomes one
  ADDED requirement carrying its own subset of the enumeration; the coverage table gives
  every enumerated check exactly one row.
- **The aggregate exit is named in two requirements and belongs to both.** The entry
  field `aggregate_exit` (R1 row O2e) is the shape an entry must declare; the aggregate
  exit as a plan-level completion condition (R3 row O11) is what the replacement must
  prove. Both rows are live sentences; neither is a restatement of the other.

### D2. One live sentence is deleted rather than split, with its locus recorded

The closing sentence of *Changes record an advisory sizing observation* —

> A split SHALL be considered only when the work is genuinely orthogonal — two unrelated
> capabilities — or when the pieces must be delivered as independent deploy/rollback
> units.

— is a restatement of the first sentence of *Splitting is optional and orthogonal-only*
("A split SHALL be considered only for genuinely orthogonal work or independent
deploy/rollback units."), which this same change rewrites and keeps in its MODIFIED
block. Rewrite rule 1 says to delete restatement and duplicated rationale, so the
sentence is deleted here rather than demoted to a scenario or given a requirement of its
own that would duplicate an existing normative rule.

Two things keep the obligation whole, and coverage row O5 records both:

- the normative rule survives unchanged at the sibling delta's MODIFIED paragraph 1, which
  this change authors and which lands in the same archive; the deleted sentence's own
  wording is not byte-identical to that sentence, but the predicate and both disjuncts are;
- the parenthetical gloss — "two unrelated capabilities" — is carried by the retained
  scenario *Orthogonal capabilities are separated* of this very requirement ("combines two
  unrelated capabilities that can be delivered and rolled back independently"), which is
  exactly the case rule 1 permits deleting: an instance list that a scenario already
  carries.

This is the only clause in the change without a locus inside its own delta, and D8's
token audit names it so a reviewer cannot miss it.

### D3. Normative force is preserved by construction, and proved clause by clause

Every rewritten requirement:

- contains `SHALL` or `MUST` in its body (checked by the hygiene gate);
- keeps at least one `#### Scenario:` block (checked by the CLI as
  `REQUIREMENT_NO_SCENARIOS`);
- keeps every existing scenario with a byte-identical body (checked by the CLI as an
  ERROR on MODIFIED blocks, and independently by task 4.2);
- loses no obligation: every `SHALL`/`MUST` clause, every enumerated item inside one, and
  every named evidence field of the original appears either in the rewritten prose or in a
  scenario of the same requirement or of a named sibling delta.

**How a reviewer proves "no obligation lost", requirement by requirement:**

1. Read the original requirement in
   `git show 4d970ab:openspec/specs/adaptive-plan-splitting/spec.md` and number its
   normative clauses `O1…On`, where an enumerated item inside one clause is its own id
   (`O1a`, `O1b`, …).
2. Read the *Obligation coverage* tables below. Each row names one id, the original
   wording it abbreviates, and the locus that now carries it (`M ¶2`, `A "…" ¶1`, `S: …`).
3. For each row, check the locus actually carries that obligation. A row whose locus is a
   scenario must have the obligation in a `THEN`/`AND` step, not in the scenario's prose
   framing.
4. Run the obligation-token loop in `tasks.md` § 4.3: it asserts, mechanically, that a
   distinctive phrase from each original clause group survives somewhere in the delta
   file. It is a sample and cannot prove *meaning*; it proves that no clause group
   vanished silently, which is the failure mode a reader misses. The coverage tables, not
   the token lists, are the authority.
5. A clause with no row is a blocking review finding. A row that points at a locus which
   does not carry the clause is the same finding.

### D4. Seven requirements in one change; 25 deltas, and why that is not overfill

The one-change budget is **at most 10 rewritten requirements**. This change rewrites
seven — the whole capability — and adds eighteen requirements, for 25 deltas.

The plan's allocation table estimated no delta count for this batch. The measured 25 is
above batch 2's 22 and is recorded rather than hidden. The reason is the bodies
themselves: at 642–2500 characters they state 1–6 behaviours and are built out of
enumerations rather than prose, so condensation deletes little. Batch 2 cut 9,129
characters into 22 deltas; this change cuts 8,869 into 25. Three examples of the choice
made in favour of fidelity:

- *Split authorizations are exact, model-level named replacements* alone becomes seven
  requirements, because its nine validator checks audit three different subjects and its
  model-level-only paragraph imposes four separate prohibitions on the field.
- *Materialization freezes the donor and binds a clean revision before child dispatch*
  becomes five. Its second paragraph was nearly folded into two — the materializer's
  action set and its prohibitions in one body, verification and its read-only guarantee
  in another — but that produced a 427-character and a 269-character body guarding
  obligations of different subjects, so the writer-attribution, action-set,
  verification, and dispatch-gate behaviours were kept apart and the prohibitions were
  attached to the action set they bound.
- The two "no round budget" clauses of *Splitting is optional and orthogonal-only* were
  **not** split: the child-inheritance sentence stays in the MODIFIED body verbatim
  alongside the general clause (body 432), because deleting it as restatement would have
  been the second deletion of the batch, and the budget was available to keep it.

The budget that matters is the requirement count (7 ≤ 10) and the reviewability of the
result; delta count is measured and reported, not used as the budget.

### D5. The 10-delta advisory is recorded, not used as the budget

`MAX_DELTAS_PER_CHANGE = 10` lives in `ChangeSchema`, which `openspec validate` never
constructs, so `openspec validate <slug> --strict` does not mention it. `openspec archive`
does, and will print `Proposal warnings in proposal.md (non-blocking): ⚠ Consider
splitting changes with more than 10 deltas`. Batches 1 and 2 recorded the same advisory
with the reasoning this change inherits: a delta is one requirement, so a split adds a
delta that is not a new review unit, and the unit a reviewer inspects is the requirement.
The archiver records the warning once, with this decision as its disposition, as an
accepted advisory and not as a finding.

### D6. Alternatives considered and rejected

- **Condense all seven in place, one delta each.** Rejected: the largest body is 2500
  characters, five times the limit, and six of the seven are over 700. Fitting them
  in-place requires deleting enumerated obligations — the six entry fields, the nine
  validator checks, the twelve ledger fields — which rule 3 forbids.
- **Move the enumerations into scenarios.** Rejected: a reader of *Split eligibility
  preserves tier, gates, human boundary, and history* must see all six conditions, and a
  reader of *Selection, ledger state, resume, and idempotence fail closed* must see all
  twelve ledger fields. This is the silent meaning change rule 3 exists to prevent.
- **Split the six-condition eligibility predicate.** Rejected: it is one `eligible only
  when` conjunction, and splitting it would leave each requirement stating a necessary
  but insufficient condition with no sign that the others exist — the fragmenting that
  rule 2's compound-obligation clause forbids.
- **Give the deleted orthogonality sentence a requirement of its own.** Rejected (D2):
  the capability would then carry one normative rule three times, and the delta would add
  a requirement name that duplicates an existing rule.
- **Split the validator's enumeration by grammar rather than by subject** — one
  requirement per semicolon-separated check. Rejected: that yields nine 60–120-character
  fragments, each unreadable without its siblings, which is the over-fragmentation the
  calibration forbids.
- **Rewrite the main spec directly, with no delta.** Rejected: the archive is the durable
  record of which obligation moved where, and `openspec archive` is the merge path that
  proves the rebuilt spec still validates.
- **Change the constant or drop `--strict`.** Rejected in batch 1 for the series; it is
  not available to a single batch either, and `AGENTS.md` names `--strict` as *the* gate.

### D7. No placeholder `Purpose` here, so no direct main-spec edit in this batch

`adaptive-plan-splitting` opens with a written `## Purpose` and
`openspec validate adaptive-plan-splitting --type spec --strict` reports no `Purpose
section is still a placeholder` warning. The three remaining placeholder Purposes in the
corpus belong to `claude-code-plan-authoring`, `phase-agent-generation` and
`plan-run-observability`, and are owned by batches 5, 7 and 11. This change therefore
makes **no** direct edit under `openspec/specs/`: all of its effect arrives through its
delta at archive time.

### D8. Residual risk: a rewrite can change meaning, and the diff is reviewed for it

The irreducible risk is that condensed prose says something subtly different: a `SHALL
NOT` becomes a `SHALL`, an "or" list becomes "and", a scope qualifier ("not in the
resolved human-gate set", "that requires it", "after all children archive", "when the plan
provides one") disappears, or an ambiguous clause is silently clarified.

Controls, in order:

1. **Verbatim preservation of names and evidence fields.** Every requirement name,
   scenario name, scenario body, backticked field name, state name, directive name, and
   exit behaviour is preserved byte for byte.
2. **No new `SHALL`, no polarity flip.** The only permitted exception is the
   indicative-to-`SHALL` conversion batch 1 recorded for one split-off requirement; this
   change performs **no modal conversion at all**. Every live clause was already modal, so
   validation forced none.
3. **Modal audit.** Live bodies carry 67 `SHALL` and 17 `SHALL NOT`, 0 `MUST`. The delta
   carries 69 `SHALL` and 17 `SHALL NOT`, 0 `MUST`. The movement is +3 framing verbs
   against −1 deleted sentence, not a new obligation in any requirement. The three are
   restatements of two live sentences in the requirements that carry their checks: "The
   validator SHALL prove the entry's document-checkable exactness: …" is restated once for
   each of its three subjects (+2), and "The materializer SHALL revalidate … , and verify
   the selected plan revision …" is restated once for each of the two requirements that
   carry its actions (+1). The one live `SHALL` sentence with no delta counterpart is D2's
   deleted restatement (−1); its `SHALL NOT` twin from *Splitting is optional and
   orthogonal-only* was kept, so no prohibition weakens.
4. **Enumeration audit.** The six entry fields, the six eligibility conditions, the nine
   validator checks, the four dependency rules, the five freeze fields, the twelve ledger
   fields, the four resume rules, the four fail-closed cases, and the nine authority
   clauses are each matched one for one against the original in the coverage tables.
5. **Scenario-name and scenario-body diff.** The CLI enforces the name invariant; task 4.2
   additionally asserts every preserved body is byte-identical, line wrapping included.
6. **`git diff` shape after archive.** Exactly one file,
   `openspec/specs/adaptive-plan-splitting/spec.md`, with the `### Requirement:` and
   `#### Scenario:` headers unchanged except for the eighteen deliberate `## ADDED` blocks
   and the seven rewritten bodies.

A rewrite that cannot pass 1–6 is reverted to a further split rather than argued through.

**Compression notes** — wording changed without a clause changing. Each row names the
coverage row that carries the obligation:

| Locus | Live wording | Delta wording | Why the obligation is unchanged |
|---|---|---|---|
| M1 ¶1 | "Each entry SHALL name:" followed by a six-item bullet list | "Each entry SHALL name exactly one parent change slug …; two or more unique, exact child change slugs; …; and an optional exact donor-path rehome map." | run-in form of the same six items in the same order; the `SHALL name` verb distributes over all of them, and "exactly one parent change slug present in the plan" is preserved verbatim |
| M2 ¶1 | "A split SHALL be eligible only when all of the following hold:" plus six bullets | one `eligible only when` sentence with the same six conditions in the same order | the conjunction is intact; run-in form only |
| M2 ¶1 | "the parent is in the plan" | "the parent is planned" | same predicate over the same document |
| M2 ¶1 | "the parent is unaccepted and not archived" | "the parent is unaccepted and unarchived" | same two states |
| M2 ¶1 | "no child is human-gated, already active as a different change, archived, or already present as a planned node" | "no child is human-gated, already active, archived, or already planned" | the "as a different change" qualifier is carried by the retained scenario *A colliding child slug fails closed* ("an active directory at a planned child slug declares a different change") |
| M2 ¶1 | "every child remains in the parent's phase and inherits the same effective acceptance tier" | "each child stays in the parent's phase with the same effective acceptance tier" | same phase, same inherited tier |
| M2 ¶1 | "the plan's `acceptance` value" | "the plan's `acceptance`" | the backticked key names the value |
| M3 ¶1–¶2 | "the union of child obligations SHALL equal the parent's obligation set with no missing, extra, or duplicated obligation" and the aggregate-exit sentence as two paragraphs | the same two clauses, the second joined with `and` to the checked-tasks prohibition | every clause present; sentence boundary only |
| M3 ¶2 | "The aggregate exit SHALL be a plan-level completion condition …" | same, with "and the parent's checked tasks SHALL NOT be reused as child acceptance" in the same sentence | same two obligations, one sentence |
| A "The validator proves the entry's slug and parent exactness" ¶1 | "The validator SHALL prove the entry's document-checkable exactness: one `split_authorizations` entry per parent slug; …" | "For each entry the validator SHALL prove one `split_authorizations` entry per parent slug; …" | the framing verb is requirement-local here; the enumerated checks are copied verbatim |
| A "A validator pass is not authority over obligation completeness" ¶1 | "It SHALL NOT prove, and SHALL NOT be documented as proving, …" | "The validator SHALL NOT prove, and SHALL NOT be documented as proving, …" | the pronoun is resolved to the requirement's subject; the prohibition is unchanged |
| M4, M5, M6 | — | — | copied verbatim, paragraph boundaries excepted |

### D9. Completion and claim discipline

This change may claim exactly four things when implemented: its own
`openspec validate <slug> --strict` is `0`; every rewritten requirement is ≤500 characters
by the validator's own extraction and shorter than the body it replaces; the scenario set
is preserved byte-identically, with eighteen additions; and the Python suite plus the
phase-agent drift check still pass.

It may **not** claim `openspec validate --all --strict` green. That is the series exit
condition, and it stays red until the last batch lands. This change also does not claim
that `adaptive-plan-splitting` validates strictly *before* archive: its seven over-length
bodies are still live until the delta merges, so the pre-archive check is scoped to this
change's own validity and to the delta's measured lengths, and the post-archive strict
pass for the capability is carried as an unchecked task (`tasks.md` 7.2) with the archiver
as its owner.

## Batch 3 dispositions

Lengths are the validator's extraction. "Existing scenarios" counts the scenarios inside
that requirement in the live spec; all of them stay in the MODIFIED block.

| Requirement | Live | Disposition | New bodies | Deltas | Existing scenarios kept + new |
|---|---|---|---|---|---|
| `Changes record an advisory sizing observation` | 642 | condense only, 1 sentence deleted as restatement (D2) | 465 | 1 | 3 kept + 0 |
| `Split authorizations are exact, model-level named replacements` | 2500 | split, 6 behaviours out | 466 + 393 + 146 + 444 + 314 + 314 + 472 | 7 | 6 kept + 6 new |
| `Split eligibility preserves tier, gates, human boundary, and history` | 801 | split, 1 behaviour out | 486 + 213 | 2 | 6 kept + 1 new |
| `The replacement preserves obligations and remaps dependencies` | 709 | split, 1 behaviour out | 413 + 303 | 2 | 6 kept + 1 new |
| `Materialization freezes the donor and binds a clean revision before child dispatch` | 1427 | split, 4 behaviours out | 254 + 278 + 269 + 427 + 218 | 5 | 6 kept + 4 new |
| `Selection, ledger state, resume, and idempotence fail closed` | 1040 | split, 2 behaviours out | 423 + 382 + 247 | 3 | 6 kept + 2 new |
| `Splitting is optional and orthogonal-only` | 1750 | split, 4 behaviours out | 432 + 233 + 383 + 263 + 435 | 5 | 6 kept + 4 new |
| **Total** | **8,869** | 7 requirements | 25 bodies, longest 486 | **25** | **39 kept + 18 new** |

Post-archive requirement count: 7 live − 7 replaced + 7 rewritten + 18 added = **25**.

## The five obligation groups the plan names

The plan's Scope line names five rules the coverage table must map. Each group's rows are
spread across several deltas; this table is the index.

| Group | Rows | Where the rule now lives |
|---|---|---|
| exact-authorization rule | R1 O1, O2a–O2f, O7, O8; R2 O18; R6 O5–O8, O12–O15 | M1 ¶1, A "The split authorization is model-level plan data only", A "A split archives nothing and substitutes no authority", A "The materializer is the sole executor of a split", A "A plan-permitted unpreauthorized split is authored to the same invariants", A "A plan-reserved split approval is honored, not invented" |
| child-dependency rule | R1 O16–O19; R3 O6–O10; R6 O9, O11 | A "The validator proves the child dependency graph", A "The replacement remaps every dependency edge", A "A plan-permitted unpreauthorized split is authored to the same invariants" |
| obligation map | R1 O2d, O20–O22, O26–O30; R3 O1–O5; R6 O10a | M1 ¶1, A "The validator proves the mapped obligation partition and aggregate exit", A "A validator pass is not authority over obligation completeness", M3 ¶1, A "A plan-permitted unpreauthorized split is authored to the same invariants" |
| aggregate-exit rule | R1 O2e, O23, O24; R3 O11, O12; R6 O10c, O18e | M1 ¶1, A "The validator proves the mapped obligation partition and aggregate exit", M3 ¶2, A "A plan-permitted unpreauthorized split is authored to the same invariants", A "An unauthorized split records a proposed re-scope decision" |
| no-implicit-authority rule | R2 O17, O18; R1 O30; R6 O12–O15 | A "A split archives nothing and substitutes no authority", A "A validator pass is not authority over obligation completeness", A "A plan-reserved split approval is honored, not invented" |

## Obligation coverage (batch 3)

Each row is one normative clause of the main-spec requirement at `4d970ab`, or one
enumerated item inside such a clause, and the locus that now carries it. `M ¶n` is the
MODIFIED requirement's paragraph *n*; `A "…" ¶n` is an ADDED requirement's paragraph *n*;
`S:` is a retained scenario of the MODIFIED block.

### `Changes record an advisory sizing observation` (642 → 465)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | before dispatching implementation for a planned change, the plan-level orchestrator SHALL record an advisory sizing observation | M ¶1 |
| O2a | covering the change's obligations | M ¶1 |
| O2b | expected touched surfaces | M ¶1 |
| O2c | expected review surface | M ¶1 |
| O2d | whether it plausibly closes in one review cycle | M ¶1 |
| O3a | the observation SHALL NOT be a blocking gate | M ¶1 |
| O3b | … a numeric score | M ¶1 |
| O3c | … or a mandatory split trigger | M ¶1 |
| O4 | one cohesive feature SHALL be one node by default, even when a fixed-size heuristic would call it large | M ¶1 |
| O5 | a split SHALL be considered only when the work is genuinely orthogonal — two unrelated capabilities — or when the pieces must be delivered as independent deploy/rollback units | deleted here as restatement (D2): the normative rule is carried verbatim by the MODIFIED ¶1 of `Splitting is optional and orthogonal-only` in this same change; the "two unrelated capabilities" gloss is carried by S: "Orthogonal capabilities are separated" |

### `Split authorizations are exact, model-level named replacements` (2500 → 466 + 393 + 146 + 444 + 314 + 314 + 472)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | plan authoring SHALL support an optional `split_authorizations` frontmatter list | M ¶1 |
| O2a | exactly one parent change slug present in the plan | M ¶1 |
| O2b | two or more unique, exact child change slugs | M ¶1 |
| O2c | each child's exact plan dependencies | M ¶1 |
| O2d | an obligation map assigning every parent obligation to exactly one child | M ¶1 |
| O2e | a non-empty aggregate exit that proves the parent's original success parameters after all children archive | M ¶1 |
| O2f | an optional exact donor-path rehome map | M ¶1 |
| O3 | the field SHALL be model-level plan data only | A "The split authorization is model-level plan data only" ¶1 |
| O4 | it SHALL add no compiled-manifest key | same ¶1 |
| O5 | SHALL NOT be consumed by any compile step | same ¶1, and S: "The authorization is checked without a compiler" (retained) |
| O6a | SHALL NOT create conditional nodes | same ¶1, and S: "The selected plan contains only chosen nodes" (retained) |
| O6b | … or authorize materialization of prose into a replacement | same ¶1 |
| O7 | it SHALL be read by the plan-level `opsx-orchestrator` | same ¶1 |
| O8 | and checked by the read-only structural validator described in `plan-authoring-guidance` | same ¶1 |
| O9 | when an entry is selected, the tracked plan SHALL be revised to contain only the chosen nodes | A "A selected entry leaves only the chosen nodes in the tracked plan" ¶1 |
| O10 | the parent and every unchosen node SHALL be absent | same ¶1 |
| O11 | one `split_authorizations` entry per parent slug | A "The validator proves the entry's slug and parent exactness" ¶1 |
| O12 | a parent that is a declared `### Change:` heading | same ¶1 |
| O13 | non-empty, exact, unique child slugs that are kebab-case | same ¶1 |
| O14 | not equal to the parent | same ¶1 |
| O15 | not reused across entries | same ¶1 |
| O16 | `child_dependencies` and `obligation_map` keyed by exactly those children | A "The validator proves the child dependency graph" ¶1 |
| O17 | every dependency value resolving to a declared change or a declared child | same ¶1 |
| O18 | an acyclic child graph | same ¶1 |
| O19 | every backticked predecessor of the parent in its `**Depends on:**` paragraph kept by at least one child | same ¶1 |
| O20 | every mapped obligation identifier present verbatim in the parent's own `**Scope:**` or `**Success parameters:**` text | A "The validator proves the mapped obligation partition and aggregate exit" ¶1 |
| O21 | assigned to exactly one child | same ¶1, and S: "The validator proves the mapped obligation partition" (retained) |
| O22 | with no child list empty | same ¶1 |
| O23 | a non-empty `aggregate_exit` after trimming | same ¶1 |
| O24 | where a null value or a comment-only value counts as empty | same ¶1 |
| O25 | because an authorized child may be a preauthorized slug with no `### Change:` heading yet, the check SHALL cover slug form and uniqueness rather than the existence of a child heading | A "The validator proves the entry's slug and parent exactness" ¶1 (second sentence) |
| O26 | it SHALL NOT prove, and SHALL NOT be documented as proving, that no obligation in the parent's prose was left unmapped | A "A validator pass is not authority over obligation completeness" ¶1 |
| O27 | that is a review judgment, not a validator proof | same ¶1 (rationale retained) |
| O28 | completeness of the obligation map SHALL remain the orchestrator's selection check and the materializer's verification | same ¶1 |
| O29 | as SHALL whether each individual child needs each predecessor and how successors are rewired | same ¶1 |
| O30 | so a validator pass SHALL NOT be treated as sufficient authority on its own | same ¶1, and S: "A validator pass is not split authority by itself" (retained) |

### `Split eligibility preserves tier, gates, human boundary, and history` (801 → 486 + 213)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | a split SHALL be eligible only when all of the following hold | M ¶1 (`eligible only when`, one conjunction over O2–O7) |
| O2 | the parent is in the plan and is not in the resolved human-gate set | M ¶1, and S: "A human-gated parent is never split" (retained) |
| O3 | the parent is unaccepted and not archived | M ¶1, and S: "An accepted or archived parent is not replaced" (retained) |
| O4 | no child is human-gated | M ¶1 |
| O5 | no child is already active as a different change | M ¶1 (`already active`; the different-change qualifier is carried by the retained scenario "A colliding child slug fails closed" in the MODIFIED block of `Selection, ledger state, resume, and idempotence fail closed`) |
| O6 | no child is archived | M ¶1, and the same retained scenario, which states both the collision and the archived case |
| O7 | no child is already present as a planned node | M ¶1 (`already planned`) |
| O8 | every child remains in the parent's phase | M ¶1 |
| O9 | and inherits the same effective acceptance tier | M ¶1, and S: "The split does not change a gate or tier" (retained) |
| O10 | the plan's `acceptance` value is unchanged | M ¶1 |
| O11 | phase tier unchanged | M ¶1 |
| O12 | gates unchanged | M ¶1, and S: "The split does not change a gate or tier" (retained) |
| O13 | `human_gates` unchanged | M ¶1 |
| O14 | trust or privacy posture unchanged | M ¶1 |
| O15 | acceptance policy unchanged | M ¶1 |
| O16 | no archived change, archived delta, or synced specification is edited | M ¶1 |
| O17 | the parent SHALL NOT be archived or spec-synced as part of the split | A "A split archives nothing and substitutes no authority" ¶1 |
| O18a | the orchestrator's general autonomy SHALL NOT substitute for an exact authorization | same ¶1, and S: "General autonomy is not split authority" (retained) |
| O18b | … a reviewer verdict | same ¶1 |
| O18c | … a passing audit | same ¶1 |
| O18d | … or a supervisor role | same ¶1, and S: "An undeclared supervisor capability fails closed", S: "A provisioned named supervisor selects the same exact entry" (retained) |

### `The replacement preserves obligations and remaps dependencies` (709 → 413 + 303)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | for a selected entry, every parent obligation SHALL map to exactly one child | M ¶1, and S: "Every parent obligation is owned once" (retained) |
| O2 | the union of child obligations SHALL equal the parent's obligation set | M ¶1 |
| O3 | with no missing obligation | M ¶1, and S: "An orphaned obligation blocks the split" (retained) |
| O4 | no extra obligation | M ¶1 |
| O5 | no duplicated obligation | M ¶1, and S: "A duplicated obligation blocks the split" (retained) |
| O6 | every parent predecessor SHALL remain a prerequisite of each entry child that requires it | A "The replacement remaps every dependency edge" ¶1, and S: "Dependency remap preserves each edge" (retained) |
| O7 | no child SHALL depend on the parent | same ¶1, and S: "Dependency remap preserves each edge" (retained) |
| O8 | every existing successor of the parent SHALL depend on all children | same ¶1, and S: "A dropped successor edge is rejected" (retained) |
| O9 | unknown dependency slugs SHALL be rejected | same ¶1 |
| O10 | cross-child dependencies not declared in the authorization SHALL be rejected | same ¶1 |
| O11 | the aggregate exit SHALL be a plan-level completion condition | M ¶2 |
| O12 | proving the parent's original success parameters after all children archive | M ¶2 |
| O13 | the parent's checked tasks SHALL NOT be reused as child acceptance | M ¶2, and S: "Old checkmarks are not child acceptance" (retained) |

### `Materialization freezes the donor and binds a clean revision before child dispatch` (1427 → 254 + 278 + 269 + 427 + 218)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | before rehoming a dirty candidate, the materialization handoff SHALL record a restorable freeze | M ¶1, and S: "A dirty candidate is frozen before rehoming" (retained) |
| O2 | containing the donor identity | M ¶1, and S: "A dirty candidate is frozen before rehoming" (retained) |
| O3 | source and evidence hashes | M ¶1, and S: "A dirty candidate is frozen before rehoming" (retained) |
| O4 | and blob or copy lineage | M ¶1, and S: "A dirty candidate is frozen before rehoming" (retained) |
| O5 | a dirty candidate without a complete freeze record SHALL block the split | M ¶1, and S: "A dirty candidate without a freeze is blocked" (retained) |
| O6 | the materialization SHALL be performed by one named, explicitly authorized writer (`opsx-split-materializer`) | A "One named authorized writer mutates the worktree" ¶1, and S: "No generic writer is substituted" (retained) |
| O7 | or by a named supervision capability that declares the action | same ¶1, and S: "No generic writer is substituted" (retained) |
| O8 | the plan-level conductor SHALL remain read-only | same ¶1 |
| O9 | only one writer SHALL mutate the worktree at a time | same ¶1 |
| O10 | the materializer SHALL revalidate the exact authorization | A "The materializer revalidates, revises, rehomes, and commits" ¶1 |
| O11 | revise the tracked plan | same ¶1 |
| O12 | rehome only exact authorized paths | same ¶1, and S: "The local commit carries only the authorized pathspecs" (new) |
| O13 | make a local commit with explicit pathspecs | same ¶1 |
| O14 | verify the selected plan revision with the read-only structural validator | A "Verification reads the committed plan and confirms the approved remap" ¶1, and S: "Verification runs without a compiler" (retained) |
| O15 | the validator run SHALL confirm that the committed document is structurally valid | same ¶1 |
| O16 | and that the parent is absent | same ¶1 |
| O17 | the materializer SHALL compare its validated node and edge set with the approved remap | same ¶1, and S: "Verification runs without a compiler" (retained) |
| O18 | the verification SHALL be a read of the committed plan document | same ¶1, and S: "A verification that cannot resolve the validator is blocked" (retained) |
| O19a | SHALL NOT produce a compiled manifest | same ¶1 |
| O19b | … load, | same ¶1 |
| O19c | … or require a compiled manifest | same ¶1 |
| O20 | the materializer SHALL NOT push | A "The materializer revalidates, revises, rehomes, and commits" ¶2 |
| O21 | … archive, | same ¶2 |
| O22 | … spec-sync, | same ¶2 |
| O23 | … change product behavior, | same ¶2 |
| O24 | … or edit archived work | same ¶2 |
| O25 | the orchestrator SHALL dispatch no child work until the selected plan revision is committed at `HEAD` | A "No child is dispatched before the revision is bound" ¶1, and S: "No child starts from an unbound revision" (retained) |
| O26 | contains only the chosen nodes | same ¶1 |
| O27 | and the validated node/edge set and plan hash are verified | same ¶1, and S: "Verification runs without a compiler" (retained) |
| O28 | and bound in the ledger | same ¶1, and S: "No child starts from an unbound revision" (retained) |

### `Selection, ledger state, resume, and idempotence fail closed` (1040 → 423 + 382 + 247)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the ledger SHALL record a split selection | M ¶1 |
| O2a | with the authorization hash | M ¶1 |
| O2b | parent | M ¶1 |
| O2c | exact children | M ¶1 |
| O2d | obligation map | M ¶1 |
| O2e | dependency map | M ¶1 |
| O2f | aggregate exit | M ¶1 |
| O2g | base and selected plan hashes | M ¶1 |
| O2h | freeze manifest | M ¶1 |
| O2i | materialization commit | M ¶1 |
| O2j | verification result | M ¶1 |
| O2k | and state | M ¶1 |
| O3 | the only valid state progression SHALL be `selected`, `frozen`, `materialized`, then `bound` | M ¶2, and S: "Resume after a partial materialization reconciles" (retained) |
| O4 | the orchestrator SHALL refuse a second non-terminal selection for the same parent | M ¶2, and S: "A second pending selection is refused" (retained) |
| O5 | on resume it SHALL read the ledger before dispatching work | A "Resume reads the ledger and reconciles or fails closed" ¶1 |
| O6 | a `bound` record with the same plan hash SHALL NOT be materialized again | same ¶1, and S: "Resume after binding is a no-op" (retained) |
| O7 | a partially completed record SHALL be revalidated against its captured hashes | same ¶1, and S: "Resume after a partial materialization reconciles" (retained) |
| O8 | and resumed from the earliest incomplete state | same ¶1 |
| O9 | any parent, child, or plan-hash mismatch SHALL be plan drift | same ¶1, and S: "Plan drift fails closed" (retained) |
| O10 | and SHALL fail closed with a proposed decision | same ¶1 |
| O11 | active or archived child-slug collisions SHALL fail closed | A "Slug collisions, unlisted children, and stale authorizations fail closed" ¶1, and S: "A colliding child slug fails closed" (retained) |
| O12 | child slugs not listed in the exact authorization SHALL fail closed | same ¶1, and S: "An unlisted child slug is refused" (retained) |
| O13 | an unmet prerequisite change SHALL fail closed | same ¶1 |
| O14 | an authorization that no longer matches the plan SHALL fail closed | same ¶1 |
| O15 | rather than overwrite, reorder, or reuse a slug | same ¶1 |

### `Splitting is optional and orthogonal-only` (1750 → 432 + 233 + 383 + 263 + 435)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | a split SHALL be considered only for genuinely orthogonal work or independent deploy/rollback units | M ¶1, and S: "A cohesive change is not split" (retained) |
| O2 | there SHALL be no mandatory split threshold | M ¶1 |
| O3 | no split-or-re-scope decision keyed to a corrective-round count | M ¶1 |
| O4 | and no corrective-round budget or inheritance | M ¶1 |
| O5 | a split child SHALL NOT inherit a corrective-round budget, because there is no such budget | M ¶2 (the rationale clause is kept as the live text's own reason for O4) |
| O6 | when a split is selected, it SHALL be executed by `opsx-split-materializer` | A "The materializer is the sole executor of a split" ¶1, and S: "Orthogonal work is split under exact authority" (retained) |
| O7 | which SHALL be the sole executor of every structural split | same ¶1 |
| O8 | a split SHALL be selected from an exact `split_authorizations` entry when the plan provides one | same ¶1 |
| O9 | where a split is indicated and no exact entry exists, an unpreauthorized split SHALL be permitted only where the plan's own split rules or plan text permit it | A "A plan-permitted unpreauthorized split is authored to the same invariants" ¶1, and S: "A plan-permitted unpreauthorized split is authored then materialized" (retained) |
| O10 | the standard change-writer SHALL then author the child set to the same exactness invariants as an authorization | same ¶1, and S: "A plan-permitted unpreauthorized split is authored then materialized" (retained) |
| O11a | a complete obligation map | same ¶1 |
| O11b | a dependency remap | same ¶1 |
| O11c | and an aggregate exit | same ¶1 |
| O12 | and the materializer SHALL execute it | same ¶1, and S: "A plan-permitted unpreauthorized split is authored then materialized" (retained) |
| O13 | where the plan reserves split approval to the operator, the orchestrator SHALL NOT split autonomously | A "A plan-reserved split approval is honored, not invented" ¶1, and S: "A plan-reserved split approval is honored" (retained) |
| O14 | it SHALL honor the plan's declared operator checkpoint | same ¶1, and S: "A plan-reserved split approval is honored" (retained) |
| O15 | or narrow the change and carry the remainder forward | same ¶1, and S: "Unauthorized split records a proposed decision" (retained) |
| O16 | it SHALL NOT invent a materializer or a plan edit | same ¶1 (second sentence) |
| O17a | when a split is indicated but unauthorized | A "An unauthorized split records a proposed re-scope decision" ¶1, and S: "Unauthorized split records a proposed decision" (retained) |
| O17b | … or the work is cohesive and should not split | same ¶1 |
| O18 | a proposed re-scope/authority decision SHALL be recorded as a ledger artifact | same ¶1 |
| O19a | naming the parent | same ¶1 |
| O19b | the proposed child slugs | same ¶1 |
| O19c | the scope and obligation mapping | same ¶1 |
| O19d | the dependency remap | same ¶1 |
| O19e | the aggregate exit | same ¶1 |
| O19f | and the authority or plan permission that is missing | same ¶1 |
| O20 | it SHALL NOT be returned as a terminal stop | same ¶1 (second sentence), and S: "Independent authorized work continues" (retained) |
| O21 | and SHALL NOT block independent authorized work | same ¶1 (second sentence), and S: "Independent authorized work continues" (retained) |
| O22 | the fix-while-narrowing rule applies to each node from its own blocker identities | M ¶3 |

### Clauses deliberately not carried

One: row O5 of *Changes record an advisory sizing observation*, whose locus is a sibling
delta rather than its own (D2). No other live clause, enumerated item, scope qualifier, or
named evidence field in these seven requirements is left without a locus. The compression
notes in D8 list every wording change that is not a one-for-one copy, and each carries the
same obligation.

## Scenario preservation

Every `#### Scenario:` block that belongs to the seven rewritten requirements is present in
the delta file with a byte-identical body, line wrapping included (verified by task 4.2 and
by the CLI's `MODIFIED` scenario-loss ERROR). Because this change rewrites every
requirement of the capability, no live scenario is expected to be absent from the delta.

### `Changes record an advisory sizing observation` — 3 existing, 0 added

| Scenario | Present verbatim |
|---|---|
| A large cohesive change stays one node | yes |
| Orthogonal capabilities are separated | yes |
| A well-sized change continues | yes |

### `Split authorizations are exact, model-level named replacements` — 6 existing, 6 added

| Scenario | Present verbatim |
|---|---|
| An exact preauthorization is selectable | yes |
| A vague split instruction is not authority | yes |
| The selected plan contains only chosen nodes | yes |
| The validator proves the mapped obligation partition | yes |
| The authorization is checked without a compiler | yes |
| A validator pass is not split authority by itself | yes |

Added, one per ADDED requirement: *The field is not consumed by any compile step*; *An
unchosen node is absent after selection*; *A child slug reused across entries is rejected*;
*A cyclic child graph is rejected*; *An aggregate exit that is a comment only counts as
empty*; *The materializer re-verifies an obligation map the validator passed*.

### `Split eligibility preserves tier, gates, human boundary, and history` — 6 existing, 1 added

| Scenario | Present verbatim |
|---|---|
| A human-gated parent is never split | yes |
| An accepted or archived parent is not replaced | yes |
| General autonomy is not split authority | yes |
| A provisioned named supervisor selects the same exact entry | yes |
| An undeclared supervisor capability fails closed | yes |
| The split does not change a gate or tier | yes |

Added: *A selected split leaves the parent unarchived and unsynced*.

### `The replacement preserves obligations and remaps dependencies` — 6 existing, 1 added

| Scenario | Present verbatim |
|---|---|
| Every parent obligation is owned once | yes |
| An orphaned obligation blocks the split | yes |
| A duplicated obligation blocks the split | yes |
| Dependency remap preserves each edge | yes |
| A dropped successor edge is rejected | yes |
| Old checkmarks are not child acceptance | yes |

Added: *An unknown dependency slug is rejected*.

### `Materialization freezes the donor and binds a clean revision before child dispatch` — 6 existing, 4 added

| Scenario | Present verbatim |
|---|---|
| A dirty candidate is frozen before rehoming | yes |
| A dirty candidate without a freeze is blocked | yes |
| No child starts from an unbound revision | yes |
| Verification runs without a compiler | yes |
| A verification that cannot resolve the validator is blocked | yes |
| No generic writer is substituted | yes |

Added: *A second writer is refused while one writer holds the split*; *The local commit
carries only the authorized pathspecs*; *Verification compares the validated graph with the
approved remap*; *An unchosen node in the committed revision stops dispatch*.

### `Selection, ledger state, resume, and idempotence fail closed` — 6 existing, 2 added

| Scenario | Present verbatim |
|---|---|
| Resume after binding is a no-op | yes |
| Resume after a partial materialization reconciles | yes |
| Plan drift fails closed | yes |
| A colliding child slug fails closed | yes |
| An unlisted child slug is refused | yes |
| A second pending selection is refused | yes |

Added: *A captured child set that differs from the plan is plan drift*; *An unmet
prerequisite change fails closed*.

### `Splitting is optional and orthogonal-only` — 6 existing, 4 added

| Scenario | Present verbatim |
|---|---|
| A cohesive change is not split | yes |
| Orthogonal work is split under exact authority | yes |
| Unauthorized split records a proposed decision | yes |
| A plan-permitted unpreauthorized split is authored then materialized | yes |
| A plan-reserved split approval is honored | yes |
| Independent authorized work continues | yes |

Added: *A structural split is executed by no other worker*; *The authored child set carries
all three exactness invariants*; *No plan edit or improvised materializer is invented*; *The
proposed decision names the missing authority or permission*.

**Totals:** 39 live scenario blocks, 39 present and byte-identical, 0 altered, 0 absent, 18
added, 57 `#### Scenario:` blocks in the delta file.

## Series allocation (batch 3 of 12)

| # | Change | Capability | Reqs | Deltas |
|---|---|---|---|---|
| 1 | `condense-single-long-requirement-specs` (archived 2026-12-10) | 8 capabilities | 8 | 15 (measured) |
| 2 | `condense-adapter-model-configuration-specs` (archived 2026-12-10) | `adapter-model-configuration` | 6 | 22 (measured) |
| **3** | **this change** `condense-adaptive-plan-splitting-specs` | `adaptive-plan-splitting` | 7 | **25 (measured)** |

This batch does not change the plan's remaining allocation. It rewrites the whole of the
capability, so after archive `adaptive-plan-splitting` contributes no length finding and
the corpus drops from 84 to 77.

## Authoring-time verification record

Run from the repository root at `4d970ab` unless stated. Exit codes are as observed;
nothing here is inferred.

| Command | Result |
|---|---|
| `openspec --version` | `2.3.0`, exit `0` |
| `openspec validate adaptive-plan-splitting --type spec --strict` | exit `1`, seven `Requirement text is very long` warnings at `requirements[0]`…`[6]`; no placeholder-`Purpose` warning |
| body lengths via the CLI's extraction on the live file | `642 2500 801 709 1427 1040 1750`, scenario counts `3 6 6 6 6 6 6` |
| `openspec validate --all --strict --json` | **84** requirement-length warnings, **3** placeholder-`Purpose` warnings, `17 passed, 13 failed` out of 30 items |
| `openspec validate condense-adaptive-plan-splitting-specs --strict` | exit `0`, `Change 'condense-adaptive-plan-splitting-specs' is valid` |
| `openspec show condense-adaptive-plan-splitting-specs --json --deltas-only` | `deltaCount 25`, `{'ADDED': 18, 'MODIFIED': 7}` |
| per-body length extraction over the delta file | 25 requirements, longest 486, every body ≤500, every MODIFIED body shorter than its live body |
| scenario comparison live ↔ delta | 57 scenario blocks: 39 live blocks byte-identical, 18 added, 0 altered, 0 dropped |
| `python3 -m unittest discover -t . -s tests` | exit `0` |
| `python3 scripts/generate-phase-agents.py --check` | exit `0`, `ok: 8 generated file(s) up to date` |

The delta semantics this design relies on (one delta per requirement; scenario loss as an
ERROR; the 10-delta advisory appearing only at archive) were measured by batch 1 in a
disposable project outside this repository and are not re-derived here.
