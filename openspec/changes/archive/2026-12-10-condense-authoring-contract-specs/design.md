# Design: condense-authoring-contract-specs

## Context

Finding F1 of `reconcile-agent-first-documentation-and-verify-execution` records
that `openspec validate --all --strict` fails across pre-existing specs after the
CLI moved from 1.9.0 to 2.3.0, with `openspec/specs/` untouched, and defers the
repair to a follow-up series. `condense-single-long-requirement-specs` (batch 1)
established the procedure and the direct-`## Purpose`-edit pattern,
`condense-adapter-model-configuration-specs` (batch 2) refined the coverage-table
form, `condense-adaptive-plan-splitting-specs` (batch 3) refined the split
discipline after review, and `condense-archive-commit-hygiene-specs` (batch 4)
refined the compression record after review. This change follows all four. It is
batch 5 of 12. Batch 1 already carried eight capabilities, so a multi-capability
batch is not new in this series; what is new here is a batch whose three
capabilities each carry exactly three findings, and whose delta set is therefore
three capability directories of equal size rather than one.

Facts established while authoring this change, at `371d2f5`, all reproduced by the
commands recorded under *Authoring-time verification record* below:

- **The CLI is 2.3.0**, the version that made requirement length a strict-mode
  failure, and the threshold is a constant (`MAX_REQUIREMENT_TEXT_LENGTH = 500`),
  not project configuration.
- **The three capabilities carry nine of the corpus' 69 remaining length
  findings, three each.** `openspec validate <capability> --type spec --json`
  reports `Requirement text is very long` at
  `claude-code-plan-authoring` `requirements[1]`, `[2]`, `[3]`;
  `conductor-delegation-contract` `requirements[0]`, `[1]`, `[3]`; and
  `task-completeness-gates` `requirements[1]`, `[2]`, `[4]`.
  `claude-code-plan-authoring` also reports `Purpose section is still a
  placeholder`.
- **The under-limit requirements the batch does not touch:**
  `claude-code-plan-authoring[0]` *Claude Code can author one implementation-plan
  document* (384); `conductor-delegation-contract[2]` *A conductor never
  substitutes a wider-permission agent for a gate* (264);
  `task-completeness-gates[0]` *Manual task marker convention* (398) and `[3]`
  *Archiver exempts manual tasks and reports an operator checklist* (427).
- **The nine over-length bodies, measured with the validator's own extraction:**
  `1024 854 710` (claude), `1037 898 1202` (conductor), `1136 942 799` (gates) —
  8,602 characters in total, 1.42× to 2.40× the limit.
- **"Requirement text" is the prose before the first `####` header.** It is the
  newline-joined, individually stripped, non-empty body lines, with
  `**Metadata**:`-style lines dropped when other body text remains, and **each
  line break counts as one character**. Moving detail into a scenario lowers the
  measured length; re-wrapping does not. Every rewritten body below is therefore
  wrapped at roughly 78 columns rather than one paragraph per line, and every
  length in this document is that extraction's answer, not a count of the
  unwrapped prose.
- **A delta is one requirement, not one capability section** (batch 1, measured),
  so this change's delta count is its MODIFIED+ADDED requirement count: 22.
- **A MODIFIED block that drops a scenario the main spec still has is an ERROR**,
  and a MODIFIED body over 500 characters is only warned about when it is
  *longer* than the live body. Neither check would catch a 470-character body
  that lost a clause, so this change measures both properties itself.
- **The corpus baseline moved by batches 1–4, not by this change.** At `371d2f5`,
  before this change's directory existed, `openspec validate --all --strict
  --json` reported **69** requirement-length findings across 11 capabilities and
  **3** placeholder-`Purpose` findings, `18 passed` and `11 failed` out of 29
  items. These three capabilities contribute their 9 and one placeholder.
- **Scenario inventory:** 36 `#### Scenario:` blocks across the three
  capabilities — 11 in `claude-code-plan-authoring`, 9 in
  `conductor-delegation-contract`, 16 in `task-completeness-gates`. The nine
  rewritten requirements hold 29 of them (9 + 8 + 12); all 29 stay in their
  MODIFIED block. The other 7 belong to the untouched requirements and do not
  appear in the delta.
- **Size shape:** 8,602 live characters become 8,063 delta characters across 22
  bodies (366.5 per body, longest 499). The 539-character net reduction is measured
  under the CLI's own extraction, which counts line breaks, so it is not a
  character-for-character compression claim: the split added 13 bodies and their
  restated context, and the wording deletions listed in D2 are what paid for it.
- **The named surfaces this change writes about exist at `371d2f5`:**
  `core/phase-agents/orchestrator.md`, `scripts/generate-phase-agents.py`, and
  `scripts/opsx-validate` are all present regular files, so the clauses that name
  them are not stale references.

Overlap with `adopt-openspec-2-compatibility`: the operator ruled on 2026-12-10
that this series supersedes that change's spec-rewrite tasks 5.1–5.22 in full, and
that this series archives first. That change is another owner's untracked work;
nothing here edits it, and this batch's MODIFIED blocks are written against the
live text at `371d2f5`.

## Goals / Non-Goals

**Goals:**

- Make all nine over-length requirement bodies of the three capabilities readable
  to 2.3.0 at ≤500 characters each, with no obligation, enumerated item, named
  evidence field, scope qualifier, or scenario name lost.
- Prove clause by clause that every delegation obligation, every gate rule, and
  every authoring-surface statement survives intact.
- Replace the placeholder `Purpose` of `claude-code-plan-authoring` with a written
  one, by direct main-spec edit, without disturbing its `## Requirements`.
- Leave the corpus strictly monotone: after this change archives, the three
  capabilities contribute zero length findings and zero placeholder Purposes, and
  no other capability changes.

**Non-Goals:**

- Turning `openspec validate --all --strict` green. That is the series exit
  condition, reachable only after the last batch.
- Changing delegation semantics, gate evaluation, or any adapter's installed
  surfaces. The five under-limit requirements are not touched at all.
- Re-litigating what the requirements say. Where a clause is verbose but sound, it
  is preserved rather than clarified (D8).
- Fixing the matters noticed while reading (D-recorded under *Observations*):
  duplicated deferral prose across two gate requirements, a capability whose name
  covers only one of its three behaviours, and a requirement name that outlives
  the packaging clause it heads. None is repaired here; a repair would be a
  semantic change, and the plan forbids one.

## Decisions

### D1. Condense first; split only at a behaviour boundary

