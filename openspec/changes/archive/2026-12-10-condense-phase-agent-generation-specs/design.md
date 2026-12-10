# Design: condense-phase-agent-generation-specs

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
proof, and `condense-adapter-and-installer-specs` (batch 6) refined the
arity-driven split record. This change follows all six. It is batch 7 of 12.

Facts established while authoring this change, at `4c58158`, all reproduced by
the commands recorded under *Authoring-time verification record* below:

- **The CLI is 2.3.0**, the version that made requirement length a strict-mode
  failure, and the threshold is a constant (`500`), not project configuration.
- **The capability carries six of the corpus' 52 remaining length findings.**
  `openspec validate phase-agent-generation --type spec --json` reports
  `Requirement text is very long` at `requirements[0]`, `[1]`, `[2]`, `[4]`,
  `[5]` and `[6]`, and one `Purpose section is still a placeholder` warning.
  `requirements[3]` is under the limit.
- **The under-limit requirement the batch does not touch:**
  *Drift between sources and generated files fails checks* (328 characters, two
  scenarios).
- **The six over-length bodies, measured with the validator's own extraction:**
  `719 1359 949 855 1415 1981` — 7,278 characters in total, 1.44× to 3.96× the
  limit.
- **The extraction basis.** "Requirement text" is the prose after
  `### Requirement: <name>` up to the first `#{1,6}` header, with blank lines and
  `**Metadata**:`-style lines skipped, each remaining line trimmed and joined with
  `\n`, so **each line break counts as one character**. Wrapping at 78 columns is
  therefore part of the measured length and re-wrapping alone changes it. Every
  length in this document is that extraction's answer, not a count of the
  unwrapped prose. **No body in this change contains a fenced code block**
  (`grep -c '```'` over the nineteen bodies is 0), so no fence line is included in
  any count and the fence-inclusive and fence-exclusive sums coincide here.
- **A delta is one requirement, not one capability section** (batch 1, measured),
  so this change's delta count is its MODIFIED+ADDED requirement count: 19.
- **A MODIFIED block that drops a scenario the main spec still has is an ERROR**,
  and a MODIFIED body over 500 characters is only warned about when it is
  *longer* than the live body. Neither check would catch a 470-character body
  that lost a clause, so this change measures both properties itself.
- **The corpus baseline at `4c58158`, before this change's directory existed:**
  `openspec validate --all --strict --json` reported **52** requirement-length
  findings across **5** capabilities (`phase-agent-generation` 6,
  `plan-authoring-guidance` 9, `plan-handoff-gate` 18, `plan-run-observability` 9,
  `reviewer-corrective-handoff` 10) and **2** placeholder-`Purpose` findings
  (`phase-agent-generation`, `plan-run-observability`), `24 passed` and `5 failed`
  out of 29 items. With this change's directory present the same command reports
  30 items and `25 passed`.
- **Scenario inventory:** 19 `#### Scenario:` blocks in the capability. The six
  rewritten requirements hold 17 of them (2 + 3 + 3 + 2 + 2 + 5); all 17 stay in
  their MODIFIED block. The other 2 belong to the untouched requirement.
- **Size shape:** 7,278 live characters become 7,102 delta characters across 19
  bodies (373.8 per body, longest 492). The 176-character net reduction is
  measured under the CLI's own extraction, which counts line breaks, so it is not
  a character-for-character compression claim: the split added 13 bodies and their
  framing, and the wording deletions listed in D2 are what paid for it. The
  reduction is small because the live bodies carry almost no restatement — their
  excess is enumerated content.
- **The named paths this change writes about exist at `4c58158`.** Every path the
  live text names is present as a directory or file: `core/phase-agents/` (with the
  six native bodies and `implementer.md`, `reviewer.md`, `archiver.md`),
  `scripts/generate-phase-agents.py`, `adapters/opencode/agent-templates/`, and
  the eight `adapters/opencode/agents/` outputs.

## Goals / Non-Goals

**Goals:**

- Make all six over-length requirement bodies of the capability readable to 2.3.0
  at ≤500 characters each, with no obligation, enumerated item, named file, scope
  qualifier, or scenario lost.
- Prove clause by clause that every generation obligation survives intact across
  the six rewritten requirements and the thirteen requirements split out of them.
- Replace the placeholder `Purpose` with a written one, by direct main-spec edit,
  without disturbing `## Requirements`.
- Leave the corpus strictly monotone: after this change archives, the capability
  contributes zero length findings and zero placeholder Purposes, and no other
  capability changes.

**Non-Goals:**

- Turning `openspec validate --all --strict` green. That is the series exit
  condition, reachable only after the last batch.
- Changing the generator, the canonical bodies, the templates, or the committed
  outputs. The plan puts all four out of scope, and the drift check in task 7.2
  proves none moved.
- Re-litigating what the requirements say. Where a clause is verbose but sound, it
  is preserved rather than clarified (D7).

## Decisions

### D1. Condense first; split only at a behaviour boundary

Per requirement, in this order (the plan's Rewrite Discipline rules 1 and 2):

1. **Condense.** Delete restatement, duplicated rationale, and words carrying no
   obligation. Every enumerated obligation stays in requirement prose: three
   canonical phase paths, five body content classes, four client metadata sets,
   the twenty-four-output decomposition, the six native role paths and names, the
   eight installed agent names, and every named prohibition, because a reader of a
   requirement must be able to see its own scope.
2. **Split.** If the condensed form still exceeds 500 characters because it states
   two or more independent behaviours, split at the behaviour boundary: the
   MODIFIED requirement keeps its original name, its first behaviour, and **all**
   of its existing scenarios; each additional behaviour becomes an ADDED
   requirement with its own name and one new scenario.

Applied here, condensation reduced wording but moved no requirement under the
limit on its own: the smallest live body is 719 characters and is composed of a
three-path enumeration plus a five-item content list. The boundaries chosen, and
why each is a behaviour rather than a paragraph:

| Requirement | Behaviour kept in MODIFIED | Behaviours split out |
|---|---|---|
| *One canonical instruction body per phase* | the uniqueness and content of the canonical body for a controller-round phase | that adapter/plugin instruction files are generated rather than authored independently |
| *Adapter templates carry only client-specific surface* | what a template provides and its single placeholder, and that client-specific surface stays out of the canonical body | role rendering per distribution; per-client metadata preservation; installed file name and destination stability |
| *Deterministic generation with generated-file markers* | the stdlib generator, its determinism, and the generated-file header | the declared per-distribution output set and its exclusions |
| *Authored and generated files are documented* | which files are authored, which generated, the regeneration command, and the documented surface | that the native roles are generated rather than hand-authored; that no command surface is documented as generated |
| *Native role bodies have one authored source and preserve their content* | one authored body per native role, rendered by the generator, never hand-edited | content preservation with its two authorized restatements and its scope limitation; the reviewer/review body distinction |
| *Installed generated artifacts are the eight native agents* | the OpenCode installation of the eight native agents and its prohibition | the non-OpenCode install prohibitions; the exact OpenCode-only output set; the eight-to-eight render and drift check; the orchestrator skill allow-list |

Three properties of the split matter and are checked in the coverage tables:

- **No compound obligation is fragmented.** "X only when C" forms stay whole: the
  OpenCode install duty keeps its "SHALL NOT install the four supervised agent
  files or the retired per-change conductor agent" prohibition in the same body;
  the output-set sentence keeps "the canonical body, its templates, and its
  generated copies are deleted" beside the deletion it describes; the skill
  allow-list keeps "deny every skill by default", "name no permission", and "add
  no new skill permission" together, because a deny-by-default rule without the
  two prohibitions would say something different.
- **Each named file, count, and path stays with the duty it serves.** The six
  native role bodies stay with the one-authored-source duty; the eight installed
  agent names stay with the OpenCode install duty; the twenty-four-output
  decomposition stays with the output-set duty; `core/commands/` and
  `command-templates/` stay with the documentation prohibition that names them.
- **Every ADDED requirement is readable on its own.** No added body leans on an
  antecedent that exists only in a sibling. The non-OpenCode install requirement
  opens with the general rule it instances (`No distribution SHALL install an
  execution agent other than the OpenCode native roles`); the output-set
  requirement names the OpenCode native role set itself; the preservation
  requirement names the six native bodies; the reviewer requirement names both
  paths. Batches 3, 4 and 6 were each flagged for the antecedent failure, and task
  5.5 re-checks it.

### D2. What is deleted, and what is not

Every normative clause of the six rewritten requirements has a row in the six
coverage tables below. The complete list of wording deletions and relocations is:

1. **`One canonical instruction body per phase` s1** — `Each of these three
   bodies` becomes `Each such body`. The quantifier and its referent are
   unchanged; two words are removed.
2. **`Native role bodies …` s1** — the six full paths
   `core/phase-agents/<file>.md` become the directory once plus the six basenames
   (`orchestrator.md`, `change-writer.md`, `review.md`, `integration-auditor.md`,
   `repo-hygiene.md`, `split-materializer.md`). All six named files survive; the
   repeated directory prefix, which carries no obligation, is deleted.
3. **`Native role bodies preserve …` s2** — `SHALL NOT add any behavioral
   instruction` becomes `SHALL NOT add behavioral instruction`; `and it SHALL NOT
   impose` becomes `and SHALL NOT impose`. Both are function words.
4. **`Installed generated artifacts …` s1** — the em-dash apposition around the
   eight agent names becomes a parenthetical. Punctuation only.
5. **`Installed generated artifacts …` lead clause** — `and no distribution SHALL
   install an execution agent other than the OpenCode native roles` is relocated
   from the end of the lead sentence to the first sentence of *No non-OpenCode
   distribution installs a generated execution agent*. The clause is preserved
   verbatim; only its host requirement changes.
6. **Re-wrapping.** Every body is wrapped at roughly 78 columns instead of one
   paragraph per line. Because the extraction counts line breaks, wrapping is part
   of the measured length, not a wording change.

Nothing else is deleted. Four of the six bodies (indices 1, 2, 4 and 6) contain no
duplicated rationale at all: their length is enumerated content — paths, role
names, metadata keys, output counts, prohibitions — and every item survives. Index
5's only restatement is the repeated directory prefix, and index 0's is the
quantifier in item 1. For all six, the character reduction is split-driven; the
MODIFIED bodies are subsets of the live prose, not compressed paraphrases.

What is deliberately **not** deleted, though a condensation pass might have
tempted it:

- *Adapter templates*' clause `whether a distribution installs a given rendered
  artifact is stated by the installed generated-artifact requirement, and this
  requirement neither adds nor removes an installed file` — deleting it would let
  the metadata requirement read as an installation duty.
- *Native role bodies*' opening `This requirement records a source location and a
  generated inventory only` — deleting it would let the location rule read as a
  conduct requirement, which is exactly the defect the sentence prevents.
- *Installed generated artifacts*' `SHALL be derived from the declared
  distribution and role set, not asserted as a literal that survives a role
  removal` — the sharpest clause in the capability, kept verbatim.
- Every count word: `twenty-four`, `twenty-one`, `six`, `eight`, `four`.

### D3. Normative force is preserved by construction, and proved clause by clause

Every rewritten requirement:

- contains `SHALL` or `MUST` in its body (checked by the hygiene gate);
- keeps at least one `#### Scenario:` block (checked by the CLI as
  `REQUIREMENT_NO_SCENARIOS`);
- keeps every existing scenario with a byte-identical body (checked by the CLI as
  an ERROR on MODIFIED blocks, and independently by task 5.2);
- loses no obligation: every `SHALL`/`MUST`/`MAY` clause, every enumerated item
  inside one, and every named field of the original appears either in the
  rewritten prose or in a named sibling delta of this change.

**How a reviewer proves "no obligation lost", requirement by requirement:**

1. Read the original in
   `git show 4c58158:openspec/specs/phase-agent-generation/spec.md` and number its
   normative clauses `O1…On`, where an enumerated item inside one clause is its
   own id (`O2a`, `O2b`, …).
2. Read the coverage table for that requirement below. Each row names one id, the
   original wording it abbreviates, and the locus that now carries it (`M s2`,
   `A "…" s1`, `S: …`).
3. For each row, check the locus actually carries that obligation. A row whose
   locus is a scenario must have the obligation in a `THEN`/`AND` step, not in the
   scenario's prose framing. No row in this change points at a scenario: every
   clause stays in requirement prose, and scenarios are evidence only.
4. Run the obligation-token loops in `tasks.md` § 5.3: they assert, mechanically,
   that a distinctive phrase from each original clause group survives somewhere in
   the delta file. They are a sample and cannot prove *meaning*; the coverage
   tables, not the token lists, are the authority.
5. Check the modal audit (D6): each rewritten requirement's delta must reproduce
   the live modal profile of that requirement. A total that matches while a
   prohibition moved is still a finding, which is why the audit is per
   requirement.
6. A clause with no row is a blocking review finding. A row that points at a locus
   which does not carry the clause is the same finding.

### D4. Six requirements, 19 deltas, and why that is not overfill

The one-change budget is **at most 10 rewritten requirements**. This change
rewrites six — every over-length requirement of the capability — and adds
thirteen requirements, for 19 deltas: 2 in requirement 0, 4 in 1, 2 in 2, 3 in 4,
3 in 5, 5 in 6.

The budget that matters is the rewritten-requirement count (6 ≤ 10) and the
reviewability of the result; delta count is measured and reported, not used as the
budget. Thirteen ADDED blocks is fewer than batches 2, 3 and 6 (16, 18 and 35),
equal to batch 5 (13), and more than batches 1 and 4 (7 and 12). The count follows from the bodies: every added body carries one
behaviour that condensation could not fit beside the MODIFIED behaviour without
exceeding 500 characters, and where a body could have been split further it was
not. *The generator's output set is the declared per-distribution role set* keeps
the role-set rule, the twenty-four-output decomposition, and the command/skill
exclusion in one 489-character body, because all three state what the output set
is. *Native role bodies preserve their content and take on no shared phase
requirements* keeps the scope limitation and the two authorized restatements in one
492-character body, because a preservation rule and the exceptions to it are one
behaviour. *The generated output set is exactly the OpenCode native role set* keeps
the three deleted surfaces, the `_SPECS` declaration, and the not-rendered rule in
one 478-character body, because each states what the output set contains.

### D4a. Over-fragmentation review of the 13 ADDED requirements

Batches 3, 4 and 6 were each reviewed for ADDED requirements that state less than
one complete behaviour: batches 3 and 4 for a sibling antecedent, and batch 6 for
a sibling antecedent and for arity. Each of the thirteen is checked here against the whole live sentence(s) it
carries, and none is a fragment:

| Added requirement | Whole live clause it carries | Alone? |
|---|---|---|
| *Adapter and plugin instruction files are generated from the canonical body* | live ¶2 s1–s2: not independently authored, and propagation through generation | yes — both sentences serve one no-duplicate-source behaviour |
| *Role rendering is scoped to each distribution's templates* | live ¶2 s1–s3: render only templated roles, the five-family/OpenCode split, no template required for an unrendered role | yes — three sentences, one role-set rule |
| *Templates preserve each client's metadata and wrapper format* | live ¶3 s1: the four client metadata sets | yes — one preservation rule with four instances |
| *Rendered artifacts keep their installed file name and destination* | live ¶3 s2: unchanged names/destinations, the cross-reference, and the neither-adds-nor-removes limitation | yes — one installation-stability behaviour |
| *The generator's output set is the declared per-distribution role set* | live ¶3 s1–s3: per-distribution selection, the exact output set with its decomposition, and the command/skill and `/opsx-ship` exclusions | yes — three sentences defining one output set |
| *Documentation states that the native roles are generated, not hand-authored* | live ¶2: six roles generated from canonical bodies plus three prohibitions | yes — one provenance statement with its prohibitions |
| *Documentation names no command or skill surface as generated* | live ¶3: the three excluded artifacts and the reason | yes — one exclusion rule |
| *Native role bodies preserve their content and take on no shared phase requirements* | live ¶2–¶3: the scope limitation, no added instruction, no shared content requirements, preservation with two restatements | yes — one preservation rule with its scope |
| *The controller-round reviewer body stays distinct from the native reviewer body* | live ¶4: reviewer.md remains the controller-round body, distinct from review.md, no substitution, render from own bodies | yes — one identity/distinctness rule |
| *No non-OpenCode distribution installs a generated execution agent* | live lead negative + bullets 3–5: the general rule and the Claude, Codex, and dsh instances | yes — one prohibition with three instances |
| *The generated output set is exactly the OpenCode native role set* | live ¶2 s1–s3: the exact set, the three deleted surfaces, `_SPECS`, and the not-rendered rule | yes — one output-set definition |
| *Generation renders and checks eight bodies, templates, and outputs* | live ¶3: eight-to-eight rendering, the drift check, and the derived count | yes — one generation/count rule |
| *The installed orchestrator grants no retired skill* | live ¶4: no retired skill, deny-by-default, no permission, no new permission | yes — one allow-list rule |

### D5. The 10-delta advisory is recorded, not used as the budget

`MAX_DELTAS_PER_CHANGE = 10` lives in `ChangeSchema`, which `openspec validate`
never constructs, so `openspec validate <slug> --strict` does not mention it.
`openspec archive` does, and will print `Proposal warnings in proposal.md
(non-blocking): ⚠ Consider splitting changes with more than 10 deltas`. Batches
1–6 recorded the same advisory with the reasoning this change inherits: a delta is
one requirement, so a split adds a delta that is not a new review unit, and the
unit a reviewer inspects is the requirement. The archiver records the warning
once, with this decision as its disposition, as an accepted advisory and not as a
finding.

### D6. Modal force: no conversion, and the live profile is reproduced exactly

No clause is converted from indicative to `SHALL` and no `SHALL` is re-anchored
onto a different predicate. Every live clause was already modal, so strict
validation forced no conversion and there is nothing to justify. The only
structural move is the relocation of the verbatim clause `No distribution SHALL
install an execution agent other than the OpenCode native roles` (D2 item 5); its
subject and predicate are unchanged.

Modal profile per rewritten requirement, in the order `SHALL` (including
`SHALL NOT`), the `SHALL NOT` subset, `MUST` (including `MUST NOT`), the `MUST
NOT` subset, `MAY`, counted over whitespace-normalised body text so line wrapping
cannot change a count:

| Requirement | Live | Delta |
|---|---|---|
| 0 *One canonical instruction body per phase* | (5, 1, 0, 0, 0) | (5, 1, 0, 0, 0) |
| 1 *Adapter templates carry only client-specific surface* | (9, 2, 0, 0, 0) | (9, 2, 0, 0, 0) |
| 2 *Deterministic generation with generated-file markers* | (7, 1, 0, 0, 0) | (7, 1, 0, 0, 0) |
| 4 *Authored and generated files are documented* | (5, 2, 0, 0, 0) | (5, 2, 0, 0, 0) |
| 5 *Native role bodies have one authored source …* | (10, 3, 0, 0, 0) | (10, 3, 0, 0, 0) |
| 6 *Installed generated artifacts are the eight native agents* | (19, 1, 0, 0, 0) | (19, 1, 0, 0, 0) |
| **Total** | **(55, 10, 0, 0, 0)** | **(55, 10, 0, 0, 0)** |

The capability's one untouched requirement (index 3) carries (2, 0, 0, 0, 0) and
is absent from the delta, so the delta is not expected to reproduce the whole
capability profile — only the six rewritten profiles.

### D7. Alternatives considered and rejected

- **Condense all six in place, one delta each.** Rejected: at 719–1981 characters
  the deletions needed to reach 500 would remove enumerated obligations — three
  phase paths, five content classes, four metadata sets, the twenty-four-output
  decomposition, six native role paths, eight installed names — which rule 3
  forbids.
- **Move the enumerations into scenarios.** Rejected: a reader of *Installed
  generated artifacts* must see the eight installed agent names and the
  OpenCode-only rule, and a reader of *Adapter templates* must see the four client
  metadata sets. A scenario is evidence, not scope.
- **Extract the `Purpose` repair as a delta.** Impossible: 2.3.0 reads a delta
  `## Purpose` only when the capability is created (batch 1 measured this).
- **Repair the internal contradictions this batch read** (D9, observations).
  Rejected: the plan forbids a semantic change, and the contradictions predate this
  change.

### D8. The placeholder `Purpose` is repaired by a direct main-spec edit

`phase-agent-generation` opens with the sentence `openspec archive` writes for a
new capability. The edit is confined to the `## Purpose` block:
`## Requirements` is byte-identical, so the delta still applies cleanly at archive.

The new Purpose (476 characters; it states what the capability now constrains):

> This capability constrains how the controller's phase-agent instruction bodies
> are authored and generated: one canonical, client-neutral body per
> controller-round phase and per native OpenCode role under `core/phase-agents/`,
> client-specific surface confined to adapter templates, a deterministic stdlib
> generator at `scripts/generate-phase-agents.py` that renders and drift-checks
> the declared output set, and installers that deploy only the generated native
> agent artifacts.

The check that can be made **before** archive is narrow on purpose: that the
placeholder sentence is gone, and that the diff is additions inside `## Purpose`.
It is not `--strict` success for the capability, because the six over-length
bodies are still live until the delta merges and `--strict` therefore still exits
`1` with length warnings. Making that the pass condition would invite the wrong
remedy — editing the bodies directly instead of archiving the delta, which D7
rejects. The full strict pass for the capability is task 9.2, after archive.

### D9. What this batch found and did not repair

Read against the requirement text, the capability is internally inconsistent:

- **Index 1 says the five non-OpenCode template families render the three
  controller-round phases, and index 6 says the controller-round body, its
  templates, and its generated copies are deleted and the generator's `_SPECS`
  declares the OpenCode distribution only.**
- **Index 1 and index 2 count twenty-four distributed outputs; index 6 requires
  exactly eight.**
- **Index 5 requires `core/phase-agents/reviewer.md` to remain the controller-round
  reviewer body; index 6 requires that body to be gone.**

These are the residue of sequential changes that edited one requirement and not
its neighbours. This change preserves both sides verbatim: the plan forbids a
behaviour change, and choosing a winner would be one. They are recorded as
observations for a later, separately authorized change; no coverage row depends on
reconciling them, and no rewritten body was allowed to pick a side.

## The four obligation groups the plan names

The plan's Scope names four rules the coverage table must map. Each row below is
one group; the tables in the next section carry the individual clauses.

- **The eight-role rule** — which generated agent artifacts an installer may
  deploy, and that no distribution installs an execution agent outside the OpenCode
  native roles. Live locus: requirement 6, lead clause plus five bullets, and the
  eight-name enumeration. Delta loci: M s1 (OpenCode's eight), A *No non-OpenCode
  distribution installs a generated execution agent* s1–s4 (the general rule and
  the Claude, Codex, and dsh instances), A *The generated output set is exactly the
  OpenCode native role set* s1–s3, A *Generation renders and checks eight bodies,
  templates, and outputs* s1–s2, A *The installed orchestrator grants no retired
  skill* s1–s2. The rule is stated in three places because the live text states it
  in three: installed outputs, generated outputs, and the skill allow-list.
- **The canonical-body/template/output split** — one authored client-neutral body
  per phase and per native role, client-specific surface only in a template, one
  placeholder per template, and generated copies never hand-edited. Live locus:
  requirements 0, 1 and 5. Delta loci: M s1–s2 of requirements 0, 1 and 5, plus
  A *Adapter and plugin instruction files are generated from the canonical body*,
  A *Role rendering is scoped to each distribution's templates*, A *Templates
  preserve each client's metadata and wrapper format*, A *Rendered artifacts keep
  their installed file name and destination*, A *Native role bodies preserve their
  content and take on no shared phase requirements*, and A *The controller-round
  reviewer body stays distinct from the native reviewer body*.
- **The generator rule** — a stdlib generator at
  `scripts/generate-phase-agents.py` renders every distributed file from canonical
  bodies and templates, deterministically, selecting the role set per distribution,
  with a header on every output and an output set exactly of the declared
  size. Live locus: requirement 2. Delta loci: M s1–s2 (render and determinism),
  M s3 (header), A *The generator's output set is the declared per-distribution
  role set* s1–s3 (selection, decomposition, exclusions).
- **The drift-check rule** — a check mode that fails on any generated file that
  differs, and the boundary that the retired `/opsx-ship` command specifications
  are outside both the output set and the drift check. The check-mode requirement
  itself (index 3) is under the limit and **untouched**; the rule appears in the
  rewritten text at A *The generator's output set is the declared per-distribution
  role set* s3 (the `/opsx-ship` exclusion) and A *Generation renders and checks
  eight bodies, templates, and outputs* s1 (the eight outputs reported up to
  date). The untouched index 3 keeps its two scenarios and is not in the delta.

## Obligation coverage

Loci: `M sN` is sentence N of that requirement's MODIFIED body; `A "<name>" sN` is
sentence N of the named ADDED requirement; `S: <scenario>` is a scenario name. No
row below points at a scenario, because no clause was demoted into one. Scenario
preservation is proved separately in *Scenario preservation*.

### Requirement 0 — *One canonical instruction body per phase* (719 → 432, 2 scenarios)

| id | Live clause | Locus |
|---|---|---|
| O1 | maintain exactly one authored, client-neutral instruction body per controller-round phase | M s1 |
| O2 | `core/phase-agents/implementer.md` | M s1 |
| O3 | `core/phase-agents/reviewer.md` | M s1 |
| O4 | `core/phase-agents/archiver.md` | M s1 |
| O5 | each body contains the shared workflow | M s2 |
| O6 | evidence-based completion and accepted deferral policy | M s2 |
| O7 | manual-task rule | M s2 |
| O8 | phase classification rules | M s2 |
| O9 | machine-readable final-response contract for that phase | M s2 |
| O10 | adapter and plugin instruction files SHALL NOT be authored independently | A "Adapter and plugin instruction files are generated from the canonical body" s1 |
| O11 | a shared policy change SHALL require editing only the canonical body for that phase | A same s2 |
| O12 | every distribution that renders the phase SHALL receive the change through generation | A same s2 |
| S1 | `Policy text exists once` | kept byte-identically in M |
| S2 | `Machine-readable contracts are preserved` | kept byte-identically in M |

### Requirement 1 — *Adapter templates carry only client-specific surface* (1359 → 410, 3 scenarios)

| id | Live clause | Locus |
|---|---|---|
| O1 | each distribution provides a template | M s1 |
| O2 | containing its client metadata | M s1 |
| O3 | wrapper format | M s1 |
| O4 | client-specific step text | M s1 |
| O5 | a single placeholder that receives the canonical body at generation time | M s1 |
| O6 | each distribution renders only the roles it provides templates for | A "Role rendering is scoped to each distribution's templates" s1 |
| O7 | the five non-OpenCode template families render the three controller-round phases | A same s2 |
| O8 | the OpenCode family renders those three plus the six native roles | A same s2 |
| O9 | a distribution SHALL NOT be required to provide a template for a role it does not render | A same s3 |
| O10 | templates preserve OpenCode frontmatter | A "Templates preserve each client's metadata and wrapper format" s1 |
| O11 | OpenCode permissions | A same s1 |
| O12 | `{env:OPSX_*_MODEL}`/`{env:OPSX_*_VARIANT}` tokens | A same s1 |
| O13 | Claude Code `tools` | A same s1 |
| O14 | `model: inherit` | A same s1 |
| O15 | `effort` | A same s1 |
| O16 | Codex CLI `sandbox_mode` | A same s1 |
| O17 | Codex model | A same s1 |
| O18 | `model_reasoning_effort` with the body in `developer_instructions` | A same s1 |
| O19 | the dsh preamble with no frontmatter | A same s1 |
| O20 | for every retained rendered artifact, installed file name and destination SHALL remain unchanged | A "Rendered artifacts keep their installed file name and destination" s1 |
| O21 | install membership is stated by the installed generated-artifact requirement | A same s2 |
| O22 | this requirement neither adds nor removes an installed file | A same s2 |
| O23 | a client-specific lookup path, tool identifier, agent file reference, or project-guidance filename appears only in the template for the distribution that uses it | M s2 |
| O24 | SHALL NOT appear in a canonical body | M s2 |
| S1 | `Client metadata survives generation` | kept byte-identically in M |
| S2 | `Client-specific steps stay out of the canonical body` | kept byte-identically in M |
| S3 | `A distribution renders only the roles it has templates for` | kept byte-identically in M |

### Requirement 2 — *Deterministic generation with generated-file markers* (949 → 436, 3 scenarios)

| id | Live clause | Locus |
|---|---|---|
| O1 | a stdlib generator at `scripts/generate-phase-agents.py` | M s1 |
| O2 | renders every distributed phase-agent file from the canonical bodies and adapter templates | M s1 |
| O3 | generation SHALL be deterministic | M s2 |
| O4 | identical inputs produce byte-identical outputs | M s2 |
| O5 | no timestamps | M s2 |
| O6 | stable ordering | M s2 |
| O7 | the generator selects the role set per distribution rather than one role list for every distribution | A "The generator's output set is the declared per-distribution role set" s1 |
| O8 | the output set is exactly the distributed phase-agent files | A same s2 |
| O9 | twenty-four outputs | A same s2 |
| O10 | six distributions times three controller-round phases plus the six OpenCode-only native roles | A same s2 |
| O11 | it renders no command, slash-command, skill, or other surface family | A same s3 |
| O12 | the retired `/opsx-ship` command specifications SHALL NOT be part of the output set or the drift check | A same s3 |
| O13 | every generated output begins with a header naming the generator and the canonical source | M s3 |
| O14 | and stating that the file is generated rather than hand-edited | M s3 |
| S1 | `Regeneration is byte-identical` | kept byte-identically in M |
| S2 | `Generated files are marked` | kept byte-identically in M |
| S3 | `The output set is phase agents only` | kept byte-identically in M |

### Requirement 4 — *Authored and generated files are documented* (855 → 298, 2 scenarios)

| id | Live clause | Locus |
|---|---|---|
| O1 | documentation states which agent files are authored canonical sources | M s1 |
| O2 | which are generated outputs | M s1 |
| O3 | and the command that regenerates them | M s1 |
| O4 | the documented generated surface is the twenty-four distributed phase-agent outputs | M s2 |
| O5 | and their twenty-one `agent-templates/` wrappers | M s2 |
| O6 | documentation states that the native roles are generated from `core/phase-agents/` bodies | A "Documentation states that the native roles are generated, not hand-authored" s1 |
| O6a | native conductor | A same s1 |
| O6b | change-author | A same s1 |
| O6c | reviewer | A same s1 |
| O6d | auditor | A same s1 |
| O6e | hygiene | A same s1 |
| O6f | split-materializer | A same s1 |
| O7 | SHALL NOT describe those roles as hand-authored | A same s1 |
| O8 | instruct a reader to port them to a canonical source | A same s1 |
| O9 | instruct a reader to edit an adapter agent file directly | A same s1 |
| O10 | documentation SHALL NOT describe a command-surface family | A "Documentation names no command or skill surface as generated" s1 |
| O11 | a `core/commands/` canonical body | A same s1 |
| O12 | a `command-templates/` wrapper directory as part of the generated surface | A same s1 |
| O13 | because the generator renders none | A same s1 |
| S1 | `A contributor finds the regeneration command` | kept byte-identically in M |
| S2 | `The documented surface names no command family` | kept byte-identically in M |

### Requirement 5 — *Native role bodies have one authored source and preserve their content* (1415 → 481, 2 scenarios)

| id | Live clause | Locus |
|---|---|---|
| O1 | maintain exactly one authored, client-neutral instruction body per native OpenCode role | M s1 |
| O2a | `core/phase-agents/orchestrator.md` | M s1 (directory plus `orchestrator.md`) |
| O2b | `core/phase-agents/change-writer.md` | M s1 (`change-writer.md`) |
| O2c | `core/phase-agents/review.md` | M s1 (`review.md`) |
| O2d | `core/phase-agents/integration-auditor.md` | M s1 (`integration-auditor.md`) |
| O2e | `core/phase-agents/repo-hygiene.md` | M s1 (`repo-hygiene.md`) |
| O2f | `core/phase-agents/split-materializer.md` | M s1 (`split-materializer.md`) |
| O3 | each body is the current native role text moved below its frontmatter | M s2 |
| O4 | rendered to that role's OpenCode agent file by `scripts/generate-phase-agents.py` | M s2 |
| O5 | the agent file SHALL NOT be authored or edited by hand | M s2 |
| O6 | this requirement records a source location and a generated inventory only | A "Native role bodies preserve their content and take on no shared phase requirements" s1 |
| O7 | SHALL NOT add any behavioral instruction to the six native bodies | A same s2 |
| O8 | SHALL NOT impose the shared workflow, manual-task, phase-classification, or final-response content requirements | A same s2 |
| O9 | each native body preserves its existing content except for two authorized client-neutral restatements | A same s3 |
| O10 | the orchestrator deny-surface clause | A same s3 |
| O11 | the split-materializer `plan-authoring` lookup clause | A same s3 |
| O12 | `core/phase-agents/reviewer.md` SHALL remain the controller-round reviewer body | A "The controller-round reviewer body stays distinct from the native reviewer body" s1 |
| O13 | distinct from `core/phase-agents/review.md`, the native reviewer body | A same s1 |
| O14 | neither body SHALL be substituted for the other | A same s2 |
| O15 | a distribution that renders both roles renders them from their own bodies | A same s2 |
| S1 | `A native role's text has one authored source` | kept byte-identically in M |
| S2 | `Native role content is preserved` | kept byte-identically in M |

### Requirement 6 — *Installed generated artifacts are the eight native agents* (1981 → 439, 5 scenarios)

| id | Live clause | Locus |
|---|---|---|
| O1 | the installers deploy the generated agent artifacts as follows | M s1 |
| O2 | no distribution installs an execution agent other than the OpenCode native roles | A "No non-OpenCode distribution installs a generated execution agent" s1 |
| O3 | the OpenCode adapter installs the eight native agent files generated from `core/phase-agents/` | M s1 |
| O4a | `opsx-orchestrator` | M s1 |
| O4b | `opsx-change-writer` | M s1 |
| O4c | `opsx-review` | M s1 |
| O4d | `opsx-integration-auditor` | M s1 |
| O4e | `opsx-repo-hygiene` | M s1 |
| O4f | `opsx-split-materializer` | M s1 |
| O4g | `opsx-implementer` | M s1 |
| O4h | `opsx-archiver` | M s1 |
| O5 | the OpenCode adapter SHALL NOT install the four supervised agent files | M s1 |
| O6 | or the retired per-change conductor agent | M s1 |
| O7 | the Claude Code adapter installs no generated execution agent | A "No non-OpenCode distribution installs a generated execution agent" s2 |
| O8 | it keeps the authored `opsx-plan-author` authoring agent | A same s2 |
| O9 | the Codex CLI adapter installs no generated `.toml` execution agent | A same s3 |
| O10 | and SHALL write none | A same s3 |
| O11 | the committed plugin bundle carries no agent copy | A same s3 |
| O12 | the dsh adapter installs no generated role instruction file | A same s4 |
| O13 | the generated output set is exactly the OpenCode native role set | A "The generated output set is exactly the OpenCode native role set" s1 |
| O14 | no controller-round reviewer body | A same s2 |
| O15 | no controller-round distribution template | A same s2 |
| O16 | no plugin execution-agent distribution | A same s2 |
| O17 | the canonical body, its templates, and its generated copies are deleted | A same s2 |
| O18 | the generator's `_SPECS` declares the OpenCode distribution only | A same s2 |
| O19 | a role a distribution does not install is not rendered at all, rather than rendered and left uninstalled | A same s3 |
| O20 | generation renders exactly eight canonical bodies through eight templates to eight committed outputs | A "Generation renders and checks eight bodies, templates, and outputs" s1 |
| O21 | the drift check reports those eight outputs as up to date | A same s1 |
| O22 | the count is derived from the declared distribution and role set, not asserted as a literal that survives a role removal | A same s2 |
| O23 | the template for the installed OpenCode orchestrator agent grants no retired skill in its `skill` allow-list | A "The installed orchestrator grants no retired skill" s1 |
| O24 | after this change the allow-list denies every skill by default | A same s2 |
| O25 | and names no permission | A same s2 |
| O26 | this change adds no new skill permission | A same s2 |
| S1 | `An OpenCode install deploys exactly the eight native agents` | kept byte-identically in M |
| S2 | `No other client installs an execution agent` | kept byte-identically in M |
| S3 | `The installed orchestrator grants no retired skill` | kept byte-identically in M |
| S4 | `Generation still renders the full output set` | kept byte-identically in M |
| S5 | `The controller-round reviewer is gone from source and output` | kept byte-identically in M |

Row counts, so the tables can be checked rather than trusted: requirement 0 has 14
rows (12 clauses + 2 scenarios), requirement 1 has 27 (24 + 3), requirement 2 has
17 (14 + 3), requirement 4 has 21 (19 + 2), requirement 5 has 22 (20 + 2), and
requirement 6 has 38 (33 + 5). The total is 139 rows, of which 122 are live
clauses and 17 are the scenarios of the six rewritten requirements. The untouched
requirement 3 has no table — its 2 scenarios are not in the delta and are proved
absent by task 5.2.

## Scenario preservation

Every `#### Scenario:` block that belongs to the six rewritten requirements is
present in the delta file with a byte-identical body, line wrapping included
(verified by task 5.2 and by the CLI's `MODIFIED` scenario-loss ERROR).

| Requirement | Existing scenarios | Present verbatim |
|---|---|---|
| *One canonical instruction body per phase* | `Policy text exists once`; `Machine-readable contracts are preserved` | 2 / 2 yes |
| *Adapter templates carry only client-specific surface* | `Client metadata survives generation`; `Client-specific steps stay out of the canonical body`; `A distribution renders only the roles it has templates for` | 3 / 3 yes |
| *Deterministic generation with generated-file markers* | `Regeneration is byte-identical`; `Generated files are marked`; `The output set is phase agents only` | 3 / 3 yes |
| *Authored and generated files are documented* | `A contributor finds the regeneration command`; `The documented surface names no command family` | 2 / 2 yes |
| *Native role bodies have one authored source and preserve their content* | `A native role's text has one authored source`; `Native role content is preserved` | 2 / 2 yes |
| *Installed generated artifacts are the eight native agents* | `An OpenCode install deploys exactly the eight native agents`; `No other client installs an execution agent`; `The installed orchestrator grants no retired skill`; `Generation still renders the full output set`; `The controller-round reviewer is gone from source and output` | 5 / 5 yes |

Totals: 19 live scenario blocks in the capability, 17 belonging to the six
rewritten requirements and preserved byte-identically, 2 belonging to the
untouched requirement 3 and absent from the delta, 13 added (one per ADDED
requirement), 30 in the delta file. No live scenario is altered, renamed, or
dropped.

## Cross-capability consistency

This batch must not contradict the capabilities earlier batches already rewrote.
The overlap is real: this capability governs the instruction bodies that
`conductor-delegation-contract` and `claude-code-plan-authoring` discuss.

- **`condense-authoring-contract-specs` (batch 5).** Its ADDED requirement *The
  conductor's instruction body has one authored source* states that
  `core/phase-agents/orchestrator.md` is rendered by
  `scripts/generate-phase-agents.py` and SHALL NOT be hand-edited. This change's
  requirement 5 states the same rule for all six native bodies, `orchestrator.md`
  among them, and adds no conflicting surface. Batch 5's row for the same file
  points at the same generator.
- **`condense-adapter-model-configuration-specs` (batch 2).** Its ladder and
  seeded-file rules live in `lib/models/` and the shared installer; this change
  names no model-configuration file, key, or exit code, so it neither restates nor
  contradicts that capability.
- **`condense-adaptive-plan-splitting-specs` (batch 3).** Its split-materializer
  authority is in `core/phase-agents/split-materializer.md`; this change preserves
  that body's `plan-authoring` lookup clause and adds no authority rule, so the two
  agree.
- **`condense-archive-commit-hygiene-specs` (batch 4).** Its archive-commit rules
  name no phase-agent body or generated path; this change touches neither.
- **`condense-adapter-and-installer-specs` (batch 6).** Its installer inventory is
  the shared payload and the two unsupported adapters; this change's requirement 6
  is about the generated agent artifacts those installers may deploy. Batch 6
  rewrote `universal-installer` and the shared installation rules, not the agent
  artifact set, and neither text now contradicts the other.

## Observations recorded while authoring

- **The three internal contradictions listed in D9** (controller-round template
  families vs their deletion; twenty-four vs eight outputs; `reviewer.md` remains
  vs is deleted). Preserved on both sides, not repaired.
- **The capability's title and requirement 6 disagree about "eight".** Requirement 6
  is titled *the eight native agents* and requires eight generated outputs, while
  requirements 1 and 2 and the documentation requirement 4 still describe
  twenty-four distributed outputs and twenty-one template wrappers. A later change
  that reconciles the capability would touch four requirements and is not this one.
- **The plan's framing of this node as "six requirements condensed or split" is
  accurate but understates the split count**: five of the six cannot be condensed
  under the limit at all, so the batch is one split into two and five splits into
  three-to-five bodies. The plan's budget of 10 rewritten requirements is respected
  (6 used).
- **The `Purpose` text is new prose, not a delta**, and is the only
  `openspec/specs/` edit in this change. It states the capability's current
  obligations without resolving the contradictions above.

## Series allocation (batch 7 of 12)

Batch 7, Phase 3 (adapter, installer, and generation surfaces), the second of the
two changes in that phase. It is independent of batch 8 onward: no later change in
the plan names `phase-agent-generation`, and no earlier batch's text needs
re-touching to land this one. This series archives before
`adopt-openspec-2-compatibility`, per the plan's ordering constraint.

## Authoring-time verification record

All commands run from the repository root at `4c58158`.

| Check | Command | Result |
|---|---|---|
| Baseline corpus | `openspec validate --all --strict --json` (aggregated) | 52 length findings, 5 capabilities, 2 placeholders, 24 passed / 5 failed / 29 items |
| Capability findings | `openspec validate phase-agent-generation --type spec --json` | 6 × `very long` at `requirements[0,1,2,4,5,6]`, 1 placeholder |
| Live bodies | extraction above | `719 1359 949 855 1415 1981`, total 7,278, index 3 = 328 |
| Delta bodies | task 5.1 script | 19 bodies, sum 7,102, longest 492, every MODIFIED shorter than live, every body has `SHALL`/`MUST` and ≥1 scenario, 0 fenced blocks |
| Scenario preservation | task 5.2 script | live 19, delta 30, preserved 17, altered 0, missing 2 (both index 3), added 13 |
| Modals | task 5.4 script | every rewritten requirement's delta profile equals its live profile; total (55, 10, 0, 0, 0) |
| Delta count | `openspec show … --deltas-only` | deltaCount 19, 6 MODIFIED + 13 ADDED |
| Change strict | `openspec validate condense-phase-agent-generation-specs --strict` | exit 0 |
| Tests | `python3 -m unittest discover -t . -s tests` | exit 0 |
| Generator drift | `python3 scripts/generate-phase-agents.py --check` | exit 0, 8 files up to date |
