# Design: condense-plan-run-observability-specs

## Context

Finding F1 of `reconcile-agent-first-documentation-and-verify-execution` records
that `openspec validate --all --strict` fails across pre-existing specs after the
CLI moved from 1.9.0 to 2.3.0, with `openspec/specs/` untouched, and defers the
repair to a follow-up series. Batches 1–10 established the procedure this change
follows: `condense-single-long-requirement-specs` (batch 1) the direct-`## Purpose`
edit and the length gate, `condense-adapter-model-configuration-specs` (2) the
coverage-table form, `condense-adaptive-plan-splitting-specs` (3) the split
discipline after review, `condense-archive-commit-hygiene-specs` (4) the
compression record, `condense-authoring-contract-specs` (5) the multi-capability
batch and the `## Purpose` replacement pattern, `condense-adapter-and-installer-specs`
(6) the arity-driven split record, `condense-phase-agent-generation-specs` (7) the
per-file inventory, `condense-plan-authoring-guidance-specs` (8) the
over-fragmentation review and the re-measurement discipline,
`condense-plan-handoff-gate-specs-first` (9) the field and gate inventories, and
`condense-plan-handoff-gate-specs-second` (10) the two-change capability handoff.
This change is batch 11 of 12 and the last batch that touches a placeholder
`Purpose`.

Facts established while authoring this change at `8bda87ed5b9ec4367714ccd76fba73dab090df60`,
all reproduced by the commands recorded under *Authoring-time verification record*
below:

- **The CLI is 2.3.0**, the version that made requirement length a strict-mode
  failure, and the threshold is a constant (`500`), not project configuration.
- **At authoring start the capability carried nine of the corpus' 19 remaining
  length findings and the corpus' only remaining placeholder `Purpose`.**
  `openspec validate plan-run-observability --type spec --json` then reported
  `Requirement text is very long` at `requirements[0]`, `[1]`, `[2]`, `[7]`, `[8]`,
  `[9]`, `[10]`, `[14]` and `[15]`, and `Purpose section is still a placeholder` at
  `overview` line 4. D6 replaces that Purpose; after the edit the same command
  reports the nine length warnings and **no** placeholder.
- **This change owns those nine indices and nothing else.** Indices 3, 4, 5, 6, 11,
  12 and 13 carry no finding and are not rewritten; they keep their live text and
  their 11 scenarios.
- **The nine live bodies, measured with the validator's own extraction:**
  `1991 1139 862 1005 675 717 1018 748 807` — 8,962 characters in total, 1.35× to
  3.98× the limit. The smallest gap to the limit is index 8 at 675; every one of
  the nine exceeds 500 after condensing, because its excess is an enumeration the
  plan's rule 3 protects, so all nine split.
- **The extraction basis.** "Requirement text" is the prose after
  `### Requirement: <name>` up to the first `#{1,6}` header, with blank lines and
  `**X**:`-style lines skipped, each remaining line trimmed and joined with `\n`,
  so **each line break counts as one character**. Wrapping is therefore part of
  the measured length. Every length in this document is that extraction's answer.
  It reproduces the CLI's own reading: it yields the nine over-500 lengths at the
  nine reported indices and keeps indices 3 (267), 4 (214), 5 (400), 6 (290), 11
  (277), 12 (486) and 13 (482) under 500.
- **No body in this change contains a fenced code block**, so no fence line is
  included in any count and the fence-inclusive and fence-exclusive sums coincide
  here.
- **A delta is one requirement, not one capability section**, so this change's
  delta count is its MODIFIED+ADDED requirement count: 30.
- **A MODIFIED block that drops a scenario the main spec still has is an ERROR**,
  and a MODIFIED body over 500 characters is only warned about when it is
  *longer* than the live body. Neither check would catch a 470-character body that
  lost a clause, so this change measures both properties itself.
- **The corpus baseline at `8bda87ed`, before this change's directory existed:**
  `openspec validate --all --strict --json` reports **19** requirement-length
  findings across **2** capabilities (`plan-run-observability` 9,
  `reviewer-corrective-handoff` 10), **1** placeholder-`Purpose` finding, `27
  passed` and `2 failed` out of 29 items. After this change's five files exist and
  its own strict validation passes, the same command reports 30 items with `28
  passed` and `2 failed`; the only movement is this change's own item. After the
  `## Purpose` replacement, the placeholder count is **0**.
- **Scenario inventory:** 38 `#### Scenario:` blocks in the capability. The nine
  rewritten requirements hold 27 of them (3 + 4 + 3 + 2 + 3 + 3 + 3 + 3 + 3); all
  27 stay in their MODIFIED block. The other 11 belong to the seven untouched
  requirements and are absent from this delta.
- **Size shape:** 8,962 live characters become 8,667 delta characters across 30
  bodies (288.9 per body, longest 498). The 295-character net *decrease* is
  measured under the CLI's own extraction; the per-requirement sums are in D1 and
  the disposition table.
- **The fields and paths this change writes about already exist in the live text:**
  `lib/pricing/catalog.toml`, `lib/pricing/loader.py`, `[catalog]`, `[[entries]]`,
  `version`, `updated`, the 13 entry field names, `CatalogLoadError`,
  `ResolvedPrice`, `UnresolvedPrice`, `get_catalog_version()`,
  `cost.pricing_catalog_version`, `.opsx-plan/telemetry/<plan_name>.jsonl`,
  `.opsx-plan/<plan_name>.state.json`, `run_id`, `started_at`, `stage`, `role`,
  `model.provider`, `model.model_id`, `usage.total_tokens`, `cost.status`,
  `cost.estimated_cost`, `duration_ms`, `warnings`, the 11 plan-metric names, the
  13 change-metric names, the eight leaderboard entry figures, `lib.supervisor`,
  and `supervision ledger`. This change introduces no new path, field,
  environment variable, or wire value (D4, `FIELD_INVENTORY`).

## Goals / Non-Goals

**Goals:**

- Make the nine over-length requirement bodies readable to 2.3.0 at ≤500
  characters each, with no obligation, enumerated item, named field, scope
  qualifier, or scenario lost.
- Prove clause by clause that every obligation survives across the nine rewritten
  requirements and the 21 requirements split out of them, including a complete
  inventory of every leaderboard entry field and the rates it names.
- Replace the capability's placeholder `## Purpose` with a written Purpose that
  states what the capability now constrains, editing only that block.
- Leave the ownership boundary exact (nine indices addressed, seven requirements
  untouched) and no other capability's text touched.

**Non-Goals:**

- Touching indices 3, 4, 5, 6, 11, 12 and 13. Their text is not in this delta.
- Changing the aggregator, the telemetry contract, any leaderboard field, any
  pricing field, or any cost formula. The plan puts all of them out of scope, and
  task 8.1 proves no non-artifact path moved.
- Re-litigating what the requirements say. Where a clause is verbose but sound, it
  is preserved rather than clarified (D2, D8).
- Repairing the live defects this batch reads (Observations). The plan's Explicit
  Non-Goals reserve an unrelated repair to a separate change.

## Decisions

### D1. Condense first; split only at a behaviour boundary

