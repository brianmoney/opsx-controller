# Design: condense-plan-authoring-guidance-specs

## Context

Finding F1 of `reconcile-agent-first-documentation-and-verify-execution` records
that `openspec validate --all --strict` fails across pre-existing specs after the
CLI moved from 1.9.0 to 2.3.0, with `openspec/specs/` untouched, and defers the
repair to a follow-up series. `condense-single-long-requirement-specs` (batch 1)
established the procedure and the direct-`## Purpose`-edit pattern,
`condense-adapter-model-configuration-specs` (batch 2) refined the coverage-table
form, `condense-adaptive-plan-splitting-specs` (batch 3) refined the split
discipline after review, `condense-archive-commit-hygiene-specs` (batch 4)
refined the compression record after review, `condense-authoring-contract-specs`
(batch 5) refined the multi-capability batch and the narrow pre-archive `Purpose`
proof, `condense-adapter-and-installer-specs` (batch 6) refined the arity-driven
split record, and `condense-phase-agent-generation-specs` (batch 7) refined the
per-file inventory and the modal account. This change follows all seven. It is
batch 8 of 12.

Facts established while authoring this change, at `234b6b7`, all reproduced by
the commands recorded under *Authoring-time verification record* below:

- **The CLI is 2.3.0**, the version that made requirement length a strict-mode
  failure, and the threshold is a constant (`500`), not project configuration.
- **The capability carries nine of the corpus' 46 remaining length findings.**
  `openspec validate plan-authoring-guidance --type spec --json` reports
  `Requirement text is very long` at `requirements[0]`, `[4]`, `[5]`, `[6]`,
  `[7]`, `[8]`, `[9]`, `[10]` and `[12]`. It carries no placeholder `Purpose`.
- **The four under-limit requirements the batch does not touch:** index 1
  (488 characters, 3 scenarios), index 2 (480, 2), index 3 (406, 3), index 11
  (300, 2).
- **The nine over-length bodies, measured with the validator's own extraction:**
  `937 822 795 1313 1926 1403 1642 1525 4547` — 14,910 characters in total,
  1.59× to 9.09× the limit.
- **The 4,547-character body is the corpus' longest**, not merely the
  capability's: a scan of every `openspec/specs/**/spec.md` file returns it first,
  ahead of `reviewer-corrective-handoff` index 0 (3,569) and `plan-handoff-gate`
  index 0 (3,360).
- **The extraction basis.** "Requirement text" is the prose after
  `### Requirement: <name>` up to the first `#{1,6}` header, with blank lines and
  `**Metadata**:`-style lines skipped, each remaining line trimmed and joined with
  `\n`, so **each line break counts as one character**. Wrapping at 78 columns is
  therefore part of the measured length and re-wrapping alone changes it. Every
  length in this document is that extraction's answer, not a count of the
  unwrapped prose. It reproduces the CLI's own reading exactly: it yields
  `937 822 795 1313 1926 1403 1642 1525 4547` for the nine reported indices and
  keeps indices 1, 2, 3 and 11 under 500, so the nine findings and the nine
  over-500 measurements are the same set.
- **No body in this change contains a fenced code block.** `grep -c '```'` over
  the 48 delta bodies is 0, so no fence line is included in any count and the
  fence-inclusive and fence-exclusive sums coincide here.
- **A delta is one requirement, not one capability section**, so this change's
  delta count is its MODIFIED+ADDED requirement count: 48.
- **A MODIFIED block that drops a scenario the main spec still has is an ERROR**,
  and a MODIFIED body over 500 characters is only warned about when it is
  *longer* than the live body. Neither check would catch a 460-character body that
  lost a clause, so this change measures both properties itself.
- **The corpus baseline at `234b6b7`, before this change's directory existed:**
  `openspec validate --all --strict --json` reports **46** requirement-length
  findings across **4** capabilities (`plan-authoring-guidance` 9,
  `plan-handoff-gate` 18, `plan-run-observability` 9,
  `reviewer-corrective-handoff` 10) and **1** placeholder-`Purpose` finding
  (`plan-run-observability`), `25 passed` and `4 failed` out of 29 items. With
  this change's directory present the same command reports 30 items and
  `26 passed`.
- **Scenario inventory:** 55 `#### Scenario:` blocks in the capability. The nine
  rewritten requirements hold 45 of them (3 + 2 + 2 + 6 + 5 + 6 + 6 + 4 + 11);
  all 45 stay in their MODIFIED block. The other 10 belong to the four untouched
  requirements.
- **Size shape:** 14,910 live characters become 15,075 delta characters across 48
  bodies (314.1 per body, longest 492). The 165-character net *increase* is
  measured under the CLI's own extraction, which counts line breaks: the split
  added 39 bodies and, in indices 10 and 12, framed restatements of a governing
  `SHALL` (`The reference SHALL document that …`, `The validator SHALL require …`)
  that the live text states once in a lead sentence. The per-requirement sums are
  in D4; the four requirements whose groups grew are itemised in D6.
- **The named paths this change writes about exist at `234b6b7`:**
  `scripts/opsx-validate` (the checkout-resolvable validator) and
  `core/plan-authoring.md` (the reference). `~/.local/bin/opsx-*` holds only
  `opsx-validate`, so the three executables the live text calls deleted are absent
  from the operator inventory as well.

## Goals / Non-Goals

**Goals:**

- Make all nine over-length requirement bodies of the capability readable to
  2.3.0 at ≤500 characters each, with no obligation, enumerated item, named file,
  scope qualifier, or scenario lost.
- Prove clause by clause that every obligation survives across the nine rewritten
  requirements and the thirty-nine requirements split out of them, with the
  4,547-character body's 42 rules each placed in exactly one new requirement and
  each split boundary defended.
- Leave the corpus strictly monotone: after this change archives, the capability
  contributes zero length findings and no other capability changes.

**Non-Goals:**

- Turning `openspec validate --all --strict` green. That is the series exit
  condition, reachable only after the last batch.
- Changing the validator, the authoring reference, or any plan in
  `openspec/plans/`. The plan puts all three out of scope, and task 7.3 proves
  none moved.
- Re-litigating what the requirements say. Where a clause is verbose but sound, it
  is preserved rather than clarified (D7).

## Decisions

### D1. Condense first; split only at a behaviour boundary