Per requirement, in this order (the plan's Rewrite Discipline rules 1 and 2):

1. **Condense.** Rewrite to ≤500 characters by deleting restatement, duplicated
   rationale, and words that carry no obligation. No enumerated obligation is
   demoted into a scenario: the ten required document sections, the two validator
   entry points, the four diagnostic classes, the five deferral-entry fields, the
   `(manual)` marker rule, and every named prohibition stay in requirement prose,
   because a reader of a requirement must be able to see its own scope.
2. **Split.** If the condensed form still exceeds 500 characters because it states
   two or more independent behaviours, split at the behaviour boundary: the
   MODIFIED requirement keeps its original name, its first behaviour, and **all**
   of its existing scenarios (the CLI forbids otherwise); each additional
   behaviour becomes an ADDED requirement with its own name and one new scenario.

Applied here, condensation alone sufficed for exactly one requirement: *A
conductor names only command forms its delegate may run* (1037 → 499). That 538-
character reduction came from deleting two explanatory `because`/`so` clauses, one
illustrative interpreter example, one restated prohibition, and the repeated list
intro, with the remainder of the difference being line breaks — no obligation
disappears (D2). The other eight are 1.42× to 2.40× the
limit and each states between two and four behaviours. The boundaries chosen, and
why each is a behaviour rather than a paragraph:

| Requirement | Behaviour kept in MODIFIED | Behaviours split out |
|---|---|---|
| *Claude-authored plans follow the shared machine-read convention* | the pre-writing reading duty: the reference lookup with its two directories, plus the five inputs | the output path and the overwrite refusal; the document's required sections and the dependency re-scan |
| *Claude authoring reports validation truthfully* | running the read-only validator and correcting diagnostics until it exits zero | reporting a document the agent could not validate; the no-compile-prerequisite prohibition |
| *Claude authoring packaging ships no execution executable* | what the adapter and plugin package, and the deference/routing duty | the prohibition on teaching or advertising a deterministic execution executable |
| *A conductor treats a delegate denial as its own dispatch defect* | the classification and the single permitted re-dispatch | the terminality of a second denial and the unqualified-gate report |
| *The conductor contract covers the two supported model-level routes* | the two routes, their driver, and their ordering | where the conductor body is authored and rendered; the retired route and the upstream per-change routing |
| *Controller gates implement advancement on task completeness* | the advancement gate: no review, corrective re-entry, budget exhaustion, manual-only advance | how an accepted deferral is recorded and that it does not count; that a label waives nothing and an active task still blocks |
| *Reviewer enforces task completeness* | the fail verdict per unchecked automatable task | the impact assessment of unimplemented requirements; the disclosure duty for an accepted deferral |
| *Implementer reports verified round progress without self-certifying change completeness* | what `status=implemented` reports and that the controller still gates | the `status=blocked` duty, manual tasks left unchecked, and honest deferral disclosure |

Three properties of the split matter and are checked in the coverage tables:

- **No compound obligation is fragmented.** "X only when C" forms stay whole: the
  controller's `SHALL NOT advance` stays with the `status=implemented` condition
  that qualifies it; `SHALL NOT check a task until its required work is
  implemented and supported by applicable evidence` stays one clause; `a gap
  SHALL block acceptance when essential to …` keeps all three of its qualifying
  grounds; `an explicitly accepted deferral SHALL be reflected in the current
  agreed scope/specs and retained as an identified plain follow-up entry` keeps
  the reflected-in-scope duty and the entry duty together, because a follow-up
  that is not reflected in the agreed scope is not an accepted deferral.
- **Each named command or path stays with the duty it serves.** The `source`
  prohibition stays in the clause that names the absolute-path interpreter; the
  `bash -c`/`sh -c`/`eval`/`env` prohibition keeps its purpose clause (`for a
  broad allow rule`), because without it the prohibition would become absolute
  and the rewrite would change direction; the two `opsx-validate` entry points
  stay with the correction loop in one body; `core/phase-agents/orchestrator.md`
  and `scripts/generate-phase-agents.py` stay together, because the location rule
  and the generation rule are one authored-source behaviour.
- **Every ADDED requirement is readable on its own.** No added body leans on an
  antecedent that exists only in a sibling: the deferral requirements name what an
  accepted deferral is, the denial requirement opens with `When a re-dispatched
  command is denied again` rather than `A denial on that single re-dispatch`, the
  retired-route requirement names `/opsx-ship` itself, and the packaging
  requirement names `Every Claude plan-authoring surface` rather than `These
  surfaces`. Batches 3 and 4 were each flagged for the antecedent failure, and
  this batch's task 5.3 re-checks it.

### D2. What is deleted, and what is not

Every normative clause of the nine rewritten requirements has a row in one of the
three coverage tables below. What the rewrites delete is confined to:

- **Rationale and examples, in one requirement.**
  *A conductor names only command forms its delegate may run* carries four
  non-normative fragments — the causal premise `Because a conductor holds no shell
  capability` (restated in its operative form, `Every command a conductor names
  runs in a delegate under that delegate's permission rules`), the illustrative
  example `<repo>/.venv/bin/python -m pytest`, the explanation `because a one-shot
  shell cannot retain the activation and the read-only reviewer surface denies it`,
  and the explanation `so a single denied sub-command does not fail an otherwise
  permitted batch`. The obligations those fragments explain are all present; the
  fragments themselves are why-sentences, and no requirement is weaker for their
  absence.
- **Restatement, in the same requirement.** Its bullet `and not instruct a
  delegate to run a form that configuration denies` restates the dispatching duty
  (`MUST choose a permitted form before dispatching`) and the deny-rule comparison
  in the same body; the repeated list intro `The conductor MUST:` is merged into
  the sentence that already carries the modal.
- **Words that carry no obligation**, listed one for one in the compression notes
  of D8.

What is deliberately **not** deleted:

- *Claude authoring packaging*'s clause `A Claude install SHALL deploy no
  executable and no execution agent` — a reader could mistake the packaging
  sentences for permission to ship a runtime agent alongside the plugin, and this
  clause forbids it.
- *The conductor contract covers the two supported model-level routes*'s closing
  meta-clause (`This clause … states no conduct requirement and changes none of
  the obligations above`) — deleting it would let the location rule read as a
  conduct requirement.
- *Controller gates*'s `Any still-active unchecked automatable task SHALL continue
  to block advancement to review` — this is the sentence that stops a deferral
  exemption from becoming a general escape, so it moves whole into an ADDED
  requirement rather than shrinking.
- *The reviewer*'s `A deferral label alone SHALL NOT establish acceptance or waive
  a task gate` — the sharpest prohibition in the capability, kept verbatim.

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

1. Read the original in `git show 371d2f5:openspec/specs/<capability>/spec.md` and
   number its normative clauses `O1…On`, where an enumerated item inside one
   clause is its own id (`O2a`, `O2b`, …).
2. Read the coverage table for that capability below. Each row names one id, the
   original wording it abbreviates, and the locus that now carries it
   (`M ¶2`, `A "…" ¶1`, `S: …`).
3. For each row, check the locus actually carries that obligation. A row whose
   locus is a scenario must have the obligation in a `THEN`/`AND` step, not in
   the scenario's prose framing.
4. Run the obligation-token loop in `tasks.md` § 5.3: it asserts, mechanically,
   that a distinctive phrase from each original clause group survives somewhere in
   the delta files. It is a sample and cannot prove *meaning*; it proves that no
   clause group vanished silently, which is the failure mode a reader misses. The
   coverage tables, not the token lists, are the authority.
5. Check the modal audit (D8): each capability's delta must reproduce the live
   modal profile of the requirements it replaces, counted requirement by
   requirement. A total that matches while a prohibition moved is still a finding,
   which is why the audit is per requirement.
6. A clause with no row is a blocking review finding. A row that points at a locus
   which does not carry the clause is the same finding.

### D4. Nine requirements, 22 deltas, and why that is not overfill

The one-change budget is **at most 10 rewritten requirements**. This change
rewrites nine — every over-length requirement of the three capabilities — and adds
thirteen requirements, for 22 deltas: 8 in `claude-code-plan-authoring` (3
MODIFIED + 5 ADDED), 6 in `conductor-delegation-contract` (3 + 3), 8 in
`task-completeness-gates` (3 + 5).

The budget that matters is the rewritten-requirement count (9 ≤ 10) and the
reviewability of the result; delta count is measured and reported, not used as the
budget. Thirteen ADDED blocks is more than batches 1 and 4 (7 and 12) and fewer than
batches 2 and 3 (16 and 18). The count follows from the bodies, not from a target: every
added body carries one behaviour that condensation could not fit beside the
MODIFIED behaviour without exceeding 500 characters. Where a body could have been
split further, it was not: *An accepted deferral is recorded and does not consume
the gate* keeps the record duty, the entry fields, and the non-counting rule in
one body (429), and *The conductor's instruction body has one authored source*
keeps the location rule, the generation rule, the hand-edit prohibition, and the
template rule in one body (489), because each is one authored-source behaviour.

### D5. The 10-delta advisory is recorded, not used as the budget

`MAX_DELTAS_PER_CHANGE = 10` lives in `ChangeSchema`, which `openspec validate`
never constructs, so `openspec validate <slug> --strict` does not mention it.
`openspec archive` does, and will print `Proposal warnings in proposal.md
(non-blocking): ⚠ Consider splitting changes with more than 10 deltas`. Batches
1–4 recorded the same advisory with the reasoning this change inherits: a delta is
one requirement, so a split adds a delta that is not a new review unit, and the
unit a reviewer inspects is the requirement. The archiver records the warning
once, with this decision as its disposition, as an accepted advisory and not as a
finding.

### D6. The placeholder `Purpose` is repaired by a direct main-spec edit

`claude-code-plan-authoring` opens with the sentence `openspec archive` writes for
a new capability. A `## Purpose` in a delta is read only when the capability is
created (batch 1 measured this), so the repair cannot be expressed as a delta and
is made directly in `openspec/specs/claude-code-plan-authoring/spec.md`. The edit
is confined to the `## Purpose` block: `## Requirements` is byte-identical, so the
delta still applies cleanly at archive.

The new Purpose (379 characters; it states what the capability now constrains, not
what it once did):

> This capability constrains how the Claude Code adapter authors plans:
> `/opsx-plan` and the `opsx-plan-author` agent produce exactly one phased
> OpenSpec implementation-plan Markdown document, follow the shared machine-read
> convention and the sections its read-only validator recognizes, report
> structural validation truthfully, and ship no execution executable or execution
> agent.

The check that can be made **before** archive is narrow on purpose: that the
placeholder sentence is gone, and that the diff is additions inside `## Purpose`.
It is not `--strict` success for the capability, because the three over-length
bodies are still live until the delta merges and `--strict` therefore still exits
`1` with length warnings. Making that the pass condition would invite the wrong
remedy — editing the bodies directly instead of archiving the delta, which D7
rejects. The full strict pass for the capability is task 9.2, after archive.

### D7. Alternatives considered and rejected

- **Condense all nine in place, one delta each.** Rejected for eight of the nine:
  at 710–1202 characters they need deletions of enumerated obligations — the
  ten required document sections, the two validator entry points, the four route
  obligations, the three gate consequences, the five deferral-entry fields —
  which rule 3 forbids. *A conductor names only command forms its delegate may
  run* is the exception, condensed in place.
- **Move the enumerations into scenarios.** Rejected: a reader of *Claude-authored
  plans carry the sections the structural validator checks* must see all ten
  required sections, and a reader of *An accepted deferral is recorded and does
  not consume the gate* must see all five entry fields. This is the silent meaning
  change rule 3 exists to prevent.
- **Condense `A conductor treats a delegate denial as its own dispatch defect`
  into one body.** Rejected: at 898 characters its four sentences carry two
  behaviours (what a denial is, and what a second denial ends), and the
  condensation that fits 500 deletes either the single-re-dispatch duty or the
  unqualified-gate report.
- **Keep the retired-route paragraph inside the two-route requirement.** Rejected:
  the two routes and their driver are one behaviour; where the conductor body
  lives and what is not a route are two others, and folding all three produced a
  1,202-character body needing deletions.
- **Split *Controller gates* into four requirements, one per sentence.** Rejected:
  the advancement gate is one predicate over one tasks file; splitting the
  budget-failure consequence from the re-entry that consumes the budget would leave
  two requirements each describing half a round.
- **Express the `Purpose` repair as a delta.** Rejected: the CLI ignores a delta
  `## Purpose` for an existing capability, so the repair would silently not happen.
- **Rewrite the main specs directly, with no deltas.** Rejected: the archive is
  the durable record of which obligation moved where, and `openspec archive` is
  the merge path that proves the rebuilt spec still validates.
- **Change the constant or drop `--strict`.** Rejected in batch 1 for the series;
  it is not available to a single batch either, and `AGENTS.md` names `--strict`
  as *the* gate.

### D8. Residual risk: a rewrite can change meaning, and the diff is reviewed for it

The irreducible risk is that condensed prose says something subtly different: a
`SHALL NOT` becomes a `SHALL`, an "or" list becomes "and", a scope qualifier
(`when a repository environment is required`, `for a broad allow rule`, `solely
because its work is unimplemented`, `when essential to that scope`) disappears, or an
ambiguous clause is silently clarified.

Controls, in order:

1. **Verbatim preservation of names and fields.** Every requirement name, scenario
   name, scenario body, backticked path, backticked command, exit behaviour, and
   named field is preserved byte for byte. No existing name is edited.
2. **No new `SHALL`, no polarity flip, no re-anchoring.** This change performs
   **no modal conversion**: every live clause was already modal, so strict
   validation forced none, and the delta reproduces each capability's live modal
   profile exactly. No live `SHALL` was moved onto a different predicate.
3. **Modal audit, per capability and per requirement.** The counts below are
   `SHALL` occurrences (including `SHALL NOT`), the `SHALL NOT` subset, `MUST`
   occurrences (including `MUST NOT`), the `MUST NOT` subset, and `MAY`:

   | Capability | Live rewritten | Delta | Untouched live | Post-archive capability |
   |---|---|---|---|---|
   | `claude-code-plan-authoring` | 19 / 5 / 0 / 0 / 0 | 19 / 5 / 0 / 0 / 0 | 4 / 1 / 0 / 0 / 0 | 23 / 6 / 0 / 0 / 0 |
   | `conductor-delegation-contract` | 10 / 3 / 13 / 4 / 0 | 10 / 3 / 13 / 4 / 0 | 0 / 0 / 2 / 1 / 0 | 10 / 3 / 15 / 5 / 0 |
   | `task-completeness-gates` | 24 / 8 / 0 / 0 / 1 | 24 / 8 / 0 / 0 / 1 | 7 / 1 / 0 / 0 / 0 | 31 / 9 / 0 / 0 / 1 |
   | **Total** | **53 / 16 / 13 / 4 / 1** | **53 / 16 / 13 / 4 / 1** | **11 / 2 / 2 / 1 / 0** | **64 / 18 / 15 / 5 / 1** |

   The post-archive capability totals equal the live whole-capability totals,
   because the MODIFIED blocks restate the requirements they replace and the
   untouched requirements keep their text. `MAY` occurs once (`Manual tasks MAY
   remain unchecked`) and is preserved.
4. **Enumeration audit.** The ten required document sections, the five pre-writing
   inputs, the two validator entry points, the four diagnostic classes, the three
   compile prohibitions, the `/opsx-plan`/`opsx-run`/`opsx-watch-plan`/`opsx-drive`
   names, the two conductor routes, the four command-form practices, the three
   distribution surfaces (frontmatter, permissions, tool identifiers), the five
   deferral-entry fields, the three implementation-required grounds, and the four
   reviewer output surfaces (`critical`, `warning`, `note`, `fix_prompt`) are each
   matched one for one against the original in the coverage tables.
5. **Scenario-name and scenario-body diff.** The CLI enforces the name invariant;
   task 5.2 additionally asserts every preserved body is byte-identical, line
   wrapping included.
6. **`git diff` shape after archive.** Exactly three files under `openspec/specs/`,
   with the `### Requirement:` headers of the untouched requirements unchanged,
   the thirteen deliberate `## ADDED` blocks added, and the nine rewritten bodies
   replaced.

A rewrite that cannot pass 1–6 is reverted to a further split rather than argued
through.

**Compression notes** — every wording change in this change that deletes, merges,
reorders, or re-subjects a clause. A row whose delta column is empty records a
*deletion* and names the coverage row that carries the obligation the deleted
fragment explained; every other row carries the same obligation as the live
wording:

| Locus | Live wording | Delta wording | Why the obligation is unchanged |
|---|---|---|---|
| M-c1 ¶1 | "Before writing a document, the authoring agent SHALL read" | "Before writing a document, the Claude plan-authoring agent SHALL read" | the actor is resolved to the capability's own agent so the body reads alone; same duty, same directory fallback |
| M-c1 ¶1 | "source material referenced by the request" | "source material the request references" | same input, same relation |
| A-c1a ¶1 | "Unless the request supplies a path, the agent SHALL write to `docs/plans/…`. It SHALL refuse to overwrite an existing document unless …" | "The Claude plan-authoring agent SHALL write to `docs/plans/…` unless the request supplies a path, and SHALL refuse to overwrite an existing document unless …" | both duties kept, in the same order, in one sentence; the condition and the modal are unchanged |
| A-c1b ¶1 | "The authored document SHALL include …" | "A Claude-authored plan SHALL include …" | the same subject, named so the ADDED body stands alone |
| M-c2 ¶1 | "When the validator runs, the agent SHALL correct …" | "When it runs, the agent SHALL correct …" | the pronoun refers to the validator named in the preceding sentence of the same body |
| A-c2a ¶1 | "SHALL report that the Markdown document was authored but not validated, and name the missing entry point" | "SHALL report that the Markdown document was authored but not validated and name the missing entry point" | one `SHALL` governs both acts, as in the live clause; punctuation only |
| A-c2b ¶1 | "The adapter SHALL NOT require …" | "The Claude adapter SHALL NOT require …" | the subject is named so the ADDED body stands alone |
| M-c3 ¶1 | "The standalone Claude plugin SHALL package …" | "the standalone plugin SHALL package …" | same surface; the adapter and plugin are both named in the same sentence |
| M-c3 ¶1 | "These surfaces SHALL defer …" | "Both surfaces SHALL defer …" | same two surfaces, named by the word that counts them |
| A-c3a ¶1 | "These surfaces SHALL NOT teach, advertise, or require …" | "Every Claude plan-authoring surface SHALL NOT teach, advertise, or require …" | the antecedent is resolved to a self-contained subject; same surfaces, same prohibitions |
| M-p1 ¶1 | "Because a conductor holds no shell capability, every command that runs is run inside a delegate under that delegate's own configured permission rules." | "Every command a conductor names runs in a delegate under that delegate's permission rules." | *deleted rationale*: the causal premise is restated in its operative form; the fact that a conductor has no shell is exactly why every command runs in a delegate (row O1) |
| M-p1 ¶1 | "A conductor MUST therefore choose a command form its delegate's configuration permits, before dispatching." | "It MUST choose a permitted form before dispatching, and MUST:" | same `MUST`, same condition, `configuration permits` → `permitted`; the list intro is merged, not dropped (row O2) |
| M-p1 ¶1 | "The conductor MUST:" + four bullets | "and MUST:" + the same four practices in one list | the second `MUST` of the live text introduced the same list (row O2) |
| M-p1 ¶1 | "compare each command form it intends to name against the target delegate's configured deny rules, and not instruct a delegate to run a form that configuration denies" | "compare each form to the delegate's deny rules" | the trailing prohibition is the same duty as the comparison and the dispatching rule; *deleted restatement*, carried by rows O2 and O3 |
| M-p1 ¶1 | "for example `<repo>/.venv/bin/python -m pytest`" | — | *deleted example*: illustrative only, and the retained scenario *A delegate denies the activation preamble* demonstrates the form |
| M-p1 ¶1 | "because a one-shot shell cannot retain the activation and the read-only reviewer surface denies it" | — | *deleted rationale*: the prohibition it explains (`MUST NOT instruct a delegate to `source` an activation script`) is kept verbatim (row O6) |
| M-p1 ¶1 | "in order to obtain a form a broad allow rule accepts" | "for a broad allow rule" | the purpose qualifier is kept, so the prohibition is not widened into an absolute ban |
| M-p1 ¶1 | "a batched or compound shell script" | "a compound script" | "batched" and "compound" named the same thing; `one read-only command per dispatch` carries both (row O9) |
| M-p1 ¶1 | "so a single denied sub-command does not fail an otherwise permitted batch" | — | *deleted rationale*: it explains the preference it follows, and the preference is kept (row O9) |
| M-p2 ¶1 | "to obtain the same evidence" | "for that evidence" | same prohibition, same object |
| A-p2a ¶1 | "A denial on that single re-dispatch MUST be terminal for that work" | "When a re-dispatched command is denied again, the denial MUST be terminal for that work" | the condition is made explicit so the ADDED body stands alone; same trigger, same consequence |
| M-p3 ¶1 | "Both SHALL be driven by `opsx-orchestrator`, one change at a time, in dependency order for a plan." | "`opsx-orchestrator` SHALL drive both, one change at a time, in dependency order for a plan." | passive to active, same driver, same ordering, same modal |
| A-p3a ¶1 | "The conductor agent file SHALL NOT be authored or edited by hand" | "The agent file SHALL NOT be hand-edited" | same prohibition; "authored or edited by hand" is what "hand-edited" means for a rendered file |
| A-p3a ¶1 | "the conductor's frontmatter, permissions, and tool identifiers" | "the frontmatter, permissions, and tool identifiers" | same three surfaces of the same agent; the sentence's subject is the conductor agent |
| A-p3a ¶1 | "rather than in the canonical body" | "not the canonical body" | same contrast |
| A-p3a ¶1 | "This clause records where the conductor body lives; it states no conduct requirement of its own and changes none of the obligations above." | "This clause records where the body lives; it states no conduct requirement and changes none of the obligations above." | the meta-assurance is kept whole; "of its own" is pleonastic beside "states no conduct requirement" |
| A-p3b ¶1 | "No conductor requirement here SHALL describe, authorize, install, or require it." | "no conductor requirement SHALL describe, authorize, install, or require it" | "here" is carried by the colon that binds the clause to *this capability* in the same sentence |
| M-g1 ¶1 | "naming the remaining automatable task ids … SHALL fail the change with a reason naming the remaining task ids" | "naming the remaining automatable task ids … SHALL fail the change with a reason naming those ids" | same ids, named once per consequence instead of twice |
| M-g2 ¶1 | "A reviewer SHALL NOT return `verdict=pass` …" | "the reviewer SHALL NOT return `verdict=pass` …" | same actor, same prohibition |
| A-g2a ¶1 | "An explicitly accepted deferral outside those obligations" | "An explicitly accepted deferral of nonessential work" | the class is named so the ADDED body stands alone; "nonessential" is the word the retained scenario *Accepted deferral is disclosed without failing review* uses for the same class (row O11) |
| A-g2b ¶1 | "these gates" | "the task-completeness gates" | the antecedent is resolved; same gates |
| A-g2b ¶1 | "SHALL continue to block advancement" | "SHALL continue to block advancement to review" | the destination the advancement would have reached is named; same prohibition |

M-c1 ¶1's `plan-authoring.md` reference sentence, M-c2 ¶1's validator-command
sentence, A-c2b ¶1's three prohibitions, M-p1 ¶1's interpreter and wrapper
clauses, M-p2 ¶1's denial classification, A-p2a ¶1's gate report, A-p3b ¶1's
routing duty, M-g1 ¶1's gate, A-g1 ¶1's entry fields, A-g2b ¶1's label rule,
M-g3 ¶1's `status=implemented` definition, and A-g3 ¶1's `status=blocked` duty are
copied from the live text; they appear in the tables above only where a clause
moved between requirements.

### D9. Completion and claim discipline

This change may claim exactly five things when implemented: its own `openspec
validate <slug> --strict` is `0`; every rewritten requirement is ≤500 characters
by the validator's own extraction and shorter than the body it replaces; the
scenario set is preserved byte-identically, with thirteen additions; the
placeholder `Purpose` of `claude-code-plan-authoring` is replaced outside its
`## Requirements` block; and the Python suite plus the phase-agent drift check
still pass.

It may **not** claim `openspec validate --all --strict` green. That is the series
exit condition, and it stays red until the last batch lands. This change also does
not claim that the three capabilities validate strictly *before* archive: their
nine over-length bodies are still live until the deltas merge, so the pre-archive
check is scoped to this change's own validity, the deltas' measured lengths, and
the narrow `Purpose` check; the post-archive strict pass for the three
capabilities is carried as an unchecked task (`tasks.md` 9.2) with the archiver as
its owner.

## Batch 5 dispositions

Lengths are the validator's extraction. "Existing scenarios" counts the scenarios
inside that requirement in the live spec; all of them stay in the MODIFIED block.

| Capability | Requirement | Idx | Live | Disposition | New bodies | Deltas | Existing scenarios kept + new |
|---|---|---|---|---|---|---|---|
| claude | `Claude-authored plans follow the shared machine-read convention` | 1 | 1024 | split, 2 out | 388 + 233 + 433 | 3 | 3 + 2 |
| claude | `Claude authoring reports validation truthfully` | 2 | 854 | split, 2 out | 468 + 191 + 236 | 3 | 3 + 2 |
| claude | `Claude authoring packaging ships no execution executable` | 3 | 710 | split, 1 out | 413 + 307 | 2 | 3 + 1 |
| conductor | `A conductor names only command forms its delegate may run` | 0 | 1037 | condense only | 499 | 1 | 2 + 0 |
| conductor | `A conductor treats a delegate denial as its own dispatch defect` | 1 | 898 | split, 1 out | 446 + 466 | 2 | 3 + 1 |
| conductor | `The conductor contract covers the two supported model-level routes` | 3 | 1202 | split, 2 out | 253 + 489 + 378 | 3 | 3 + 2 |
| gates | `Controller gates implement advancement on task completeness` | 1 | 1136 | split, 2 out | 475 + 429 + 220 | 3 | 5 + 2 |
| gates | `Reviewer enforces task completeness` | 2 | 942 | split, 2 out | 403 + 258 + 280 | 3 | 4 + 2 |
| gates | `Implementer reports verified round progress without self-certifying change completeness` | 4 | 799 | split, 1 out | 439 + 359 | 2 | 3 + 1 |
| **Total** | **9 requirements** | | **8,602** | 1 condense, 8 split | **22 bodies, longest 499, 8,063 characters, 366.5 per body** | **22** | **29 kept + 13 new** |

Post-archive requirement counts, derived from the live counts:

- `claude-code-plan-authoring`: 4 live − 3 replaced + 3 MODIFIED + 5 ADDED = **9**.
- `conductor-delegation-contract`: 4 − 3 + 3 + 3 = **7**.
- `task-completeness-gates`: 5 − 3 + 3 + 5 = **10**.

The corpus requirement count rises by 13, because MODIFIED blocks restate
requirements that already exist and ADDED blocks are the only new names.

## The three obligation groups the plan names

The plan's Scope line names three groups the coverage tables must map. Each
group's rows are spread across several deltas; this table is the index. The plan's
names are the controller's, not the capabilities' own wording, so each row also
names the live clauses that carry the concept.

| Group | Rows | Where the rule now lives |
|---|---|---|
| delegation obligations | conductor R0 O1–O8; R1 O1–O17; R3 O15–O18, plus the untouched R2 gate-substitution duty | M-p1 ¶1, M-p2 ¶1, A-p2a ¶1, M-p3 ¶1, A-p3a ¶1, A-p3b ¶1, and the untouched requirement *A conductor never substitutes a wider-permission agent for a gate* |
| gate rules | gates R1 O1–O19; R2 O1–O13; R4 O1–O12, plus the untouched manual-marker and archiver-exemption rules | M-g1 ¶1, A-g1a ¶1, A-g1b ¶1, M-g2 ¶1, A-g2a ¶1, A-g2b ¶1, M-g3 ¶1, A-g3 ¶1, and the untouched requirements *Manual task marker convention* and *Archiver exempts manual tasks and reports an operator checklist* |
| authoring-surface statements | claude R1 O1–O15; R2 O1–O16; R3 O1–O13, plus the untouched `/opsx-plan` surface | M-c1 ¶1, A-c1a ¶1, A-c1b ¶1, M-c2 ¶1, A-c2a ¶1, A-c2b ¶1, M-c3 ¶1, A-c3a ¶1, and the untouched requirement *Claude Code can author one implementation-plan document* |

## Obligation coverage

Each row is one normative clause of the main-spec requirement at `371d2f5`, or one
enumerated item inside such a clause, and the locus that now carries it. `M ¶n` is
the MODIFIED requirement's paragraph *n*; `A "…" ¶n` is that ADDED requirement's
paragraph *n*; `S:` is a retained scenario of the MODIFIED block. `M-c1` is the
MODIFIED block of the claude requirement at index 1, `A-c1a` the first ADDED
requirement split out of it, and so on.

### `claude-code-plan-authoring` — *Claude-authored plans follow the shared machine-read convention* (1024 → 388 + 233 + 433)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | before writing a document, the authoring agent SHALL read the installed `plan-authoring.md` reference from the project controller support directory, falling back to the global controller support directory | M-c1 ¶1 |
| O2a | available `CLAUDE.md` guidance | M-c1 ¶1 |
| O2b | `AGENTS.md` guidance | M-c1 ¶1 |
| O2c | source material referenced by the request | M-c1 ¶1 |
| O2d | existing capabilities | M-c1 ¶1 |
| O2e | active and archived OpenSpec change IDs | M-c1 ¶1 |
| O3 | unless the request supplies a path, the agent SHALL write to `docs/plans/<kebab-case-topic>-plan.md` | A-c1a ¶1 |
| O4 | the agent SHALL refuse to overwrite an existing document unless the request explicitly asks to replace or revise it | A-c1a ¶1, and S: "Existing plan is protected" (retained) |
| O5 | the authored document SHALL include the required frontmatter | A-c1b ¶1 |
| O6 | purpose | A-c1b ¶1 |
| O7 | the required `## Capability Ownership` section with its disposition table optional | A-c1b ¶1, and S: "A plan proposing no capability still declares ownership" (retained) |
| O8 | phase and change structure | A-c1b ¶1 |
| O9 | dependency syntax | A-c1b ¶1, and S: "Dependency syntax is checked before success" (retained) |
| O10 | scope boundaries | A-c1b ¶1 |
| O11 | success parameters | A-c1b ¶1 |
| O12 | recommended sequence | A-c1b ¶1 |
| O13 | completion criteria | A-c1b ¶1 |
| O14 | explicit non-goals recognized by the read-only structural validator | A-c1b ¶1 |
| O15 | the agent SHALL re-scan every dependency paragraph before reporting success | A-c1b ¶1, and S: "Dependency syntax is checked before success" (retained) |

### `claude-code-plan-authoring` — *Claude authoring reports validation truthfully* (854 → 468 + 191 + 236)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the authoring agent SHALL run the read-only structural validator over the authored document before reporting success | M-c2 ¶1, and S: "Validator self-check passes" (retained) |
| O2a | `opsx-validate <doc>` when the entry point resolves on `PATH` | M-c2 ¶1 |
| O2b | otherwise `scripts/opsx-validate <doc>` from a repository checkout | M-c2 ¶1 |
| O3 | when the validator runs, the agent SHALL correct the plan-structure defect each diagnostic names | M-c2 ¶1 |
| O4 | dependency defect | M-c2 ¶1 |
| O5 | gate defect | M-c2 ¶1 |
| O6 | acceptance defect | M-c2 ¶1 |
| O7 | split defect | M-c2 ¶1 |
| O8 | and re-run it until it exits zero | M-c2 ¶1 |
| O9 | or report any remaining diagnostic as an authoring defect | M-c2 ¶1 |
| O10 | when no entry point resolves, the agent SHALL report that the Markdown document was authored but not validated | A-c2a ¶1, and S: "Claude-only authoring is not represented as compilation" (retained) |
| O11 | and name the missing entry point | A-c2a ¶1, and the same retained scenario |
| O12 | SHALL NOT require a compile adapter | A-c2b ¶1 |
| O13 | SHALL NOT require a compile client | A-c2b ¶1 |
| O14 | SHALL NOT require a controller model for authoring | A-c2b ¶1, and S: "Authoring needs no compile adapter" (retained) |
| O15 | SHALL NOT claim that Markdown authoring is TOML compilation | A-c2b ¶1, and S: "Claude-only authoring is not represented as compilation" (retained) |
| O16 | SHALL NOT tell the operator that a compile step is required | A-c2b ¶1 |

### `claude-code-plan-authoring` — *Claude authoring packaging ships no execution executable* (710 → 413 + 307)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the standalone Claude adapter SHALL package the `opsx-plan` skill | M-c3 ¶1 |
| O2 | and the `opsx-plan-author` agent | M-c3 ¶1 |
| O3 | the standalone Claude plugin SHALL package equivalent artifacts | M-c3 ¶1 |
| O4 | and expose `/opsx-controller:opsx-plan <planning request>` | M-c3 ¶1, and S: "Plugin exposes the namespaced authoring command" (retained) |
| O5 | with namespaced agent delegation | M-c3 ¶1, and the same retained scenario |
| O6 | these surfaces SHALL defer plan conventions to the installed shared reference | M-c3 ¶1 |
| O7 | and SHALL direct per-change propose, apply, archive, and verify work to upstream OpenSpec | M-c3 ¶1, and S: "Guidance defers per-change work upstream" (retained) |
| O8 | these surfaces SHALL NOT teach, advertise, or require a deterministic execution executable | A-c3a ¶1 |
| O9 | they SHALL name no `opsx-plan` command | A-c3a ¶1 |
| O10 | no `opsx-run` command | A-c3a ¶1 |
| O11 | no `opsx-watch-plan` command | A-c3a ¶1, and S: "A global Claude install deploys no executable" (retained) |
| O12 | and SHALL NOT teach the deleted `opsx-drive` workflow | A-c3a ¶1 |
| O13 | a Claude install SHALL deploy no executable and no execution agent | A-c3a ¶1, and S: "A global Claude install deploys no executable" (retained) |

### `conductor-delegation-contract` — *A conductor names only command forms its delegate may run* (1037 → 499)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | because a conductor holds no shell capability, every command that runs is run inside a delegate under that delegate's own configured permission rules | M-p1 ¶1 |
| O2 | a conductor MUST choose a command form its delegate's configuration permits, before dispatching | M-p1 ¶1 |
| O3 | compare each command form it intends to name against the target delegate's configured deny rules | M-p1 ¶1 |
| O4 | and not instruct a delegate to run a form that configuration denies | M-p1 ¶1: the dispatching duty and the deny-rule comparison state the same prohibition |
| O5 | name an interpreter by absolute path when a repository environment is required | M-p1 ¶1 |
| O6 | and MUST NOT instruct a delegate to `source` an activation script | M-p1 ¶1, and S: "A delegate denies the activation preamble" (retained) |
| O7 | avoid reaching the same command through `bash -c`, `sh -c`, `eval`, or `env` in order to obtain a form a broad allow rule accepts | M-p1 ¶1 (the purpose clause `for a broad allow rule` keeps the prohibition scoped, not absolute) |
| O8 | prefer one read-only command per dispatch over a batched or compound shell script | M-p1 ¶1, and S: "A batched command is not used to gather evidence" (retained) |

### `conductor-delegation-contract` — *A conductor treats a delegate denial as its own dispatch defect* (898 → 446 + 466)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | a permission denial returned by a delegate MUST be treated as a conductor dispatch defect | M-p2 ¶1, and S: "A denial is not a failed check" (retained) |
| O2 | never as a failed gate | M-p2 ¶1 |
| O3 | never as a check result | M-p2 ¶1 |
| O4 | the conductor MUST record the delegate | M-p2 ¶1 |
| O5 | and the denied command text | M-p2 ¶1, and S: "A conductor does not widen permissions to proceed" (retained) |
| O6 | MUST re-dispatch the same work once in a command form that delegate's configuration permits | M-p2 ¶1, and S: "A second denial stops the work" (retained) |
| O7 | MUST NOT request a permission change | M-p2 ¶1 |
| O8 | MUST NOT edit a delegate's configuration | M-p2 ¶1 |
| O9 | MUST NOT substitute an agent with wider permissions to obtain the same evidence | M-p2 ¶1, and S: "A conductor does not widen permissions to proceed" (retained) |
| O10 | a denial on that single re-dispatch MUST be terminal for that work | A-p2a ¶1, and S: "A second denial stops the work" (retained) |
| O11 | MUST NOT attempt a third form | A-p2a ¶1 |
| O12 | MUST record the gate as unqualified naming what would qualify it | A-p2a ¶1, and S: "A second denial stops the work" (retained) |
| O13 | MUST stop rather than continue to a conclusion that depends on it | A-p2a ¶1, and the same retained scenario |
| O14 | an unqualified gate MUST NOT be reported as a pass | A-p2a ¶1 |
| O15 | a conductor whose report would otherwise describe the run as complete MUST name the unqualified gate | A-p2a ¶1 |
| O16 | the delegate | A-p2a ¶1 |
| O17 | and the denied command | A-p2a ¶1 |

### `conductor-delegation-contract` — *The conductor contract covers the two supported model-level routes* (1202 → 253 + 489 + 378)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the conductor contract SHALL cover exactly two supported routes | M-p3 ¶1, and S: "Only the two native routes are conductor routes" (retained) |
| O2 | a named Markdown implementation plan | M-p3 ¶1, and the same retained scenario |
| O3 | and a standalone already-authored change selected by slug | M-p3 ¶1, and the same retained scenario |
| O4 | both SHALL be driven by `opsx-orchestrator` | M-p3 ¶1 |
| O5 | one change at a time | M-p3 ¶1 |
| O6 | in dependency order for a plan | M-p3 ¶1 |
| O7 | the instruction body SHALL be authored once, client-neutrally, at `core/phase-agents/orchestrator.md` | A-p3a ¶1, and S: "The conductor body has one authored source" (retained) |
| O8 | and SHALL be rendered to the OpenCode conductor agent by `scripts/generate-phase-agents.py` | A-p3a ¶1, and the same retained scenario |
| O9 | the conductor agent file SHALL NOT be authored or edited by hand | A-p3a ¶1 |
| O10 | the conductor's frontmatter | A-p3a ¶1 |
| O11 | permissions | A-p3a ¶1 |
| O12 | and tool identifiers | A-p3a ¶1 |
| O13 | SHALL live in that distribution's template rather than in the canonical body | A-p3a ¶1 |
| O14 | this clause records where the conductor body lives; it states no conduct requirement of its own and changes none of the obligations above | A-p3a ¶1 |
| O15 | the retired `/opsx-ship` per-change conductor SHALL NOT be a supported route | A-p3b ¶1, and S: "Only the two native routes are conductor routes" (retained) |
| O16 | and SHALL NOT be restated as one by this capability | A-p3b ¶1 |
| O17 | no conductor requirement here SHALL describe, authorize, install, or require it | A-p3b ¶1 |
| O18 | per-change propose, apply, archive, and verify work outside a plan run SHALL route to the upstream OpenSpec commands and skills rather than to a controller-owned conductor | A-p3b ¶1, and S: "Per-change work routes upstream" (retained) |

### `task-completeness-gates` — *Controller gates implement advancement on task completeness* (1136 → 475 + 429 + 220)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | when an implement worker returns `status=implemented` with one or more unchecked automatable tasks remaining | M-g1 ¶1, and S: "Implemented with automatable tasks remaining" (retained) |
| O2 | the controller SHALL NOT advance the change to review | M-g1 ¶1, and the same retained scenario |
| O3 | SHALL re-enter implement with a corrective prompt naming the remaining automatable task ids | M-g1 ¶1, and the same retained scenario |
| O4 | consuming the change's normal round budget | M-g1 ¶1, and S: "Round budget exhausted with automatable tasks remaining" (retained) |
| O5 | and SHALL fail the change with a reason naming the remaining task ids when the budget is exhausted | M-g1 ¶1, and the same retained scenario |
| O6 | when every remaining unchecked task is manual, the controller SHALL advance to review normally | M-g1 ¶1, and S: "Only manual tasks remaining" (retained) |
| O7 | an explicitly accepted deferral SHALL be reflected in the current agreed scope/specs | A-g1a ¶1, and S: "Accepted scoped-out follow-up does not consume a round" (retained) |
| O8 | and retained as an identified plain follow-up entry rather than an active task checkbox | A-g1a ¶1, and the same retained scenario |
| O9 | the entry SHALL retain the requirement or task id | A-g1a ¶1 |
| O10 | reason | A-g1a ¶1, and S: "Accepted deferral is disclosed without failing review" (retained, reviewer side) |
| O11 | impact | A-g1a ¶1 |
| O12 | follow-up | A-g1a ¶1 |
| O13 | accepting agreement/scope reference | A-g1a ¶1 |
| O14 | such a scoped-out follow-up SHALL NOT count as an unchecked automatable task | A-g1a ¶1, and S: "Accepted scoped-out follow-up does not consume a round" (retained) |
| O15 | or force a retry solely because its work is unimplemented | A-g1a ¶1, and the same retained scenario |
| O16 | workers SHALL NOT invent acceptance | A-g1b ¶1 |
| O17 | check deferred work as completed | A-g1b ¶1, and S: "Accepted scoped-out follow-up does not consume a round" (retained: disclosed as unimplemented, not counted as completed) |
| O18 | or misuse `(manual)` to evade these gates | A-g1b ¶1, and S: "A deferral label does not waive an active task" (retained) |
| O19 | any still-active unchecked automatable task SHALL continue to block advancement | A-g1b ¶1, and the same retained scenario |

### `task-completeness-gates` — *Reviewer enforces task completeness* (942 → 403 + 258 + 280)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | when the reviewer input reports fewer complete tasks than total tasks | M-g2 ¶1, and S: "Incomplete automatable task fails review" (retained) |
| O2 | the reviewer SHALL inspect the change's tasks file | M-g2 ¶1 |
| O3 | and SHALL return `verdict=fail` with a blocking finding per unchecked automatable task | M-g2 ¶1, and S: "Incomplete automatable task fails review" (retained) |
| O4 | citing the tasks file as locus | M-g2 ¶1 |
| O5 | unchecked tasks marked manual SHALL NOT produce findings on their own | M-g2 ¶1, and S: "Only manual tasks unchecked passes the completeness gate" (retained) |
| O6 | a reviewer SHALL NOT return `verdict=pass` while unchecked automatable tasks remain | M-g2 ¶1 |
| O7 | the reviewer SHALL assess unimplemented requirements by impact against the current agreed acceptance scope | A-g2a ¶1 |
| O8 | a gap SHALL block acceptance when essential to that scope | A-g2a ¶1, and S: "Required guarantees cannot be deferred by a worker label" (retained) |
| O9 | correct operation of implemented features | A-g2a ¶1 |
| O10 | or a required security or correctness guarantee | A-g2a ¶1, and the same retained scenario |
| O11 | an explicitly accepted deferral outside those obligations SHALL be disclosed in the existing result summary or artifact references | A-g2b ¶1, and S: "Accepted deferral is disclosed without failing review" (retained) |
| O12 | not as a `critical`, `warning`, or `note` finding or corrective `fix_prompt` | A-g2b ¶1, and the same retained scenario |
| O13 | a deferral label alone SHALL NOT establish acceptance or waive a task gate | A-g2b ¶1 |

### `task-completeness-gates` — *Implementer reports verified round progress without self-certifying change completeness* (799 → 439 + 359)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the implementer worker contract SHALL define `status=implemented` as reporting verified work completed in the current round | M-g3 ¶1, and S: "A round completes verified partial work" (retained) |
| O2 | even when additional active automatable tasks remain | M-g3 ¶1, and the same retained scenario |
| O3 | it SHALL report the true remaining tasks and counts | M-g3 ¶1, and the same retained scenario |
| O4 | and SHALL NOT check a task until its required work is implemented | M-g3 ¶1 |
| O5 | and supported by applicable evidence | M-g3 ¶1 |
| O6 | the controller SHALL independently apply the existing task-completeness gate before advancing to review | M-g3 ¶1, and S: "A round completes verified partial work" (retained) |
| O7 | the implementer SHALL report `status=blocked` with a reason when a hard blocker stops further progress | A-g3 ¶1, and S: "A hard blocker prevents further implementation" (retained) |
| O8 | rather than merely because remaining work does not fit in one round | A-g3 ¶1 |
| O9 | manual tasks MAY remain unchecked | A-g3 ¶1, and S: "Manual task left pending" (retained) |
| O10 | explicitly accepted scoped-out deferrals SHALL be recorded as plain follow-ups | A-g3 ¶1 |
| O11 | and disclosed honestly | A-g3 ¶1 |
| O12 | they SHALL NOT be represented as completed work | A-g3 ¶1 |

### Clauses deliberately not carried

None. Every normative clause, enumerated item, scope qualifier, and named field of
the nine rewritten requirements appears in a row above with a locus inside this
change. The deletions are the four non-normative fragments and one restated
prohibition recorded in D2 and the compression notes; no normative clause's only
locus is a sibling requirement without a row saying so.

## Scenario preservation

Every `#### Scenario:` block that belongs to the nine rewritten requirements is
present in its delta file with a byte-identical body, line wrapping included
(verified by task 5.2 and by the CLI's `MODIFIED` scenario-loss ERROR).

### `claude-code-plan-authoring` — 9 existing, 5 added

| Requirement | Existing scenarios | Present verbatim |
|---|---|---|
| *Claude-authored plans follow the shared machine-read convention* | Existing plan is protected; Dependency syntax is checked before success; A plan proposing no capability still declares ownership | 3 / 3 yes |
| *Claude authoring reports validation truthfully* | Validator self-check passes; Claude-only authoring is not represented as compilation; Authoring needs no compile adapter | 3 / 3 yes |
| *Claude authoring packaging ships no execution executable* | Plugin exposes the namespaced authoring command; Guidance defers per-change work upstream; A global Claude install deploys no executable | 3 / 3 yes |

Added, one per ADDED requirement: *An explicit replacement request permits the
rewrite*; *A missing required section is not reported as success*; *An absent
validator entry point is reported as an authoring limit*; *No compile step is
reported to the operator*; *A deleted workflow is not taught*. The 2 live
scenarios absent from the delta belong to *Claude Code can author one
implementation-plan document*, which is under the limit and not rewritten.

### `conductor-delegation-contract` — 8 existing, 3 added

| Requirement | Existing scenarios | Present verbatim |
|---|---|---|
| *A conductor names only command forms its delegate may run* | A delegate denies the activation preamble; A batched command is not used to gather evidence | 2 / 2 yes |
| *A conductor treats a delegate denial as its own dispatch defect* | A denial is not a failed check; A second denial stops the work; A conductor does not widen permissions to proceed | 3 / 3 yes |
| *The conductor contract covers the two supported model-level routes* | Only the two native routes are conductor routes; Per-change work routes upstream; The conductor body has one authored source | 3 / 3 yes |

Added, one per ADDED requirement: *An unqualified gate keeps the report open*; *A
hand-edited conductor agent is not authoritative*; *No conductor requirement
reinstates the retired route*. The 1 live scenario absent from the delta belongs
to *A conductor never substitutes a wider-permission agent for a gate*, which is
under the limit and not rewritten.

### `task-completeness-gates` — 12 existing, 5 added

| Requirement | Existing scenarios | Present verbatim |
|---|---|---|
| *Controller gates implement advancement on task completeness* | Implemented with automatable tasks remaining; Round budget exhausted with automatable tasks remaining; Only manual tasks remaining; Accepted scoped-out follow-up does not consume a round; A deferral label does not waive an active task | 5 / 5 yes |
| *Reviewer enforces task completeness* | Incomplete automatable task fails review; Only manual tasks unchecked passes the completeness gate; Accepted deferral is disclosed without failing review; Required guarantees cannot be deferred by a worker label | 4 / 4 yes |
| *Implementer reports verified round progress without self-certifying change completeness* | A round completes verified partial work; A hard blocker prevents further implementation; Manual task left pending | 3 / 3 yes |

Added, one per ADDED requirement: *An accepted deferral is not an open task*; *A
worker label does not waive the gate*; *A gap in the accepted scope blocks
review*; *A disclosed deferral adds no finding*; *An unclear requirement blocks
the round*. The 4 live scenarios absent from the delta belong to *Manual task
marker convention* and *Archiver exempts manual tasks and reports an operator
checklist*, which are under the limit and not rewritten.

**Totals:** 36 live scenario blocks, 29 of them belonging to the nine rewritten
requirements, all 29 present and byte-identical, 0 altered, 0 absent among the
rewritten set, 13 added, 42 `#### Scenario:` blocks across the three delta files
(14 + 11 + 17). The 7 blocks absent from the deltas are the scenarios of the five
under-limit requirements and are unaffected.

## Observations recorded while authoring

These are findings about the live text, not about this change. None of them is
fixed here (plan *Explicit Non-Goals* and this change's Out of scope), and none
requires a change to `openspec/specs/` in this batch:

1. **The plan's group names are the controller's, not the capabilities'.** The
   plan's Scope line names "each delegation obligation, each gate rule, and each
   authoring-surface statement". No live clause uses those phrases: the conductor
   capability states *command-form duties* and *denial handling*, the gate
   capability states *advancement gates*, *reviewer findings* and *implementer
   reporting*, and the Claude capability states *packaging*, *deference*, and
   *validation reporting* rather than "authoring-surface statements". The coverage
   tables map each group to the clauses that actually carry it; no clause was added
   to make the plan's names appear in prose.
2. **`conductor-delegation-contract` is not purely a conduct contract.** Its
   requirement at index 3 mixes three subjects: the two supported routes (a conduct
   question), where the conductor's instruction body is authored and rendered (a
   distribution question), and the retirement of `/opsx-ship` (a history
   question). The body itself says of the second that "it states no conduct
   requirement of its own". The rewrite keeps all three and splits them on that
   boundary; merging or removing the distribution clause would delete a rule that
   `AGENTS.md` and `phase-agent-generation` also state.
3. **Two gate requirements describe the same deferral mechanism twice.**
   `task-completeness-gates` requirement 1 states it from the controller's side
   (reflected in scope, plain follow-up, not counted) and requirement 2 states it
   from the reviewer's side (impact, disclosure outside findings, a label waives
   nothing). After this change each side is two requirements, so four bodies
   describe deferrals. That is duplication of *subject*, not of *obligation*:
   deduplicating it would be a semantic merge, so the plan's non-goal applies and
   the rewrites preserve both sides.
4. **A requirement name that its body does not cover.**
   *Claude authoring packaging ships no execution executable* names only its second
   paragraph's prohibition, while its first paragraph is the packaging and
   deference rule. The plan forbids renaming, and the rewrite keeps the first
   behaviour in the MODIFIED block per rule 2, so the mismatch is preserved and the
   prohibition moves to an ADDED requirement whose own name states it. Recorded as
   a naming-quality follow-up of the same class the plan already records for
   batch 1.
5. **`task-completeness-gates` requirement 4's `MAY` is the corpus' only
   permission.** `Manual tasks MAY remain unchecked` is preserved verbatim, and the
   modal audit keeps `MAY` at 1 in that capability. A condensation that dropped it
   would turn a permission into a silence.
6. **The three capabilities' finding counts match the plan exactly.** The plan's
   Capability Ownership row reads `claude-code-plan-authoring` 3 + placeholder,
   `conductor-delegation-contract` 3, `task-completeness-gates` 3, and
   `openspec validate <capability> --type spec --json` reports those indices. No
   discrepancy to carry forward.

## Series allocation (batch 5 of 12)

| # | Change | Capabilities | Reqs | Deltas |
|---|---|---|---|---|
| 1 | `condense-single-long-requirement-specs` (archived 2026-12-10) | 8 capabilities | 8 | 15 (measured) |
| 2 | `condense-adapter-model-configuration-specs` (archived 2026-12-10) | `adapter-model-configuration` | 6 | 22 (measured) |
| 3 | `condense-adaptive-plan-splitting-specs` (archived 2026-12-10) | `adaptive-plan-splitting` | 7 | 25 (measured) |
| 4 | `condense-archive-commit-hygiene-specs` (archived 2026-12-10) | `archive-commit-hygiene` | 8 | 20 (measured) |
| **5** | **this change** `condense-authoring-contract-specs` | **`claude-code-plan-authoring`, `conductor-delegation-contract`, `task-completeness-gates`** | **9** | **22 (measured)** |

This batch does not change the plan's remaining allocation. It rewrites every
over-length requirement of the three capabilities, so after archive they contribute
no length finding and the corpus drops from 69 to 60 across 8 capabilities, with
the placeholder count at 2 (`phase-agent-generation` and
`plan-run-observability`, owned by later batches).

## Authoring-time verification record

Run from the repository root at `371d2f5`. Exit codes are as observed; nothing here
is inferred.

| Command | Result |
|---|---|
| `openspec --version` | `2.3.0`, exit `0` |
| `openspec validate --all --strict --json` (before this change's directory existed) | **69** requirement-length warnings across 11 capabilities, **3** placeholder-`Purpose` warnings, `18 passed, 11 failed` out of 29 items |
| `openspec validate <capability> --type spec --json` for the three | `Requirement text is very long` at claude `requirements[1] [2] [3]`, conductor `[0] [1] [3]`, gates `[1] [2] [4]`; placeholder-`Purpose` at claude only |
| body lengths via the CLI's extraction on the live files | `1024 854 710` / `1037 898 1202` / `1136 942 799`; scenario counts `3 3 3` / `2 3 3` / `5 4 3` |
| `openspec validate condense-authoring-contract-specs --strict` | exit `0`, `Change 'condense-authoring-contract-specs' is valid` |
| `openspec show condense-authoring-contract-specs --json --deltas-only` | `deltaCount 22`, `{'MODIFIED': 9, 'ADDED': 13}` |
| per-body length extraction over the three delta files | 22 requirements, longest 499, sum 8,063, every body ≤500, every MODIFIED body shorter than its live body |
| scenario comparison live ↔ delta | 42 delta scenario blocks: the 29 of the rewritten requirements byte-identical, 13 added, 0 altered; 7 live blocks (in the five untouched requirements) not in the deltas |
| modal audit live ↔ delta | claude `19/5/0/0/0`, conductor `10/3/13/4/0`, gates `24/8/0/0/1`; each delta reproduces its capability's live rewritten profile exactly |
| `openspec validate claude-code-plan-authoring --type spec --strict 2>&1 \| grep -c 'Purpose section is still a placeholder'` | `0` (the three length warnings remain until archive) |
| `git diff --numstat -- openspec/specs/claude-code-plan-authoring/spec.md` | `5 1` — five added lines and the one placeholder line removed, all inside `## Purpose` |
| `openspec validate --all --strict --json` (after the `Purpose` edit, before archive) | **69** length warnings, **2** placeholder warnings, `19 passed, 11 failed` out of 30 items |
| `python3 -m unittest discover -t . -s tests` | recorded under task 7.1 |
| `python3 scripts/generate-phase-agents.py --check` | recorded under task 7.2 |

The delta semantics this design relies on (one delta per requirement; scenario loss
as an ERROR; the 10-delta advisory appearing only at archive; a delta `## Purpose`
being ignored for an existing capability) were measured by batch 1 in a disposable
project outside this repository and are not re-derived here.