Per requirement, in this order (the plan's Rewrite Discipline rules 1 and 2):

1. **Condense.** Delete restatement, duplicated rationale, and words carrying no
   obligation. Every enumerated obligation stays in requirement prose: the 13
   entry fields, the eight load-time validation conditions, the resolver's return
   union and its two reasons, the five plan counts and the three cost breakdown
   counts, the two plan rates and their `None` rules, the three plan sums and
   their qualifiers, the four change statuses, the 13 change-metric fields, the
   cost-comparison rules, the four leaderboard groupings, the eight leaderboard
   entry figures, the full-combination admission rule, the five supervisor-family
   role names, the read-only rule, and the not-reported rule.
2. **Split.** If the condensed form still exceeds 500 characters because it states
   two or more independent behaviours, split at the behaviour boundary: the
   MODIFIED requirement keeps its original name, its first behaviour, and **all**
   of its existing scenarios; each additional behaviour becomes an ADDED
   requirement with its own name and one new scenario.

Applied here, no requirement condenses under the limit without a split: the
smallest live body is 675 (index 8), and after deleting its restatement it still
states the four status conditions *and* a 13-field list, so the only condensation
that reaches 500 deletes fields rule 3 protects. The boundaries chosen, and why
each is a behaviour rather than a paragraph:

| Requirement (live index) | Behaviour kept in MODIFIED | Behaviours split out |
|---|---|---|
| *Pricing catalog stores versioned model pricing entries* (0) | the file location, the `[catalog]` metadata section, and the `[[entries]]` array | four: the six required fields; the seven optional fields; the per-billing-mode population rules; the latest-`effective_date` precedence |
| *Pricing catalog loader validates entries at load time* (1) | the load-time parse-and-validate duty with the required-field, `billing_mode` domain, and `currency` conditions | three: rate presence and sign validation; subscription and date validation; the error's index-and-rule content |
| *Pricing catalog resolver returns typed results for known and unknown models* (2) | the return union with the latest-`effective_date` tie-break and both `reason` values | two: the `ResolvedPrice` field set; the `UnresolvedPrice` field set |
| *Plan-level metrics include completion and cost breakdown* (7) | the five plan counts | three: the two rates with their `None` rules; the three sums with their qualifiers; the three cost breakdown counts |
| *Change-level metrics derive status from state and telemetry together* (8) | the derivation rule and the four statuses | one: the 13 per-change metric fields |
| *Cost aggregates separate estimated from unresolved and unknown costs* (9) | estimated-versus-unresolved separation and the zero-cost contribution rules | two: the unknown-identity separation; the average denominator and its `None` |
| *Model-combination leaderboard groups by stage role* (10) | the four groupings | two: the eight entry figures; the full-combination admission rule |
| *Supervisor-family role usage is excluded…* (14) | the five role names, the exclusion, its input-stream application, and the no-semantics-change prohibition | two: continued visibility outside the leaderboard; the unchanged entry for a change with no supervisor records |
| *Offline metrics aggregation carries no supervisor-ledger dependency* (15) | offline usability, the on-disk input basis, no `lib.supervisor` import, no ledger read | two: the not-reported figures with the tolerated store; the read-only rule |

Three properties of the split matter and are checked in the coverage tables:

- **No compound obligation is fragmented.** "X only when C" forms stay whole: the
  full-combination admission rule keeps "only completed changes" and "all three
  identities known" in one body; the not-reported rule keeps "reported as not
  reported rather than zero" and "a machine that still holds a store aggregates
  without error and without reading it" in one body, because both sentences state
  one behaviour — the ledger is not a dependency.
- **The first behaviour stays in the MODIFIED block.** The MODIFIED body is the
  live body's opening statement in every case, never a later paragraph.
- **No ADDED requirement depends on an antecedent that lives only in a sibling.**
  Each states its own subject: `Each [[entries]] entry`, `Validation`,
  `The aggregator`, `Plan-level aggregation`, `Per-change metrics`, `Cost
  averages`, `Supervisor-family usage`, `The exclusion`, `Aggregation`.

### D2. What is deleted, and what is not

Deletions are limited to list plumbing, duplicated rationale, and illustrative
examples that carry no obligation. The complete list of deleted fragments, with
the row id it was carried under:

| Deleted fragment | From | Why it is not a lost obligation |
|---|---|---|
| the list-intro `for any of the following conditions:` | index 1 | enumeration plumbing; each surviving statement names its own condition set |
| the list-intro `the following metrics from telemetry and state:` | index 7 | the source is stated once in `M7` (`from telemetry and state`); the split-off bodies keep the subject `Plan-level aggregation` |
| the list-intro `Change status SHALL be one of:` | index 8 | plumbing for the four statuses, which state their own conditions in `M8` |
| the list-intro `grouped by:` and its bullet markers | index 10 | plumbing for the four groupings, stated as clauses in `M10` |
| the field markers `(float, optional)` and `(string, optional)` | index 0 | carried as `MAY omit any of them` in `A0b` |
| `Each [[entries]] SHALL include the following fields:` | index 0 | carried as the two lead statements in `A0a` (`SHALL include`, six fields) and `A0b` (`SHALL accept`, seven optional fields) |
| the provider examples `"anthropic"` and `"google"` | index 0 | illustrative; `"openai"` is retained, and an example list is not an obligation |
| the word `model` in `A human-readable model name for reports` | index 0 | `a human-readable name for reports` in `A0a`; `display_name` is defined as a report name for a model entry |
| `any of the following conditions` on `effective_date` | index 1 | `or when effective_date is not a valid ISO-8601 date string` in `A1b` |
| `which remain governed by their existing requirements` | index 14 | restatement of the preceding `SHALL NOT change` prohibition; the grouping, attribution, and placeholder semantics remain governed by indices 5 and 6, which are untouched |
| the adverb `exactly` in `computed exactly as before` | index 14 | `computed as before` in `A14b`; the adverb adds emphasis, not an obligation |

Nothing else is deleted: no normative clause, enumerated item, named field, scope
qualifier, code identifier, path, or scenario count changed. Clause-by-clause
placement is in *Obligation coverage*; each row names one live clause and the
single locus that carries it.

### D3. Normative force is preserved by construction, and proved clause by clause

A rewrite cannot silently weaken a modal verb, so this change counts them. Live
nine requirements versus the 30 delta bodies:

| | SHALL | SHALL NOT | MUST | MUST NOT | MAY |
|---|---|---|---|---|---|
| live (9 requirements) | 38 | 4 | 0 | 0 | 1 |
| delta (30 bodies) | 44 | 4 | 0 | 0 | 2 |

`SHALL NOT`, `MUST` and `MUST NOT` are equal. The two differences are accounted
for in full:

- **+6 `SHALL` — governing-lead restatements, no new duty.** Index 0's single
  *Each `[[entries]]` SHALL include the following fields* becomes two statements
  (`A0a`, `A0b`), +1. Index 1's single *Validation SHALL fail with a
  `CatalogLoadError` for any of the following conditions* becomes three (`M1`,
  `A1a`, `A1b`), +2. Index 7's single *Plan-level aggregation SHALL compute the
  following metrics* becomes four (`M7`, `A7a`, `A7b`, `A7c`), +3. Each
  restatement governs a disjoint subset of the same predicate; none introduces a
  predicate the live text did not state.
- **+1 `MAY` — the optional-field markers become a permission.** Index 0 marks
  seven fields `optional` in the indicative and states one `MAY` (*Multiple
  entries … MAY exist*). `A0b` states `MAY omit any of them` for the seven, and
  `A0d` keeps the `MAY exist`, so the delta carries two `MAY`s. The conversion is
  indicative-to-`MAY` inside a split-off ADDED requirement, forced because a
  split body must state its own permission; it is this change's only modal
  conversion.

`A0b`'s `SHALL accept` is the field-list lead restated for the optional group, and
it is the only `SHALL` in the delta whose predicate wording differs from the live
sentence that governs it (`SHALL include … the following fields`). It says the
same thing: an entry's schema takes these seven typed fields, and an entry may
omit them.

Per-requirement modal profile (live → the sum of that requirement's delta bodies):

| Index | SHALL | SHALL NOT | MUST | MAY |
|---|---|---|---|---|
| 0 | 6 → 7 | 0 → 0 | 0 → 0 | 1 → 2 |
| 1 | 3 → 5 | 0 → 0 | 0 → 0 | 0 → 0 |
| 2 | 5 → 5 | 0 → 0 | 0 → 0 | 0 → 0 |
| 7 | 1 → 4 | 0 → 0 | 0 → 0 | 0 → 0 |
| 8 | 3 → 3 | 0 → 0 | 0 → 0 | 0 → 0 |
| 9 | 5 → 5 | 1 → 1 | 0 → 0 | 0 → 0 |
| 10 | 4 → 4 | 0 → 0 | 0 → 0 | 0 → 0 |
| 14 | 4 → 4 | 2 → 2 | 0 → 0 | 0 → 0 |
| 15 | 7 → 7 | 1 → 1 | 0 → 0 | 0 → 0 |

**No subject is narrowed.** Each MODIFIED body keeps its live subject
(`The pricing catalog`, `The PricingCatalog constructor … Validation`,
`The PricingCatalog.resolve(…) method`, `Plan-level aggregation`, `Per-change
aggregation`, `Every cost aggregate`, `The aggregator`, `Records whose role …`,
`The offline pricing catalog and the offline metrics aggregation`). Each ADDED
body either restates that subject or names the artifact the live sentence names
(`Each [[entries]] entry`, `Validation`, `The CatalogLoadError`, `The
ResolvedPrice`, `The UnresolvedPrice`, `Plan-level aggregation`, `Per-change
metrics`, `The aggregator`, `Cost averages`, `Each leaderboard entry`,
`Supervisor-family usage`, `The exclusion`, `Aggregation`). No `SHALL` is
re-anchored onto a different predicate, and no qualifier — `only`, `all three`,
`at minimum`, `non-null`, `not reported rather than as zero` — is dropped.

### D4. The leaderboard entry-field and rate inventory (plan-named group)

The plan's Scope requires every leaderboard entry field to be accounted for. The
live leaderboard requirement names its fields without defining them, so the
inventory records both the field and where its definition lives. The rewrite adds
no formula and moves no definition.

| Field | Live locus | Delta locus | Definition in the live corpus |
|---|---|---|---|
| the model identifier(s) | index 10, entry-field sentence | `A10a` | index 10's grouping sentence: `model.provider` + `model.model_id`, or the triple for a full combination |
| `implementer_model` | index 10, scenario *Full-combination leaderboard entry* | `M10`, scenario retained | index 10's grouping sentence |
| `reviewer_model` | index 10, scenario *Full-combination leaderboard entry* | `M10`, scenario retained | index 10's grouping sentence |
| `archiver_model` | index 10, scenario *Full-combination leaderboard entry* | `M10`, scenario retained | index 10's grouping sentence |
| `change_count` | index 10, entry-field sentence | `A10a` | not defined in index 10; the entry is per grouping, and its scenario asserts `change_count = 3` for three matching changes |
| `success_rate` | index 10, entry-field sentence | `A10a` | not defined in index 10; index 7 defines the plan-level formula `completed_changes / (completed_changes + failed_changes)` and its scenario asserts `success_rate = 1.0` / `0.5` |
| `first_pass_rate` | index 10, entry-field sentence | `A10a` | not defined in index 10; index 8 defines the per-change boolean `first_pass_review` |
| `average_rounds` | index 10, entry-field sentence | `A10a` | not defined in index 10; index 13 (untouched) computes `average_rounds` and `median_rounds` across completed changes |
| `average_duration_ms` | index 10, entry-field sentence | `A10a` | not defined in index 10; index 13 (untouched) computes `average_duration_implement`, `average_duration_review`, `average_duration_archive` from completed stage records |
| `average_tokens` | index 10, entry-field sentence | `A10a` | not defined in index 10; index 13 (untouched) computes `average_tokens_per_change` |
| `average_cost` | index 10, entry-field sentence | `A10a` | not defined in index 10; index 9 defines the denominator (records with estimated cost, `None` when none) and index 13 (untouched) computes `average_cost_per_change` |

The rates the nine rewritten requirements name, with their definition locus:

| Rate or average | Named at | Defined at | `None` rule |
|---|---|---|---|
| `completion_rate` | index 7 | index 7 → `A7a` | `None` when `total_changes = 0` |
| `success_rate` | index 7 and index 10 | index 7 → `A7a` | `None` when `completed + failed = 0` |
| `first_pass_rate` | index 10 | not defined in index 10; input `first_pass_review` at index 8 → `A8a` | not stated in the live corpus |
| `average_rounds` | index 10 | index 13 (untouched) | index 13: all averages `None` when the denominator is zero |
| `average_duration_ms` | index 10 | index 13 (untouched) | as above |
| `average_tokens` | index 10 | index 13 (untouched) | as above |
| `average_cost` | index 10 | index 9 → `A9b` (denominator) and index 13 (untouched) | `None` when no record has an estimated cost |
| the cost averages generally | index 9 | index 9 → `A9b` | `None` when no records have estimated cost |

The divergences this inventory exposes — a rate named without a formula, and a
denominator stated per record and per change — are pre-existing live conditions.
They are recorded in *Observations* and deliberately not repaired (plan *Explicit
Non-Goals*; rule 4 forbids a semantic change).

### D5. Nine requirements, 30 deltas, and why that is not overfill

One requirement is one review unit; the delta count follows from the behaviour
count. The nine MODIFIED blocks carry 3,526 characters and the 21 ADDED blocks
5,141, for 8,667 characters over 30 bodies — 288.9 per body, longest 498. The
per-index delta counts are `5, 4, 3, 4, 2, 3, 3, 3, 3` and they sum to 30.

No requirement is condensed in place: every one of the nine still exceeds 500
characters after condensation, because its excess is an enumeration that rule 3
protects. That is the difference between this batch and batch 5, where one of nine
condensed in place.

### D6. The placeholder `Purpose` is repaired by a direct main-spec edit

`plan-run-observability` opens with the sentence `openspec archive` writes for a
new capability. A `## Purpose` in a delta is read only when the capability is
created (batch 1 measured this, batch 5 repeated it), so the repair cannot be
expressed as a delta and is made directly in
`openspec/specs/plan-run-observability/spec.md`. The edit is confined to the
`## Purpose` block: `## Requirements` is byte-identical, so the delta still applies
cleanly at archive.

The new Purpose (532 characters; it states what the capability now constrains, not
what it once did):

> This capability constrains how a plan-level run is priced and observed: a
> versioned TOML pricing catalog at `lib/pricing/catalog.toml` whose entries are
> validated at load time and resolved into typed prices; and a read-only metrics
> aggregation over `.opsx-plan/telemetry/<plan_name>.jsonl` and
> `.opsx-plan/<plan_name>.state.json` that reports plan, change, stage, cost, and
> model-combination figures with data-quality warnings, works with no supervisor
> present, and reports the reserved figures it no longer derives as not reported.

The check that can be made **before** archive is narrow on purpose: that the
placeholder sentence is gone, and that the diff is additions inside `## Purpose`.
It is not `--strict` success for the capability, because the nine over-length
bodies are still live until the delta merges and `--strict` therefore still exits
`1` with length warnings. Making that the pass condition would invite the wrong
remedy — editing the bodies directly instead of archiving the delta, which D7
rejects. The full strict pass for the capability is task 9.1, after archive.

### D7. Alternatives considered and rejected

- **Condense all nine in place, one delta each.** Rejected for all nine: at 675 to
  1,991 characters their excess is enumerated content — the 13 entry fields, the
  eight validation conditions, the 13 change-metric fields, the eight leaderboard
  figures, the eleven plan metrics — and the condensation that fits 500 deletes
  items rule 3 protects.
- **Move the enumerations into scenarios.** Rejected: a reader of *Pricing entries
  carry six required fields* must see the six names, and a reader of *A leaderboard
  entry reports its identifiers and seven figures* must see all seven. Rule 1
  permits an instance list to move into a scenario only when that scenario already
  carries it; none of these does. This is the silent meaning change rule 3 exists
  to prevent.
- **Merge index 7's costs with index 9's cost separation.** Rejected: index 7
  states which figures exist, index 9 states how they compare and average; a merge
  would join two subjects and cut against "one behaviour per requirement".
- **Express the `Purpose` repair as a delta.** Rejected: the CLI ignores a delta
  `## Purpose` for an existing capability, so the repair would silently not happen.
- **Collapse index 14's visibility and unchanged-entry sentences into the MODIFIED
  body.** Rejected: at 517 characters the combined body exceeds the limit by 17,
  and the only deletion that fits is the `SHALL NOT alter` prohibition, which
  would flip a `SHALL NOT` into a positive `SHALL`.
- **Cite `reviewer-corrective-handoff` as already rewritten.** Rejected: it is
  batch 12 and its wording is not yet decided; nothing in this change depends on
  it.

### D8. Residual risk: a rewrite can change meaning, and the diff is reviewed for it

The residual risk is unchanged from batches 1–10 and is managed the same way:
every live clause appears in a coverage row with one locus; every deleted
fragment appears in D2's table; a reviewer can compare each delta body against its
live counterpart and its row set. The specific drift this batch could introduce,
and the check that catches it:

- a field name dropped from an enumeration → the coverage rows name each field
  individually, and the *leaderboard entry-field* inventory (D4) names all eight
  entry figures plus the three triple field names;
- a count word (`thirteen`, `seven`, `six`, `eight`) that the body's own list
  contradicts → the verification script counts the backticked names in each list
  body and compares against the word, and the tasks quote both;
- a qualifier lost in condensation (`at minimum`, `non-null`, `only completed
  changes`, `all three`, `not reported rather than as zero`) → each has its own
  coverage row and is quoted in D3's qualifier list.

### D9. Completion and claim discipline

This change may claim exactly five things when implemented: its own `openspec
validate <slug> --strict` is `0`; every rewritten requirement is ≤500 characters
by the validator's own extraction and shorter than the body it replaces; the
scenario set is preserved byte-identically, with 21 additions; the placeholder
`Purpose` is replaced outside the `## Requirements` block; and the Python suite
plus the phase-agent drift check still pass.

It may **not** claim `openspec validate --all --strict` green. That is the series
exit condition, and it stays red until batch 12 lands. This change also does not
claim that the capability validates strictly *before* archive: its nine
over-length bodies are still live until the deltas merge, so the pre-archive check
is scoped to this change's own validity, the deltas' measured lengths, and the
narrow `Purpose` check; the post-archive strict pass for the capability is carried
as an unchecked task (`tasks.md` 9.1) with the archiver as its owner.

## Batch 11 dispositions

Lengths are the validator's extraction. "Existing scenarios" counts the scenarios
inside that requirement in the live spec; all of them stay in the MODIFIED block.

| Requirement (live index) | Idx | Live | Disposition | New bodies | Deltas | Existing scenarios kept + new |
|---|---|---|---|---|---|---|
| *Pricing catalog stores versioned model pricing entries* | 0 | 1991 | split, 4 out | 257 + 498 + 489 + 291 + 172 | 5 | 3 + 4 |
| *Pricing catalog loader validates entries at load time* | 1 | 1139 | split, 3 out | 455 + 318 + 311 + 129 | 4 | 4 + 3 |
| *Pricing catalog resolver returns typed results for known and unknown models* | 2 | 862 | split, 2 out | 481 + 230 + 99 | 3 | 3 + 2 |
| *Plan-level metrics include completion and cost breakdown* | 7 | 1005 | split, 3 out | 398 + 253 + 317 + 142 | 4 | 2 + 3 |
| *Change-level metrics derive status from state and telemetry together* | 8 | 675 | split, 1 out | 421 + 249 | 2 | 3 + 1 |
| *Cost aggregates separate estimated from unresolved and unknown costs* | 9 | 717 | split, 2 out | 368 + 198 + 155 | 3 | 3 + 2 |
| *Model-combination leaderboard groups by stage role* | 10 | 1018 | split, 2 out | 461 + 190 + 305 | 3 | 3 + 2 |
| *Supervisor-family role usage is excluded from the legacy model leaderboard projection* | 14 | 748 | split, 2 out | 355 + 142 + 178 | 3 | 3 + 2 |
| *Offline metrics aggregation carries no supervisor-ledger dependency* | 15 | 807 | split, 2 out | 330 + 365 + 110 | 3 | 3 + 2 |
| **Total** | **9** | **8,962** | 9 split | **30 bodies, longest 498, 8,667 characters, 288.9 per body** | **30** | **27 kept + 21 new** |

Post-archive requirement and scenario counts, derived from the live counts:

- 16 live requirements − 9 replaced + 9 MODIFIED + 21 ADDED = **37**.
- 38 live scenarios − 27 replaced-with-themselves + 27 retained + 21 new = **59**.

The delta's own scenario-block count is 48 (27 retained + 21 new), and the 11
scenario blocks of the seven untouched requirements are absent from it.

## The four obligation groups the plan names

The plan's Scope line names four groups the coverage tables must map. Each group's
rows are spread across several deltas; this table is the index. The plan's names
are the controller's, not the capability's own wording, so each row also names the
live clauses that carry the concept.

| Group | Rows | Where the rule now lives |
|---|---|---|
| the telemetry-input rule | index 5 (untouched) names both input paths; index 6 (untouched) the `run_id` grouping; index 15 O1–O4 the on-disk basis and the two prohibitions | the untouched *Metrics aggregator reads telemetry and state without mutation* and *Aggregator groups records by run_id*; `M15` ¶1 |
| the read-only aggregator rule | index 5 O1 (untouched, `SHALL NOT write to either file`); index 15 O8 | the untouched *Metrics aggregator reads telemetry and state without mutation*; `A15b` ¶1 |
| every leaderboard entry field | index 10 O5–O15, plus the three triple field names in index 10's first scenario | `M10` ¶1, `A10a` ¶1, `A10b` ¶1, and D4's inventory |
| each reporting obligation | index 7 O1–O13; index 8 O1–O19; index 9 O1–O7; index 10 O1–O15; index 15 O5–O8 | `M7` ¶1, `A7a`–`A7c` ¶1, `M8` ¶1, `A8a` ¶1, `M9` ¶1, `A9a`–`A9b` ¶1, `M10` ¶1, `A10a`–`A10b` ¶1, `A15a`–`A15b` ¶1 |

The reporting obligations of indices 11, 12 and 13 — graceful missing-input
handling, the seven warning conditions, and the stage-level statistics — carry no
length finding and are untouched, so they are reported by the live text exactly as
before. They are named here because the plan's fourth group is broader than this
change's delta set; mapping them to a delta would be false.

## Obligation coverage

Each row is one normative clause of the main-spec requirement at `8bda87ed`, or one
enumerated item inside such a clause, and the locus that now carries it. `M<n>` is
the MODIFIED requirement for live index `<n>`; `A<n><letter>` is a requirement
split out of it. `S:` is a retained scenario of the MODIFIED block.

### *Pricing catalog stores versioned model pricing entries* — index 0 (1991 → 257 + 498 + 489 + 291 + 172)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the pricing catalog SHALL be a TOML file at `lib/pricing/catalog.toml` | `M0` ¶1 |
| O2 | a `[catalog]` metadata section with `version` (string) and `updated` (ISO-8601 date string) | `M0` ¶1 |
| O3 | an array of `[[entries]]` where each entry describes a model's pricing | `M0` ¶1 |
| O4 | each `[[entries]]` SHALL include the enumerated fields (governing lead) | `A0a` ¶1, `A0b` ¶1 |
| O5 | `provider` (string, required), the API provider name, e.g. `"openai"`, `"anthropic"`, `"google"` | `A0a` ¶1 |
| O6 | `model_id` (string, required), the canonical model identifier, e.g. `"gpt-4o"` | `A0a` ¶1 |
| O7 | `display_name` (string, required), a human-readable model name for reports | `A0a` ¶1 |
| O8 | `billing_mode` (string, required) SHALL be `"per_token"` or `"subscription"` | `A0a` ¶1 |
| O9 | `currency` (string, required), an ISO 4217 code, e.g. `"USD"` | `A0a` ¶1 |
| O10 | `effective_date` (string, required), the ISO-8601 date the pricing became or becomes effective | `A0a` ¶1 |
| O11 | `input_price_per_mtok` (float, optional), USD per million input tokens for per-token models | `A0b` ¶1 |
| O12 | `output_price_per_mtok` (float, optional) | `A0b` ¶1 |
| O13 | `cached_input_price_per_mtok` (float, optional) | `A0b` ¶1 |
| O14 | `reasoning_price_per_mtok` (float, optional) | `A0b` ¶1 |
| O15 | `subscription_period` (string, optional), `"monthly"` or `"yearly"` | `A0b` ¶1 |
| O16 | `subscription_price` (float, optional), the period price in the specified currency | `A0b` ¶1 |
| O17 | `notes` (string, optional), freeform operator notes about the entry | `A0b` ¶1 |
| O18 | per-token entries SHALL have at minimum `input_price_per_mtok` populated | `A0c` ¶1 |
| O19 | the other per-mtok rate fields are optional | `A0c` ¶1 |
| O20 | subscription entries SHALL have `subscription_period` and `subscription_price` populated | `A0c` ¶1 |
| O21 | multiple entries for the same `(provider, model_id)` pair MAY exist | `A0d` ¶1 |
| O22 | the entry with the latest `effective_date` SHALL be considered the current pricing entry | `A0d` ¶1 |
| S1–S3 | *Valid per-token entry in catalog*, *Valid subscription entry in catalog*, *Multiple entries for same model — latest effective_date wins* | `M0`, retained byte-identically |

### *Pricing catalog loader validates entries at load time* — index 1 (1139 → 455 + 318 + 311 + 129)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the `PricingCatalog` constructor in `lib/pricing/loader.py` SHALL parse the TOML catalog file | `M1` ¶1 |
| O2 | it SHALL validate every `[[entries]]` entry at load time | `M1` ¶2 |
| O3 | validation SHALL fail with a `CatalogLoadError` for the enumerated conditions (governing lead) | `M1` ¶2, `A1a` ¶1, `A1b` ¶1 |
| O4 | a required field is missing or empty (`provider`, `model_id`, `display_name`, `billing_mode`, `currency`, `effective_date`) | `M1` ¶2 |
| O5 | `billing_mode` is not one of `"per_token"` or `"subscription"` | `M1` ¶2 |
| O6 | `currency` is not a valid ISO 4217 three-letter code | `M1` ¶2 |
| O7 | `billing_mode` is `"per_token"` and `input_price_per_mtok` is missing, negative, or zero | `A1a` ¶1 |
| O8 | any present per-mtok rate field contains a negative value (four names) | `A1a` ¶1 |
| O9 | `billing_mode` is `"subscription"` and either `subscription_period` or `subscription_price` is missing | `A1b` ¶1 |
| O10 | `subscription_period` is not one of `"monthly"` or `"yearly"` for a subscription entry | `A1b` ¶1 |
| O11 | `effective_date` is not a valid ISO-8601 date string | `A1b` ¶1 |
| O12 | the `CatalogLoadError` SHALL include the index of the failing entry | `A1c` ¶1 |
| O13 | and a message identifying which validation rule was violated | `A1c` ¶1 |
| S1–S4 | *Missing provider field…*, *Negative input_price_per_mtok…*, *Unknown billing_mode…*, *Subscription entry missing subscription_price…* | `M1`, retained byte-identically |

### *Pricing catalog resolver returns typed results for known and unknown models* — index 2 (862 → 481 + 230 + 99)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | `resolve(provider: str, model_id: str)` SHALL return a `ResolvedPrice` dataclass when a matching entry exists for the pair | `M2` ¶1 |
| O2 | when multiple entries match, the entry with the latest `effective_date` SHALL be returned | `M2` ¶1 |
| O3 | it SHALL return an `UnresolvedPrice` dataclass when no entry matches | `M2` ¶1 |
| O4 | the `reason` field SHALL describe why resolution failed | `M2` ¶1 |
| O5 | `"unknown provider"` when the provider has no entries | `M2` ¶1 |
| O6 | `"unknown model"` when the provider has entries but none match the given `model_id` | `M2` ¶1 |
| O7 | `ResolvedPrice` SHALL include `provider`, `model_id`, `display_name`, `billing_mode`, `currency` | `A2a` ¶1 |
| O8 | per-mtok rates or `None` | `A2a` ¶1 |
| O9 | subscription fields or `None` | `A2a` ¶1 |
| O10 | `effective_date`, `notes` | `A2a` ¶1 |
| O11 | `UnresolvedPrice` SHALL include `provider` | `A2b` ¶1 |
| O12 | `model_id` as provided to the call | `A2b` ¶1 |
| O13 | and `reason` | `A2b` ¶1 |
| S1–S3 | *Resolve known per-token model*, *Resolve unknown model for known provider*, *Resolve unknown provider* | `M2`, retained byte-identically |

### *Plan-level metrics include completion and cost breakdown* — index 7 (1005 → 398 + 253 + 317 + 142)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | plan-level aggregation SHALL compute the enumerated metrics from telemetry and state (governing lead, with the source) | `M7` ¶1 |
| O2 | `total_changes`: count of all changes in the plan manifest | `M7` ¶1 |
| O3 | `completed_changes`: changes where plan state marks them done | `M7` ¶1 |
| O4 | `failed_changes`: changes that failed, including max-rounds exceeded | `M7` ¶1 |
| O5 | `blocked_changes`: changes explicitly marked blocked in plan state | `M7` ¶1 |
| O6 | `incomplete_changes`: remaining changes not yet finished | `M7` ¶1 |
| O7 | `completion_rate`: `completed_changes / total_changes`, or `None` when `total_changes = 0` | `A7a` ¶1 |
| O8 | `success_rate`: `completed_changes / (completed_changes + failed_changes)`, or `None` when the denominator is zero | `A7a` ¶1 |
| O9 | `total_duration_ms`: sum of `duration_ms` for all completed stage records | `A7b` ¶1 |
| O10 | `total_tokens`: sum of `usage.total_tokens` for records where it is non-null | `A7b` ¶1 |
| O11 | `total_estimated_cost`: sum of `cost.estimated_cost` for records where `cost.status = "estimated"` | `A7b` ¶1 |
| O12 | the cost breakdown counts `estimated_cost_changes`, `unresolved_cost_changes`, `unknown_cost_changes` | `A7c` ¶1 |
| S1–S2 | *Plan metrics for a completed 2-change run*, *Plan metrics for a partially complete run* | `M7`, retained byte-identically |

### *Change-level metrics derive status from state and telemetry together* — index 8 (675 → 421 + 249)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | per-change aggregation SHALL derive status from plan state, authoritative for "is this change done?" | `M8` ¶1 |
| O2 | combined with telemetry, authoritative for stage outcomes | `M8` ¶1 |
| O3 | `"completed"`: plan state marks the change done | `M8` ¶1 |
| O4 | `"failed"`: plan state marks it done and telemetry shows non-passing outcomes | `M8` ¶1 |
| O5 | `"blocked"`: plan state marks it blocked | `M8` ¶1 |
| O6 | `"incomplete"`: plan state does not mark it done | `M8` ¶1 |
| O7 | per-change metrics SHALL include `change_id` | `A8a` ¶1 |
| O8 | `status` | `A8a` ¶1 |
| O9 | `total_rounds` | `A8a` ¶1 |
| O10 | `duration_ms` | `A8a` ¶1 |
| O11 | `tokens` | `A8a` ¶1 |
| O12 | `estimated_cost` | `A8a` ¶1 |
| O13 | `cost_status` | `A8a` ¶1 |
| O14 | `first_pass_review` | `A8a` ¶1 |
| O15 | `review_failures` | `A8a` ¶1 |
| O16 | `no_progress` | `A8a` ¶1 |
| O17 | `max_rounds_exceeded` | `A8a` ¶1 |
| O18 | `archive_failed` | `A8a` ¶1 |
| O19 | `fast_check_failed` | `A8a` ¶1 |
| S1–S3 | *Completed change with first-pass review*, *Failed change with max rounds*, *Blocked change with no recent telemetry* | `M8`, retained byte-identically |

### *Cost aggregates separate estimated from unresolved and unknown costs* — index 9 (717 → 368 + 198 + 155)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | every cost aggregate SHALL separate records with `cost.status = "estimated"` from `"unresolved"` or `"unavailable"` | `M9` ¶1 |
| O2 | the aggregator SHALL also separate records with unknown model identity (`model.provider` or `model.model_id` null) from known identity with unresolved pricing | `A9a` ¶1 |
| O3 | zero estimated cost (`estimated_cost = 0.0`) is distinct from absent cost | `M9` ¶1 |
| O4 | zero-cost records SHALL contribute to cost sums and averages | `M9` ¶1 |
| O5 | records with unresolved or unavailable cost status SHALL NOT contribute to cost sums or averages | `M9` ¶1 |
| O6 | averages SHALL use only the count of records with estimated cost as the denominator | `A9b` ¶1 |
| O7 | when no records have estimated cost, the average SHALL be `None` | `A9b` ¶1 |
| S1–S3 | *Mixed estimated and unresolved costs*, *All costs unresolved*, *Zero estimated cost is included* | `M9`, retained byte-identically |

### *Model-combination leaderboard groups by stage role* — index 10 (1018 → 461 + 190 + 305)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | implementer model: `model.provider` + `model.model_id` from records where `stage = "implement"` | `M10` ¶1 |
| O2 | reviewer model: the same pair from `stage = "review"` records | `M10` ¶1 |
| O3 | archiver model: the same pair from `stage = "archive"` records | `M10` ¶1 |
| O4 | full combination: the triple `(implementer_model, reviewer_model, archiver_model)` from each change's latest implement, review, and archive records | `M10` ¶1 |
| O5 | each entry SHALL include the model identifier(s) | `A10a` ¶1 |
| O6 | `change_count` | `A10a` ¶1 |
| O7 | `success_rate` | `A10a` ¶1 |
| O8 | `first_pass_rate` | `A10a` ¶1 |
| O9 | `average_rounds` | `A10a` ¶1 |
| O10 | `average_duration_ms` | `A10a` ¶1 |
| O11 | `average_tokens` | `A10a` ¶1 |
| O12 | `average_cost` | `A10a` ¶1 |
| O13 | full-combination entries include only completed changes with all three model identities known | `A10b` ¶1 |
| O14 | changes with unknown identity for any role are excluded from the full-combination leaderboard | `A10b` ¶1 |
| O15 | but included in per-role leaderboards where that role's identity is known | `A10b` ¶1 |
| S1–S3 | *Full-combination leaderboard entry*, *Unknown model excluded from full combination*, *Per-role leaderboard with partial model identity* | `M10`, retained byte-identically |

### *Supervisor-family role usage is excluded from the legacy model leaderboard projection* — index 14 (748 → 355 + 142 + 178)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | records whose `role` names a supervisor-family role — `supervisor`, `supervised_author`, `acceptance_reviewer`, `fixer`, `verifier` | `M14` ¶1 |
| O2 | SHALL be excluded from the legacy per-change model leaderboard projection | `M14` ¶1 |
| O3 | the exclusion SHALL be applied to the leaderboard's input stream | `M14` ¶1 |
| O4 | it SHALL NOT change the leaderboard's grouping, attribution, or placeholder semantics | `M14` ¶1 |
| O5 | those semantics remain governed by their existing requirements | not carried — restatement of O4 (D2) |
| O6 | supervisor-family usage SHALL remain visible in per-role telemetry and core metrics | `A14a` ¶1 |
| O7 | only the legacy model leaderboard projection excludes it | `A14a` ¶1 |
| O8 | the exclusion SHALL NOT alter leaderboard entries for changes with no supervisor-family records | `A14b` ¶1 |
| O9 | their model-combination triples and aggregate values SHALL be computed exactly as before | `A14b` ¶1 |
| S1–S3 | *Supervisor-role usage does not pollute the leaderboard*, *Legacy leaderboard entries are unchanged*, *Excluded usage remains visible elsewhere* | `M14`, retained byte-identically |

### *Offline metrics aggregation carries no supervisor-ledger dependency* — index 15 (807 → 330 + 365 + 110)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the offline pricing catalog and the offline metrics aggregation SHALL remain usable with no deterministic runtime and no supervisor present | `M15` ¶1 |
| O2 | the aggregation SHALL compute every figure it reports from telemetry and state records already stored on disk | `M15` ¶1 |
| O3 | it SHALL import no `lib.supervisor` module | `M15` ¶1 |
| O4 | and SHALL read no supervision ledger | `M15` ¶1 |
| O5 | the job-level reserved-cost, reserved-elapsed, and reservation-count figures previously derived from the supervisor ledger SHALL be reported as not reported rather than as zero | `A15a` ¶1 |
| O6 | so a reader cannot mistake an absent component for a measured one | `A15a` ¶1 |
| O7 | a machine that still holds a supervisor store SHALL aggregate without error and without reading it | `A15a` ¶1 |
| O8 | aggregation SHALL remain read-only: it SHALL NOT create, modify, or delete a telemetry, state, or ledger file | `A15b` ¶1 |
| S1–S3 | *Reserved totals are reported as not reported*, *A legacy supervisor store is inert*, *The aggregation imports no supervisor module* | `M15`, retained byte-identically |

## Clauses deliberately not carried

One clause is deliberately not carried: index 14's `which remain governed by their
existing requirements` (O5), whose prohibition is already stated by O4 and whose
governors — the read-only requirement at index 5 and the `run_id` grouping at index
6 — are untouched. The remaining deletions are the list plumbing, optional-field
markers, and illustrative examples enumerated in D2. No normative clause,
enumerated item, scope qualifier, or named field has any locus outside this
change.

## Scenario preservation

Every `#### Scenario:` block that belongs to the nine rewritten requirements is
present in the delta file with a byte-identical body, line wrapping included
(verified by task 5.2 and by the CLI's `MODIFIED` scenario-loss ERROR).

| Requirement (index) | Existing scenarios | Present verbatim |
|---|---|---|
| *Pricing catalog stores versioned model pricing entries* (0) | Valid per-token entry in catalog; Valid subscription entry in catalog; Multiple entries for same model — latest effective_date wins | 3 / 3 yes |
| *Pricing catalog loader validates entries at load time* (1) | Missing provider field raises CatalogLoadError; Negative input_price_per_mtok raises CatalogLoadError; Unknown billing_mode raises CatalogLoadError; Subscription entry missing subscription_price raises CatalogLoadError | 4 / 4 yes |
| *Pricing catalog resolver returns typed results for known and unknown models* (2) | Resolve known per-token model; Resolve unknown model for known provider; Resolve unknown provider | 3 / 3 yes |
| *Plan-level metrics include completion and cost breakdown* (7) | Plan metrics for a completed 2-change run; Plan metrics for a partially complete run | 2 / 2 yes |
| *Change-level metrics derive status from state and telemetry together* (8) | Completed change with first-pass review; Failed change with max rounds; Blocked change with no recent telemetry | 3 / 3 yes |
| *Cost aggregates separate estimated from unresolved and unknown costs* (9) | Mixed estimated and unresolved costs; All costs unresolved; Zero estimated cost is included | 3 / 3 yes |
| *Model-combination leaderboard groups by stage role* (10) | Full-combination leaderboard entry; Unknown model excluded from full combination; Per-role leaderboard with partial model identity | 3 / 3 yes |
| *Supervisor-family role usage is excluded…* (14) | Supervisor-role usage does not pollute the leaderboard; Legacy leaderboard entries are unchanged; Excluded usage remains visible elsewhere | 3 / 3 yes |
| *Offline metrics aggregation carries no supervisor-ledger dependency* (15) | Reserved totals are reported as not reported; A legacy supervisor store is inert; The aggregation imports no supervisor module | 3 / 3 yes |

Added, one per ADDED requirement (21): *A complete required field set is a valid
entry*; *An optional field is read when an entry carries it*; *Each billing mode
satisfies its own population rule*; *A later entry supersedes an earlier one*;
*Zero input rate raises CatalogLoadError*; *Invalid effective date raises
CatalogLoadError*; *A load error names the failing entry index*; *A resolved price
echoes absent fields as none*; *An unresolved price echoes the requested
identifiers*; *A plan of no changes has no rates*; *A null token count is left out
of the token sum*; *Each cost status has its own count*; *A change metric exposes
all thirteen fields*; *Unknown identity is not counted as unresolved pricing*; *A
single estimated record sets the average*; *An entry reports the model and all
seven figures*; *An incomplete change stays out of the combination roll-up*;
*Excluded usage stays in per-role telemetry*; *A clean change is unaffected by
another change's supervisor records*; *A reserved figure never reads as zero*; *The
aggregation leaves its input files byte-identical*.

**Totals:** 38 live scenario blocks, 27 of them belonging to the nine rewritten
requirements, all 27 present and byte-identical, 0 altered, 0 absent among the
rewritten set, 21 added, 48 `#### Scenario:` blocks in the delta file. The 11
blocks absent from the delta are the scenarios of the seven under-limit
requirements and are unaffected.

Two of the new scenarios share a subject with a retained one — *Excluded usage
stays in per-role telemetry* with *Excluded usage remains visible elsewhere*, and
*A clean change is unaffected by another change's supervisor records* with *Legacy
leaderboard entries are unchanged*. That is duplication of *subject*, not of
obligation: index 14 states each of those behaviours once and already carries a
scenario for it, so a split of that requirement necessarily gives the split-off
body a scenario with the same subject. Deduplicating them would be a semantic
merge, which the plan's non-goal forbids.

## Observations recorded while authoring

These are findings about the live text, not about this change. None of them is
fixed here (plan *Explicit Non-Goals* and this change's Out of scope), and none
requires a change to `openspec/specs/` in this batch:

1. **`input_price_per_mtok` is both optional and required.** Index 0's field list
   marks it `(float, optional)`, index 0's third paragraph requires it "at
   minimum" for per-token entries, and index 1 raises `CatalogLoadError` when it is
   missing for a per-token entry. The three statements coexist in the live text;
   the rewrite preserves all three (`A0b` `MAY omit any of them`, `A0c` the
   per-token minimum, `A1a` the load-time failure). Verified as a real live
   condition, preserved and not repaired.
2. **Two different cost-average denominators are stated.** Index 9 says averages
   use "only the count of records with estimated cost as the denominator"; index 13
   (untouched) computes `average_cost_per_change` "using only completed changes with
   at least one estimated cost record". A record count and a change count are not
   the same denominator. Both survive — `A9b` for the former, live index 13 for the
   latter — and this change does not reconcile them.
3. **Leaderboard rates are named without formulas.** Index 10 names `success_rate`,
   `first_pass_rate`, `average_rounds`, `average_duration_ms`, `average_tokens` and
   `average_cost` and defines none of them; the definitions live in indices 7, 8, 9
   and 13 (D4's inventory). `A10a` names the fields and invents no formula, so a
   reader must consult the sibling requirements. This is pre-existing.
4. **The read-only rule is stated twice live.** Index 5 says the aggregator "SHALL
   NOT write to either file" and index 15 says aggregation "SHALL NOT create,
   modify, or delete a telemetry, state, or ledger file". Index 5 is under the limit
   and untouched; index 15's sentence becomes `A15b`. Both remain, and `A15b` is
   the broader one because it covers the ledger too.
5. **Index 15 states the no-ledger-read prohibition twice.** "SHALL read no
   supervision ledger" in the first paragraph and "without reading it" in the
   second are the same duty stated twice. The rewrite keeps both (`M15`, `A15a`)
   because each sits in a different behaviour.
6. **`display_name` is described with a drop I had to make for length.** `A0a`
   reads "a human-readable name for reports"; the live text reads "A human-readable
   model name for reports". The word `model` is the only semantic word removed
   anywhere in this batch, and D2 records it.
7. **The plan's group names are the controller's, not the capability's.** The
   plan's Scope names "the telemetry-input rule", "the read-only aggregator rule",
   "every leaderboard entry field", and "each reporting obligation". No live
   requirement uses the first two phrases; the input contract is stated by the
   untouched index 5, and the read-only rule is stated by index 5 and index 15. The
   group index maps each name to the clauses that actually carry it; no clause was
   added to make the plan's names appear in prose.
8. **The plan's counts match exactly.** Capability Ownership says
   `plan-run-observability` has 9 length findings and 1 placeholder Purpose;
   `openspec validate plan-run-observability --type spec --json` reports the nine
   indices above plus the `overview` line-4 placeholder. No discrepancy to carry
   forward.
9. **The placeholder sentence names the archived change that created it**
   (`2026-07-05-define-plan-run-telemetry-schema`). The replacement Purpose states
   the capability's current constraints and names no archived change, matching the
   pattern batch 5 used.

## Cross-capability comparison

The rewritten text was compared against the capabilities earlier batches already
rewrote, and against the live text of the capability batch 12 will rewrite. No
clause of those is contradicted:

- `plan-authoring-guidance`: *Change authoring enumerates the acceptance surface
  before writing*, *Scenarios and tasks cover only the enumerated surface* ("A
  behavior absent from the enumeration SHALL NOT be added to the change later as a
  review correction"), and *A named surface is a distinct externally observable
  contract*. This change adds no behaviour that the plan's Scope and this design's
  enumeration do not contain, and the 21 new scenarios accompany behaviours the
  live text already states.
- `plan-handoff-gate`: *Post-archive findings are carried forward, not reopened*
  (the record names the archived change, the current change, the locus, observed
  and required behavior, evidence, impact, and whether it affects a later planned
  change). No archived change's text was read as a defect to repair in this batch,
  so this change carries no `carry_forward` item.
- `archive-commit-hygiene`: *An archive-only commit is not completion* and *The
  dated archive directory is staged and committed with the archive commit*. This
  change commits and stages nothing; its post-archive task is the archiver's.
- Batch 5 contracts: *Claude authoring reports validation truthfully* (report a
  diagnostic as an authoring defect rather than claiming success) — this change
  claims only what tasks 6–7 measure and reports the corpus gate as still red;
  *Claude authoring requires no compile prerequisite*; and
  `task-completeness-gates`' *Manual task marker convention* — no task in this
  change is marked manual, because every step is a command an agent can run.
- `reviewer-corrective-handoff` is batch 12 and **not yet rewritten**. Nothing in
  this change quotes, anticipates, or depends on its future wording; the capability
  appears only in the corpus after-counts, by its live requirement count.

## FIELD_INVENTORY

This capability's delta has no runtime surface: it is requirement prose, and no
artifact here is written, rendered, templated, or carried on a wire. Every field
below already exists in the live text, and this change neither adds nor redefines
one. `source` is the live requirement that states the field; `trust` is which input
is authoritative where the live text says so; `boundary` is the file, record, or
scope the field lives in; `control` is the requirement that now enforces it;
`regression` is the scenario that exercises it.

| Field | Source | Trust | Boundary | Control | Regression |
|---|---|---|---|---|---|
| `[catalog].version`, `[catalog].updated` | index 0 | catalog metadata is authoritative for the catalog's version and update date | `lib/pricing/catalog.toml` | `M0` | *Valid per-token entry in catalog* |
| `[[entries]].provider`, `.model_id` | index 0 | entry-declared | catalog entry | `A0a` | *A complete required field set is a valid entry* |
| `[[entries]].display_name`, `.currency`, `.effective_date` | index 0 | entry-declared; `effective_date` orders entries | catalog entry | `A0a` | *A later entry supersedes an earlier one* |
| `[[entries]].billing_mode` | index 0, index 1 | entry-declared, domain-checked at load | catalog entry | `A0a`, `M1` | *Unknown billing_mode raises CatalogLoadError* |
| the four per-mtok rate fields | index 0, index 1 | entry-declared; sign-checked at load | catalog entry | `A0b`, `A1a` | *Zero input rate raises CatalogLoadError* |
| `subscription_period`, `subscription_price` | index 0, index 1 | entry-declared; presence and domain checked at load | catalog entry | `A0b`, `A1b` | *Subscription entry missing subscription_price raises CatalogLoadError* |
| `notes` | index 0 | entry-declared, freeform, no obligation | catalog entry | `A0b` | *An optional field is read when an entry carries it* |
| `CatalogLoadError` (entry index, message) | index 1 | the loader's error is authoritative for which entry and rule failed | load-time failure | `A1c` | *A load error names the failing entry index* |
| `ResolvedPrice` fields | index 2 | the catalog entry is authoritative; absent optional fields are `None` | resolver result | `A2a` | *A resolved price echoes absent fields as none* |
| `UnresolvedPrice.provider`, `.model_id`, `.reason` | index 2 | the call's own identifiers and the resolver's reason | resolver result | `A2b` | *An unresolved price echoes the requested identifiers* |
| `total_changes`, `completed_changes`, `failed_changes`, `blocked_changes`, `incomplete_changes` | index 7 | plan state is authoritative for done and blocked; telemetry for stage outcomes | plan manifest and state | `M7` | *Plan metrics for a partially complete run* |
| `completion_rate`, `success_rate` | index 7 | derived | plan aggregate | `A7a` | *A plan of no changes has no rates* |
| `total_duration_ms`, `total_tokens`, `total_estimated_cost` | index 7 | telemetry records, with `cost.status = "estimated"` the filter for cost | plan aggregate | `A7b` | *A null token count is left out of the token sum* |
| `estimated_cost_changes`, `unresolved_cost_changes`, `unknown_cost_changes` | index 7 | telemetry cost status | plan aggregate | `A7c` | *Each cost status has its own count* |
| the 13 per-change metric fields | index 8 | plan state authoritative for status; telemetry for stage outcomes | change aggregate | `A8a` | *A change metric exposes all thirteen fields* |
| the cost and model-identity separations | index 9 | telemetry `cost.status`, `model.provider`, `model.model_id` | cost aggregate | `M9`, `A9a` | *Unknown identity is not counted as unresolved pricing* |
| cost average and its denominator | index 9 | records with an estimated cost | cost aggregate | `A9b` | *A single estimated record sets the average* |
| the eight leaderboard entry figures | index 10 | telemetry stage, role, model identity, usage, cost, duration | leaderboard entry | `A10a` | *An entry reports the model and all seven figures* |
| `implementer_model`, `reviewer_model`, `archiver_model` | index 10 | the change's latest record per stage | full-combination entry | `M10` | *Full-combination leaderboard entry* |
| full-combination admission | index 10 | completion status plus three known identities | leaderboard | `A10b` | *An incomplete change stays out of the combination roll-up* |
| `role` (supervisor-family values) | index 14 | telemetry record | leaderboard input stream | `M14` | *Supervisor-role usage does not pollute the leaderboard* |
| the three reserved figures | index 15 | absent by construction; never `0` | job-level report | `A15a` | *A reserved figure never reads as zero* |
| read-only input files | index 5 (untouched), index 15 | telemetry, state, and ledger files are inputs only | aggregation | live index 5, `A15b` | *The aggregation leaves its input files byte-identical* |

Fields named in the live corpus that this change does **not** touch, because their
requirements are under the limit: `run_id`, `started_at`, `schema_version`,
`warnings`, `AggregationResult`, `average_rounds`, `median_rounds`,
`average_duration_implement`, `average_duration_review`, `average_duration_archive`,
`review_failure_rate`, `average_tokens_per_change`, `average_cost_per_change`,
`get_catalog_version()`, `cost.pricing_catalog_version`.

## Series allocation (batch 11 of 12)

| # | Change | Capabilities | Reqs | Deltas |
|---|---|---|---|---|
| 1–10 | batches 1–10, archived 2026-12-10 | 20 distinct capabilities (21 capability-changes; `plan-handoff-gate` twice) | 79 | 284 |
| **11** | **this change** `condense-plan-run-observability-specs` | **`plan-run-observability`** | **9** | **30** |
| 12 | `condense-reviewer-corrective-handoff-specs` | `reviewer-corrective-handoff` | 10 | not yet authored |

The ten archived batches shipped 15, 22, 25, 20, 22, 43, 19, 48, 43 and 27 deltas
— 284 in total — and rewrote 79 of the plan's 98 requirement findings, leaving
this change's 9 and batch 12's 10. With this change the series reaches 314 deltas
and 88 rewritten requirements; batch 12's 10 remain.

This batch does not change the plan's remaining allocation. It rewrites every
over-length requirement of the capability and replaces its only placeholder
`Purpose`, so after archive the capability contributes no length finding and no
placeholder, and the corpus drops from 19 to 10 length findings across one
capability (`reviewer-corrective-handoff`), with the placeholder count at 0.

## Authoring-time verification record

Run from the repository root at `8bda87ed`. Exit codes are as observed; nothing
here is inferred.

| Command | Result |
|---|---|
| `openspec --version` | `2.3.0` |
| `openspec validate --all --strict --json` (before this change's directory existed) | exit `1`: **19** requirement-length warnings across 2 capabilities, **1** placeholder-`Purpose` warning, `27 passed, 2 failed` of 29 items |
| `openspec validate plan-run-observability --type spec --json` | `Requirement text is very long` at `requirements[0] [1] [2] [7] [8] [9] [10] [14] [15]`; placeholder at `overview` line 4 |
| live body lengths, validator extraction | `1991 1139 862 1005 675 717 1018 748 807` (8,962); untouched `267 214 400 290 277 486 482` |
| delta body lengths | MODIFIED `257 455 481 398 421 368 461 355 330` (3,526); ADDED `498 489 291 172 318 311 129 230 99 253 317 142 249 198 155 190 305 142 178 365 110` (5,141); 30 bodies, 8,667 total, longest 498, mean 288.9; no fenced block |
| `openspec validate condense-plan-run-observability-specs --strict` | exit `0`, `Change 'condense-plan-run-observability-specs' is valid` |
| `openspec show condense-plan-run-observability-specs --json --deltas-only` | `deltaCount 30`; `ADDED 21`, `MODIFIED 9`; per-index `5, 4, 3, 4, 2, 3, 3, 3, 3` = 30 |
| `openspec validate plan-run-observability --type spec --strict 2>&1 \| grep -c 'Purpose section is still a placeholder'` | `0` (the command exits `1` because it matched nothing) |
| `git diff --numstat -- openspec/specs/plan-run-observability/spec.md` | `7 1` — seven added lines and the one placeholder line removed, all inside `## Purpose` |
| `openspec validate plan-run-observability --type spec --strict` | exit `1`, with exactly the nine owned length warnings and no placeholder — expected until archive |
| `openspec validate --all --strict --json` (after the `Purpose` edit, before archive) | exit `1`: **19** requirement-length warnings across 2 capabilities, **0** placeholder warnings, `28 passed, 2 failed` of 30 items |
| `python3 -m unittest discover -t . -s tests` | exit `0` |
| `python3 scripts/generate-phase-agents.py --check` | exit `0`, `ok: 8 generated file(s) up to date` |
| `git status --porcelain -uall` | this change's five files untracked; `openspec/specs/plan-run-observability/spec.md` modified; nothing staged |

The CLI's only advisory on this change is the >10-delta note, recorded as an
accepted advisory under D5 and not as a finding: a delta is one requirement, so a
split adds a delta that is not a new review unit, and the unit a reviewer inspects
is the requirement.
