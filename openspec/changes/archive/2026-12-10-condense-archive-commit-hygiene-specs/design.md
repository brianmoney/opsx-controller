# Design: condense-archive-commit-hygiene-specs

## Context

Finding F1 of `reconcile-agent-first-documentation-and-verify-execution` records that
`openspec validate --all --strict` fails across pre-existing specs after the CLI moved
from 1.9.0 to 2.3.0, with `openspec/specs/` untouched, and defers the repair to a
follow-up series. `condense-single-long-requirement-specs` (batch 1) established the
procedure, `condense-adapter-model-configuration-specs` (batch 2) refined the
coverage-table form, and `condense-adaptive-plan-splitting-specs` (batch 3) refined the
split discipline after review; this change follows all three. This is batch 4 of 12, for
`archive-commit-hygiene` — the capability that decides what a compliant archive commit
contains, when the dated archive directory and the change-directory deletion are staged,
what evidence makes an archive durable, and what a tracked archive tree guarantees.

Facts established while authoring this change, at `8f36ddf`, all reproduced by the
commands recorded under *Authoring-time verification record* below:

- **The CLI is 2.3.0**, the version that made requirement length a strict-mode failure,
  and the threshold is a constant (`MAX_REQUIREMENT_TEXT_LENGTH = 500`), not project
  configuration.
- **The capability has ten requirements and carries eight of the corpus' 77 remaining
  length findings.** `openspec validate archive-commit-hygiene --type spec --json`
  reports `Requirement text is very long` at `requirements[0]`, `[1]`, `[2]`, `[5]`,
  `[6]`, `[7]`, `[8]` and `[9]`, and no placeholder-`Purpose` finding. Indices 3 and 4
  are under the limit and are not rewritten: 3 *Plan-level archive runs require an
  implementation scope* (445), 4 *The archiver fails closed on an archive-only scope
  with pending source* (393).
- **The eight over-length bodies, measured with the validator's own extraction:** 758,
  583, 1089, 519, 770, 642, 1383, 898 — 6,642 characters in total, 1.04× to 2.77× the
  limit.
- **"Requirement text" is the prose before the first `####` header.** It is the
  newline-joined, individually stripped, non-empty body lines, with `**Metadata**:`-style
  lines dropped when other body text remains. Moving detail into a scenario lowers the
  measured length; re-wrapping does not. Line breaks count one character each, which is
  why every rewritten body below is wrapped at roughly 78 columns rather than one
  paragraph per line. Every length in this document is that extraction's answer, not a
  count of the unwrapped prose.
- **A delta is one requirement, not one capability section** (batch 1, measured), so this
  change's delta count is its MODIFIED+ADDED requirement count: 20.
- **A MODIFIED block that drops a scenario the main spec still has is an ERROR**, and a
  MODIFIED body over 500 characters is only warned about when it is *longer* than the
  live body. Neither check would catch a 479-character body that lost a clause, so this
  change measures both properties itself.
- **The corpus baseline moved by batches 1–3, not by this change.**
  `openspec validate --all --strict --json` reports **77** requirement-length findings
  across 12 capabilities and **3** placeholder-`Purpose` findings, `18 passed, 12 failed`
  out of 30 items (28 specs plus 2 changes: this one and the untracked
  `adopt-openspec-2-compatibility`). This capability contributes its 8 and no
  placeholder Purpose.
- **Scenario inventory:** 22 `#### Scenario:` blocks in the capability, 2 or 3 inside each
  of the ten requirements. The eight requirements this change rewrites hold 18 of them;
  all 18 stay in their MODIFIED block. The other 4 belong to the two untouched
  requirements and do not appear in the delta.
- **Size shape against batch 3:** batch 3 rewrote 8,869 characters into 25 deltas (354.8
  characters per delta); this change rewrites 6,642 into 20 deltas (332.1 per delta). The
  ratio is close because this capability's bodies are mostly one or two sentences of
  enumerated obligations — backticked paths, a five-item retirement inventory, four
  named counts, three probe commands — with little restatement to delete.
- **Two of this capability's bytes are load-bearing for the series itself:** this change
  is archived under `archive-commit-hygiene`, so the run that lands it is judged by the
  text it rewrites. Nothing below loosens an archive obligation; D8 proves the modal
  profile is preserved requirement by requirement.

Overlap with `adopt-openspec-2-compatibility`: the operator ruled on 2026-12-10 that this
series supersedes that change's spec-rewrite tasks 5.1–5.22 in full, and that this series
archives first. That change is another owner's untracked work; nothing here edits it, and
this batch's MODIFIED blocks are written against the live text at `8f36ddf`.

## Goals / Non-Goals

**Goals:**

- Make all eight over-length requirement bodies of `archive-commit-hygiene` readable to
  2.3.0 at ≤500 characters each, with no obligation, enumerated item, named evidence
  field, scope qualifier, or scenario name lost.
- Prove clause by clause that the tracked-archive rule, the dated-directory rule, the
  per-path content-proof rule, the clean-`HEAD` record, and the no-`git add -A` rule
  survive intact.
- Leave the corpus strictly monotone: after this change archives, this capability
  contributes zero length findings, and no other capability changes.

**Non-Goals:**

- Turning `openspec validate --all --strict` green. That is the series exit condition,
  reachable only after the last batch.
- Changing what an archive commit must contain, or any archiver behaviour. The two
  under-limit requirements are not touched at all.
- Re-litigating what the requirements say. Where a clause is verbose but sound, it is
  preserved rather than clarified (D8).
- Fixing a defect noticed while reading. Two framings in this capability do not match its
  live text; they are recorded under *Observations* and carried forward as findings for
  their own owners, not folded into this rewrite.

## Decisions

### D1. Condense first; split only at a behaviour boundary