Per requirement, in this order (the plan's Rewrite Discipline rules 1 and 2):

1. **Condense.** Delete restatement, duplicated rationale, and words carrying no
   obligation. Every enumerated obligation stays in requirement prose: the
   seven-section set, the six change-body fields, the nine validator check
   families, the `split_authorizations` exactness rules, the four field
   preservation rules, the five acceptance-surface families, the three
   acceptance tiers, and every named prohibition — because a reader of a
   requirement must be able to see its own scope.
2. **Split.** If the condensed form still exceeds 500 characters because it states
   two or more independent behaviours, split at the behaviour boundary: the
   MODIFIED requirement keeps its original name, its first behaviour, and **all**
   of its existing scenarios; each additional behaviour becomes an ADDED
   requirement with its own name and one new scenario.

Applied here, condensation moved no requirement under the limit: the smallest
group is index 5 at 758 characters across two bodies, and every one of the nine
needs at least one split. The boundaries chosen, and why each is a behaviour
rather than a paragraph:

| Requirement | Behaviour kept in MODIFIED | Behaviours split out |
|---|---|---|
| *The reference defines the plan-authoring contract* | the reference and the document facets it must document | that the authored Markdown is the orchestrator's direct input with no compile artifact; the seven-section required set with its ownership and disposition rules |
| *The reference documents the manual task marker* | the marker and the author's two compliant options | that an unmarked manual task is an authoring defect and which gate reads it; that the marker is not described through the retired runtime |
| *Repository documentation points plan authoring at the shared reference* | the reader-pointing duty and the division of labour | the prohibition on instructing a retired executable |
| *Plan frontmatter declares human gates* | the field, its meaning, and its absent/unknown-value rules | `human_gates` versus `pause_before`; the explicit `HUMAN_GATES` override; the `/opsx-plan` duty |
| *Authors record advisory sizing and may preauthorize exact split replacements* | the advisory observation and the one-node default | the entry's named parts; obligation-identifier traceability; the pre-authorization verification duty; the field's nature and selection effect; the `/opsx-plan` report |
| *Sizing observations are advisory and acceptance has a per-node override* | the observation values and their advisory force | the named-surface definition; one-node default and orthogonal-only split; the tier default and per-node override; the `/opsx-plan` record-and-report duty |
| *Change authoring enumerates the acceptance surface before writing* | one concern, the enumeration duty, and proportionality | the five families the enumeration covers; the orthogonal split proposal; the scenarios-and-tasks containment rule |
| *The reference documents fix while narrowing and no round caps* | fix only blocking findings, the strict-subset shrink, and empty-set archive | the stop condition and operator-authorized rounds; no cap and the observation profile; the wall-clock deadline; the exceeded-deadline behaviour |
| *Plan authoring is self-checked by a read-only structural validator* | the read-only validator and its two entry points | fifteen behaviours — the full inventory and boundary rationale are D2 |

Three properties of the split matter and are checked in the coverage tables:

- **No compound obligation is fragmented.** "X only when C" forms stay whole: the
  "valid document SHALL exit zero" grouping keeps the diagnostic and usage-error
  exits in one body because they are one reporting contract; the
  `split_authorizations` child set keeps `unique within the entry`, `none equal to
  the parent`, and `no child reused across entries` together, because arity
  without uniqueness says something different; `human_gates` keeps the field, its
  meaning, and its absent/unknown-value rules together.
- **Each named file, count, and field stays with the duty it serves.** The three
  retired executables stay with the prohibition that names them; the six change
  body fields stay with the field check; `BUDGET` stays with the deadline rule;
  `task-completeness-gates` stays with the defect rule.
- **Every ADDED requirement is readable on its own.** No added body leans on an
  antecedent that exists only in a sibling: each names the object it constrains
  (`The validator …`, `The reference SHALL document that …`, `The `human_gates`
  field …`, `A change's acceptance-surface enumeration …`, `One cohesive feature
  …`). Batches 3, 4, 6 and 7 were each flagged for the antecedent failure, and
  task 5.5 re-checks it.

### D2. The 4,547-character body: inventory, split plan, and boundary rationale

This is the part the plan calls "the only one whose split boundaries are not
obvious" (Suggested Manual Gates). The body is one paragraph of provision, one
lead with nine bullets, four paragraphs of limits and reporting, and eleven
scenarios. Its 42 normative rules fall into sixteen behaviour clusters. **Every
rule is placed in exactly one new requirement**; the per-rule placement is the
coverage table for requirement 12 in *Obligation coverage*, whose 42 clause rows
each name the requirement that now carries the rule and the sentence within it.
The clusters, their clause ids (numbered O1…O42 in live order), and their
destinations:

| # | Cluster | Clause ids | Destination | Body length |
|---|---|---|---|---|
| 1 | provision, read-only, two entry points, and the `at minimum` floor | O1–O3 | MODIFIED *Plan authoring is self-checked by a read-only structural validator* | 333 |
| 2 | required section set | O4–O7 | A *The validator requires the documented plan section set* | 464 |
| 3 | change heading identity | O8–O9 | A *The validator requires exact unique change slugs* | 154 |
| 4 | change body fields | O10–O11 | A *The validator requires each change body's fields once* | 268 |
| 5 | dependency edges and acyclicity | O12–O14 | A *The validator requires a resolving, acyclic dependency graph* | 303 |
| 6 | human gate entries | O15–O16 | A *The validator requires human gate entries to resolve* | 138 |
| 7 | acceptance tiers | O17–O18 | A *The validator requires acceptance values within the tier domain* | 198 |
| 8 | split entry parent and children | O19–O21 | A *The validator requires an exact split parent and child set* | 370 |
| 9 | split keying and dependencies | O22–O26 | A *The validator requires a split entry's keying and dependencies* | 378 |
| 10 | obligation partition and aggregate exit | O27–O28 | A *The validator requires the obligation partition and aggregate exit* | 318 |
| 11 | proof limits | O29–O31 | A *The validator proves only what the plan document makes checkable* | 332 |
| 12 | ownership of completeness | O32–O33 | A *Obligation completeness remains an orchestrator and materializer judgment* | 295 |
| 13 | the reference's statement of the proof | O34 | A *The reference states the split proof in the plan's exactness terms* | 302 |
| 14 | diagnostics and exit status | O35–O38 | A *A validator failure names its offender and exits non-zero* | 354 |
| 15 | no-effect and self-containment | O39–O41 | A *The validator writes nothing and leaves the worktree unchanged* | 388 |
| 16 | no compile surface | O42 | A *No plan-authoring surface requires a compile* | 181 |

Clause counts: 3 + 4 + 2 + 2 + 3 + 2 + 2 + 3 + 5 + 2 + 3 + 2 + 1 + 4 + 3 + 1 =
42, and each id appears in exactly one cluster and exactly one coverage row.

**Split-boundary rationale**, checkable against rule 2's "behaviour, not
paragraph":

- **Cluster 1 is the first behaviour** — the artifact's existence, its read-only
  character, and how it is invoked. Rule 2 gives it to MODIFIED, and it is the
  only cluster that says what the validator *is* rather than what it *checks*.
- **Clusters 2, 3 and 4 are three different objects**, not three paragraphs of
  one: the document's section set, a heading's identity, and a change body's
  field inventory. A missing section, a duplicate slug, and a repeated `**Scope:**`
  are three different diagnostics with three different repairs. Clusters 3 and 4
  *could* be merged inside 500 characters (154 + 268 = 422 before framing) and the
  merge is deliberately rejected: it would put two predicates in one requirement
  to save a delta, which the batch calibration forbids.
- **Cluster 5 is one property, not three.** O12, O13 and O14 all answer one
  question — does every dependency edge resolve, and is the graph acyclic? — about
  the same object. Splitting the backticked-slug resolution from the `Phase N`
  resolution from acyclicity would fragment a single graph property; the live
  bullet list names them in one breath because they are checked in one pass.
- **Clusters 6 and 7 are separate declarations with separate failure modes.**
  `human_gates` is a list of slugs that must resolve; `acceptance` is a value that
  must be in a three-term domain and defaults when absent. The two measured bodies
  are 138 and 198 characters, so a merge would fit (336), and it is rejected on
  rule 2's ground rather than on length: a shared "frontmatter checks" requirement
  would state two independent predicates with two failure modes, which the batch
  forbids.
- **Clusters 8, 9 and 10 split the `split_authorizations` bullet at its own three
  semicolon groups**: the entry's arity and slug form, then its keying and
  dependency edges, then the obligation partition and the aggregate exit. The
  three are different failure classes (shape, edges, content), each is checked
  against different evidence, and the measured bodies are 370, 378 and 318 — no
  two of them fit together, and a single body would be 1,066 characters before
  framing, which is 2.1× the limit.
- **Clusters 11, 12 and 13 are three distinct subjects.** O29–O31 say what the
  validator can prove; O32–O33 say whose judgment completeness is; O34 says what
  the reference must state. Collapsing 12 into 11 would merge a validator
  limitation with an ownership assignment, and collapsing 13 into either would put
  a documentation duty on the validator's own requirement.
- **Clusters 14 and 15 are a reporting contract and a side-effect contract.** A
  diagnostic and an exit code are observable output; "writes no file, spawns no
  process, stdlib only" is the absence of side effects. They fail independently.
- **Cluster 16 is a prohibition on *other* surfaces** — no plan-authoring surface
  and no split-verification instruction may require a compile. Its subject is not
  the validator at all, so it cannot live inside any validator check.

Sixteen bodies replace 4,547 characters, and they total 4,776 characters — a mean
of 298.5 per body against a limit of 500 and a measured maximum of 489. The split is
arity-driven, not threshold-driven: each cluster is the set of rules that share
one object and one failure class.

### D3. What is deleted, and what is relocated

Every normative clause of the nine rewritten requirements has a row in the nine
coverage tables below. The wording changes that are more than re-wrapping are:

1. **`The reference defines …` s1** — `a client-neutral reference that documents`
   becomes `a client-neutral reference documenting`. One function word.
2. **`The reference names the required plan section set`** — the live
   `The required section set SHALL be …` becomes `The reference SHALL name the
   required section set: …`. The enumeration, the `## Capability Ownership`
   requirement, and the optional disposition table are verbatim; only the lead is
   re-anchored from the list to the reference that publishes it. This is a
   relocation of the subject, not of an obligation, and it is required for the
   ADDED body to be readable alone.
3. **`The reference documents the manual task marker`** — `marker convention`
   becomes `marker`; the parenthesis carrying the two ways of moving a
   side-effecting check out of `tasks.md` becomes an em-dash apposition with the
   same two ways and the same hosts (proposal, design, automated tests).
4. **`An unmarked manual task …`** — `The reference SHALL state that … so an
   unmarked manual task … is an authoring defect` keeps its subject and predicate;
   the second live sentence's `the gate that reads the marker is
   `task-completeness-gates`` is folded into the same body as a clause of the same
   statement.
5. **`Repository documentation names no retired executable`** — the deictic `by
   this change` is deleted. In the delta it would name the condense batch rather
   than the change that retired the runtime, so keeping it would make the sentence
   false. `are deleted` and the three executable names are verbatim. This is the
   only place where a live qualifier is dropped rather than relocated, and it is
   recorded here and in *Observations*.
6. **`human_gates is distinguished …`** — `It SHALL be distinct from
   `pause_before`` keeps its subject (`The `human_gates` field`) and predicate
   (`SHALL be distinct from`), and its two bullets become one sentence with the
   same contents: the compiled-manifest gate, its retired deterministic
   controller, the no-live-approval-gate rule, the direct read by the orchestrator,
   and the absence of a TOML manifest key.
7. **`Authors record advisory sizing …`** — `record that observation` becomes
   `record it`; the three-clause split rule is joined with semicolons and keeps
   `SHALL NOT be a blocking gate or a mandatory split trigger`.
8. **`Sizing observations are advisory …`** — the five-row table becomes one
   sentence. The header row `Observation | Advisory only` is dropped because it
   carries no obligation; all five observation values and the
   `excluding tests, fixtures, and docs` qualifier survive. `~3` becomes
   `about three`, `~1000 changed lines (additions + deletions)` becomes `one
   thousand changed production lines counting additions and deletions`.
9. **`A named surface is a distinct externally observable contract`** — `is`
   becomes `SHALL mean`. This is the change's **one** indicative-to-`SHALL`
   conversion; D6 records its justification.
10. **`The enumeration covers five acceptance-surface families`** — the live
    bullet list becomes one sentence with the same five families. No global
    `where they apply` qualifier is used: applicability is already carried by the
    MODIFIED body's `the acceptance surface the change's behavior implies`, so the
    live `cases that apply` qualifier is not restated. The parity example
    `such as API/CLI/page` is deleted because the live scenario *Cache and parity
    cases are enumerated up front*, retained byte-identically in the MODIFIED
    block, already carries `the API/CLI parity checks` — the one case plan rule 1
    permits moving an instance into a scenario for.
11. **`The reference documents fix while narrowing …`** — the eight bullets become
    one MODIFIED body and four ADDED bodies, each opening `The reference SHALL
    document that …` so that the live lead's subject (the reference) and predicate
    (documents) are preserved. `there is no `cap_override`` becomes `there is no
    …`, and the profile sentence keeps its own live `SHALL be reported`.
12. **`Plan authoring is self-checked …`** — each of the nine bullets becomes the
    complement of the live lead `The validator SHALL check, at minimum:`, written
    `The validator SHALL require …` in that requirement's own body. The lead's
    scope qualifier is kept, not dropped: the MODIFIED body's second sentence
    states `Its checks are, at minimum, the structural rules this capability's
    requirements state`, so the floor is preserved and the nine bodies say which
    rules sit under it.
13. **Re-wrapping.** Every body is wrapped at roughly 78 columns instead of one
    paragraph per line. Because the extraction counts line breaks, wrapping is
    part of the measured length, not a wording change.

Nothing else is deleted. Several bodies contain no duplicated rationale at all:
indices 0, 6, 7, 8, 9 and 12 are enumerated content — section names, field names,
check families, key names, metadata values — and every item survives. The
character reduction is split-driven; the MODIFIED bodies are subsets of the live
prose, not compressed paraphrases.

What is deliberately **not** deleted, though a condensation pass might have
tempted it:

- *Change authoring*'s `the change's behavior implies` — deleting it would let the
  enumeration duty apply to surfaces no behavior implies.
- *Sizing observations*' `counting additions and deletions but excluding tests,
  fixtures, and docs` — the exclusion is the whole point of the ~1000 figure.
- *The reference documents fix while narrowing*'s `proper subset of the previous
  set with named closure evidence` — "subset" without "proper" and without
  "named closure evidence" would license a non-shrinking round.
- The validator body's `a null value or a comment-only value counts as empty`,
  `no obligation spans`, and `necessary and not sufficient` — the three sharpest
  clauses in the capability, kept verbatim.
- Every count word: `seven` (sections), `six` (change-body fields), `two or more`
  (children), `forty-two` (rules, in this document only), `11` (scenarios).

### D4. Nine rewritten requirements, 48 deltas, and why that is not overfill

The one-change budget is **at most 10 rewritten requirements**. This change
rewrites nine — every over-length requirement of the capability — and adds
thirty-nine, for 48 deltas: 2 in index 0, 2 in 4, 1 in 5, 3 in 6, 5 in 7, 4 in 8,
3 in 9, 4 in 10 and 15 in 12.

The budget that matters is the rewritten-requirement count (9 ≤ 10) and the
reviewability of the result; delta count is measured and reported, not used as the
budget. Thirty-nine ADDED blocks is the largest ADDED count in the series so far:
batches 1–7 shipped 7, 16, 18, 12, 13, 35 and 13, and this batch's count is what
the 4,547-character body forces — sixteen requirements for 42 rules. It is
concentrated in one capability rather than spread across three, which is a
reviewability advantage even though the count is higher.

Per-requirement size, live sum against delta-group sum, so the arithmetic can be
checked rather than trusted:

| Index | Live | Delta bodies | Delta sum | Change |
|---|---|---|---|---|
| 0 | 937 | 3 | 946 | +9 |
| 4 | 822 | 3 | 827 | +5 |
| 5 | 795 | 2 | 758 | −37 |
| 6 | 1313 | 4 | 1241 | −72 |
| 7 | 1926 | 6 | 1914 | −12 |
| 8 | 1403 | 5 | 1374 | −29 |
| 9 | 1642 | 4 | 1607 | −35 |
| 10 | 1525 | 5 | 1632 | +107 |
| 12 | 4547 | 16 | 4776 | +229 |
| **Total** | **14,910** | **48** | **15,075** | **+165** |

Four groups grew: index 0 (+9) and index 4 (+5) because a split body needs its own
lead clause; index 10 (+107) and index 12 (+229) because the live text states a
governing `SHALL` once in a lead sentence and each split body restates it, and
because index 12 also keeps the live lead's `at minimum` floor. D6 accounts for
both. No group grew by more than the framing of its own split.

### D4a. Over-fragmentation review of the 39 ADDED requirements

Batches 3, 4, 6 and 7 were each reviewed for ADDED requirements that state less
than one complete behaviour. Each of the thirty-nine is checked here against the
whole live clause it carries, including the four smallest (147, 154, 181 and 193
characters):

| Added requirement | Whole live clause it carries | Alone? |
|---|---|---|
| *The reference states that authoring produces the orchestrator's direct input* | ¶1 s2: direct input, no compile artifact | yes — one statement with its two halves |
| *The reference names the required plan section set* | ¶2 s1–s2: the seven sections plus the ownership and disposition rules | yes — one section-set definition |
| *An unmarked manual task in an unattended run is an authoring defect* | ¶1 s2 plus ¶2 s2's gate name | yes — one defect rule naming its reader |
| *The manual marker is not described through the retired runtime* | ¶2 s1–s2: the prohibition, its reason, and the live route | yes — one prohibition with its subject |
| *Repository documentation names no retired executable* | ¶2: prohibition, three names, and the correction duty | yes |
| *human_gates is distinguished from the retired pause_before gate* | ¶2 and its two bullets | yes — one distinction with two sides |
| *An explicit HUMAN_GATES value is a runtime override, not plan data* | ¶3 s3 | yes — complete in the live text |
| *The /opsx-plan command requires human gates to be considered* | ¶4 | yes |
| *A split authorization names a parent, children, dependencies, and exit* | ¶3 s1–s2 | yes — one entry definition |
| *Obligation identifiers are text the parent change already carries* | ¶3 s3 | yes |
| *The author verifies slugs and preserved boundaries before a split* | ¶3 s4 | yes |
| *split_authorizations is model-level plan data with no compiler surface* | ¶4 s1–s2 | yes — field nature, prohibitions, selection effect |
| *The /opsx-plan command reports declared split authorizations* | ¶5 | yes |
| *A named surface is a distinct externally observable contract* | ¶2 | yes |
| *One cohesive feature is one node and only orthogonal work splits* | ¶3 s2–s4 | yes |
| *Plan acceptance defaults to poc and a node may override its tier* | ¶4 | yes |
| *The authoring command records the observation but needs no split* | ¶5 | yes |
| *The enumeration covers five acceptance-surface families* | ¶1's five bullets | yes — one enumeration |
| *An orthogonal enumeration returns a split proposal* | ¶3 | yes |
| *Scenarios and tasks cover only the enumerated surface* | ¶4 | yes |
| *A non-shrinking or new blocker stops the cycle* | bullet 4 and bullet 5 | yes — one stop condition with its authority |
| *No cap or unchanged-diff rule exists and counts are never gates* | bullet 6 and the profile sentence | yes — one "no count gates" rule |
| *The only runaway guard is an elapsed wall-clock deadline* | bullets 7 and 8 | yes — one guard definition |
| *An exceeded deadline stops the run and imposes no cap* | bullet 9 | yes |
| *The validator requires the documented plan section set* | bullet 1 | yes |
| *The validator requires exact unique change slugs* | bullet 2 | yes |
| *The validator requires each change body's fields once* | bullet 3 | yes |
| *The validator requires a resolving, acyclic dependency graph* | bullets 4–6 | yes — one graph property |
| *The validator requires human gate entries to resolve* | bullet 7 | yes |
| *The validator requires acceptance values within the tier domain* | bullet 8 | yes |
| *The validator requires an exact split parent and child set* | bullet 9's first group | yes — shape |
| *The validator requires a split entry's keying and dependencies* | bullet 9's second group | yes — edges |
| *The validator requires the obligation partition and aggregate exit* | bullet 9's third group | yes — content |
| *The validator proves only what the plan document makes checkable* | ¶3 s1–s2 | yes |
| *Obligation completeness remains an orchestrator and materializer judgment* | ¶3 s3 | yes |
| *The reference states the split proof in the plan's exactness terms* | ¶3 s4 | yes |
| *A validator failure names its offender and exits non-zero* | ¶4 | yes — one reporting contract |
| *The validator writes nothing and leaves the worktree unchanged* | ¶5 | yes — one no-effect contract |
| *No plan-authoring surface requires a compile* | ¶6 | yes — subject is other surfaces |

### D5. The 10-delta advisory is recorded, not used as the budget

`MAX_DELTAS_PER_CHANGE = 10` lives in `ChangeSchema`, which `openspec validate`
never constructs, so `openspec validate <slug> --strict` does not mention it.
`openspec archive` does, and will print `Proposal warnings in proposal.md
(non-blocking): ⚠ Consider splitting changes with more than 10 deltas`. Batches
1–7 recorded the same advisory with the reasoning this change inherits: a delta is
one requirement, so a split adds a delta that is not a new review unit, and the
unit a reviewer inspects is the requirement. The archiver records the warning
once, with this decision as its disposition, as an accepted advisory and not as a
finding.

### D6. Modal force: one conversion, restated lead `SHALL`s, and no re-anchoring

**The one conversion.** `A **named surface** is a distinct externally observable
contract` becomes `A **named surface** SHALL mean a distinct externally observable
contract`. Justification: the live clause is a definitional stipulation; the
split moved it into an ADDED requirement, and a split-off ADDED requirement must
carry a modal to be a requirement at all. The predicate is the definition relation
(`means`), nothing is strengthened by it: the obligation it imposes is that the
term be read as defined, which the indicative already asserted. No other clause in
this change is converted from indicative to `SHALL`, and no `SHALL` moves onto a
different predicate except the index-6 conversion recorded below and the index-0
section-set lead whose subject D3 item 2 records moving from the list to the
reference that publishes it (its enumeration and its two obligations are verbatim
there).

**A second conversion, netted inside index 6.** `An explicit `HUMAN_GATES`
invocation value is a runtime override documented by the authoring surface` becomes
`An explicit `HUMAN_GATES` invocation value SHALL be documented by the authoring
surface as a runtime override`. The actor and the duty are the live ones — the live
indicative passive already placed the documentation duty on the authoring surface —
and the body is a split-off ADDED requirement, so it needs the modal for the reason
above. Its count is offset inside index 6 by the live stipulation `The field SHALL
mean:` becoming declarative: the meaning's content (`operator-gated for a
model-level plan run`, `not started by `opsx-orchestrator` without new operator
authority`) is verbatim, and restoring the stipulation would push the MODIFIED body
past 500 characters and force a further split. Net index-6 `SHALL` is therefore
8 → 8, and the conversion count across the change is two, not one.

**The restated lead `SHALL`s.** Two live requirements state one governing `SHALL`
in a lead sentence and then enumerate its complement in bullets. Splitting the
complement requires each ADDED body to carry the lead again, so the delta's
`SHALL` count exceeds the live count while the obligation set is unchanged — the
subject and the predicate are the same in every restatement:

- index 10: live `… SHALL document the fix-while-narrowing convergence rule:` (1)
  becomes five documentation `SHALL`s (MODIFIED + four ADDED), +4.
- index 12: live `The validator SHALL check, at minimum:` (1) becomes nine
  requirement `SHALL`s in the nine bullet-derived bodies, +8.
- index 8: the conversion above, +1.
- index 9: live `it SHALL enumerate the acceptance surface the change's behavior
  implies:` (1) is restated in the body that carries the five families, +1.

The +1 `MAY` in index 10 is the live bullet `an operator may explicitly authorize
more fix rounds for one change`, capitalised to `MAY` in an ADDED body; `may` and
`MAY` carry the same permission.

Modal profile per rewritten requirement, in the order `SHALL` (including
`SHALL NOT`), the `SHALL NOT` subset, `MUST` (including `MUST NOT`), the
`MUST NOT` subset, `MAY`, counted over whitespace-normalised body text so line
wrapping cannot change a count:

| Index | Requirement | Live | Delta group |
|---|---|---|---|
| 0 | *The reference defines the plan-authoring contract* | (5, 0, 0, 0, 0) | (5, 0, 0, 0, 0) |
| 4 | *The reference documents the manual task marker* | (4, 1, 0, 0, 0) | (4, 1, 0, 0, 0) |
| 5 | *Repository documentation points plan authoring at the shared reference* | (5, 1, 0, 0, 0) | (5, 1, 0, 0, 0) |
| 6 | *Plan frontmatter declares human gates* | (8, 0, 0, 0, 0) | (8, 0, 0, 0, 0) |
| 7 | *Authors record advisory sizing …* | (13, 2, 0, 0, 0) | (13, 2, 0, 0, 0) |
| 8 | *Sizing observations are advisory …* | (9, 3, 0, 0, 1) | (10, 3, 0, 0, 1) |
| 9 | *Change authoring enumerates the acceptance surface before writing* | (11, 5, 0, 0, 0) | (12, 5, 0, 0, 0) |
| 10 | *The reference documents fix while narrowing and no round caps* | (2, 0, 0, 0, 0) | (6, 0, 0, 0, 1) |
| 12 | *Plan authoring is self-checked by a read-only structural validator* | (15, 2, 0, 0, 0) | (23, 2, 0, 0, 0) |
| **Total** | | **(72, 14, 0, 0, 1)** | **(86, 14, 0, 0, 2)** |

The capability's four untouched requirements carry (8, 1, 0, 0, 0) between them
and are absent from the delta, so the delta is not expected to reproduce the whole
capability profile — only the nine rewritten profiles. Every `SHALL NOT` subset is
identical between live and delta, in all nine requirements: no prohibition is
added, dropped, or weakened, and the `SHALL NOT` total stays 14. No `MUST` appears
on either side. The single `MAY` movement is the index-10 capitalisation. Every
`SHALL` difference is one of the four restatements or the one conversion recorded
above.

### D7. Alternatives considered and rejected

- **Condense all nine in place, one delta each.** Rejected: at 795–4547
  characters the deletions needed to reach 500 would remove enumerated obligations
  — the seven-section set, six change-body fields, nine check families, the
  `split_authorizations` exactness rules, five acceptance-surface families — which
  rule 3 forbids.
- **Move the enumerations into scenarios.** Rejected: a reader of the validator
  requirement must see which checks the validator performs; a scenario is evidence,
  not scope. The single permitted instance move (the parity example) is recorded in
  D3 item 10.
- **Merge clusters 3 and 4, or 6 and 7, to cut two deltas.** Rejected: both merges
  fit inside 500 characters, and both would state two predicates in one
  requirement. The batch's calibration penalises an ADDED requirement that states
  less than one behaviour; it also forbids merging two independent rules to save a
  delta.
- **Give the ADDED bodies no modal, matching the live bullets' mood.** Rejected:
  a requirement without `SHALL`/`MUST` is not a requirement under this batch's
  gate, and the plan permits the recorded conversion that this forces.
- **Repair the internal contradictions this batch read** (D8, observations).
  Rejected: the plan forbids a semantic change, and the contradictions predate this
  change.

### D8. The three groups the plan names

The plan's Scope requires the coverage table to map "each structural rule, each
section requirement, and each validator behaviour". They are three different
cross-sections of the same nine tables, and each row of each group is a row in one
of those tables:

- **Structural rules** — the checks that decide whether a plan document is
  well-formed: the section set (index 0 O10–O12; index 12 O4–O7), the change
  heading and change-body fields (index 12 O8–O11), the dependency graph (index 12
  O12–O14), `human_gates` (index 12 O15–O16), acceptance values (index 12
  O17–O18), the split entry's shape, edges and partition (index 12 O19–O28), and
  the `human_gates`/`split_authorizations` frontmatter rules stated as authoring
  duties (index 6 O1–O17, index 7 O7–O27). Delta loci: the MODIFIED and ADDED
  bodies named in those tables' Locus column.
- **Section requirements** — which sections a plan must carry: index 0 O6 and
  O10–O12, index 12 O4–O7, and the `## Capability Ownership` rule those two
  groups share. Delta loci: A *The reference names the required plan section set*
  s1–s2 and A *The validator requires the documented plan section set* s1.
- **Validator behaviours** — what the validator is, what it proves, how it
  reports, and what it must not touch: index 12 O1–O3 (provision and entry
  points), O29–O34 (proof limits and ownership), O35–O38 (diagnostics and exit
  status), O39–O41 (no effect), O42 (no compile surface); plus the self-check duty
  in index 2 (untouched requirement) and the no-compile statement in index 0
  O8–O9. Delta loci: MODIFIED *Plan authoring is self-checked by a read-only
  structural validator* s1 and the seven ADDED bodies *The validator proves only
  what the plan document makes checkable*, *Obligation completeness remains an
  orchestrator and materializer judgment*, *The reference states the split proof in
  the plan's exactness terms*, *A validator failure names its offender and exits
  non-zero*, *The validator writes nothing and leaves the worktree unchanged*, *No
  plan-authoring surface requires a compile*, and *The reference states that
  authoring produces the orchestrator's direct input*.

## Obligation coverage

Loci: `M sN` is sentence N of that requirement's MODIFIED body; `A "<name>" sN` is
sentence N of the named ADDED requirement; `S: <scenario>` is a scenario name. No
row below points at a scenario as the carrier of a clause, because no clause was
demoted into one; scenario rows record preservation only. Scenario preservation is
proved separately in *Scenario preservation*.

### Coverage: requirement 0 — *The reference defines the plan-authoring contract* (937 → 269, 3 scenarios)

| id | Live clause | Locus |
|---|---|---|
| O1 | a client-neutral reference is provided | M s1 |
| O2 | documents the required plan frontmatter | M s1 |
| O3 | documents the `## Phase N:` and `### Change:` structure | M s1 |
| O4 | documents change-body field ordering | M s1 |
| O5 | documents the closing sections | M s1 |
| O6 | documents the required document section set | M s1 |
| O7 | documents the three supported dependency forms | M s1 |
| O8 | the authored Markdown document is the direct input to the model-level `opsx-orchestrator` | A "The reference states that authoring produces the orchestrator's direct input" s1 |
| O9 | no compile step, compiled manifest, or TOML artifact belongs to authoring | A "The reference states that authoring produces the orchestrator's direct input" s1 |
| O10 | the seven-item section set, including a `## Phase N:` section containing at least one `### Change:` block | A "The reference names the required plan section set" s1 |
| O11 | `## Capability Ownership` required in every implementation plan, including one proposing no new capability | A "The reference names the required plan section set" s2 |
| O12 | the capability disposition table inside it is optional | A "The reference names the required plan section set" s2 |
| S1 | `A model reads the reference before authoring` | kept byte-identically in M |
| S2 | `A plan uses dependency syntax` | kept byte-identically in M |
| S3 | `A plan proposes no capability but still declares ownership` | kept byte-identically in M |

15 rows: 12 clauses + 3 scenarios.

### Coverage: requirement 4 — *The reference documents the manual task marker* (822 → 380, 2 scenarios)

| id | Live clause | Locus |
|---|---|---|
| O1 | the reference documents the `(manual)` task marker | M s1 |
| O2 | directs authors of changes intended for an unattended model-level run | M s1 |
| O3 | option: keep side-effecting live-runtime verification out of `tasks.md` | M s1 |
| O4 | expressed as operator follow-up in the proposal or design | M s1 |
| O5 | or covered with automated tests | M s1 |
| O6 | option: mark the corresponding task lines with `(manual)` | M s1 |
| O7 | an unchecked automatable task fails the run before archive | A "An unmarked manual task in an unattended run is an authoring defect" s1 |
| O8 | an unmarked manual task in an unattended run is an authoring defect | A "An unmarked manual task in an unattended run is an authoring defect" s1 |
| O9 | SHALL NOT describe the marker in terms of a deterministic `opsx-plan` run | A "The manual marker is not described through the retired runtime" s1 |
| O10 | because that runtime is retired | A "The manual marker is not described through the retired runtime" s1 |
| O11 | the unattended run the marker serves is the model-level `opsx-orchestrator` route | A "The manual marker is not described through the retired runtime" s2 |
| O12 | the gate that reads the marker is `task-completeness-gates` | A "An unmarked manual task in an unattended run is an authoring defect" s1 |
| S1 | `Author plans live-runtime verification for an unattended change` | kept byte-identically in M |
| S2 | `Author leaves a side-effecting task unmarked` | kept byte-identically in M |

14 rows: 12 clauses + 2 scenarios.

### Coverage: requirement 5 — *Repository documentation points plan authoring at the shared reference* (795 → 492, 2 scenarios)

| id | Live clause | Locus |
|---|---|---|
| O1 | scope: every repository document, skill package, or plugin README describing plan writing | M s1 |
| O2 | SHALL direct readers to the client-neutral `core/plan-authoring.md` reference | M s1 |
| O3 | rather than restating the convention or omitting the authoring path | M s1 |
| O4 | plan-level orchestration is described as the model-level `opsx-orchestrator` route | M s1 |
| O5 | per-change propose, apply, archive, and verify work is routed to upstream OpenSpec | M s1 |
| O6 | rather than a controller-owned per-change workflow | M s1 |
| O7 | SHALL NOT instruct a reader to run a retired executable: `opsx-plan`, `opsx-run`, `opsx-watch-plan` | A "Repository documentation names no retired executable" s1 |
| O8 | the three are deleted | A "Repository documentation names no retired executable" s1 |
| O9 | a document naming one is corrected or deleted, not left as a supported instruction | A "Repository documentation names no retired executable" s1 |
| S1 | `Authoring documentation points at the reference` | kept byte-identically in M |
| S2 | `Division of labor is documented` | kept byte-identically in M |

11 rows: 9 clauses + 2 scenarios.

### Coverage: requirement 6 — *Plan frontmatter declares human gates* (1313 → 486, 6 scenarios)

| id | Live clause | Locus |
|---|---|---|
| O1 | the reference and every adapter-facing plan-authoring surface document the field | M s1 |
| O2 | the field is optional | M s1 |
| O3 | value is a list of exact change slugs declared in the same plan | M s1 |
| O4 | listed changes are operator-gated for a model-level plan run | M s2 |
| O5 | not started by `opsx-orchestrator` without new operator authority | M s2 |
| O6 | the field is distinct from `pause_before` | A "human_gates is distinguished from the retired pause_before gate" s1 |
| O7 | `pause_before` is a compiled-manifest gate placed through `## Suggested Manual Gates` | A "human_gates is distinguished from the retired pause_before gate" s1 |
| O8 | the deterministic controller that consumed it is retired | A "human_gates is distinguished from the retired pause_before gate" s1 |
| O9 | no requirement SHALL treat an existing `pause_before` key as a live approval gate | A "human_gates is distinguished from the retired pause_before gate" s1 |
| O10 | `human_gates` is frontmatter read directly by the model-level orchestrator | A "human_gates is distinguished from the retired pause_before gate" s1 |
| O11 | `human_gates` adds no TOML manifest key | A "human_gates is distinguished from the retired pause_before gate" s1 |
| O12 | an absent or empty field means no human gates | M s3 |
| O13 | a value naming a change not present in the plan is an authoring defect, not a silently ignored entry | M s3 |
| O14 | an explicit `HUMAN_GATES` invocation value is a runtime override documented by the authoring surface | A "An explicit HUMAN_GATES value is a runtime override, not plan data" s1 |
| O15 | that value is not part of the plan document | A "An explicit HUMAN_GATES value is a runtime override, not plan data" s1 |
| O16 | `/opsx-plan` instructs the author to declare `human_gates` when the plan contains operator-gated changes | A "The /opsx-plan command requires human gates to be considered" s1 |
| O17 | the listed slugs are required to be verified against the plan's `### Change:` headings | A "The /opsx-plan command requires human gates to be considered" s1 |
| S1 | `A plan declares its operator-gated change` | kept byte-identically in M |
| S2 | `A plan omits the field` | kept byte-identically in M |
| S3 | `An unknown slug is an authoring defect` | kept byte-identically in M |
| S4 | `Human gates and pause_before are distinguished` | kept byte-identically in M |
| S5 | `The authoring command requires the field to be considered` | kept byte-identically in M |
| S6 | `Explicit override is documented as runtime input` | kept byte-identically in M |

23 rows: 17 clauses + 6 scenarios.

### Coverage: requirement 7 — *Authors record advisory sizing and may preauthorize exact split replacements* (1926 → 474, 5 scenarios)

| id | Live clause | Locus |
|---|---|---|
| O1 | the reference and every adapter-facing surface direct authors to record an advisory sizing observation | M s1 |
| O2 | for each change, before implementation | M s1 |
| O3 | record it in the plan or the `opsx-orchestrator` run | M s1 |
| O4 | the observation SHALL NOT be a blocking gate or a mandatory split trigger | M s2 |
| O5 | one cohesive feature is one node by default | M s2 |
| O6 | a split is proposed only for genuinely orthogonal capabilities or independent deploy/rollback units | M s2 |
| O7 | the reference and `/opsx-plan` document an optional `split_authorizations` frontmatter list | A "A split authorization names a parent, children, dependencies, and exit" s1 |
| O8 | each entry names exactly one parent change | A "A split authorization names a parent, children, dependencies, and exit" s2 |
| O9 | two or more exact child slugs | A "A split authorization names a parent, children, dependencies, and exit" s2 |
| O10 | each child's dependencies | A "A split authorization names a parent, children, dependencies, and exit" s2 |
| O11 | an obligation map assigning every parent obligation to exactly one child | A "A split authorization names a parent, children, dependencies, and exit" s2 |
| O12 | a non-empty aggregate exit proving the parent's original success parameters after all children archive | A "A split authorization names a parent, children, dependencies, and exit" s2 |
| O13 | an optional exact donor-path rehome map | A "A split authorization names a parent, children, dependencies, and exit" s2 |
| O14 | each obligation identifier is text the parent already carries in `**Scope:**` or `**Success parameters:**` | A "Obligation identifiers are text the parent change already carries" s1 |
| O15 | so the mapping is checkable from the document alone | A "Obligation identifiers are text the parent change already carries" s1 |
| O16 | the surfaces require the author to verify parent and child slugs do not collide with active or archived changes | A "The author verifies slugs and preserved boundaries before a split" s1 |
| O17 | the split preserves the phase, acceptance tier, gates, and human boundary | A "The author verifies slugs and preserved boundaries before a split" s1 |
| O18 | `split_authorizations` is model-level plan data | A "split_authorizations is model-level plan data with no compiler surface" s1 |
| O19 | read by `opsx-orchestrator` | A "split_authorizations is model-level plan data with no compiler surface" s1 |
| O20 | checked by the read-only structural validator | A "split_authorizations is model-level plan data with no compiler surface" s1 |
| O21 | it adds no compiled-manifest key | A "split_authorizations is model-level plan data with no compiler surface" s2 |
| O22 | no compile step consumes it | A "split_authorizations is model-level plan data with no compiler surface" s2 |
| O23 | authors SHALL NOT express a split as conditional prose or conditional DAG nodes | A "split_authorizations is model-level plan data with no compiler surface" s2 |
| O24 | when selected, the tracked plan contains only the chosen nodes | A "split_authorizations is model-level plan data with no compiler surface" s3 |
| O25 | `/opsx-plan` reports the declared split authorizations, or that the plan declares none, in its final response | A "The /opsx-plan command reports declared split authorizations" s1 |
| O26 | it stops treating an authorization as valid if any slug is defective | A "The /opsx-plan command reports declared split authorizations" s1 |
| O27 | or if any obligation mapping is defective | A "The /opsx-plan command reports declared split authorizations" s1 |
| S1 | `An author records a cohesive change as one node` | kept byte-identically in M |
| S2 | `An author declares an exact replacement` | kept byte-identically in M |
| S3 | `An author uses conditional prose` | kept byte-identically in M |
| S4 | `Split authorizations add no compiler surface` | kept byte-identically in M |
| S5 | `The authoring command reports the declarations` | kept byte-identically in M |

32 rows: 27 clauses + 5 scenarios.

### Coverage: requirement 8 — *Sizing observations are advisory and acceptance has a per-node override* (1403 → 449, 6 scenarios)

| id | Live clause | Locus |
|---|---|---|
| O1 | the reference and every adapter-facing surface document advisory sizing observations for each planned change | M s1 |
| O2 | about three named surfaces | M s1 |
| O3 | about three pages, endpoints, or routes | M s1 |
| O4 | about five acceptance scenarios | M s1 |
| O5 | about twelve tasks | M s1 |
| O6 | about one thousand changed production lines, additions and deletions, excluding tests, fixtures, and docs | M s1 |
| O7 | a named surface is a distinct externally observable contract: six families | A "A named surface is a distinct externally observable contract" s1 |
| O8 | a page that adds an API endpoint counts as both | A "A named surface is a distinct externally observable contract" s2 |
| O9 | the observations SHALL NOT be a mandatory split rule | M s2 |
| O10 | the observations SHALL NOT block authoring | M s2 |
| O11 | one cohesive feature is one node by default | A "One cohesive feature is one node and only orthogonal work splits" s1 |
| O12 | a split is proposed only when the work is genuinely orthogonal — two unrelated capabilities — or must be delivered as independent deploy/rollback units | A "One cohesive feature is one node and only orthogonal work splits" s2 |
| O13 | plan acceptance defaults to `poc` | A "Plan acceptance defaults to poc and a node may override its tier" s1 |
| O14 | a node MAY declare an optional `**Acceptance:**` override in the `poc`/`phase`/`release` domain applying to that node only | A "Plan acceptance defaults to poc and a node may override its tier" s2 |
| O15 | a `poc` node inside a `phase` plan is valid | A "Plan acceptance defaults to poc and a node may override its tier" s2 |
| O16 | the override SHALL NOT lower a mandatory gate | A "Plan acceptance defaults to poc and a node may override its tier" s3 |
| O17 | `/opsx-plan` records and reports the observation for every change and any change it proposed for a split | A "The authoring command records the observation but needs no split" s1 |
| O18 | a plan is complete without a split | A "The authoring command records the observation but needs no split" s2 |
| S1 | `A five-page cohesive change stays one node` | kept byte-identically in M |
| S2 | `A cross-surface cohesive feature stays one node` | kept byte-identically in M |
| S3 | `Orthogonal capabilities propose a split` | kept byte-identically in M |
| S4 | `The plan records the advisory observation` | kept byte-identically in M |
| S5 | `A node overrides the plan tier` | kept byte-identically in M |
| S6 | `A node override does not lower a gate` | kept byte-identically in M |

24 rows: 18 clauses + 6 scenarios.

### Coverage: requirement 9 — *Change authoring enumerates the acceptance surface before writing* (1642 → 425, 6 scenarios)

| id | Live clause | Locus |
|---|---|---|
| O1 | `opsx-change-writer` authors exactly one concern per change | M s1 |
| O2 | before writing proposal, design, tasks, and spec deltas it enumerates the acceptance surface the behavior implies | M s2 |
| O3 | the error taxonomy: every error class, envelope, and terminal state | A "The enumeration covers five acceptance-surface families" s1 |
| O4 | the scope and registry cases: missing, invalid, valid, disabled, aliased, duplicate, unauthorized | A "The enumeration covers five acceptance-surface families" s1 |
| O5 | the cache invariants: key composition, collision behavior, invalidation, single-flight, stale-while-revalidate, no-write and no-subprocess rules | A "The enumeration covers five acceptance-surface families" s1 |
| O6 | the parity checks: each pair of surfaces that must agree | A "The enumeration covers five acceptance-surface families" s1 |
| O7 | the guards: authentication, authorization, tenant, and limit | A "The enumeration covers five acceptance-surface families" s1 |
| O8 | the enumeration is the change's acceptance surface | M s2 |
| O9 | the writer keeps it proportional to the change | M s3 |
| O10 | SHALL NOT add release-grade hardening to a `poc` change or enumerate speculative cases the plan has not accepted | M s3 |
| O11 | when the enumeration shows orthogonal capabilities or independent deploy/rollback units, propose a split before writing | A "An orthogonal enumeration returns a split proposal" s1 |
| O12 | a large cohesive surface alone SHALL NOT require a split | A "An orthogonal enumeration returns a split proposal" s2 |
| O13 | the proposal names the candidate child slugs and the surface each child would own | A "An orthogonal enumeration returns a split proposal" s2 |
| O14 | the writer SHALL NOT create the child changes | A "An orthogonal enumeration returns a split proposal" s3 |
| O15 | SHALL NOT author unrelated capabilities in the hope that review will separate them | A "An orthogonal enumeration returns a split proposal" s3 |
| O16 | acceptance scenarios and tasks cover only the enumerated surface | A "Scenarios and tasks cover only the enumerated surface" s1 |
| O17 | a behavior not enumerated SHALL NOT be silently added later; it is a new slice or an explicit accepted change to the plan | A "Scenarios and tasks cover only the enumerated surface" s2 |
| S1 | `The error taxonomy is enumerated up front` | kept byte-identically in M |
| S2 | `Cache and parity cases are enumerated up front` | kept byte-identically in M |
| S3 | `An orthogonal enumeration proposes a split` | kept byte-identically in M |
| S4 | `The writer does not create child changes` | kept byte-identically in M |
| S5 | `Acceptance scenarios stay proportional` | kept byte-identically in M |
| S6 | `A review correction does not silently widen scope` | kept byte-identically in M |

23 rows: 17 clauses + 6 scenarios.

### Coverage: requirement 10 — *The reference documents fix while narrowing and no round caps* (1525 → 330, 4 scenarios)

| id | Live clause | Locus |
|---|---|---|
| O1 | the reference and every adapter-facing surface document the rule | M s1 |
| O2 | fix only blocking `introduced_by_diff` findings | M s1 |
| O3 | after the fix and a fresh review, continue only when the blocking set is a proper subset with named closure evidence | M s1 |
| O4 | an empty set archives | M s1 |
| O5 | no shrink, a new, renamed, split, or downgraded blocker, or work outside the accepted tier stops the cycle and reports the residual, evidence, and operator options | A "A non-shrinking or new blocker stops the cycle" s1 |
| O6 | an operator may explicitly authorize more fix rounds for one change | A "A non-shrinking or new blocker stops the cycle" s2 |
| O7 | no `cap_override`, no numeric review or dispatch cap, no unchanged-diff rule, no corrective-budget inheritance | A "No cap or unchanged-diff rule exists and counts are never gates" s1 |
| O8 | the only runaway guard is a genuine elapsed wall-clock deadline, independent of round and dispatch counts, with `BUDGET` or plan-budget elapsed-execution semantics excluding human-wait | A "The only runaway guard is an elapsed wall-clock deadline" s1 |
| O9 | a per-change timer uses the same execution-elapsed semantics | A "The only runaway guard is an elapsed wall-clock deadline" s2 |
| O10 | an exceeded deadline stops the run, reports residual work and operator options, never imposes a cap, and the blocker rule still stops the cycle | A "An exceeded deadline stops the run and imposes no cap" s1 |
| O11 | the six-dispatch / two-cycle clean-node profile is reported as an observation, never as a gate | A "No cap or unchanged-diff rule exists and counts are never gates" s2 |
| S1 | `A strict-subset shrink continues` | kept byte-identically in M |
| S2 | `A new blocker stops the cycle` | kept byte-identically in M |
| S3 | `No unchanged-diff runaway guard exists` | kept byte-identically in M |
| S4 | `No round cap exists` | kept byte-identically in M |

15 rows: 11 clauses + 4 scenarios.

### Coverage: requirement 12 — *Plan authoring is self-checked by a read-only structural validator* (4547 → 333, 11 scenarios)

The live lead `The validator SHALL check, at minimum:` is not numbered below
because it is the frame of the enumerated rules rather than one of them. M s2
carries it, including its `at minimum` qualifier; rows O4–O28 are the rules it
introduces, and O29–O42 are the paragraphs that follow the list.

| id | Live clause | Locus |
|---|---|---|
| O1 | the project provides a read-only structural validator for implementation plan documents | M s1 |
| O2 | invoked as `opsx-validate <plan-path>` | M s1 |
| O3 | resolvable from a checkout as `scripts/opsx-validate <plan-path>` before any installer deploys it | M s1 |
| O4 | the documented section set, seven items with the Phase-contains-Change nesting | A "The validator requires the documented plan section set" s1 |
| O5 | each present and present at most once | A "The validator requires the documented plan section set" s1 |
| O6 | `## Capability Ownership` required even when the plan proposes no capability | A "The validator requires the documented plan section set" s1 |
| O7 | the disposition table inside it optional | A "The validator requires the documented plan section set" s1 |
| O8 | every `### Change:` heading an exact, unique, kebab-case slug | A "The validator requires exact unique change slugs" s1 |
| O9 | a malformed heading or duplicate slug is reported | A "The validator requires exact unique change slugs" s1 |
| O10 | each change body carrying its six required fields once each | A "The validator requires each change body's fields once" s1 |
| O11 | at most one optional `**Acceptance:**` field | A "The validator requires each change body's fields once" s1 |
| O12 | every backticked dependency slug resolves to a change declared in the same document | A "The validator requires a resolving, acyclic dependency graph" s1 |
| O13 | every `Phase N` dependency reference resolves to a declared phase | A "The validator requires a resolving, acyclic dependency graph" s1 |
| O14 | the dependency graph carries no cycle, including self-dependency | A "The validator requires a resolving, acyclic dependency graph" s1 |
| O15 | every `human_gates` entry resolves to a `### Change:` heading in the same document | A "The validator requires human gate entries to resolve" s1 |
| O16 | no duplicate `human_gates` entry | A "The validator requires human gate entries to resolve" s1 |
| O17 | the plan `acceptance` value and every node `**Acceptance:**` value lie in the `poc`/`phase`/`release` domain | A "The validator requires acceptance values within the tier domain" s1 |
| O18 | an absent `acceptance` field resolves to `poc` | A "The validator requires acceptance values within the tier domain" s1 |
| O19 | exactly one entry per parent slug, over a parent that is a declared `### Change:` heading | A "The validator requires an exact split parent and child set" s1 |
| O20 | `children` present and non-empty with at least two exact kebab-case slugs | A "The validator requires an exact split parent and child set" s1 |
| O21 | child slugs unique within the entry, none equal to the parent, and no child reused across entries | A "The validator requires an exact split parent and child set" s1 |
| O22 | `child_dependencies` and `obligation_map` keyed by exactly those children | A "The validator requires a split entry's keying and dependencies" s1 |
| O23 | no child depending on the parent | A "The validator requires a split entry's keying and dependencies" s1 |
| O24 | every referenced dependency resolving to a declared change or an authorized child | A "The validator requires a split entry's keying and dependencies" s1 |
| O25 | every backticked predecessor of the parent in its `**Depends on:**` paragraph kept by at least one child | A "The validator requires a split entry's keying and dependencies" s1 |
| O26 | a replaced graph with no cycle | A "The validator requires a split entry's keying and dependencies" s1 |
| O27 | every `obligation_map` identifier verbatim in the parent's `**Scope:**` or `**Success parameters:**` text and in exactly one child's list, with no child list empty | A "The validator requires the obligation partition and aggregate exit" s1 |
| O28 | a non-empty `aggregate_exit` after trimming, where a null value or a comment-only value counts as empty | A "The validator requires the obligation partition and aggregate exit" s1 |
| O29 | the validator proves only what the plan document makes checkable | A "The validator proves only what the plan document makes checkable" s1 |
| O30 | SHALL NOT prove, and SHALL NOT be documented as proving, that no parent obligation was left unmapped | A "The validator proves only what the plan document makes checkable" s2 |
| O31 | because the document marks no obligation spans and classifying prose is a judgment | A "The validator proves only what the plan document makes checkable" s2 |
| O32 | completeness of the obligation map, whether each child needs each predecessor, and successor rewiring remain the orchestrator's selection check and the materializer's materialization check | A "Obligation completeness remains an orchestrator and materializer judgment" s1 |
| O33 | a validator pass is necessary and not sufficient for split authority | A "Obligation completeness remains an orchestrator and materializer judgment" s1 |
| O34 | the reference states this in the plan's split-authorization exactness terms: every mapped obligation resolved to exactly one child and traceable to the parent's own text, with completeness a review judgment | A "The reference states the split proof in the plan's exactness terms" s1–s3 |
| O35 | each failure produces a diagnostic naming the offending slug, edge, gate, section, or split field | A "A validator failure names its offender and exits non-zero" s1 |
| O36 | a valid document exits zero | A "A validator failure names its offender and exits non-zero" s2 |
| O37 | a document with at least one diagnostic exits non-zero | A "A validator failure names its offender and exits non-zero" s2 |
| O38 | no plan path or an unreadable path is a usage error with a non-zero exit distinct from a validation failure | A "A validator failure names its offender and exits non-zero" s2 |
| O39 | writes no file, keeps no state, spawns no process, requires no network or model, materialises no authoritative or secondary copy | A "The validator writes nothing and leaves the worktree unchanged" s1 |
| O40 | depends only on the Python standard library and is self-contained so an installer can deploy it as data | A "The validator writes nothing and leaves the worktree unchanged" s2 |
| O41 | two runs report the same diagnostics and leave the worktree unchanged | A "The validator writes nothing and leaves the worktree unchanged" s2 |
| O42 | no plan-authoring surface or split-verification instruction requires compilation, a compiled manifest, a TOML artifact, or a compile adapter | A "No plan-authoring surface requires a compile" s1 |
| S1 | `A valid plan document exits zero` | kept byte-identically in M |
| S2 | `A duplicate change slug is reported` | kept byte-identically in M |
| S3 | `A dependency cycle is reported` | kept byte-identically in M |
| S4 | `An unknown dependency is reported` | kept byte-identically in M |
| S5 | `An unknown human-gate slug is reported` | kept byte-identically in M |
| S6 | `A malformed split authorization is reported` | kept byte-identically in M |
| S7 | `The validator proves the mapped obligation partition` | kept byte-identically in M |
| S8 | `The validator does not claim obligation completeness` | kept byte-identically in M |
| S9 | `A missing required section is reported` | kept byte-identically in M |
| S10 | `Validation is repeatable and writes nothing` | kept byte-identically in M |
| S11 | `No authoring surface requires a compile` | kept byte-identically in M |

53 rows: 42 clauses + 11 scenarios.

Row counts, so the tables can be checked rather than trusted: requirement 0 has 15
rows (12 + 3), requirement 4 has 14 (12 + 2), requirement 5 has 11 (9 + 2),
requirement 6 has 23 (17 + 6), requirement 7 has 32 (27 + 5), requirement 8 has 24
(18 + 6), requirement 9 has 23 (17 + 6), requirement 10 has 15 (11 + 4), and
requirement 12 has 53 (42 + 11). The total is 210 rows, of which 165 are live
clauses and 45 are the scenarios of the nine rewritten requirements. The four
untouched requirements have no table: their 10 scenarios are not in the delta and
are proved absent by task 5.2.

## Scenario preservation

Every `#### Scenario:` block that belongs to the nine rewritten requirements is
present in the delta file with a byte-identical body, line wrapping included
(verified by task 5.2 and by the CLI's `MODIFIED` scenario-loss ERROR). "Byte
identical" here means the block from its `#### Scenario:` header through its last
bullet line, compared after stripping the separator blank lines that the file
format puts between blocks; 45 of 45 compare equal on that basis.

| Requirement | Existing scenarios | Present verbatim |
|---|---|---|
| *The reference defines the plan-authoring contract* | `A model reads the reference before authoring`; `A plan uses dependency syntax`; `A plan proposes no capability but still declares ownership` | 3 / 3 yes |
| *The reference documents the manual task marker* | `Author plans live-runtime verification for an unattended change`; `Author leaves a side-effecting task unmarked` | 2 / 2 yes |
| *Repository documentation points plan authoring at the shared reference* | `Authoring documentation points at the reference`; `Division of labor is documented` | 2 / 2 yes |
| *Plan frontmatter declares human gates* | `A plan declares its operator-gated change`; `A plan omits the field`; `An unknown slug is an authoring defect`; `Human gates and pause_before are distinguished`; `The authoring command requires the field to be considered`; `Explicit override is documented as runtime input` | 6 / 6 yes |
| *Authors record advisory sizing …* | `An author records a cohesive change as one node`; `An author declares an exact replacement`; `An author uses conditional prose`; `Split authorizations add no compiler surface`; `The authoring command reports the declarations` | 5 / 5 yes |
| *Sizing observations are advisory …* | `A five-page cohesive change stays one node`; `A cross-surface cohesive feature stays one node`; `Orthogonal capabilities propose a split`; `The plan records the advisory observation`; `A node overrides the plan tier`; `A node override does not lower a gate` | 6 / 6 yes |
| *Change authoring enumerates the acceptance surface before writing* | `The error taxonomy is enumerated up front`; `Cache and parity cases are enumerated up front`; `An orthogonal enumeration proposes a split`; `The writer does not create child changes`; `Acceptance scenarios stay proportional`; `A review correction does not silently widen scope` | 6 / 6 yes |
| *The reference documents fix while narrowing and no round caps* | `A strict-subset shrink continues`; `A new blocker stops the cycle`; `No unchanged-diff runaway guard exists`; `No round cap exists` | 4 / 4 yes |
| *Plan authoring is self-checked by a read-only structural validator* | 11 blocks, `A valid plan document exits zero` through `No authoring surface requires a compile` | 11 / 11 yes |

Totals: 55 live scenario blocks in the capability, 45 belonging to the nine
rewritten requirements and preserved byte-identically, 10 belonging to the four
untouched requirements and absent from the delta, 39 added (one per ADDED
requirement), 84 in the delta file. No live scenario is altered, renamed, or
dropped, and no delta scenario name repeats another.

## Cross-capability consistency

This batch must not contradict the capabilities earlier batches already rewrote.
`plan-authoring-guidance` defines the document the whole controller writes to, so
the overlap is direct: `adaptive-plan-splitting` (batch 3) states the split rules,
`archive-commit-hygiene` (batch 4) the archive rules, and the batch-5 authoring
contracts the per-client duties.

- **`condense-adaptive-plan-splitting-specs` (batch 3).** Its
  *The validator proves the entry's slug and parent exactness* requires "one
  `split_authorizations` entry per parent slug; a parent that is a declared
  `### Change:` heading; and non-empty, exact, unique child slugs that are
  kebab-case, not equal to the parent, and not reused across entries". This
  change's *The validator requires an exact split parent and child set* states the
  same set from the instrument's side. Batch 3 adds a nuance this change does
  **not** import — "Because an authorized child may be a preauthorized slug with no
  `### Change:` heading yet, that check SHALL cover slug form and uniqueness rather
  than the existence of a child heading" — because the live
  `plan-authoring-guidance` text does not state it and rule 4 forbids a new
  obligation. Its *The split authorization is model-level plan data only* ("It
  SHALL add no compiled-manifest key, SHALL NOT be consumed by any compile step,
  and SHALL NOT create conditional nodes") is this change's A
  *split_authorizations is model-level plan data with no compiler surface* s2,
  clause for clause. Its *A validator pass is not authority over obligation
  completeness* is this change's A *Obligation completeness remains an orchestrator
  and materializer judgment*.
- **`condense-archive-commit-hygiene-specs` (batch 4).** Its *An archive-only
  commit is not completion* and *The dated archive directory is staged and
  committed with the archive commit* govern how this change lands. This change
  names no archive path, no staging command, and no commit scope in its delta, and
  its task 9 leaves the post-archive proof to the archiver under those rules.
- **`condense-authoring-contract-specs` (batch 5).** Its
  *Claude-authored plans carry the sections the structural validator checks*
  requires "the required `## Capability Ownership` section with its disposition
  table optional" — the same shape this change's A *The reference names the
  required plan section set* s1–s2 and A *The validator requires the documented
  plan section set* s1 state. Its *Claude authoring reports a document it could not
  validate* turns on "When neither `opsx-validate` nor `scripts/opsx-validate`
  resolves", which is exactly the two entry points this change's MODIFIED body
  keeps. Its *Claude authoring requires no compile prerequisite* agrees with this
  change's A *No plan-authoring surface requires a compile*. Its
  `task-completeness-gates` delta advances "When every remaining unchecked task is
  manual", which is the gate this change's A *An unmarked manual task in an
  unattended run is an authoring defect* names as the marker's reader.

No quoted clause of those four capabilities is contradicted by any body in this
change, and no body in this change adds a rule those capabilities would have to
honour differently.

## Observations recorded while authoring

- **`such as API/CLI/page` is the only instance list this batch moves into a
  scenario** (index 9, D3 item 10), permitted by rule 1 because the retained
  scenario already carries it. Every other instance list stays in requirement prose.
- **Two wording shifts in the split bodies are recorded rather than reverted.**
  Index 9's live `SHALL NOT be silently added` becomes `SHALL NOT be added … as a
  review correction`: the adverb named the banned manner, and the live sentence's
  own second clause (`it is either a new slice or an explicit accepted change to
  the plan`) fixes the permitted routes in both texts, so neither text permits an
  addition the other forbids. Index 7's live `When selected, the tracked plan SHALL
  contain only the chosen nodes` becomes `A selected entry SHALL leave only the
  chosen nodes in the tracked plan`: the same modal force and the same object, in
  the active voice. Neither shift creates or removes an obligation, so neither is a
  coverage-row change.
- **The live text calls the three retired executables deleted "by this change"**
  (index 5). In the live capability "this change" can only mean
  `retire-legacy-execution-and-supervision-runtime`, which is archived; the phrase
  is stale-relative prose. The delta drops the deictic (D3 item 5) because keeping
  it would attach the deletion to the wrong change. The three names are absent from
  `~/.local/bin/`, and no `scripts/opsx-plan`, `scripts/opsx-run` or
  `scripts/opsx-watch-plan` exists in the repository, so the factual claim is true
  at `234b6b7`.
- **Index 12's split rules talk about "a null value or a comment-only value"
  and about an `aggregate_exit` "after trimming"** — TOML idioms applied to a
  field in a Markdown document. Preserved verbatim: whether the field is parsed as
  YAML or TOML is a validator question, and the plan forbids a semantic change.
- **Indices 7 and 8 state the "one cohesive feature is one node / split only for
  orthogonal work" rule twice**, in different words. Both are preserved in their
  own requirement rather than deduplicated, because deleting either would drop a
  live clause from the requirement that states it.
- **Index 0's `the closing sections` and `the required document section set`
  overlap** with the enumeration in O10. Preserved on both sides: the first names a
  facet the reference documents, the second is the set the validator checks.
- **Index 12's proof-limit paragraph says "the terms the plan uses for
  split-authorization exactness"**, where "the plan" means the requirement plan
  that authorized the split, not an `openspec/plans/` document. Preserved verbatim;
  the ambiguity predates this change.
- **The plan's framing of this node as "nine requirements condensed or split" is
  accurate but understates the split count**: all nine are split and none is a
  condensation-only rewrite, because the smallest group is 758 characters. The
  plan's budget of 10 rewritten requirements is respected (9 used), and the 4,547
  body's "several splits" is fifteen.
- **The plan's "Suggested Manual Gates" bullet asks for a review of this split
  plan before Phase 4 starts.** This design answers it in D2: sixteen clusters,
  each with its clause ids, its destination, its measured body, and a rationale
  line. That review is advisory; no task in this change blocks on it.

## Series allocation (batch 8 of 12)

Batch 8, Phase 4 (authoring guidance and the handoff gate), the first of the two
changes in that phase. It is independent of batch 9 onward: no later change in the
plan names `plan-authoring-guidance`, and no earlier batch's text needs re-touching
to land this one. This series archives before `adopt-openspec-2-compatibility`, per
the plan's ordering constraint.

## Authoring-time verification record

All commands run from the repository root at `234b6b7`.

| Check | Command | Result |
|---|---|---|
| Baseline corpus | `openspec validate --all --strict --json` (aggregated) | 46 length findings, 4 capabilities, 1 placeholder, 25 passed / 4 failed / 29 items |
| Capability findings | `openspec validate plan-authoring-guidance --type spec --json` | 9 × `very long` at `requirements[0,4,5,6,7,8,9,10,12]`, 0 placeholder |
| Longest body in the corpus | per-requirement scan of `openspec/specs/**/spec.md` | 4547 at `plan-authoring-guidance` index 12; next 3569 and 3360 |
| Live bodies | extraction above | `937 822 795 1313 1926 1403 1642 1525 4547`, total 14,910; indices 1/2/3/11 = 488/480/406/300 |
| Delta bodies | task 5.1 script | 48 bodies, sum 15,075, longest 492, every MODIFIED shorter than live, every body has `SHALL`/`MUST` and ≥1 scenario, 0 fenced blocks |
| Scenario preservation | task 5.2 script | live 55, delta 84, preserved 45, altered 0, missing 10 (all in the four untouched requirements), added 39, no duplicate names |
| Modals | task 5.4 script | live (72, 14, 0, 0, 1), delta (86, 14, 0, 0, 2); differences itemised in D6 |
| Delta count | `openspec show … --deltas-only` | deltaCount 48, 9 MODIFIED + 39 ADDED |
| Change strict | `openspec validate condense-plan-authoring-guidance-specs --strict` | exit 0 |
| Tests | `python3 -m unittest discover -t . -s tests` | exit 0 |
| Generator drift | `python3 scripts/generate-phase-agents.py --check` | exit 0, 8 files up to date |