Per requirement, in this order (the plan's Rewrite Discipline rules 1 and 2):

1. **Condense.** Rewrite to ≤500 characters by deleting restatement, duplicated
   rationale, and words that carry no obligation. No enumerated obligation is demoted
   into a scenario: the five retired paths, the three covered definition surfaces, the
   three named probe commands, the five named archive-count details, and every named
   prohibition stay in requirement prose, because a reader of a requirement must be able
   to see its own scope.
2. **Split.** If the condensed form still exceeds 500 characters because it states two or
   more independent behaviours, split at the behaviour boundary: the MODIFIED requirement
   keeps its original name, its first behaviour, and **all** of its existing scenarios
   (the CLI forbids otherwise); each additional behaviour becomes an ADDED requirement
   with its own name and one new scenario.

Applied here, condensation alone sufficed for exactly one requirement (*An archive-only
commit is not completion*, 519 → 479). Its 40 characters came from deleting "that the
orchestrator" and "as", resolving "The orchestrator" to "It" one sentence later, writing
"that waiver" as "the waiver", and joining two sentences with a semicolon: no clause
disappears. The other seven are
1.16× to 2.77× the limit and each states between two and four behaviours. The boundaries
chosen, and why each is a behaviour rather than a paragraph:

| Requirement | Behaviour kept in MODIFIED | Behaviours split out |
|---|---|---|
| *The change directory is inside the explicit archive commit scope* | the scope composition: the two archive paths plus the two existing member classes | the narrowness guarantee and the out-of-scope/unstaged rule |
| *The pre-commit staged-set inspection requires the deletion* | the two-direction staged-set verification, with the `MUST` on the deletion | the fail-closed response for a tracked directory and the no-block rule for an untracked one |
| *Archiver definitions stay consistent across adapters* | the consistency rule and the three covered definition surfaces | the retirement of five definitions and its no-obligation clause; the single-reference status of the retained definition |
| *The dated archive directory is staged and committed with the archive commit* | the staging duty and the no-untracked/no-ignored prohibition | the destination probe and what a non-zero exit means; the force-added-directory exemption |
| *An archive commit is required evidence of completion* | the evidence rule, both failure conditions, and the fail-not-done consequence | how the answer is derived from the ignore state |
| *The retained archive tree is tracked and readable from a fresh clone* | the tracking duty, the back-fill, and fresh-clone readability | the non-uniform inventory and no-fabrication rule; additive history with the 31 out-of-scope deletions; the not-gitignored rule with run-state exclusion |
| *The archive commit includes the change-directory deletion and the dated archive destination* | the deletion-staging duty and its no-unstaged prohibition | the `git ls-files` probe with the no-`git add -A` rule; the unconditional dated-destination staging with the no-empty-commit rule |

Three properties of the split matter and are checked in the coverage tables:

- **No compound obligation is fragmented.** "X only when C" forms stay whole: the
  inspection's `MUST be present for the change directory tracked before the move` stays
  with the `git diff --cached` inspection it qualifies; `SHALL fail closed … rather than
  create the commit or report status=archived` stays one clause; `SHALL NOT run git add
  -A` stays with the pathspec failure that explains it, not separated from it; `no
  archived change may end with an empty commit` stays with the staging duty that
  guarantees it.
- **The two probe commands are split by subject, not by clause.** One live sentence names
  `git check-ignore` (R6) and one names `git ls-files` (R9). Each names a different
  document question — is the *destination* ignored, and is the *change directory*
  tracked — so each ADDED requirement carries its own command whole, and no requirement
  is left quoting half a probe.
- **`no git add -A` is not detached from its reason.** Live R9 gives both the prohibition
  and the failure it prevents (`fatal: pathspec ... did not match any files`). Both stay
  in one ADDED body, because a prohibition without its reason is the clause a reader
  would be tempted to drop.

### D2. No clause is deleted in this batch

Batches 1 and 3 each deleted one live sentence as restatement and recorded its
relocation. This change deletes none: every sentence of the eight rewritten requirements
is carried into its own delta or a sibling delta of this change, and no clause's only
locus is a sibling of a *different* requirement without a row saying so. Two sentences
that read like restatement were deliberately kept:

- *An archive-only commit is not completion*'s exception — "A genuine artifacts-only
  change that the orchestrator expressly scoped with no source is not this case" — is not
  restatement of the first sentence; it narrows the exception to an **express** scoping,
  and deleting it would widen the obligation to any artifacts-only archive.
- *The retained archive tree*'s closing clause — "this requirement neither restores them
  nor claims they are unrecoverable" — is not restatement of "they remain retrievable":
  it forbids two readings of the requirement, and dropping it would leave the back-fill's
  silence about the 31 deleted directories unaddressed.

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
   `git show 8f36ddf:openspec/specs/archive-commit-hygiene/spec.md` and number its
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

### D4. Eight requirements, 20 deltas, and why that is not overfill

The one-change budget is **at most 10 rewritten requirements**. This change rewrites
eight — every over-length requirement of the capability — and adds twelve requirements,
for 20 deltas.

The delta count is above batch 3's per-requirement rate only because the bodies are
dense: 6,642 live characters became 6,492 delta characters across 20 bodies, so
condensation removed 150 characters (2.3%) and the rest of the room came from moving
whole behaviours into their own requirements. Three examples of the choice made in favour
of fidelity:

- *The retained archive tree is tracked and readable from a fresh clone* alone becomes
  four requirements, because its three middle paragraphs state three different
  behaviours: what the retained tree contains and refuses to fabricate, how history is
  added and what the 31 deleted directories are, and which paths may and may not be
  ignored.
- *Archiver definitions stay consistent across adapters* becomes three. Its second
  paragraph mixes a five-path retirement inventory with two normative clauses about
  who is obliged; keeping them together produced a 570-character body, and
  dropping either clause would have changed who the consistency rule binds.
- *The dated archive directory* becomes three rather than two, because the
  force-added-directory exemption (247 characters) governs a *category of directory*, not
  the probe command beside it; folding it into the probe requirement produced a
  544-character body.

The budget that matters is the requirement count (8 ≤ 10) and the reviewability of the
result; delta count is measured and reported, not used as the budget.

### D5. The 10-delta advisory is recorded, not used as the budget

`MAX_DELTAS_PER_CHANGE = 10` lives in `ChangeSchema`, which `openspec validate` never
constructs, so `openspec validate <slug> --strict` does not mention it. `openspec archive`
does, and will print `Proposal warnings in proposal.md (non-blocking): ⚠ Consider
splitting changes with more than 10 deltas`. Batches 1–3 recorded the same advisory with
the reasoning this change inherits: a delta is one requirement, so a split adds a delta
that is not a new review unit, and the unit a reviewer inspects is the requirement. The
archiver records the warning once, with this decision as its disposition, as an accepted
advisory and not as a finding.

### D6. Alternatives considered and rejected

- **Condense all eight in place, one delta each.** Rejected for seven of the eight: at
  583–1383 characters they need deletions of enumerated obligations — the five retired
  paths, the three probe commands, the four inventory counts — which rule 3 forbids.
  *An archive-only commit is not completion* is the exception and is condensed in place.
- **Move the enumerations into scenarios.** Rejected: a reader of *Retired archiver
  definitions carry no consistency obligation* must see all five retired paths, and a
  reader of *The retained inventory is not a uniform artifact set* must see all four
  counts. This is the silent meaning change rule 3 exists to prevent.
- **Split the two-direction inspection into two requirements.** Rejected: "verify the
  staged set both ways" is one predicate over one staged set, with one `MUST` on the
  deletion half; splitting it would leave two requirements each describing half a check,
  which is the fragmenting rule 2's compound-obligation clause forbids.
- **Keep the retirement inventory and the no-obligation clause in the MODIFIED block.**
  Rejected: it produced a 570-character body, and the retirement inventory is not the
  consistency rule the MODIFIED block exists to state.
- **Fold the force-added-directory exemption into the probe requirement.** Rejected:
  545 characters, and the exemption's subject is a directory category, not a command.
- **Rewrite the main spec directly, with no delta.** Rejected: the archive is the durable
  record of which obligation moved where, and `openspec archive` is the merge path that
  proves the rebuilt spec still validates.
- **Change the constant or drop `--strict`.** Rejected in batch 1 for the series; it is
  not available to a single batch either, and `AGENTS.md` names `--strict` as *the* gate.

### D7. No placeholder `Purpose` here, so no direct main-spec edit in this batch

`archive-commit-hygiene` opens with a written `## Purpose` and
`openspec validate archive-commit-hygiene --type spec --json` reports no `Purpose section
is still a placeholder` warning. The three remaining placeholder Purposes in the corpus
belong to `claude-code-plan-authoring`, `phase-agent-generation` and
`plan-run-observability`, and are owned by batches 5, 7 and 11. This change therefore
makes **no** direct edit under `openspec/specs/`: all of its effect arrives through its
delta at archive time.

### D8. Residual risk: a rewrite can change meaning, and the diff is reviewed for it

The irreducible risk is that condensed prose says something subtly different: a `SHALL
NOT` becomes a `SHALL`, an "or" list becomes "and", a scope qualifier ("expressly
scoped", "for the change directory tracked before the move", "independent of what is
tracked today", "no archived change may end with an empty commit") disappears, or an
ambiguous clause is silently clarified.

Controls, in order:

1. **Verbatim preservation of names and evidence fields.** Every requirement name,
   scenario name, scenario body, backticked path, backticked command, exit behaviour, and
   named probe is preserved byte for byte.
2. **No new `SHALL`, no polarity flip.** This change performs **no modal conversion**:
   every live clause was already modal (35 `SHALL`, 11 `SHALL NOT`, 1 `MUST` across the
   eight rewritten requirements), so strict validation forced none and none was needed.
3. **Modal audit, per requirement.** The delta keeps the live modal profile exactly, and
   the audit is done requirement by requirement because totals alone would hide a
   movement between two requirements:

   | Requirement | Live `SHALL`/`SHALL NOT`/`MUST` | Delta loci | Delta totals |
   |---|---|---|---|
   | *The change directory is inside the explicit archive commit scope* | 3 / 1 / 0 | M ¶1 + A "Widening the archive commit scope does not relax narrowness" | 3 / 1 / 0 |
   | *The pre-commit staged-set inspection requires the deletion* | 3 / 1 / 1 | M ¶1 + A "A missing deletion blocks only a tracked change directory" | 3 / 1 / 1 |
   | *Archiver definitions stay consistent across adapters* | 3 / 0 / 0 | M ¶1 + A "Retired archiver definitions carry no consistency obligation" + A "The retained OpenCode definition is the single archiver definition" | 3 / 0 / 0 |
   | *An archive-only commit is not completion* | 5 / 3 / 0 | M ¶1 | 5 / 3 / 0 |
   | *The dated archive directory is staged and committed with the archive commit* | 4 / 1 / 0 | M ¶1 + A "The destination probe decides tracked status before staging" + A "A force-added dated directory needs no special handling" | 4 / 1 / 0 |
   | *An archive commit is required evidence of completion* | 3 / 0 / 0 | M ¶1 + A "The evidence gate reads the ignore state, not current tracking" | 3 / 0 / 0 |
   | *The retained archive tree is tracked and readable from a fresh clone* | 9 / 3 / 0 | M ¶1 + A "The retained inventory is not a uniform artifact set" + A "Back-filled archived history is additive" + A "The archive tree is not gitignored and run state stays ignored" | 9 / 3 / 0 |
   | *The archive commit includes the change-directory deletion and the dated archive destination* | 5 / 2 / 0 | M ¶1 + A "The tracked-state probe decides whether a deletion is staged" + A "The dated destination is staged even for an untracked change directory" | 5 / 2 / 0 |
   | **Total (delta)** | **35 / 11 / 1** | 20 bodies | **35 / 11 / 1** |

   The two untouched requirements (index 3: 3 / 0 / 0; index 4: 3 / 1 / 0) are not in the
   delta and keep their text, so the post-archive spec's totals are 41 / 12 / 1 — the
   live totals, unchanged.
4. **Enumeration audit.** The two archive paths, the two existing scope members, the five
   retired definitions plus their templates and generator entries, the three covered
   definition surfaces, the four inventory counts, the two probe commands, and the fields
   and states this capability names (`implementation_paths`, `HEAD`, `status=archived`,
   `ambiguous archive commit scope`, `post_archive_dirty_tracked`) are each matched one for
   one against the original in the coverage tables.
5. **Scenario-name and scenario-body diff.** The CLI enforces the name invariant; task 4.2
   additionally asserts every preserved body is byte-identical, line wrapping included.
6. **`git diff` shape after archive.** Exactly one file,
   `openspec/specs/archive-commit-hygiene/spec.md`, with the `### Requirement:` headers of
   the two untouched requirements unchanged, the twelve deliberate `## ADDED` blocks
   added, and the eight rewritten bodies replaced.

A rewrite that cannot pass 1–6 is reverted to a further split rather than argued through.

**Compression notes** — every wording change in this change that is not a one-for-one
copy of the live sentence it restates. Each row names the coverage row that carries the
obligation:

| Locus | Live wording | Delta wording | Why the obligation is unchanged |
|---|---|---|---|
| M0 ¶1 | "SHALL include paths under A and B in the explicit archive commit scope it names before mutating files, alongside the existing members of that scope:" + a two-item bullet list | "SHALL name the explicit archive commit scope before mutating files, including A and B alongside the existing members: " + the same two members run in | the naming act is the modal verb rather than a presupposition, the same two paths and the same two member classes appear in the same order, and no other path becomes included |
| M0 ¶1 | "changed files under `openspec/specs/` created or updated by delta sync" | "`openspec/specs/` files created or updated by delta sync" | same set, same qualifier |
| A0 ¶1 | "Widening the scope SHALL NOT relax …" | "Widening the explicit archive commit scope SHALL NOT relax …" | the pronoun is resolved to the term the live sentence's own requirement defines |
| M1 ¶1 | "SHALL verify the staged set in both directions" | "SHALL verify the staged set both ways" | same check, same two directions named immediately after |
| M1 ¶1 | "no staged path may fall outside the explicit archive set" | "no staged path outside the explicit archive set" | the prohibition is unchanged; "may fall" is the copula of the exclusion, which the ellipsis supplies |
| M1 ¶1 | "and, when the change directory was tracked before the move, the change-directory deletions MUST be present" | "and the change-directory deletions MUST be present for the change directory tracked before the move" | same `MUST`, same object, same temporal qualifier, reordered so the modal governs its object |
| A1 ¶1 | "If the change directory was tracked, was moved, and its deletions are not staged, the archiver SHALL fail closed and return blocked JSON" | "For a tracked, moved change directory with unstaged deletions, the archiver SHALL fail closed with blocked JSON" | all three conditions kept as one qualifier; "return blocked JSON" → "with blocked JSON" |
| A1 ¶1 | "rather than creating the commit or reporting `status=archived`" | "rather than create the commit or report `status=archived`" | parallel infinitive after `SHALL`; both prohibited acts unchanged |
| A1 ¶1 | "When the change directory was untracked before the move, absent deletions are expected and SHALL NOT block the archive." | "An untracked change directory has nothing to delete, and its absence SHALL NOT block the archive." | same condition, same prohibition; "absent deletions are expected" states the same fact as "has nothing to delete", which the retained scenario *Untracked change directory still produces the archive commit* also grounds |
| M2 ¶1 | "Every installed `opsx-archiver` worker definition" | "Every installed `opsx-archiver` definition" | "worker" is the same object the second sentence still calls a worker definition |
| M2 ¶1 | "so no supported surface can archive successfully while another leaves a dirty tree" | "so no supported surface can archive while another leaves a dirty tree" | "successfully" adds no obligation to "can archive" |
| M2 ¶1 | "After this change the OpenCode native agent is the only installed execution archiver" | "The OpenCode native agent is the only installed execution archiver" | the retirement the temporal clause points at is the subject of A "Retired archiver definitions carry no consistency obligation" in this same change |
| M2 ¶1 | three-item bullet list of the covered definitions | "so the definitions covered are `adapters/opencode/agents/opsx-archiver.md`, its template `…tmpl`, and the canonical body `core/phase-agents/archiver.md` it is rendered from" | same three surfaces, same order, same template and canonical-body relation |
| A2a ¶1 | "The Claude Code, Codex CLI, plugin, and dsh archiver definitions are retired with the controller-round distribution:" | "The Claude Code, Codex CLI, plugin, and dsh archivers are retired with the controller-round distribution, including their templates and generator entries:" | "definitions" → "archivers" is the same four surfaces; the templates/generator-entries qualifier moves from a trailing phrase of "deletes" into "including" |
| A2a ¶1 | "this change deletes P1, P2, P3, P4, and P5 with their templates and generator entries" | the same five paths listed after the colon, with the retirement verb supplying the act | the five paths are identical and in the same order; the tense is normalised because the delta is read after the deletion landed |
| A6a ¶1 | "The worker SHALL determine the destination's status" | "`opsx-archiver` SHALL determine the destination's status" | the pronoun is resolved to the role it denotes, so the ADDED requirement stands alone |
| A6a ¶1 | "A non-zero exit means the destination is tracked, the moved directory belongs in the archive commit, and an archive that leaves it unstaged is a defect." | "A non-zero exit means the destination is tracked, so the moved directory belongs in the archive commit and an archive that leaves it unstaged is a defect." | the same three consequences in the same order, with the causal link the asyndeton implied |
| A6b ¶1 | "A directory that has been tracked since before this requirement, because it was force-added under the previous policy, SHALL be treated exactly like any other dated archive directory" | "A dated archive directory tracked since before this requirement, because it was force-added under the previous policy, SHALL be treated exactly like any other dated archive directory" | "A directory" → "A dated archive directory" is the phrase the same sentence already uses for the comparison class; "has been tracked" → "tracked" |
| M7 ¶1 | "an `archive(<change>):` commit that is reachable from `HEAD`" | "an `archive(<change>):` commit reachable from `HEAD`" | the restrictive relative clause without its copula |
| A7 ¶1 | "The orchestrator SHALL determine the answer from the repository's ignore state by asking git whether `openspec/changes/archive/` is covered by an ignore rule" | "The plan-level orchestrator SHALL decide whether the archive commit is required evidence from the repository's ignore state, by asking git whether `openspec/changes/archive/` is covered by an ignore rule" | "the answer" is resolved to the question the sibling requirement asks; the probe command and its object are verbatim |
| A7 ¶1 | "independent of what happens to be tracked today" | "independent of what is tracked today" | same independence clause |
| M8 ¶1 | "A file that is tracked at `HEAD`" | "A file tracked at `HEAD`" | the restrictive relative clause without its copula |
| A8a ¶1 | "The retained inventory at `b3d8e82` is 46 dated directories; all 46 carry `proposal.md` and `tasks.md`, 42 carry `design.md`, and 44 carry `.openspec.yaml`." | "the retained inventory at `b3d8e82` is 46 dated directories, all carrying `proposal.md` and `tasks.md`, 42 carrying `design.md`, and 44 carrying `.openspec.yaml`" | the same four counts, the same artifacts, the same order; the sentence break after "artifact set" becomes a colon, and "all 46 carry" → "all carrying" drops a repetition of the total |
| A8b ¶1 | "Back-filled archived history SHALL be additive. Adding an archived change directory SHALL NOT …" | "Back-filled archived history SHALL be additive: adding an archived change directory SHALL NOT …" | sentence boundary only |
| A8b ¶1 | "The 31 dated directories deleted from `HEAD` by `f44cb3a` are outside this requirement. They remain retrievable from `f44cb3a^`; this requirement neither restores them nor claims they are unrecoverable." | "The 31 dated directories deleted from `HEAD` by `f44cb3a` are outside this requirement: they remain retrievable from `f44cb3a^`, and this requirement neither restores them nor claims they are unrecoverable." | three clauses kept, punctuation only |
| M9 ¶1 | "… as part of the archive commit, when the change directory is tracked at archive time. The archiver SHALL NOT leave the change-directory deletion as an unstaged worktree modification." | "… as part of the archive commit, when the change directory is tracked at archive time, and SHALL NOT leave that deletion as an unstaged worktree modification." | one subject carries both modals; "the change-directory deletion" → "that deletion" points at the same deletion |
| A9a ¶1 | "The archiver SHALL determine whether the change directory is tracked" | "`opsx-archiver` SHALL determine whether the change directory is tracked" | the pronoun is resolved to the role it denotes |
| A9a ¶1 | "When that check lists no files, the change directory was never committed: there is no deletion to stage, and the archiver SHALL NOT run `git add -A` on that pathspec, since it would fail with `fatal: …`" | "When that check lists no files the directory was never committed, so there is no deletion to stage and the archiver SHALL NOT run `git add -A` on that pathspec, which fails with `fatal: …`" | colon → "so"; "since it would fail" → "which fails"; "the change directory" → "the directory" is the same subject |
| M5 ¶1 | "A genuine artifacts-only change that the orchestrator expressly scoped with no source is not this case." | "a genuine artifacts-only change expressly scoped with no source is not this case." | the actor is the plan-level orchestrator the sentence's subject names; "expressly" is kept because it narrows the exception |
| M5 ¶1 | "The orchestrator SHALL record" | "It SHALL record" | same subject, one sentence later |
| M5 ¶1 | "SHALL NOT report the change as delivered" | "SHALL NOT report the change delivered" | same prohibited report |
| M5 ¶1 | "and that waiver is recorded" | "and the waiver is recorded" | the same waiver the clause requires |
| A2b ¶1 | "the retained OpenCode definition SHALL remain the single definition the others were checked against" | "The retained OpenCode `opsx-archiver` definition SHALL remain the single archiver definition this repository installs, and is the definition every other archiver definition was checked against" | "the others" is resolved to "every other archiver definition"; "the single definition" is stated concretely as the single archiver definition this repository installs; the one live `SHALL` distributes over both halves of the sentence |

M6 ¶1, A8c ¶1, A9b ¶1, and the second sentence of M8 ¶1 are copied from the live text
verbatim; they appear in the table above only where a clause moved between requirements.

### D9. Completion and claim discipline

This change may claim exactly four things when implemented: its own
`openspec validate <slug> --strict` is `0`; every rewritten requirement is ≤500 characters
by the validator's own extraction and shorter than the body it replaces; the scenario set
is preserved byte-identically, with twelve additions; and the Python suite plus the
phase-agent drift check still pass.

It may **not** claim `openspec validate --all --strict` green. That is the series exit
condition, and it stays red until the last batch lands. This change also does not claim
that `archive-commit-hygiene` validates strictly *before* archive: its eight over-length
bodies are still live until the delta merges, so the pre-archive check is scoped to this
change's own validity and to the delta's measured lengths, and the post-archive strict
pass for the capability is carried as an unchecked task (`tasks.md` 7.2) with the
archiver as its owner.

## Batch 4 dispositions

Lengths are the validator's extraction. "Existing scenarios" counts the scenarios inside
that requirement in the live spec; all of them stay in the MODIFIED block.

| Requirement | Idx | Live | Disposition | New bodies | Deltas | Existing scenarios kept + new |
|---|---|---|---|---|---|---|
| `The change directory is inside the explicit archive commit scope` | 0 | 758 | split, 1 behaviour out | 372 + 338 | 2 | 2 kept + 1 |
| `The pre-commit staged-set inspection requires the deletion` | 1 | 583 | split, 1 behaviour out | 237 + 268 | 2 | 2 kept + 1 |
| `Archiver definitions stay consistent across adapters` | 2 | 1089 | split, 2 behaviours out | 457 + 463 + 193 | 3 | 2 kept + 2 |
| `An archive-only commit is not completion` | 5 | 519 | condense only | 479 | 1 | 2 kept + 0 |
| `The dated archive directory is staged and committed with the archive commit` | 6 | 770 | split, 2 behaviours out | 231 + 297 + 247 | 3 | 2 kept + 2 |
| `An archive commit is required evidence of completion` | 7 | 642 | split, 1 behaviour out | 311 + 357 | 2 | 2 kept + 1 |
| `The retained archive tree is tracked and readable from a fresh clone` | 8 | 1383 | split, 3 behaviours out | 376 + 401 + 427 + 178 | 4 | 3 kept + 3 |
| `The archive commit includes the change-directory deletion and the dated archive destination` | 9 | 898 | split, 2 behaviours out | 260 + 367 + 233 | 3 | 3 kept + 2 |
| **Total** | | **6,642** | 8 requirements | **20 bodies, longest 479, 6,492 characters, 324.6 per body** | **20** | **18 kept + 12 new** |

Post-archive requirement count: 10 live − 8 replaced + 8 rewritten + 12 added = **22**.
The corpus requirement count rises by 12, because MODIFIED blocks restate requirements
that already exist and ADDED blocks are the only new names.

## The five obligation groups the plan names

The plan's Scope line names five rules the coverage table must map. Each group's rows are
spread across several deltas; this table is the index. The plan's names are the
controller's, not this capability's own wording — *per-path content-proof* and
*clean-`HEAD` record* have no verbatim phrase in the live text — so each row also names
the live clause that carries the concept.

| Group | Rows | Where the rule now lives |
|---|---|---|
| tracked-archive rule | R8 O1–O3, O12–O14; R9 O8–O11; R6 O1–O6 | M8 ¶1, A "The archive tree is not gitignored and run state stays ignored", M9 ¶1, A "The dated destination is staged even for an untracked change directory", M6 ¶1, A "The destination probe decides tracked status before staging" |
| dated-directory rule | R6 O1–O8c; R9 O8–O11 | M6 ¶1, A "The destination probe decides tracked status before staging", A "A force-added dated directory needs no special handling", A "The dated destination is staged even for an untracked change directory" |
| per-path content-proof rule | R0 O2b; R2 O6; R5 O1–O2; R9 O1–O2 | M0 ¶1, A "Retired archiver definitions carry no consistency obligation" ¶1, M5 ¶1, M9 ¶1 — plus the untouched R3 ("controller-owned archive-scope evidence", "the accepted source manifest") and R4 ("no implementation scope") |
| clean-`HEAD` record | R7 O1–O7; R8 O2a; R9 S: "Tracked worktree is clean after the archive commit" | M7 ¶1, A "The evidence gate reads the ignore state, not current tracking", M8 ¶1, and the retained scenario *Tracked worktree is clean after the archive commit* |
| no-`git add -A` rule | R9 O3–O7 | A "The tracked-state probe decides whether a deletion is staged" |

## Obligation coverage (batch 4)

Each row is one normative clause of the main-spec requirement at `8f36ddf`, or one
enumerated item inside such a clause, and the locus that now carries it. `M ¶n` is the
MODIFIED requirement's paragraph *n*; `A "…" ¶n` is an ADDED requirement's paragraph *n*;
`S:` is a retained scenario of the MODIFIED block.

### `The change directory is inside the explicit archive commit scope` (758 → 372 + 338)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | each archiver SHALL include paths under `openspec/changes/<change>/` and the dated archive directory in the explicit archive commit scope it names before mutating files, alongside the existing members of that scope | M ¶1 |
| O2a | changed files under `openspec/specs/` created or updated by delta sync | M ¶1 |
| O2b | implementation files from controller-owned archive-scope evidence that live outside the change directory | M ¶1 |
| O3 | widening the scope SHALL NOT relax the narrowness guarantee for any other path | A "Widening the archive commit scope does not relax narrowness" ¶1 |
| O4a | files that are neither under the change directory, the dated archive directory, synced `openspec/specs/` paths, nor the trusted implementation set remain out of scope | same ¶1 |
| O4b | untracked files outside the archive set SHALL remain unstaged | same ¶1, and S: "Unrelated dirty files stay out of the commit" (retained) |

### `The pre-commit staged-set inspection requires the deletion` (583 → 237 + 268)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the pre-commit inspection of `git diff --cached` SHALL verify the staged set | M ¶1 |
| O2 | in both directions: no staged path may fall outside the explicit archive set | M ¶1 |
| O3 | and, when the change directory was tracked before the move, the change-directory deletions MUST be present | M ¶1 |
| O4 | if the change directory was tracked, was moved, and its deletions are not staged, the archiver SHALL fail closed and return blocked JSON | A "A missing deletion blocks only a tracked change directory" ¶1, and S: "Missing deletion blocks the archive" (retained) |
| O5 | rather than creating the commit or reporting `status=archived` | same ¶1 |
| O6 | when the change directory was untracked before the move, absent deletions are expected | same ¶1 |
| O7 | and SHALL NOT block the archive | same ¶1 |

### `Archiver definitions stay consistent across adapters` (1089 → 457 + 463 + 193)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | every installed `opsx-archiver` worker definition SHALL carry the same change-directory staging rule | M ¶1, and S: "Every adapter archives with a clean tree" (retained) |
| O2 | so no supported surface can archive successfully while another leaves a dirty tree | M ¶1 |
| O3 | after this change the OpenCode native agent is the only installed execution archiver | M ¶1 |
| O4a | the definition `adapters/opencode/agents/opsx-archiver.md` | M ¶1 |
| O4b | its template `adapters/opencode/agent-templates/opsx-archiver.md.tmpl` | M ¶1 |
| O4c | the canonical body `core/phase-agents/archiver.md` it is rendered from | M ¶1 |
| O5 | the Claude Code, Codex CLI, plugin, and dsh archiver definitions are retired with the controller-round distribution | A "Retired archiver definitions carry no consistency obligation" ¶1 |
| O6a | `adapters/claude-code/agents/opsx-archiver.md` | same ¶1 |
| O6b | `adapters/codex-cli/agents/opsx-archiver.toml` | same ¶1 |
| O6c | `adapters/codex-cli/plugin/agents/opsx-archiver.toml` | same ¶1 |
| O6d | `plugins/opsx-controller/agents/opsx-archiver.md` | same ¶1 |
| O6e | `adapters/dsh/agents/opsx-archiver.md` | same ¶1 |
| O6f | with their templates and generator entries | same ¶1 |
| O7 | no requirement SHALL oblige a retired copy to stay consistent | same ¶1, and S: "No retired archiver definition remains to drift" (retained) |
| O8 | the retained OpenCode definition SHALL remain the single definition the others were checked against | A "The retained OpenCode definition is the single archiver definition" ¶1 |

### `An archive-only commit is not completion` (519 → 479)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the plan-level orchestrator SHALL treat an archive commit whose `implementation_paths` is zero, while accepted source remains outside `HEAD`, as not handoff-ready | M ¶1, and S: "Archive-only commit blocks continuation" (retained) |
| O2 | a genuine artifacts-only change that the orchestrator expressly scoped with no source is not this case | M ¶1 |
| O3 | the orchestrator SHALL record the archive as durable | M ¶1 |
| O4 | SHALL NOT report the change as delivered | M ¶1 |
| O5 | SHALL NOT start the next change | M ¶1, and S: "Archive-only commit blocks continuation" (retained) |
| O6 | SHALL NOT report "no open blockers" unless the operator explicitly waives continuation and that waiver is recorded | M ¶1 |

### `The dated archive directory is staged and committed with the archive commit` (770 → 231 + 297 + 247)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | every `opsx-archiver` worker, on every adapter, SHALL stage the dated archive directory `openspec/changes/archive/YYYY-MM-DD-<change>/` as part of the archive commit | M ¶1, and S: "A newly archived dated directory is committed" (retained) |
| O2 | and SHALL NOT leave it as an untracked or ignored worktree path | M ¶1 |
| O3 | the worker SHALL determine the destination's status by running `git check-ignore --no-index -q openspec/changes/archive/` before staging | A "The destination probe decides tracked status before staging" ¶1, and S: "The destination probe selects the tracked branch" (retained) |
| O4 | a non-zero exit means the destination is tracked | same ¶1 |
| O5 | the moved directory belongs in the archive commit | same ¶1 |
| O6 | and an archive that leaves it unstaged is a defect | same ¶1 |
| O7 | a directory tracked since before this requirement, because it was force-added under the previous policy, SHALL be treated exactly like any other dated archive directory | A "A force-added dated directory needs no special handling" ¶1 |
| O8a | it needs no exclude rule | same ¶1 |
| O8b | no special staging | same ¶1 |
| O8c | and no migration | same ¶1 |

### `An archive commit is required evidence of completion` (642 → 311 + 357)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the plan-level orchestrator SHALL treat an `archive(<change>):` commit that is reachable from `HEAD` as required evidence that a change was durably archived | M ¶1, and S: "Reachable archive commit satisfies the evidence gate" (retained) |
| O2 | when an archived change has no such commit, or its recorded commit is not reachable from `HEAD` | M ¶1, and S: "Tracked archive destination requires the archive commit" (retained) |
| O3 | the orchestrator SHALL fail the change rather than mark it done | M ¶1 |
| O4 | the orchestrator SHALL determine the answer from the repository's ignore state by asking git whether `openspec/changes/archive/` is covered by an ignore rule | A "The evidence gate reads the ignore state, not current tracking" ¶1 |
| O5 | independent of what happens to be tracked today | same ¶1 |
| O6 | this repository's destination is not ignored | same ¶1 |
| O7 | so the archive commit is never downgraded to a corroborating signal | same ¶1 |

### `The retained archive tree is tracked and readable from a fresh clone` (1383 → 376 + 401 + 427 + 178)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the repository SHALL track the retained archive tree | M ¶1 |
| O2a | every file present under `openspec/changes/archive/` at the time of the back-fill SHALL be committed | M ¶1, and S: "The tracked tree equals the retained tree" (retained) |
| O2b | every dated archive directory created after this requirement takes effect SHALL be committed with its archive commit | M ¶1 |
| O3 | a file that is tracked at `HEAD` is readable from a fresh clone without the working tree that archived it | M ¶1, and S: "A fresh clone reads a retained archived delta" (retained) |
| O4 | the guarantee is scoped to the tree that is retained, not to a uniform artifact set | A "The retained inventory is not a uniform artifact set" ¶1 |
| O5 | the retained inventory at `b3d8e82` is 46 dated directories | same ¶1 |
| O6a | all 46 carry `proposal.md` and `tasks.md` | same ¶1 |
| O6b | 42 carry `design.md` | same ¶1 |
| O6c | 44 carry `.openspec.yaml` | same ¶1 |
| O7 | the back-fill tracks what exists and SHALL NOT fabricate a missing artifact | same ¶1 |
| O8 | so no reader may infer that every dated directory holds every artifact type | same ¶1 |
| O9 | the 31 dated directories deleted from `HEAD` by `f44cb3a` are outside this requirement | A "Back-filled archived history is additive" ¶1 |
| O10 | they remain retrievable from `f44cb3a^` | same ¶1 |
| O11 | this requirement neither restores them nor claims they are unrecoverable | same ¶1 |
| O12 | `openspec/changes/archive/` SHALL NOT be gitignored | A "The archive tree is not gitignored and run state stays ignored" ¶1 |
| O13 | run state SHALL remain ignored | same ¶1, and S: "Run state stays out of history" (retained) |
| O14 | `.opsx-run/` and `.opsx-plan/` are ephemeral per-run and machine-local surfaces, not history | same ¶1 |
| O15 | back-filled archived history SHALL be additive | A "Back-filled archived history is additive" ¶1 |
| O16 | adding an archived change directory SHALL NOT rewrite, amend, or drop existing history | same ¶1 |
| O17 | an archive that predates this policy SHALL remain readable exactly as committed | same ¶1 |

### `The archive commit includes the change-directory deletion and the dated archive destination` (898 → 260 + 367 + 233)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | every `opsx-archiver` worker, on every adapter, SHALL stage the removal of `openspec/changes/<change>/` as part of the archive commit, when the change directory is tracked at archive time | M ¶1, and S: "Change-directory deletion is committed with the archive destination" (retained) |
| O2 | the archiver SHALL NOT leave the change-directory deletion as an unstaged worktree modification | M ¶1, and S: "Tracked worktree is clean after the archive commit" (retained) |
| O3 | the archiver SHALL determine whether the change directory is tracked by running `git ls-files -- openspec/changes/<change>` before staging | A "The tracked-state probe decides whether a deletion is staged" ¶1 |
| O4 | when that check lists no files, the change directory was never committed | same ¶1, and S: "Untracked change directory still produces the archive commit" (retained) |
| O5 | there is no deletion to stage | same ¶1 |
| O6 | and the archiver SHALL NOT run `git add -A` on that pathspec | same ¶1 |
| O7 | since it would fail with `fatal: pathspec ... did not match any files` | same ¶1 |
| O8 | the dated archive directory SHALL be staged whether or not the change directory was tracked | A "The dated destination is staged even for an untracked change directory" ¶1 |
| O9 | because the destination is tracked | same ¶1 |
| O10 | an archive therefore always has something to stage | same ¶1 |
| O11 | and no archived change may end with an empty commit | same ¶1 |

### Clauses deliberately not carried

None. Every normative clause, enumerated item, scope qualifier, and named evidence field
of the eight rewritten requirements appears in a row above with a locus inside this
change. No live sentence is deleted (D2), so there is no sibling-only relocation to
record. The compression notes in D8 list every wording change that is not a one-for-one
copy, and each carries the same obligation.

## Scenario preservation

Every `#### Scenario:` block that belongs to the eight rewritten requirements is present in
the delta file with a byte-identical body, line wrapping included (verified by task 4.2
and by the CLI's `MODIFIED` scenario-loss ERROR). Because this change rewrites every
requirement that carries a length finding, the only live scenarios absent from the delta
are the four inside the two under-limit requirements, which are not rewritten.

### `The change directory is inside the explicit archive commit scope` — 2 existing, 0 added

| Scenario | Present verbatim |
|---|---|
| Change-directory paths are in scope | yes |
| Unrelated dirty files stay out of the commit | yes |

### `The pre-commit staged-set inspection requires the deletion` — 2 existing, 0 added

| Scenario | Present verbatim |
|---|---|
| Missing deletion blocks the archive | yes |
| Extra staged path still blocks the archive | yes |

### `Archiver definitions stay consistent across adapters` — 2 existing, 2 added

| Scenario | Present verbatim |
|---|---|
| Every adapter archives with a clean tree | yes |
| No retired archiver definition remains to drift | yes |

Added, one per ADDED requirement: *No retired archiver definition regains a consistency
duty*; *A reinstated archiver definition is not a second reference*.

### `An archive-only commit is not completion` — 2 existing, 0 added

| Scenario | Present verbatim |
|---|---|
| Archive-only commit blocks continuation | yes |
| Complete archive commit permits continuation | yes |

### `The dated archive directory is staged and committed with the archive commit` — 2 existing, 2 added

| Scenario | Present verbatim |
|---|---|
| A newly archived dated directory is committed | yes |
| The destination probe selects the tracked branch | yes |

Added: *The destination status is probed before anything is staged*; *A force-added dated
directory needs no migration*.

### `An archive commit is required evidence of completion` — 2 existing, 1 added

| Scenario | Present verbatim |
|---|---|
| Tracked archive destination requires the archive commit | yes |
| Reachable archive commit satisfies the evidence gate | yes |

Added: *The evidence gate is read from the ignore rule*.

### `The retained archive tree is tracked and readable from a fresh clone` — 3 existing, 3 added

| Scenario | Present verbatim |
|---|---|
| A fresh clone reads a retained archived delta | yes |
| The tracked tree equals the retained tree | yes |
| Run state stays out of history | yes |

Added: *A dated directory without design.md is still retained*; *A deleted dated directory
is not restored by the back-fill*; *A proposed ignore rule for the archive tree is
refused*.

### `The archive commit includes the change-directory deletion and the dated archive destination` — 3 existing, 2 added

| Scenario | Present verbatim |
|---|---|
| Change-directory deletion is committed with the archive destination | yes |
| Untracked change directory still produces the archive commit | yes |
| Tracked worktree is clean after the archive commit | yes |

Added: *An untracked change directory has no pathspec to add*; *The relocation is staged
without a change-directory deletion*.

**Totals:** 22 live scenario blocks, 18 of them belonging to the eight rewritten
requirements, all 18 present and byte-identical, 0 altered, 0 absent among the rewritten
set, 12 added, 30 `#### Scenario:` blocks in the delta file. The 4 blocks absent from the
delta are the scenarios of the two under-limit requirements and are unaffected.

## Observations recorded while authoring

These are findings about the live text, not about this change. None of them is fixed here
(plan *Explicit Non-Goals*), and none requires a change to `openspec/specs/` in this
batch:

1. **The plan's five obligation names are the controller's, not the capability's.**
   `AGENTS.md` names "clean `HEAD`", "explicit non-empty implementation paths", and
   "per-path content proof" as archiver records. The live capability expresses those
   obligations as *evidence that a change was durably archived* (R7), *accepted source
   remains outside `HEAD`* (R5), *the accepted source manifest* (R3), and *a clean tracked
   tree after the archive commit* (R9's third scenario). The coverage tables map each
   group to the clauses that actually carry it; no clause was added to make the plan's
   names appear in prose.
2. **Three of the eight bodies describe a historical change in the present tense** —
   "After this change", "this change deletes", "the previous policy", "before this
   requirement takes effect". They are preserved in those forms; only A2a's verb is
   normalised (D8 compression notes), because an ADDED requirement has to be readable
   after the archived change is history.
3. **`b3d8e82`, `f44cb3a`, and `f44cb3a^` are load-bearing record identities** in R8's
   inventory paragraph. They are preserved verbatim; a reader who cannot resolve them
   should treat them as the live text's own evidence references, not as this change's.

## Series allocation (batch 4 of 12)

| # | Change | Capability | Reqs | Deltas |
|---|---|---|---|---|
| 1 | `condense-single-long-requirement-specs` (archived 2026-12-10) | 8 capabilities | 8 | 15 (measured) |
| 2 | `condense-adapter-model-configuration-specs` (archived 2026-12-10) | `adapter-model-configuration` | 6 | 22 (measured) |
| 3 | `condense-adaptive-plan-splitting-specs` (archived 2026-12-10) | `adaptive-plan-splitting` | 7 | 25 (measured) |
| **4** | **this change** `condense-archive-commit-hygiene-specs` | `archive-commit-hygiene` | 8 | **20 (measured)** |

This batch does not change the plan's remaining allocation. It rewrites every
over-length requirement of the capability, so after archive `archive-commit-hygiene`
contributes no length finding and the corpus drops from 77 to 69 across 11 capabilities.

## Authoring-time verification record

Run from the repository root at `8f36ddf`. Exit codes are as observed; nothing here is
inferred.

| Command | Result |
|---|---|
| `openspec --version` | `2.3.0`, exit `0` |
| `openspec validate archive-commit-hygiene --type spec --json` | eight `Requirement text is very long` warnings at `requirements[0]`, `[1]`, `[2]`, `[5]`, `[6]`, `[7]`, `[8]`, `[9]`; no placeholder-`Purpose` warning |
| body lengths via the CLI's extraction on the live file | `758 583 1089 519 770 642 1383 898` for the eight; `445 393` for the two under the limit; scenario counts `2 2 2 2 2 2 2 2 3 3` |
| `openspec validate --all --strict --json` | **77** requirement-length warnings, **3** placeholder-`Purpose` warnings, `18 passed, 12 failed` out of 30 items |
| `openspec validate condense-archive-commit-hygiene-specs --strict` | exit `0`, `Change 'condense-archive-commit-hygiene-specs' is valid` |
| `openspec show condense-archive-commit-hygiene-specs --json --deltas-only` | `deltaCount 20`, `{'MODIFIED': 8, 'ADDED': 12}` |
| per-body length extraction over the delta file | 20 requirements, longest 479, sum 6,492, every body ≤500, every MODIFIED body shorter than its live body |
| scenario comparison live ↔ delta | 30 scenario blocks: 18 rewritten-requirement blocks byte-identical, 12 added, 0 altered; 4 live blocks (in the two untouched requirements) not in the delta |
| modal audit live ↔ delta | live 8-requirement profile `35 SHALL / 11 SHALL NOT / 1 MUST`; delta `35 / 11 / 1`, matched requirement by requirement |
| `python3 -m unittest discover -t . -s tests` | `Ran 789 tests`, `OK`, exit `0` |
| `python3 scripts/generate-phase-agents.py --check` | exit `0`, `ok: 8 generated file(s) up to date` |

The delta semantics this design relies on (one delta per requirement; scenario loss as an
ERROR; the 10-delta advisory appearing only at archive) were measured by batch 1 in a
disposable project outside this repository and are not re-derived here.
