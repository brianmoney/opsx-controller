# Design: condense-adapter-and-installer-specs

## Context

Finding F1 of `reconcile-agent-first-documentation-and-verify-execution` records that
`openspec validate --all --strict` fails across pre-existing specs after the CLI moved
from 1.9.0 to 2.3.0, with `openspec/specs/` untouched, and defers the repair to a
follow-up series. `condense-single-long-requirement-specs` (batch 1) established the
procedure and the direct-`## Purpose`-edit pattern; `condense-adapter-model-configuration-specs`
(batch 2) refined the coverage-table form; `condense-adaptive-plan-splitting-specs`
(batch 3) refined the split discipline after review; `condense-archive-commit-hygiene-specs`
(batch 4) refined the compression record after review; `condense-authoring-contract-specs`
(batch 5) refined the multi-capability batch form. This change follows all five. It is
batch 6 of 12.

Facts established while authoring this change, at `51d1f27`, all reproduced by the
commands recorded under *Authoring-time verification record* below:

- **The CLI is 2.3.0**, the version that made requirement length a strict-mode
  failure, and the threshold is a constant, not project configuration.
- **The three capabilities carry eight of the corpus' 60 remaining length findings.**
  `openspec validate <capability> --type spec --json` reports
  `Requirement text is very long` at `codex-cli-adapter` `requirements[0]` and `[1]`;
  `shared-orchestrator-installation` `requirements[0]`, `[1]`, `[2]`, `[3]`; and
  `universal-installer` `requirements[0]` and `[2]`. None of the three reports a
  placeholder `Purpose`.
- **The one under-limit requirement the batch does not touch:**
  `universal-installer[1]` *Universal installer preserves existing adapter
  installers* (281 characters, one scenario).
- **The eight over-length bodies, measured with the validator's own extraction:**
  `2181 634` (codex), `1941 2198 916 5536` (shared), `1437 1309` (universal) —
  16,152 characters in total, 1.27× to 11.07× the limit.
- **"Requirement text" is the prose before the first header inside the requirement.**
  It is the newline-joined, individually stripped, non-empty body lines, with
  `**Metadata**:`-style lines dropped when other body text remains, and **each line
  break counts as one character**. Moving detail into a scenario lowers the measured
  length; re-wrapping does not. Every length in this document is that extraction's
  answer, not a count of the unwrapped prose.
- **A delta is one requirement, not one capability section** (batch 1, measured), so
  this change's delta count is its MODIFIED+ADDED requirement count: 43.
- **A MODIFIED block that drops a scenario the main spec still has is an ERROR**, and
  a MODIFIED body over 500 characters is only warned about when it is *longer* than
  the live body. Neither check would catch a 460-character body that lost a clause, so
  this change measures both properties itself.
- **The corpus baseline at `51d1f27`, before this change's directory existed:**
  `openspec validate --all --strict --json` reported **60** requirement-length
  findings across **8** capabilities and **2** placeholder-`Purpose` findings, `22
  passed` and `8 failed` out of 29 items. With this change's directory present the
  same command reports `60 2 22 8 30`: the new item passes.
- **Scenario inventory:** 47 `#### Scenario:` blocks across the three capabilities —
  11 in `codex-cli-adapter`, 25 in `shared-orchestrator-installation`, 11 in
  `universal-installer`. The eight rewritten requirements hold 46 of them (11 + 25 +
  10); all 46 stay in their MODIFIED block. The other 1 belongs to the untouched
  requirement.
- **Size shape:** 16,152 live characters become 15,311 delta characters across 43
  bodies (356.1 per body, longest 496). The 841-character net reduction is measured
  under the CLI's own extraction, which counts line breaks, so it is not a
  character-for-character compression claim: the split added 35 bodies and their
  restated framing, and the wording deletions listed in D8 are what paid for it.
- **The named paths this change writes about exist at `51d1f27`:**
  `core/plan-authoring.md`, `scripts/generate-phase-agents.py`,
  `scripts/opsx-validate`, and `install.sh` are all present regular files, so the
  clauses that name them are not stale references.

Overlap with `adopt-openspec-2-compatibility`: the operator ruled on 2026-12-10 that
this series supersedes that change's spec-rewrite tasks 5.1–5.22 in full, and that
this series archives first. That change is another owner's untracked work; nothing
here edits it, and this batch's MODIFIED blocks are written against the live text at
`51d1f27`.

## Goals / Non-Goals

**Goals:**

- Make all eight over-length requirement bodies of the three capabilities readable to
  2.3.0 at ≤500 characters each, with no obligation, enumerated item, named path,
  scope qualifier, or scenario name lost.
- Prove clause by clause that every install-mode rule, every model-resolution rule,
  every retained-inventory item, both attribution tiers, the `--verify` contract, and
  the inherited exact-path exception survive intact.
- Leave the corpus strictly monotone: after this change archives, the three
  capabilities contribute zero length findings and no other capability changes.

**Non-Goals:**

- Turning `openspec validate --all --strict` green. That is the series exit condition,
  reachable only after the last batch.
- Changing installed surfaces, attribution tiers, or any installer script. The one
  under-limit requirement is not touched at all.
- Re-litigating what the requirements say. Where a clause is verbose but sound, it is
  preserved rather than clarified (D1, D8).
- Repairing the matters noticed while reading (recorded under *Observations*): the
  `dsh` overlap being described twice in one body, and the live text's unexplained
  claim that tightening the legacy cleanup would amend archived pinned tests. Neither
  is repaired here; a repair would be a semantic change, and the plan forbids one.

## Decisions

### D1. Condense first; split only at a behaviour boundary

Per requirement, in this order (the plan's Rewrite Discipline rules 1 and 2):

1. **Condense.** Rewrite to ≤500 characters by deleting restatement, duplicated
   rationale, and words that carry no obligation. No enumerated obligation is demoted
   into a scenario except the one case rule 1 permits — a list whose every member a
   retained or new scenario already names (D2, row A-s3e).
2. **Split.** If the condensed form still exceeds 500 characters because it states two
   or more independent behaviours, split at the behaviour boundary: the MODIFIED
   requirement keeps its original name, its first behaviour, and **all** of its
   existing scenarios (the CLI forbids otherwise); each additional behaviour becomes
   an ADDED requirement with its own name and one new scenario.

Condensation alone sufficed for **none** of the eight. At 634 characters the smallest
body still cannot lose a third of its text without dropping either the manifest field
list or the authoring-only bundle rule; at 5,536 the largest states a dozen
behaviours. The boundaries chosen, and why each is a behaviour rather than a
paragraph:

| Requirement | Behaviour kept in MODIFIED | Behaviours split out |
|---|---|---|
| *Install script* | the script and its three modes, the modifiers' existence, the `--project` ignore rule, the usage failure | the `--plugin` bundle construction; the no-write modifier contract; the retained inventory and its prohibitions; the attribution-only removal of a retired artifact; what the installed skill reads and states; the validator self-check |
| *Plugin manifest for marketplace distribution* | the manifest path, its required keys, the no-`opsx-drive` prohibition | the authoring-only declared bundle surface |
| *Installations resolve model configuration without the deterministic runner* | resolution through the non-runner entry point, before any write, with no runner on `PATH` | seeding a new file and honouring an existing one; the unresolved-role abort; the unreadable-file abort and the fail-closed tree; non-blocking validation findings |
| *Each shared-payload adapter install deploys exactly the declared retained inventory* | the bound installers and the validator pair's four placements | the two document artifacts; the forbidden retired artifacts; the lookup contract; the `dsh` exception; cross-installer identity |
| *Shared payload installation is idempotent and verifiable* | repeated-install idempotence | what verification reports and its exit status; what verification identifies and smoke-tests |
| *Retired installed copies are removed only by attribution and a source-absent copy is kept* | the two-tier gate and tier 1's render comparison | rendered-bytes comparison; tier 2's marker; source-absent inventory; tier-2-only attribution; no path-alone attribution; the directory rule; the non-OPSX deletion floor; verification's two verdicts; the legacy exception and its prohibitions; the exact legacy lines; verification at a legacy exact path |
| *Universal installer supports selection and verification flags* | the four flag semantics, `--only`, and the dry-run preview | the `--verify` assertions; the source-absent paths that verify without failing |
| *Universal installer deploys every adapter and the retained shared payload* | the root `install.sh`, its equivalence to the adapter installers, and the fixed adapter set | the shared-payload mechanism and identical layout; the `dsh` subtree; the retired-artifact prohibitions |

Three properties of the splits matter and are checked in the coverage tables:

- **No compound obligation is fragmented.** "X only when C" forms stay whole: the
  attribution gate keeps its two tiers and the evaluated-in-order qualifier; tier 2
  keeps its "tier 1 did not attribute" trigger; the directory rule keeps its
  every-file-attributed condition with its no-other-file condition; the no-write
  verification keeps its "performs no write" clause attached to the assertions it
  governs.
- **Each named path stays with the duty it serves.** The six global/project validator
  placements stay together in one body because the lookup contract compares exactly
  those two; the marker comment stays with its three permitted placements; the legacy
  shell lines stay in one block body because the prohibition on adding a condition
  refers to those exact lines.
- **Every ADDED requirement is readable on its own.** No added body leans on an
  antecedent that exists only in a sibling: the `dsh` body names `dsh` and
  `dsh-adapter`; the tier bodies name "Tier 1" and "Tier 2" as their own subjects; the
  payload-documents body repeats the bound installer list rather than saying "the same
  installs"; the parity body names the four installers. Batches 3 and 4 were each
  flagged for the antecedent failure, and task 5.5 re-checks it.

### D2. What is deleted, and what is not

Every normative clause of the eight rewritten requirements has a row in one of the
three coverage tables below. What the rewrites delete is confined to:

- **Restatement.** `shared-orchestrator-installation` requirement 1's closing
  paragraph `The two requirements do not overlap: this one binds the three adapters
  that install the shared payload plus the universal installer, and `dsh-adapter`
  binds the authoring-only adapter` restates the scope sentence of the MODIFIED body
  and the `dsh` exception's own first clause; it is deleted once (row O15 of that
  requirement).
- **Duplicated rationale.** Four clauses that explain rather than oblige:
  `Tier 1 SHALL compare rendered bytes … because an installed generated agent is a
  rendered file` keeps its obligation and loses no wording; the clauses actually
  removed are `because that is the removal the install failed to perform` and `since
  the requirement forbids the installer from removing it` (verification's two
  verdicts), and `Tightening them would require amending the archived changes' pinned
  tests — … — which is a separate decision outside this change` (the legacy
  exception). The obligation each explains is carried whole: the non-zero verdict by
  A-s3h ¶1's first sentence, the no-removal rule by A-s3j ¶1, and the no-tightening
  rule by A-s3i ¶1.
- **One illustrative list whose members scenarios carry.** `shared-orchestrator-
  installation` requirement 3's four examples of a file that matches no tier — `a
  stale legacy executable, a locally modified legacy copy, a foreign file at a
  retired path, and a rendered copy whose model or variant environment has changed
  since the install` — is deleted from A-s3e ¶1 and carried by four scenarios: the
  retained *A source-deleted retired executable is reported and kept*, the retained
  *A locally modified legacy copy is reported and kept*, the new *A foreign file at a
  retired path is kept*, and the new *An agent rendered under another variant
  environment is not tier 1*. This is the one place rule 1's "move an instance list
  into a scenario only when that scenario already carries it" is used, and each
  member is named by a scenario title in that list.
- **Two structural labels.** `**A retired path whose producing source this change
  deletes is source-absent.**` and `**Recorded exception — the inherited legacy
  exact-path cleanup.**` are bold lead-ins, not clauses; the first becomes the opening
  clause of A-s3c ¶1, the second is dropped and its content is the MODIFIED-block
  subject of A-s3i and A-s3k.
- **Two count labels.** `four modes` (codex) and `exactly two further`-style counts are
  replaced by the enumerated names they counted; every member survives, and no scan
  for "four modes" is possible in a body that enumerates its modes.

What is deliberately **not** deleted:

- `Each shared-payload adapter install …`'s `and nothing else from the OPSX retained
  inventory` — it moves to A-s1a ¶1 as `and no other artifact from the OPSX retained
  inventory`, because `exactly` alone does not forbid a fifth artifact.
- `This table is attribution-only; the install path resolves the retained roles alone`
  — kept as `The tier table is attribution-only; the install path resolves the
  retained roles alone`, because deleting it would let the attribution render read as
  a licence to resolve roles the install does not need.
- `This is the one place the "never delete a file the installer cannot attribute to
  OPSX" floor is met by inherited precedent instead of new content checking, and it is
  recorded as such` — the recorded-exception claim the plan's Scope line names.
- `because the installers are forbidden to remove it` — kept in the universal
  `--verify` body, because without it the "reported without failing" rule reads as an
  arbitrary exception.

### D3. Normative force is preserved by construction, and proved clause by clause

Every rewritten requirement:

- contains `SHALL` or `MUST` in its body (checked by the hygiene gate);
- keeps at least one `#### Scenario:` block (checked by the CLI as
  `REQUIREMENT_NO_SCENARIOS`);
- keeps every existing scenario with a byte-identical body (checked by the CLI as an
  ERROR on MODIFIED blocks, and independently by task 5.2);
- loses no obligation: every `SHALL`/`SHALL NOT`/`MUST` clause, every enumerated item
  inside one, and every named path of the original appears either in the rewritten
  prose or in a named sibling delta of this change.

**How a reviewer proves "no obligation lost", requirement by requirement:**

1. Read the original in `git show 51d1f27:openspec/specs/<capability>/spec.md` and
   number its normative clauses `O1…On`, where an enumerated item inside one clause is
   its own id (`O2a`, `O2b`, …).
2. Read the coverage table for that capability below. Each row names one id, the
   original wording it abbreviates, and the locus that now carries it (`M ¶2`,
   `A-s3b ¶1`, `S: …`).
3. For each row, check the locus actually carries that obligation. A row whose locus
   is a scenario must have the obligation in a `THEN`/`AND` step, not in the
   scenario's prose framing.
4. Run the obligation-token loops in `tasks.md` § 5.3: they assert, mechanically, that
   a distinctive phrase from each original clause group survives somewhere in the
   delta files. They are a sample and cannot prove *meaning*; they prove that no
   clause group vanished silently, which is the failure mode a reader misses. The
   coverage tables, not the token lists, are the authority.
5. Check the modal audit and the conversion record (D7): each capability's delta must
   reproduce the live modal profile of the requirements it replaces, and every
   difference must be one of the enumerated conversions or distributive restatements.
6. A clause with no row is a blocking review finding. A row that points at a locus
   which does not carry the clause is the same finding.

### D4. Eight requirements, 43 deltas, and why that is not overfill

The one-change budget is **at most 10 rewritten requirements**. This change rewrites
eight — every over-length requirement of the three capabilities — and authors 35
additional requirements, for 43 deltas: 9 in `codex-cli-adapter` (2 MODIFIED + 7
ADDED), 27 in `shared-orchestrator-installation` (4 + 23), 7 in `universal-installer`
(2 + 5).

The budget that matters is the rewritten-requirement count (8 ≤ 10) and the
reviewability of the result; delta count is measured and reported, not used as the
budget. The arity is a property of the text, not a target:

- The eight live bodies total **16,152 characters**, the largest live total of any
  batch in this series (batch 2: 9,129; batch 3: 8,869; batch 4: 6,642; batch 5:
  8,602).
- The four archived batches that preceded this one authored their delta sets at
  **332** (batch 4), **355** (batch 3), **391** (batch 5) and **415** (batch 2) live
  characters per body. At that established density 16,152 characters land between 38.9
  and 48.7 bodies.
- This change authors 43 bodies averaging **356.1** characters — between batches 3
  and 4. A lower count is not available: `Retired installed copies are removed only by
  attribution and a source-absent copy is kept` alone is 5,536 characters, i.e. at
  least twelve bodies at 500 characters before any condensation, and it has thirteen.

Where a body could have been split further, it was not: `The legacy exact-path cleanup
adds no condition, wrapper, or ship line` keeps the prohibition on a condition, the
prohibition on a new `opsx-ship` line, the unconditional-before-attribution rule, the
reason the sources are gone, and the not-a-third-tier status in one 490-character
body, because each qualifies the same line of code. `The installed validator pair
satisfies the entry point's lookup contract` keeps all three lookup locations and the
no-checkout consequence in one 307-character body for the same reason.

### D4a. Over-fragmentation review of the 35 ADDED requirements

Every ADDED requirement was re-tested against rule 2 and this batch's calibration:
would folding it back into a same-requirement sibling leave a body ≤500, and would the
join state one behaviour? Measured with the final bodies:

- **No fold into a MODIFIED sibling is possible.** The eight MODIFIED bodies are 496,
  359, 487, 496, 240, 483, 413 and 375; the smallest ADDED body is 154, so the closest
  candidate is `Shared payload installation is idempotent and verifiable` (240) plus its
  verification sibling (283) = 523, which still exceeds 500.
- **Every same-requirement ADDED pair that fits is two behaviours.** In
  `Install script`: 154+242=396, 154+244=398, 242+244=486 — an attribution rule beside a
  no-write modifier contract, and a `--plugin` bundle construction beside the same
  contract. In `Each shared-payload adapter install …`: 306+188=494 (forbidden artifacts
  beside cross-installer identity) and 307+188=495 (lookup contract beside identity). In
  `Retired installed copies …`: 210+215=425 (the directory rule beside legacy-path
  verification).
- **Every other pair exceeds 500:** shared R0 388+416=804, shared R2 283+391=674,
  universal R2 201+387=588, codex R1 359+291=650, shared R3 314+215=529.

Result: **0 folded, 35 kept, 43 deltas**. Each ADDED body states one behaviour the
live requirement stated separately, and no fold is available that both fits 500
characters and avoids joining unrelated behaviours. The per-item adjudication (35 rows)
is carried in this change's task 5.6 and in the authoring report.

### D5. The 10-delta advisory is recorded, not used as the budget

`MAX_DELTAS_PER_CHANGE = 10` lives in `ChangeSchema`, which `openspec validate` never
constructs, so `openspec validate <slug> --strict` does not mention it. `openspec
archive` does, and will print `Proposal warnings in proposal.md (non-blocking): ⚠
Consider splitting changes with more than 10 deltas`. Batches 1–5 recorded the same
advisory with the reasoning this change inherits: a delta is one requirement, so a
split adds a delta that is not a new review unit, and the unit a reviewer inspects is
the requirement. The archiver records the warning once, with this decision as its
disposition, as an accepted advisory and not as a finding.

### D6. No placeholder `Purpose` repair is needed

All three capabilities open with a written `## Purpose`; `openspec validate
<capability> --type spec --json` reports no `Purpose section is still a placeholder`
for any of them. Unlike batches 1 and 5, this batch therefore makes **no direct
main-spec edit**: its authored set is exactly seven files under
`openspec/changes/condense-adapter-and-installer-specs/`, and at archive three
`openspec/specs/` files change through delta sync and nothing else.

### D7. Modal force: three recorded conversions, no re-anchoring

Strict validation requires `SHALL` or `MUST` in every requirement body. Every live
clause was already modal except four indicative sentences, and three of those four
land in split-off ADDED requirements, where the plan permits an indicative-to-`SHALL`
conversion forced by strict validation if the change records it. The record:

| # | Locus | Live (indicative) | Delta (modal) | Why it is the same obligation |
|---|---|---|---|---|
| 1 | A-c0a ¶1 | `--plugin`: removes … then creates a plugin bundle directory structure with … | The `--plugin` mode SHALL remove … then create … | same subject (`--plugin` mode), same removal, same creation; strict validation forces the modal in an ADDED body |
| 2 | A-c0b ¶1 | `--verify` and `--dry-run` modifiers … the first asserts …, the second reports … and writes nothing | The `--verify` and `--dry-run` modifiers of the install script SHALL write nothing: … | same subject (both modifiers), same two acts, same no-write rule |
| 3 | A-s1d ¶1 | A dsh install therefore deploys neither the `plan_validator.py` module nor the `opsx-validate` entry point, and installs no executable at all | A dsh install therefore SHALL NOT deploy a worker shim, a role agent file, the `plan_validator.py` module, the `opsx-validate` entry point, or any executable at all | same subject, same prohibition; the two live negatives and the `no worker shim, no role agent file` phrase are merged into one prohibition list |
| 4 | A-s3b ¶1 | Tier 2: … the file carries the phase-agent generator's marker comment | Tier 2 SHALL attribute the file tier 1 did not, when the file carries … | same subject (tier 2), same trigger, same attribution act already imposed by M ¶1 |
| 5 | A-u2b ¶1 | a universal install's dsh subtree carries those two documents and no executable and no validator module | a universal install's dsh subtree SHALL carry those two documents and no executable and no validator module | same subject, same contents, same absence |

Rows 1–5 are the only modal conversions. Three further count changes are distributive
restatements, not conversions — the same predicate stated once per body after an
enumeration was split between bodies:

- `Install script`'s live `It SHALL state that Codex plan-run is unsupported, direct
  per-change … work to upstream OpenSpec, and direct its structural self-check at …`
  is one `SHALL` over three verbs; A-c0e ¶1 and A-c0f ¶1 each restate it with their own
  verb and the same subject.
- `Each shared-payload adapter install …`'s live `SHALL deploy exactly the retained
  shared payload` covers four artifacts; M-s1 ¶1 and A-s1a ¶1 each restate that
  predicate because the artifacts sit in two bodies.
- `Universal installer deploys every adapter …`'s live `A clean install into an empty
  scope SHALL produce none of them` moves to A-u2c ¶1, which is where a clean install's
  absence is the subject.

No live `SHALL` was moved onto a different predicate. Two counterfactual moves were
considered and rejected: making A-s3e carry the deleted four-class list under a new
`SHALL` (that would have created an obligation the live text does not state, and the
scenarios already carry the list), and folding the legacy block's lines into a prose
paraphrase under a new `SHALL` (that would have re-anchored the `SHALL remain exactly
as the earlier changes left it` predicate onto a paraphrase of the lines instead of the
lines).

### D8. Residual risk: a rewrite can change meaning, and the diff is reviewed for it

The irreducible risk is that condensed prose says something subtly different: a
`SHALL NOT` becomes a `SHALL`, an "or" list becomes "and", a scope qualifier (`at
global scope and at project scope`, `for a source-absent path`, `before attribution is
consulted`, `only when it attributes that file`) disappears, or an ambiguous clause is
silently clarified.

Controls, in order:

1. **Verbatim preservation of names and paths.** Every requirement name, scenario name,
   scenario body, backticked path, backticked command, exit behaviour, and named field
   is preserved. No existing name is edited.
2. **No new obligation, no polarity flip, no re-anchoring** (D7).
3. **Modal audit, per capability and per requirement.** The counts are `SHALL`
   occurrences (including `SHALL NOT`), the `SHALL NOT` subset, `MUST` occurrences
   (including `MUST NOT`), the `MUST NOT` subset, and `MAY`:

   | Capability | Live rewritten | Delta | Untouched live | Post-archive capability |
   |---|---|---|---|---|
   | `codex-cli-adapter` | 12 / 3 / 0 / 0 / 0 | 15 / 3 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 15 / 3 / 0 / 0 / 0 |
   | `shared-orchestrator-installation` | 47 / 13 / 0 / 0 / 0 | 50 / 14 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 50 / 14 / 0 / 0 / 0 |
   | `universal-installer` | 18 / 3 / 0 / 0 / 0 | 18 / 2 / 0 / 0 / 0 | 4 / 2 / 0 / 0 / 0 | 22 / 4 / 0 / 0 / 0 |
   | **Total** | **77 / 19 / 0 / 0 / 0** | **83 / 19 / 0 / 0 / 0** | **4 / 2 / 0 / 0 / 0** | **87 / 21 / 0 / 0 / 0** |

   Every difference is enumerated, and none is a lost prohibition:
   `codex-cli-adapter` gains 3 `SHALL` (conversions 1 and 2, plus the `It SHALL state …
   and direct` distributive restatement); `shared-orchestrator-installation` gains 3
   `SHALL` and 1 `SHALL NOT` (conversions 3 and 4, plus the payload-deploy distributive
   restatement); `universal-installer` loses 1 `SHALL` and 1 `SHALL NOT` and gains 2
   `SHALL`: the elliptical merge `SHALL NOT report them as a failed removal or delete
   them` replaces two prohibitions over the same object (A-u0b ¶1), the relocated
   clean-install clause (+1, D7), and conversion 5 (+1). `MUST` and `MAY` are zero
   across the batch in both directions.
4. **Enumeration audit.** The five retained Codex artifacts, the seven forbidden Codex
   installs, the five plugin-manifest keys and four `interface` keys, the four model
   roles and their seeding, the four retained shared-payload artifacts with six
   install placements, the five forbidden runtime artifacts, the three lookup
   locations, the two attribution tiers with the marker's three placements, the six
   source-absent executables, the four source-absent source groups, the four non-OPSX
   deletion classes, the four legacy shell names lists, and the four universal flags
   are each matched one for one against the original in the coverage tables and the
   retained-path inventory.
5. **Scenario-name and scenario-body diff.** The CLI enforces the name invariant; task
   5.2 additionally asserts every preserved body is byte-identical, line wrapping
   included.
6. **`git diff` shape after archive.** Exactly three files under `openspec/specs/`,
   with the `### Requirement:` header of the one untouched requirement unchanged, the
   35 deliberate `## ADDED` blocks added, and the eight rewritten bodies replaced.

A rewrite that cannot pass 1–6 is reverted to a further split rather than argued
through.

**Compression notes** — every wording change in this change that deletes, merges,
reorders, or re-subjects a clause. A row whose delta column is empty records a
*deletion* and names the coverage row that carries the obligation the deleted fragment
explained; every other row carries the same obligation as the live wording:

| Locus | Live wording | Delta wording | Why the obligation is unchanged |
|---|---|---|---|
| M-c0 ¶1 | `supporting four modes:` + four bullets | `supporting `--global`, `--project <path>`, and `--plugin`, with `--verify` and `--dry-run` modifiers` | the four bullet-modes are enumerated instead of counted; every member present (row O1) |
| M-c0 ¶1 | `copies the retained Codex artifacts to the global Codex locations` / `to the project Codex locations` | `before copying the retained artifacts to that scope's Codex locations` | one predicate over two already-named scopes; no artifact class dropped (rows O3, O5) |
| A-c0a ¶1 | `removes any stale `opsx-drive` skill from a regenerated plugin bundle, then creates` | `SHALL remove … then create` | conversion 1 (D7) |
| A-c0b ¶1 | `the first asserts … the second reports … and writes nothing` | `The `--verify` and `--dry-run` modifiers … SHALL write nothing: …` | conversion 2 (D7); the ordinals are replaced by the names they referred to |
| A-c0c ¶1 | `The retained Codex installed inventory SHALL be exactly: the authoring `opsx-plan` skill, …` | same wording, re-wrapped | verbatim |
| A-c0e ¶1 | `It SHALL state that Codex plan-run is unsupported, direct … , and direct its structural self-check at …` | `It SHALL state … and direct …` here, `SHALL direct its structural self-check` in A-c0f ¶1 | distributive restatement (D7); same subject, one verb each |
| M-c1 ¶1 | `with:` + three bullets (`name`, `skills`, `interface`) | one sentence with the same eleven names | enumerated members preserved; no field dropped (rows O3–O5) |
| M-s0 ¶1 | `Every global adapter installer, every project adapter installer, and the universal installer SHALL resolve …` | same wording | verbatim |
| A-s0b ¶1 | `and SHALL leave the existing configuration file unchanged` | `and the existing configuration file SHALL remain unchanged` | passive re-subject, same predicate and object |
| A-s0c ¶1 | `SHALL leave both the configuration file and the install destination tree unchanged` | `both the configuration file and the install destination tree SHALL remain unchanged` | same predicate, same two objects |
| M-s1 ¶1 | `SHALL deploy exactly the retained shared payload and nothing else from the OPSX retained inventory:` | `SHALL deploy exactly the retained shared payload:` here; `and no other artifact from the OPSX retained inventory` in A-s1a ¶1 | the qualifier moves to the body that completes the payload; no artifact class is left unbounded |
| M-s1 ¶1 | `at global scope` / `at project scope` | `globally` / `in a project` | same two scopes |
| A-s1a ¶1 | `described by the model-configuration requirement below` | `this capability's model-configuration requirement describes` | `below` is resolved to the owning capability; same requirement |
| A-s1c ¶1 | `These two validator placements SHALL satisfy` | `The validator module and entry point placements SHALL satisfy` | antecedent resolved to self-contained subject |
| A-s1d ¶1 | `and `dsh-adapter` owns the other half of this rule` | `and `dsh-adapter` owns that half of the rule` | same ownership claim, same referent |
| A-s1d ¶1 | `— no worker shim, no role agent file. A dsh install therefore deploys neither … nor …, and installs no executable at all` | `A dsh install therefore SHALL NOT deploy a worker shim, a role agent file, the `plan_validator.py` module, the `opsx-validate` entry point, or any executable at all` | conversion 3 (D7); both negatives and both examples preserved |
| A-s1d ¶1 | `The two requirements do not overlap: this one binds the three adapters that install the shared payload plus the universal installer, and `dsh-adapter` binds the authoring-only adapter.` | — | *deleted restatement*: M-s1 ¶1 names the bound installers and A-s1d ¶1's first clause names `dsh-adapter` (coverage row O15) |
| M-s3 ¶1 | `1. **Re-rendered source comparison.** The repository source …` | `Tier 1 is a re-rendered source comparison: the repository source …` | bullet label becomes the tier's own name; the tier-1 content is unchanged |
| M-s3 ¶1 | `… so the compared form is the installed form.` (tier 1) | moved to A-s3a ¶1 | same tier-1 predicate, restated once in the body that argues rendered bytes |
| A-s3a ¶1 | `This table is attribution-only` | `The tier table is attribution-only` | antecedent resolved; same table |
| A-s3b ¶1 | `2. **Generated marker.** Tier 1 did not attribute the file, and the file carries …` | `Tier 2 SHALL attribute the file tier 1 did not, when the file carries …` | conversion 4 (D7); same trigger, same attribution act |
| A-s3c ¶1 | `**A retired path whose producing source this change deletes is source-absent.** The retired executables (…)` | `A retired path whose producing source this change deletes is source-absent: the executables (…)` | bold lead-in becomes the opening clause; the list is unchanged |
| A-s3e ¶1 | `It SHALL NOT be deleted by path name alone` | `A retired file SHALL NOT be deleted by path name alone` | antecedent resolved to the subject the row already names |
| A-s3e ¶1 | `covering a stale legacy executable, a locally modified legacy copy, a foreign file at a retired path, and a rendered copy whose model or variant environment has changed since the install` | — | *deleted illustrative list*: each member is named by a scenario (D2): *A source-deleted retired executable is reported and kept*, *A locally modified legacy copy is reported and kept*, *A foreign file at a retired path is kept*, *An agent rendered under another variant environment is not tier 1* |
| A-s3h ¶1 | `Verification SHALL exit non-zero for a retired artifact that is present and attributable, because that is the removal the install failed to perform.` | `Verification SHALL exit non-zero for a retired artifact that is present and attributable, and SHALL report an unattributed file at a retired path without treating it as a failure.` | *deleted rationale*: the verdict is unchanged; the clause explained it |
| A-s3h ¶1 | `without treating it as a failure, since the requirement forbids the installer from removing it` | `without treating it as a failure` | *deleted rationale*: the prohibition it points at is A-s3j ¶1 |
| A-s3i ¶1 | `SHALL remain exactly as the earlier changes that introduced it left it, and this change SHALL NOT tighten or loosen it:` | `SHALL NOT be tightened or loosened` here, `SHALL remain exactly as the earlier changes that introduced it left it:` in A-s3k ¶1 | the two modal clauses split onto their own bodies, one predicate each; no modal moved |
| A-s3i ¶1 | `**Recorded exception — the inherited legacy exact-path cleanup.**` | — | *deleted structural label*: the exception is the subject of A-s3i and A-s3k, which name it |
| A-s3j ¶1 | `Tightening them would require amending the archived changes' pinned tests — the installer test that writes arbitrary stale content at the ship agent and command paths and asserts their removal, and the retired-ship-surface suite — which is a separate decision outside this change.` | — | *deleted rationale*: the obligation it justifies is A-s3i ¶1's no-tightening rule; the two test identities are recorded here because they are the only live mention of them |
| A-s3l ¶1 | `as a retired artifact that is present and attributable, and exit non-zero for it` | `… and SHALL exit non-zero for it` | explicit modal on the same predicate |
| M-u0 ¶1 | `--dry-run` SHALL be a preview mode …` (last paragraph) | same clause in the MODIFIED body | moved within one requirement, no split |
| A-u0b ¶1 | `it SHALL NOT report them as a failed removal, and it SHALL NOT delete them` | `and SHALL NOT report them as a failed removal or delete them` | elliptical merge of two prohibitions over the same object; neither is weakened (D8.3) |
| A-u0b ¶1 | `A clean install into an empty scope SHALL produce none of them.` | same clause in A-u2c ¶1 | relocated to the body that forbids the artifacts; same subject over the same list |
| M-u2 ¶1 | `Running the universal installer SHALL have the same effect as …` | `and running it SHALL have the same effect as …` | pronoun subject, same predicate (D7 distributive row 3) |
| A-u2b ¶1 | `so a universal install's dsh subtree carries` | `so a universal install's dsh subtree SHALL carry` | conversion 5 (D7) |

Clauses copied from the live text with no wording change at all — `M-c0`'s usage
sentence, `A-c0c`'s retained inventory and prohibition, `A-c0d`'s attribution rule,
`A-c0e`/`A-c0f`'s skill duties, `M-c1`'s keys, `A-c1`'s bundle rule, `M-s0`'s whole
body, `A-s0a`'s seeding and identity rules, `A-s0b`/`A-s0c`'s aborts, `A-s0d`'s
finding rule, `M-s1`'s placements, `A-s1b`'s forbidden list, `A-s1e`'s parity rule,
`M-s2`'s idempotence rule, `A-s2a`/`A-s2b`'s verification clauses, `M-s3`'s tier-1
render and substitution, `A-s3c`'s source-absent inventory, `A-s3d`'s tier-2-only
rule, `A-s3f`'s directory rule, `A-s3g`'s deletion floor and visited-paths rule,
`A-s3k`'s code block, `M-u0`'s flag list, `A-u0a`'s assertions, `M-u2`'s adapter set,
`A-u2a`'s mechanism rule, and `A-u2c`'s prohibition list — appear in the tables above
only where a clause moved between requirements. The code block in A-s3k is
byte-identical to the live block (369 bytes, compared in task 5.6).

### D9. Completion and claim discipline

This change may claim exactly four things when implemented: its own `openspec validate
<slug> --strict` is `0`; every rewritten requirement is ≤500 characters by the
validator's own extraction and shorter than the body it replaces; the scenario set is
preserved byte-identically, with 35 additions; and the Python suite plus the
phase-agent drift check still pass.

It may **not** claim `openspec validate --all --strict` green. That is the series exit
condition, and it stays red until the last batch lands. This change also does not claim
that the three capabilities validate strictly *before* archive: their eight over-length
bodies are still live until the deltas merge, so the pre-archive check is scoped to this
change's own validity, the deltas' measured lengths, and the corpus reading; the
post-archive strict pass for the three capabilities is carried as an unchecked task
(`tasks.md` 9.1) with the archiver as its owner.

## Batch 6 dispositions

Lengths are the validator's extraction. "Existing scenarios" counts the scenarios
inside that requirement in the live spec; all of them stay in the MODIFIED block.

| Capability | Requirement | Idx | Live | Disposition | New bodies | Deltas | Existing scenarios kept + new |
|---|---|---|---|---|---|---|---|
| codex | `Install script` | 0 | 2181 | split, 6 out | 496 + 244 + 242 + 442 + 154 + 311 + 274 | 7 | 9 + 6 |
| codex | `Plugin manifest for marketplace distribution` | 1 | 634 | split, 1 out | 359 + 291 | 2 | 2 + 1 |
| shared | `Installations resolve model configuration without the deterministic runner` | 0 | 1941 | split, 4 out | 487 + 420 + 388 + 416 + 231 | 5 | 7 + 4 |
| shared | `Each shared-payload adapter install deploys exactly the declared retained inventory` | 1 | 2198 | split, 5 out | 496 + 429 + 306 + 307 + 373 + 188 | 6 | 5 + 5 |
| shared | `Shared payload installation is idempotent and verifiable` | 2 | 916 | split, 2 out | 240 + 283 + 391 | 3 | 4 + 2 |
| shared | `Retired installed copies are removed only by attribution and a source-absent copy is kept` | 3 | 5536 | split, 12 out | 483 + 359 + 314 + 487 + 373 + 359 + 210 + 370 + 421 + 320 + 490 + 476 + 215 | 13 | 9 + 12 |
| universal | `Universal installer supports selection and verification flags` | 0 | 1437 | split, 2 out | 413 + 440 + 456 | 3 | 5 + 2 |
| universal | `Universal installer deploys every adapter and the retained shared payload` | 2 | 1309 | split, 3 out | 375 + 394 + 201 + 387 | 4 | 5 + 3 |
| **Total** | **8 requirements** | | **16,152** | 0 condense, 8 split | **43 bodies, longest 496, 15,311 characters, 356.1 per body** | **43** | **46 kept + 35 new** |

Post-archive requirement counts, derived from the live counts:

- `codex-cli-adapter`: 2 live − 2 replaced + 2 MODIFIED + 7 ADDED = **9**.
- `shared-orchestrator-installation`: 4 − 4 + 4 + 23 = **27**.
- `universal-installer`: 3 live − 2 replaced + 2 MODIFIED + 5 ADDED = **8**, including
  the untouched requirement at index 1.

The corpus requirement count rises by 35, because MODIFIED blocks restate requirements
that already exist and ADDED blocks are the only new names.

## The five obligation groups the plan names

The plan's Scope line names five groups the coverage tables must map: the
authoring-only boundary, the retained inventory, the two attribution tiers, the
`--verify` contract, and the inherited exact-path exception. The plan's names are the
controller's, not the capabilities' own wording, so each row also names the live
clauses that carry the concept.

| Group | Rows | Where the rule now lives |
|---|---|---|
| authoring-only boundary | codex O13–O21, O24–O31; shared O11–O14; universal O8–O9 | A-c0c ¶1, A-c0e ¶1, A-c0f ¶1, A-s1d ¶1, A-u2b ¶1 |
| retained inventory | codex O13–O21; shared O1–O8, O16–O20; universal O10–O17 | A-c0c ¶1, M-s1 ¶1, A-s1a ¶1, A-s1b ¶1, A-u2a ¶1, A-u2c ¶1 |
| the two attribution tiers | shared R3 O1–O13, O20–O29 | M-s3 ¶1, A-s3a ¶1, A-s3b ¶1, A-s3d ¶1, A-s3e ¶1 |
| the `--verify` contract | codex O10–O12; shared R2 O5–O13; shared R3 O37–O41, O53; universal O3–O4, O8–O20 | A-c0b ¶1, A-s2a ¶1, A-s2b ¶1, A-s3h ¶1, A-s3l ¶1, A-u0a ¶1, A-u0b ¶1 |
| the inherited exact-path exception | shared R3 O42–O52 | A-s3i ¶1, A-s3j ¶1, A-s3k ¶1, A-s3l ¶1 |

Two groups overlap by design and are not double obligations: the authoring-only
boundary is a sub-case of the retained inventory (what is shipped), and the
`--verify` contract names the same two attribution tiers from the reporting side. Each
row's locus is a single body in both cases.

## Obligation coverage

Each row is one normative clause of the main-spec requirement at `51d1f27`, or one
enumerated item inside such a clause, and the locus that now carries it. `M ¶n` is the
MODIFIED requirement's paragraph *n*; `A ¶n` is that ADDED requirement's paragraph *n*;
`S:` is a retained scenario of the MODIFIED block. Locus codes: `M-c0` = the MODIFIED
block of codex requirement 0, `A-c0a` = its first ADDED sibling, and so on; `M-s0…M-s3`
and `A-s0a…`, `M-u0`/`M-u2`, `A-u0a…` follow the same scheme per capability.

### `codex-cli-adapter` — *Install script* (2181 → 495 + 244 + 242 + 442 + 154 + 311 + 274)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the adapter SHALL provide an install script at `install.sh` supporting four modes | M-c0 ¶1 |
| O2 | `--global`: removes any previously deployed `opsx-drive` skill directory | M-c0 ¶1 |
| O3 | then copies the retained Codex artifacts to the global Codex locations | M-c0 ¶1, S: Global install includes plan authoring |
| O4 | `--project <path>`: removes any previously deployed `opsx-drive` skill directory | M-c0 ¶1 |
| O5 | then copies the retained Codex artifacts to the project Codex locations | M-c0 ¶1, S: Project install includes plan authoring |
| O6 | and creates or updates `.codex/.gitignore` to ignore `opsx-controller/*.json` | M-c0 ¶1 |
| O7 | `--plugin`: removes any stale `opsx-drive` skill from a regenerated plugin bundle | A-c0a ¶1, S: Plugin install packages plan authoring |
| O8 | then creates a plugin bundle directory structure with `.codex-plugin/plugin.json` | A-c0a ¶1 |
| O9 | and the two retained authoring skills without an `opsx-drive` path | A-c0a ¶1, S: Plugin regeneration removes a retired skill copy |
| O10 | `--verify` and `--dry-run` modifiers, which apply to the selected mode | M-c0 ¶1 |
| O11 | the first asserts the retained Codex inventory is present and the retired inventory absent | A-c0b ¶1 |
| O12 | the second reports what would be installed and removed, and both write nothing | A-c0b ¶1 |
| O13 | the retained Codex installed inventory SHALL be exactly: the authoring `opsx-plan` skill | A-c0c ¶1 |
| O14 | the `opsx-controller` skill | A-c0c ¶1 |
| O15 | the state support README | A-c0c ¶1 |
| O16 | the `plan-authoring.md` reference | A-c0c ¶1 |
| O17 | the shared validator pair | A-c0c ¶1 |
| O18 | the installer SHALL NOT install a Codex execution agent | A-c0c ¶1, S: Global install installs no execution agent |
| O19 | a controller-round implementer, reviewer, or archiver `.toml` agent | A-c0c ¶1 |
| O20 | a plugin execution agent copy | A-c0c ¶1 |
| O21 | or the `opsx-plan-manifest`, `opsx-plan-ops`, or `opsx-supervision` skill | A-c0c ¶1, S: Plugin regeneration removes a retired skill copy |
| O22 | a retired Codex artifact a previous install deployed SHALL be removed when attributable to OPSX | A-c0d ¶1 |
| O23 | and reported and left in place when it is not | A-c0d ¶1, S: A retired execution agent is reported and kept when it is not attributable |
| O24 | the installed Codex plan-authoring skill SHALL read `plan-authoring.md` from the project controller support directory first | A-c0e ¶1 |
| O25 | and the global controller support directory second | A-c0e ¶1 |
| O26 | it SHALL state that Codex plan-run is unsupported | A-c0e ¶1 |
| O27 | and direct per-change propose, apply, archive, and verify work to upstream OpenSpec | A-c0e ¶1 |
| O28 | and direct its structural self-check at the read-only validator | A-c0f ¶1, S: No compile adapter is configured |
| O29 | `opsx-validate <doc>` when the entry point resolves on `PATH` | A-c0f ¶1 |
| O30 | otherwise `scripts/opsx-validate <doc>` from a repository checkout | A-c0f ¶1, S: No validator entry point is resolvable |
| O31 | rather than at a compile adapter | A-c0f ¶1 |
| O32 | the install script SHALL fail with a usage message when no valid mode is provided | M-c0 ¶1, S: No mode specified |

### `codex-cli-adapter` — *Plugin manifest for marketplace distribution* (634 → 359 + 291)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the adapter SHALL provide a plugin manifest at `plugin/.codex-plugin/plugin.json` | M-c1 ¶1 |
| O2 | conforming to the Codex plugin specification | M-c1 ¶1 |
| O3 | `name`, `version`, `description`, `author` | M-c1 ¶1 |
| O4 | `skills` pointing to `./skills/` | M-c1 ¶1 |
| O5 | `interface` with `displayName`, `shortDescription`, `category`, and `capabilities` | M-c1 ¶1 |
| O6 | the manifest SHALL NOT register or describe `opsx-drive` | M-c1 ¶1, S: Plugin manifest is valid |
| O7 | the declared bundle surface SHALL be authoring-only | A-c1 ¶1 |
| O8 | the `./skills/` directory a regenerated bundle ships SHALL contain the `opsx-plan` and `opsx-controller` skills and no retired or execution surface | A-c1 ¶1, S: The regenerated bundle declares authoring skills only |
| O9 | and regenerating the bundle SHALL NOT write a Codex execution agent into it | A-c1 ¶1, S: Regeneration writes no execution agent into the bundle |

### `shared-orchestrator-installation` — *Installations resolve model configuration without the deterministic runner* (1941 → 487 + 420 + 388 + 416 + 231)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | every global adapter installer, every project adapter installer, and the universal installer SHALL resolve and validate the four required model roles | M-s0 ¶1 |
| O2 | for the adapter being installed | M-s0 ¶1 |
| O3 | through the non-runner model-configuration entry point | M-s0 ¶1 |
| O4 | through the controller source tree | M-s0 ¶1 |
| O5 | before writing any installed artifact | M-s0 ¶1 |
| O6 | SHALL NOT require `opsx-plan`, `opsx-run`, or `opsx-watch-plan` on `PATH` | M-s0 ¶1, S: A fresh global install resolves with no runner on PATH |
| O7 | and SHALL NOT invoke any of them to perform model setup | M-s0 ¶1 |
| O8 | when no configuration file exists and the environment supplies all four `OPSX_<ROLE>_MODEL` values | A-s0a ¶1, S: A seeded file carries exactly the four required roles |
| O9 | the install SHALL seed the user-global configuration file with exactly the four required roles and their resolved variants | A-s0a ¶1, S: A fresh global install resolves with no runner on PATH |
| O10 | and SHALL complete | A-s0a ¶1 |
| O11 | a required role that cannot be resolved — no file and an incomplete environment, or an existing file that does not define it | A-s0b ¶1, S: An incomplete environment aborts before any install write |
| O12 | the install SHALL abort with a non-zero exit before writing any installed artifact | A-s0b ¶1 |
| O13 | SHALL name the unresolved role and the configuration file that must define it | A-s0b ¶1, S: An incomplete existing configuration aborts and is not rewritten |
| O14 | and SHALL leave the existing configuration file unchanged | A-s0b ¶1, S: An incomplete existing configuration aborts and is not rewritten |
| O15 | a present configuration file that cannot be read or parsed as TOML | A-s0c ¶1 |
| O16 | the install SHALL abort with a non-zero exit before writing any installed artifact, naming that file | A-s0c ¶1, S: An unparseable file aborts before the agent directory is touched |
| O17 | and SHALL leave both the configuration file and the install destination tree unchanged | A-s0c ¶1 |
| O18 | a fail-closed install SHALL leave the entire install destination tree unchanged — every artifact and directory, not only the agent files | A-s0c ¶1, S: A configuration failure leaves the install destination unchanged |
| O19 | validation findings about identifier syntax or reasoning-variant labels SHALL be reported and SHALL NOT abort an installation | A-s0d ¶1, S: A non-blocking identifier finding does not fail the install |
| O20 | an advisory variant label outside a documented set SHALL be installed verbatim rather than rejected | A-s0d ¶1, S: An advisory variant label installs rather than aborting |
| O21 | an existing configuration that resolves all four required roles SHALL install the same effective models and variants it installed before this behavior existed | A-s0a ¶1, S: An existing four-role configuration installs identically |

### `shared-orchestrator-installation` — *Each shared-payload adapter install deploys exactly the declared retained inventory* (2198 → 496 + 429 + 306 + 307 + 373 + 188)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | each global and project install by the OpenCode, Claude Code, or Codex CLI adapter, and each universal installer run | M-s1 ¶1 |
| O2 | SHALL deploy exactly the retained shared payload and nothing else from the OPSX retained inventory | M-s1 ¶1 and A-s1a ¶1 (`and no other artifact from the OPSX retained inventory`) |
| O3 | the validator module `plan_validator.py` as `~/.local/lib/opsx-controller/plan_validator.py` at global scope | M-s1 ¶1, S: Each shared-payload global install deploys the validator pair |
| O4 | and `.opsx-controller/lib/plan_validator.py` at project scope | M-s1 ¶1, S: Each shared-payload project install deploys the validator pair |
| O5 | the validator entry point `opsx-validate` as an executable `~/.local/bin/opsx-validate` at global scope | M-s1 ¶1, S: Each shared-payload global install deploys the validator pair |
| O6 | and `.opsx-controller/bin/opsx-validate` at project scope | M-s1 ¶1, S: Each shared-payload project install deploys the validator pair |
| O7 | the client-neutral plan-authoring reference installed as `plan-authoring.md` in that client's controller support directory, at global and project scope | A-s1a ¶1, S: A project install places the reference in the client support directory |
| O8 | the resolved model configuration described by the model-configuration requirement | A-s1a ¶1 |
| O9 | these two validator placements SHALL satisfy the lookup contract `scripts/opsx-validate` already implements — `<own dir>/`, `<own dir>/../lib/opsx-controller/`, then `<own dir>/../lib/` | A-s1c ¶1 |
| O10 | so the installed entry point resolves the installed module with no source checkout and no code change | A-s1c ¶1, S: The installed entry point validates outside a checkout |
| O11 | the `dsh` adapter is the one exception, and `dsh-adapter` owns the other half of this rule | A-s1d ¶1 |
| O12 | its install is authoring-only, deploying the support README and the `plan-authoring.md` reference and nothing executable | A-s1d ¶1, S: The dsh install deploys no validator |
| O13 | no worker shim, no role agent file | A-s1d ¶1 |
| O14 | a dsh install deploys neither the `plan_validator.py` module nor the `opsx-validate` entry point, and installs no executable at all | A-s1d ¶1, S: The dsh install deploys no validator |
| O15 | the two requirements do not overlap: this one binds the three adapters plus the universal installer, and `dsh-adapter` binds the authoring-only adapter | M-s1 ¶1 (the bound installers) and A-s1d ¶1 (`dsh-adapter` owns that half) — deleted as restatement (D2) |
| O16 | an install SHALL NOT deploy the `opsx-plan`, `opsx-run`, or `opsx-watch-plan` executables | A-s1b ¶1, S: A global install deploys no deterministic runtime |
| O17 | the `metrics`, `pricing`, `models`, `orchestrator`, or `supervisor` packages | A-s1b ¶1, S: A universal install leaves the shared runtime root authoring-free |
| O18 | the canonical sample pair | A-s1b ¶1, S: A global install deploys no deterministic runtime |
| O19 | the supervision or autopilot service packaging | A-s1b ¶1, S: A global install deploys no deterministic runtime |
| O20 | or the plan-authoring reference under the shared runtime root | A-s1b ¶1 |
| O21 | installed shared payload paths and content SHALL be identical regardless of which installer performed the installation | A-s1e ¶1, S: Two installers leave the same payload bytes at both scopes |

### `shared-orchestrator-installation` — *Shared payload installation is idempotent and verifiable* (916 → 240 + 283 + 391)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the shared payload installation SHALL replace its managed artifacts on repeated installs, at global and project scope | M-s2 ¶1 |
| O2 | with no accumulating duplicate | M-s2 ¶1 |
| O3 | no installed file whose content lags the repository | M-s2 ¶1, S: Repeated install refreshes the payload |
| O4 | and no dependent state between runs | M-s2 ¶1 |
| O5 | the installers SHALL diagnose an installed tree through a verification mode that performs no write | A-s2a ¶1, S: Verification writes nothing |
| O6 | verification SHALL report a missing retained artifact | A-s2a ¶1, S: Verification names a missing retained artifact |
| O7 | and a retained copy-only artifact whose content differs from the repository source | A-s2a ¶1, S: Verification names a diverged retained copy |
| O8 | and SHALL exit non-zero when either is found | A-s2a ¶1, S: One verification run names both the absent and the diverged artifact |
| O9 | for an install made by one of the shared-payload adapters, verification SHALL identify the validator module path | A-s2b ¶1 |
| O10 | the entry point path and its executable bit | A-s2b ¶1, S: A verification report names the executable bit |
| O11 | and the plan-authoring reference path and its installation status | A-s2b ¶1 |
| O12 | and SHALL run the installed entry point from outside the checkout as its smoke check | A-s2b ¶1, S: The installed entry point validates outside a checkout |
| O13 | the authoring-only dsh adapter verifies its own two documents and no validator | A-s2b ¶1, S: The dsh install deploys no validator |

### `shared-orchestrator-installation` — *Retired installed copies are removed only by attribution and a source-absent copy is kept* (5536 → 483 + 355 + 314 + 487 + 373 + 359 + 210 + 370 + 421 + 320 + 490 + 476 + 215)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | an install SHALL remove a file at a declared retired install path only when it attributes that file to OPSX under exactly one of two tiers, evaluated in order | M-s3 ¶1 |
| O2 | tier 1: the repository source for that path still exists | M-s3 ¶1 |
| O3 | and a fresh render of that source under the current model environment is byte-identical to the installed file | M-s3 ¶1, S: An attributable legacy copy is removed |
| O4 | the render SHALL apply the same line-wise `{env:OPSX_<ROLE>_MODEL}` and `{env:OPSX_<ROLE>_VARIANT}` substitution the install applies | M-s3 ¶1 |
| O5 | so the compared form is the installed form | A-s3a ¶1 |
| O6 | tier 2 applies when tier 1 did not attribute the file and the file carries the generator's marker | A-s3b ¶1 |
| O7 | the marker comment `# Generated by scripts/generate-phase-agents.py from <source>; do not edit by hand.` | A-s3b ¶1 |
| O8 | in a Markdown body or a Codex `.toml` header | A-s3b ¶1 |
| O9 | or that comment in its `<!-- … -->` HTML form in a dsh role file | A-s3b ¶1, S: A marker in its HTML form attributes a dsh role file |
| O10 | tier 1 SHALL compare rendered bytes rather than raw source bytes | A-s3a ¶1 |
| O11 | because an installed generated agent is a rendered file | A-s3a ¶1 |
| O12 | the attribution render SHALL resolve the model and variant of every role the rendered source references | A-s3a ¶1 |
| O13 | this table is attribution-only; the install path resolves the retained roles alone | A-s3a ¶1, S: An agent rendered under another variant environment is not tier 1 |
| O14 | a retired path whose producing source this change deletes is source-absent | A-s3c ¶1 |
| O15 | the retired executables (`opsx-plan`, `opsx-run`, `opsx-watch-plan`, `opsx-supervise`, `opsx-worker-exec`, the retired DSH worker shim) | A-s3c ¶1 |
| O16 | the retired `lib/orchestrator`, `lib/supervisor`, `samples`, and autopilot-unit sources | A-s3c ¶1, S: A deleted source leaves no mapping behind |
| O17 | and the supervised and controller-round execution agent sources | A-s3c ¶1 |
| O18 | are deleted here | A-s3c ¶1 |
| O19 | and the retired inventory SHALL carry no source mapping for them rather than a mapping to a file that no longer exists | A-s3c ¶1 |
| O20 | their installed paths SHALL remain in the declared retired inventory | A-s3d ¶1 |
| O21 | so removal and verification still visit and name them | A-s3d ¶1, S: A source-deleted retired executable is reported and kept |
| O22 | such a path is attributable only under tier 2 | A-s3d ¶1 |
| O23 | a wrapper, a shim, a package file, or a supervised agent installed by a previous version carries no generator marker | A-s3d ¶1 |
| O24 | so it SHALL be reported by path and left on disk | A-s3d ¶1, S: A source-absent wrapper is named and kept |
| O25 | it SHALL NOT be deleted by path name alone | A-s3e ¶1 |
| O26 | and this change SHALL NOT add a third tier, a pinned-content table, or an unconditional removal line | A-s3e ¶1 |
| O27 | the installer SHALL NOT carry a per-path table of content checks for source-absent retired paths | A-s3e ¶1 |
| O28 | and SHALL NOT attribute a file by path alone | A-s3e ¶1 |
| O29 | a file that matches no tier is reported by path and left on disk | A-s3e ¶1, S: A foreign file at a retired path is kept |
| O30 | that covers a stale legacy executable, a locally modified legacy copy, a foreign file at a retired path, and a rendered copy whose model or variant environment has changed since the install | S: A source-deleted retired executable is reported and kept; S: A locally modified legacy copy is reported and kept; S: A foreign file at a retired path is kept; S: An agent rendered under another variant environment is not tier 1 (list deleted, D2) |
| O31 | a directory SHALL be removed only when every regular file in it is attributed under tier 1 or 2 and it holds no other file | A-s3f ¶1, S: A directory holding an unattributed file is reported and kept |
| O32 | a directory holding any unattributed file SHALL be reported by path and left in place | A-s3f ¶1, S: A retired directory is removed only when every file in it is attributed |
| O33 | an install SHALL NOT delete a user configuration, history, plan, telemetry, session, upstream tooling, or non-OPSX file | A-s3g ¶1, S: An operator file beside a retired path survives |
| O34 | and SHALL NOT delete outside the OPSX-owned install roots | A-s3g ¶1 |
| O35 | the installer reports only the paths it visits in its declared inventory | A-s3g ¶1, S: A near-miss name is not visited |
| O36 | a name adjacent to a declared path is outside the paths the installer visits, so it is neither removed nor reported | A-s3g ¶1, S: A near-miss name is not visited |
| O37 | verification SHALL exit non-zero for a retired artifact that is present and attributable | A-s3h ¶1 |
| O38 | (because that is the removal the install failed to perform) | deleted rationale (D2, D8) — obligation carried by O37 |
| O39 | verification SHALL report an unattributed file at a retired path without treating it as a failure | A-s3h ¶1, S: A source-deleted retired executable is reported and kept |
| O40 | (since the requirement forbids the installer from removing it) | deleted rationale (D2, D8) — obligation carried by O27 and O39 |
| O41 | a machine that still holds a pre-change install therefore verifies successfully: retained artifacts present, retired copies reported by path, the operator removes them by hand if unwanted | A-s3h ¶1, S: A pre-change machine verifies successfully |
| O42 | the unconditional exact-path cleanup for the retired ship assets and the superseded command surfaces SHALL remain exactly as the earlier changes that introduced it left it | A-s3k ¶1 |
| O43 | and this change SHALL NOT tighten or loosen it | A-s3i ¶1 |
| O44 | these paths are removed unconditionally, before attribution is consulted | A-s3j ¶1, S: A pre-change ship asset is removed without any tier matching it |
| O45 | because `retire-opsx-ship-conductor` and `remove-legacy-command-surfaces` deleted their sources | A-s3j ¶1 |
| O46 | no re-render exists to compare and no marker line exists to match | A-s3j ¶1 |
| O47 | they are therefore an inherited exception rather than a third tier of it | A-s3j ¶1 |
| O48 | an install SHALL NOT add a condition, content check, or wrapper around these lines | A-s3j ¶1, S: The cleanup lines are unchanged by this change |
| O49 | and SHALL NOT introduce a new installer line naming `opsx-ship` | A-s3j ¶1 |
| O50 | tightening them would require amending the archived changes' pinned tests — the installer test that writes arbitrary stale content at the ship agent and command paths and asserts their removal, and the retired-ship-surface suite — which is a separate decision outside this change | deleted rationale (D2, D8) — obligation carried by O43 |
| O51 | this is the one place the "never delete a file the installer cannot attribute to OPSX" floor is met by inherited precedent instead of new content checking, and it is recorded as such | A-s3i ¶1 |
| O52 | the cleanup shell block (six loop names, three `rm -f` lines, four `rm -rf` lines) | A-s3k ¶1 (code block, byte-identical) |
| O53 | verification SHALL report a present file at a declared legacy exact path as present and attributable, and exit non-zero for it | A-s3l ¶1 |

### `universal-installer` — *Universal installer supports selection and verification flags* (1437 → 413 + 440 + 456)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the universal installer SHALL accept `--global` | M-u0 ¶1 |
| O2 | `--project <path>` | M-u0 ¶1 |
| O3 | `--verify` | M-u0 ¶1 |
| O4 | and `--dry-run` | M-u0 ¶1 |
| O5 | with the same semantics as the adapter installers | M-u0 ¶1 |
| O6 | and SHALL accept an `--only <adapter>` flag that limits installation to a subset of adapters | M-u0 ¶1, S: Installing a subset with --only |
| O7 | when `--only` is omitted, all four adapters SHALL be installed | M-u0 ¶1 |
| O8 | `--verify` SHALL be a verification mode that performs no write | A-u0a ¶1, S: Verify flag reports installation status |
| O9 | it SHALL assert that the retained inventory is present | A-u0a ¶1 |
| O10 | and that no retired artifact attributable to OPSX is present | A-u0a ¶1, S: Verify flag exits non-zero when a retired artifact is present |
| O11 | for each selected adapter at the selected scope | A-u0a ¶1, S: A failed assertion names the selected adapter and scope |
| O12 | and SHALL exit non-zero when either assertion fails | A-u0a ¶1 |
| O13 | a retired path present but matching no attribution tier SHALL be reported by path without failing | A-u0a ¶1, S: Verify flag reports an unattributable file without failing |
| O14 | because the installers are forbidden to remove it | A-u0a ¶1 |
| O15 | a retired path whose producing source this change deleted — the deterministic executables, the runtime and supervisor packages, the sample pair, and the supervised and controller-round execution agent copies | A-u0b ¶1 |
| O16 | and the files a previous install left at those paths carry no generated marker | A-u0b ¶1 |
| O17 | `--verify` on such a machine SHALL report those paths and SHALL exit zero when the retained inventory is present | A-u0b ¶1, S: A pre-change machine with retired copies verifies zero |
| O18 | it SHALL NOT report them as a failed removal | A-u0b ¶1 |
| O19 | and SHALL NOT delete them | A-u0b ¶1 |
| O20 | a clean install into an empty scope SHALL produce none of them | A-u2c ¶1 (relocated, D7) |
| O21 | `--dry-run` SHALL be a preview mode that reports what would be installed and removed and performs no write | M-u0 ¶1, S: Preview reports the plan and writes nothing |

### `universal-installer` — *Universal installer deploys every adapter and the retained shared payload* (1309 → 375 + 394 + 201 + 387)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the repository SHALL provide an `install.sh` at the repository root | M-u2 ¶1 |
| O2 | that installs all four supported adapters (opencode, claude-code, codex-cli, dsh) in one invocation | M-u2 ¶1, S: Universal global install deploys every adapter |
| O3 | running the universal installer SHALL have the same effect as running each individual adapter installer's corresponding command | M-u2 ¶1, S: Universal install delegates to adapter installers |
| O4 | the adapter set SHALL remain exactly those four | M-u2 ¶1 |
| O5 | this change adds no adapter and removes none | M-u2 ¶1 |
| O6 | the universal installer SHALL deploy the retained shared payload through the same shared mechanism the shared-payload adapter installers use | A-u2a ¶1 |
| O7 | so the installed layout — the `plan_validator.py` module, the `opsx-validate` entry point, and the plan-authoring reference — is identical whichever installer performed it | A-u2a ¶1, S: The universal installer lands the payload the adapter installers land |
| O8 | the `dsh` adapter installs the support README and the `plan-authoring.md` reference only | A-u2b ¶1 |
| O9 | so a universal install's dsh subtree carries those two documents and no executable and no validator module | A-u2b ¶1, S: The universal install writes no executable into the dsh subtree |
| O10 | SHALL NOT deploy a deterministic runtime executable or runtime package | A-u2c ¶1, S: A universal install deploys no retired artifact |
| O11 | a sample plan pair | A-u2c ¶1, S: A clean universal install of either scope holds no retired artifact |
| O12 | a supervision or autopilot service unit, template, or runbook | A-u2c ¶1 |
| O13 | a supervisor or worker shell wrapper | A-u2c ¶1 |
| O14 | a supervised agent | A-u2c ¶1 |
| O15 | a controller-round execution agent copy | A-u2c ¶1 |
| O16 | a retired skill | A-u2c ¶1 |
| O17 | or the usage-emitter plugin | A-u2c ¶1 |

### Clauses deliberately not carried

None beyond the six deletions recorded as rows O15, O30, O38, O40 and O50 of the
tables above and the two structural labels and two count labels in D2. Every normative
clause, enumerated item, scope qualifier, and named path of the eight rewritten
requirements appears in a row above with a locus inside this change; no clause's only
locus is a sibling requirement without a row saying so.

## Retained-path and diagnostic-string inventory

The plan's success parameter requires that every retained path and diagnostic string
in the live text be accounted for. This table is that account. Each row is one
backticked path, filename, command, quoted string, or fenced line group from the eight
live bodies, with the locus that carries it. Every row was checked mechanically by
task 5.4.

### `codex-cli-adapter`

| Path or string | Delta locus |
|---|---|
| `install.sh` | M-c0 ¶1 |
| `--global`, `--project <path>`, `--plugin` | M-c0 ¶1 |
| `--verify`, `--dry-run` | M-c0 ¶1, A-c0b ¶1 |
| `opsx-drive` | M-c0 ¶1, A-c0a ¶1 |
| `.codex/.gitignore`, `opsx-controller/*.json` | M-c0 ¶1 |
| `$HOME/.agents/skills/opsx-drive/` | S: Global install includes plan authoring |
| `/path/to/project/.agents/skills/opsx-drive/` | S: Project install includes plan authoring |
| `~/.codex/agents` | S: Global install installs no execution agent; S: A retired execution agent is reported and kept when it is not attributable |
| `.codex-plugin/plugin.json`, `plugin/.codex-plugin/plugin.json` | A-c0a ¶1, M-c1 ¶1 |
| `opsx-plan`, `opsx-controller` (skills) | A-c0c ¶1 |
| state support README | A-c0c ¶1 |
| `plan-authoring.md` | A-c0c ¶1 |
| shared validator pair | A-c0c ¶1 |
| `.toml` (agent) | A-c0c ¶1 |
| `opsx-plan-manifest`, `opsx-plan-ops`, `opsx-supervision` | A-c0c ¶1; S: Plugin regeneration removes a retired skill copy |
| `name`, `version`, `description`, `author`, `skills`, `./skills/`, `interface`, `displayName`, `shortDescription`, `category`, `capabilities` | M-c1 ¶1 |
| `opsx-validate <doc>`, `PATH`, `scripts/opsx-validate <doc>` | A-c0f ¶1 |

Diagnostic strings quoted in this capability's live bodies: none. The one
"missing entry point" report is a scenario obligation (`S: No validator entry point is
resolvable`), which is retained byte-identically.

### `shared-orchestrator-installation`

| Path or string | Delta locus |
|---|---|
| `opsx-plan`, `opsx-run`, `opsx-watch-plan`, `PATH` | M-s0 ¶1 |
| `OPSX_<ROLE>_MODEL` | M-s0 ¶1, A-s0a ¶1 |
| `plan_validator.py` | M-s1 ¶1, A-s1d ¶1 |
| `~/.local/lib/opsx-controller/plan_validator.py` | M-s1 ¶1 |
| `.opsx-controller/lib/plan_validator.py` | M-s1 ¶1 |
| `opsx-validate` | M-s1 ¶1, A-s1d ¶1 |
| `~/.local/bin/opsx-validate` | M-s1 ¶1 |
| `.opsx-controller/bin/opsx-validate` | M-s1 ¶1 |
| `plan-authoring.md` | A-s1a ¶1, A-s1d ¶1 |
| `scripts/opsx-validate` | A-s1c ¶1 |
| `<own dir>/`, `<own dir>/../lib/opsx-controller/`, `<own dir>/../lib/` | A-s1c ¶1 |
| `dsh`, `dsh-adapter` | A-s1d ¶1 |
| `metrics`, `pricing`, `models`, `orchestrator`, `supervisor` | A-s1b ¶1 |
| `{env:OPSX_<ROLE>_MODEL}`, `{env:OPSX_<ROLE>_VARIANT}` | M-s3 ¶1 |
| `# Generated by scripts/generate-phase-agents.py from <source>; do not edit by hand.` | A-s3b ¶1 |
| `<!-- … -->` and the three placements (Markdown body, Codex `.toml` header, dsh role file) | A-s3b ¶1 |
| `opsx-plan`, `opsx-run`, `opsx-watch-plan`, `opsx-supervise`, `opsx-worker-exec`, the retired DSH worker shim | A-s3c ¶1 |
| `lib/orchestrator`, `lib/supervisor`, `samples`, autopilot-unit sources | A-s3c ¶1 |
| `retire-opsx-ship-conductor`, `remove-legacy-command-surfaces` | A-s3j ¶1 |
| `opsx-ship` | A-s3j ¶1 |
| `opsx-author.md`, `opsx-archive-no-prompt.md`, `opsx-verify-auto.md`, `opsx-review.md`, `opsx-drive.md`, `opsx-ship.md`, `opsx-controller.md`, `$dest_dir`, `$dest_root`, `$plugin_dir/skills/opsx-drive`, `$plugin_dir/skills/opsx-ship` (both `rm -f` and both `rm -rf` forms) | A-s3k ¶1 (code block) |
| "never delete a file the installer cannot attribute to OPSX" (quoted floor) | A-s3i ¶1 |
| `~/.local/lib/opsx-controller/plan-authoring.md`, `core/plan-authoring.md` | S: An attributable legacy copy is removed |
| `~/.local/bin/opsx-plan` | S: A source-deleted retired executable is reported and kept |
| `~/.local/lib/opsx-controller/lib/supervisor` | S: A source-deleted retired directory is reported and kept |
| `~/.config/opencode/agents/opsx-ship.md`, `~/.config/opencode/commands/opsx-ship.md` | S: The inherited legacy exact paths are removed unconditionally |
| `~/.config/opencode/agents/opsx-ship-backup.md` | S: A near-miss name is not visited |
| `~/.local/lib/opsx-controller/lib`, `~/.local/lib/opsx-controller` | S: A global install deploys no deterministic runtime |

Diagnostic strings quoted in this capability's live bodies: the floor phrase
"never delete a file the installer cannot attribute to OPSX" (A-s3i ¶1) and the two
generator-marker forms (A-s3b ¶1). Both are carried. The live text's other quoted
material is scenario prose, retained byte-identically.

### `universal-installer`

| Path or string | Delta locus |
|---|---|
| `--global`, `--project <path>`, `--verify`, `--dry-run` | M-u0 ¶1 |
| `--only <adapter>`, `--only` | M-u0 ¶1 |
| `install.sh` | M-u2 ¶1 |
| `plan_validator.py`, `opsx-validate`, plan-authoring reference | A-u2a ¶1 |
| `plan-authoring.md` | A-u2b ¶1 |
| `~/.local/bin/opsx-validate`, `~/.local/lib/opsx-controller/plan_validator.py` | S: Universal global install deploys every adapter |
| `/path/to/project/.opsx-controller/lib`, `/path/to/project/.opsx-controller/bin` | S: Universal project install deploys every adapter |
| `.opsx-controller` ignore rules, `.opsx-controller/dsh` | S: Project install keeps the validator out of git history |

Diagnostic strings quoted in this capability's live bodies: none. `bash adapters/
claude-code/install.sh --global` appears only in the untouched requirement's scenario
and is not part of this rewrite.

## Scenario preservation

Every `#### Scenario:` block that belongs to the eight rewritten requirements is
present in its delta file with a byte-identical body, line wrapping included (verified
by task 5.2 and by the CLI's `MODIFIED` scenario-loss ERROR).

### `codex-cli-adapter` — 11 existing, 7 added

| Requirement | Existing scenarios | Present verbatim |
|---|---|---|
| *Install script* | Global install includes plan authoring; Global install installs no execution agent; Project install includes plan authoring; Plugin install packages plan authoring; Plugin regeneration removes a retired skill copy; A retired execution agent is reported and kept when it is not attributable; No validator entry point is resolvable; No compile adapter is configured; No mode specified | 9 / 9 yes |
| *Plugin manifest for marketplace distribution* | Plugin manifest is valid; The regenerated bundle declares authoring skills only | 2 / 2 yes |

Added, one per ADDED requirement: *A stale skill copy does not survive regeneration*;
*A verifying run leaves the installed tree unchanged*; *An install adds no retired skill
to an existing tree*; *A foreign agent file survives an install*; *Plan execution is not
offered as a Codex surface*; *The repository fallback self-check runs without an
installed entry point*; *Regeneration writes no execution agent into the bundle*. No
live scenario is absent from the delta.

### `shared-orchestrator-installation` — 25 existing, 23 added

| Requirement | Existing scenarios | Present verbatim |
|---|---|---|
| *Installations resolve model configuration without the deterministic runner* | A fresh global install resolves with no runner on PATH; A fresh project install resolves with no runner on PATH; An incomplete environment aborts before any install write; An incomplete existing configuration aborts and is not rewritten; An existing four-role configuration installs identically; A configuration failure leaves the install destination unchanged; An advisory variant label installs rather than aborting | 7 / 7 yes |
| *Each shared-payload adapter install deploys exactly the declared retained inventory* | Each shared-payload global install deploys the validator pair; Each shared-payload project install deploys the validator pair; The dsh install deploys no validator; The installed entry point validates outside a checkout; A global install deploys no deterministic runtime | 5 / 5 yes |
| *Shared payload installation is idempotent and verifiable* | Repeated install refreshes the payload; Verification names a missing retained artifact; Verification names a diverged retained copy; Verification writes nothing | 4 / 4 yes |
| *Retired installed copies are removed only by attribution and a source-absent copy is kept* | An attributable legacy copy is removed; A generated marker attributes a source-absent retired path; A source-deleted retired executable is reported and kept; A source-deleted retired directory is reported and kept; A locally modified legacy copy is reported and kept; A directory holding an unattributed file is reported and kept; The inherited legacy exact paths are removed unconditionally; A near-miss name is not visited; An operator file beside a retired path survives | 9 / 9 yes |

Added, one per ADDED requirement: *A seeded file carries exactly the four required
roles*; *An unresolved role names the file that must define it*; *An unparseable file
aborts before the agent directory is touched*; *A non-blocking identifier finding does
not fail the install*; *A project install places the reference in the client support
directory*; *A universal install leaves the shared runtime root authoring-free*; *A
moved entry point still resolves the module*; *The dsh install and the shared-payload
installs agree on what they do not ship*; *Two installers leave the same payload bytes
at both scopes*; *One verification run names both the absent and the diverged
artifact*; *A verification report names the executable bit*; *An agent rendered under
another variant environment is not tier 1*; *A marker in its HTML form attributes a dsh
role file*; *A deleted source leaves no mapping behind*; *A source-absent wrapper is
named and kept*; *A foreign file at a retired path is kept*; *A partly attributable
directory is kept whole*; *A plan document under an install root survives*; *A
pre-change machine verifies successfully*; *The cleanup lines are unchanged by this
change*; *A pre-change ship asset is removed without any tier matching it*; *A surviving
ship command file fails verification*. No live scenario is absent from the delta.

### `universal-installer` — 11 live blocks, 10 preserved, 5 added

| Requirement | Existing scenarios | Present verbatim |
|---|---|---|
| *Universal installer supports selection and verification flags* | Installing a subset with --only; Verify flag reports installation status; Verify flag exits non-zero when a retired artifact is present; Verify flag reports an unattributable file without failing; Preview reports the plan and writes nothing | 5 / 5 yes |
| *Universal installer deploys every adapter and the retained shared payload* | Universal global install deploys every adapter; Universal project install deploys every adapter; Project install keeps the validator out of git history; Universal install delegates to adapter installers; A universal install deploys no retired artifact | 5 / 5 yes |

Added, one per ADDED requirement: *A failed assertion names the selected adapter and
scope*; *A pre-change machine with retired copies verifies zero*; *The universal
installer lands the payload the adapter installers land*; *The universal install writes
no executable into the dsh subtree*; *A clean universal install of either scope holds
no retired artifact*. The 1 live block absent from the delta belongs to *Universal
installer preserves existing adapter installers*, which is under the limit and not
rewritten.

**Totals:** 47 live scenario blocks, 46 of them belonging to the eight rewritten
requirements, all 46 present and byte-identical, 0 altered, 0 absent among the
rewritten set, 35 added, 81 `#### Scenario:` blocks across the three delta files
(18 + 48 + 15). The 1 block absent from the deltas is the scenario of the under-limit
requirement and is unaffected.

## Cross-capability consistency

This batch rewrites installer and adapter text; three capabilities rewritten earlier in
this same run also speak about installers, adapters, and the validator pair. Each was
re-read at `51d1f27` and compared clause by clause with this change's text.

| Already-rewritten capability | Clause compared | This change's text | Verdict |
|---|---|---|---|
| `adapter-model-configuration` | `Resolution for an `(adapter, role)` pair SHALL apply these sources in order, highest precedence first: `[adapters.<adapter>].<role>` …, `[defaults].<role>` …, the ambient `OPSX_<ROLE>_MODEL` environment variable; unresolved.` | A-s0a ¶1 seeds the user-global file `with exactly the four required roles and their resolved variants` when the environment supplies them | consistent: seeding records the resolution result, and the ladder is unchanged |
| `adapter-model-configuration` | `A configuration file value SHALL take precedence over the ambient environment variable for the same role.` | M-s0 ¶1 resolves `through the non-runner model-configuration entry point`; it states no precedence | consistent: this change delegates precedence to that capability and restates none of it |
| `adapter-model-configuration` | scenario *A reported violation does not abort installation*: `installation proceeds with the resolved value and the violation is reported, naming the role` | A-s0d ¶1: findings `SHALL be reported and SHALL NOT abort an installation`, and `an advisory variant label outside a documented set SHALL be installed verbatim` | consistent, and the same rule from the install side |
| `adaptive-plan-splitting` | scenario *Verification runs without a compiler*: `no `opsx-plan` executable, compile adapter, or controller model is available` | M-s0 ¶1: installation `SHALL NOT require the `opsx-plan`, `opsx-run`, or `opsx-watch-plan` executables to be present on `PATH`` | consistent: this change makes the premise that scenario relies on an install obligation |
| `adaptive-plan-splitting` | scenario *A verification that cannot resolve the validator is blocked*: `neither `opsx-validate` nor the checkout `scripts/opsx-validate` resolves` | A-c0f ¶1 names the same two entry points in the same order | consistent: same two lookup surfaces, same checkout fallback |
| `archive-commit-hygiene` | `The Claude Code, Codex CLI, plugin, and dsh archivers are retired with the controller-round distribution … No requirement SHALL oblige a retired copy to stay consistent.` | A-c0c ¶1: the installer `SHALL NOT install … a controller-round implementer, reviewer, or archiver `.toml` agent` | consistent: this change forbids installing the definitions that capability declares retired |
| `archive-commit-hygiene` | `The retained OpenCode `opsx-archiver` definition SHALL remain the single archiver definition this repository installs` | A-c0c ¶1's prohibition is the same rule from the Codex side | consistent: no requirement here asks for a second installed archiver definition |
| `archive-commit-hygiene` | `The dated archive directory `openspec/changes/archive/YYYY-MM-DD-<change>/` … SHALL stage …` | nothing in this change touches archive staging | not applicable — no overlapping subject |

No clause in this change contradicts those three capabilities, and none of them needed
an edit; `openspec/specs/adapter-model-configuration/spec.md`,
`openspec/specs/adaptive-plan-splitting/spec.md` and
`openspec/specs/archive-commit-hygiene/spec.md` are untouched by this change (task 8.2).

## Observations recorded while authoring

These are findings about the live text, not about this change. None of them is fixed
here (plan *Explicit Non-Goals* and this change's Out of scope), and none requires a
change to `openspec/specs/` in this batch:

1. **`shared-orchestrator-installation` requirement 1 describes the `dsh` boundary
   twice.** Its `dsh` paragraph says both what a dsh install deploys and that "the two
   requirements do not overlap", the second being a scope-allocation statement about
   *this requirement* and *`dsh-adapter`*, written in the third person about its own
   text. The rewrite keeps the allocation content in M-s1 ¶1 + A-s1d ¶1 and deletes the
   redundant sentence (row O15). A stricter future edit would move the allocation to
   the capability's `## Purpose`; that is a semantic change and is out of scope.
2. **`universal-installer` requirement 0 mixes flag acceptance with assertion
   semantics.** The `--verify` assertions read as a contract for the verification mode
   in general but are stated inside a requirement named for flag selection. The rewrite
   splits them into A-u0a and keeps the flag list in the MODIFIED block; the name
   mismatch is preserved because renaming is forbidden by the plan.
3. **The live text asserts a fact this change does not verify.**
   `Retired installed copies …` says "Tightening them would require amending the
   archived changes' pinned tests — the installer test that writes arbitrary stale
   content at the ship agent and command paths and asserts their removal, and the
   retired-ship-surface suite — which is a separate decision outside this change." The
   clause is deleted as rationale (D2, D8), so no claim is carried forward; the
   observation is recorded because the deletion means a later reader of the spec can no
   longer see that justification. Verifying whether those two tests exist today is a
   separate question and is not answered here.
4. **The plan's group names are the controller's, not the capabilities'.** The plan's
   Scope line names "the authoring-only boundary", "the retained inventory", "the two
   attribution tiers", "the `--verify` contract", and "the inherited exact-path
   exception". Only the last two phrases appear in the live text nearly verbatim
   (`--verify`, "Recorded exception"). The other three are the controller's summaries:
   the live text says "retained Codex installed inventory", "authoring-only", and
   "tier 1"/"tier 2". The coverage tables map each group to the clauses that carry it;
   no clause was added to make the plan's names appear in prose.
5. **`universal-installer`'s untouched requirement restates the delegation rule the
   MODIFIED requirement also states.** Index 1 says the universal installer `SHALL NOT
   reimplement an adapter-specific step`, and index 2's scenario says each adapter's own
   `install.sh` is invoked. That duplication is left intact: index 1 is under the limit
   and out of this change's rewritten set.
6. **The three capabilities' finding counts match the plan exactly.** The plan's
   Capability Ownership row reads `codex-cli-adapter` 2,
   `shared-orchestrator-installation` 4, `universal-installer` 2, and
   `openspec validate <capability> --type spec --json` reports those indices. No
   discrepancy to carry forward.

## Series allocation (batch 6 of 12)

| # | Change | Capabilities | Reqs | Deltas |
|---|---|---|---|---|
| 1 | `condense-single-long-requirement-specs` (archived 2026-12-10) | 8 capabilities | 8 | 15 (measured) |
| 2 | `condense-adapter-model-configuration-specs` (archived 2026-12-10) | `adapter-model-configuration` | 6 | 22 (measured) |
| 3 | `condense-adaptive-plan-splitting-specs` (archived 2026-12-10) | `adaptive-plan-splitting` | 7 | 25 (measured) |
| 4 | `condense-archive-commit-hygiene-specs` (archived 2026-12-10) | `archive-commit-hygiene` | 8 | 20 (measured) |
| 5 | `condense-authoring-contract-specs` (archived 2026-12-10) | `claude-code-plan-authoring`, `conductor-delegation-contract`, `task-completeness-gates` | 9 | 22 (measured) |
| **6** | **this change** `condense-adapter-and-installer-specs` | **`codex-cli-adapter`, `shared-orchestrator-installation`, `universal-installer`** | **8** | **43 (measured)** |

This batch does not change the plan's remaining allocation. It rewrites every
over-length requirement of the three capabilities, so after archive they contribute no
length finding and the corpus drops from 60 to 52 across the five capabilities
`phase-agent-generation` (6), `plan-authoring-guidance` (9), `plan-handoff-gate` (18),
`plan-run-observability` (9) and `reviewer-corrective-handoff` (10), with the
placeholder count unchanged at 2 (`phase-agent-generation` and
`plan-run-observability`, owned by later batches).

## Authoring-time verification record

Run from the repository root at `51d1f27`. Exit codes are as observed; nothing here is
inferred.

| Command | Result |
|---|---|
| `openspec --version` | `2.3.0`, exit `0` |
| `openspec validate --all --strict --json` (before this change's directory existed) | **60** requirement-length warnings across 8 capabilities, **2** placeholder-`Purpose` warnings, `22 passed, 8 failed` out of 29 items |
| `openspec validate <capability> --type spec --json` for the three | `Requirement text is very long` at codex `requirements[0] [1]`, shared `[0] [1] [2] [3]`, universal `[0] [2]`; no placeholder at any of the three |
| body lengths via the CLI's extraction on the live files | `2181 634` / `1941 2198 916 5536` / `1437 1309`; scenario counts `9 2` / `7 5 4 9` / `5 5` |
| `openspec validate condense-adapter-and-installer-specs --strict` | exit `0`, `Change 'condense-adapter-and-installer-specs' is valid` |
| `openspec show condense-adapter-and-installer-specs --json --deltas-only` | `deltaCount 43`; `{'codex-cli-adapter': 2 MODIFIED, 7 ADDED, 'shared-orchestrator-installation': 4 + 23, 'universal-installer': 2 + 5}` |
| per-body length extraction over the three delta files | 43 requirements, longest 496, sum 15,311, every body ≤500, every MODIFIED body shorter than its live body |
| scenario comparison live ↔ delta | 81 delta scenario blocks: the 46 of the rewritten requirements byte-identical, 35 added, 0 altered; 1 live block (in the untouched requirement) not in the deltas |
| modal audit live ↔ delta | codex `12/3/0/0/0` → `15/3/0/0/0`; shared `47/13/0/0/0` → `50/14/0/0/0`; universal `18/3/0/0/0` → `18/2/0/0/0`; every difference enumerated in D7/D8.3 |
| `openspec validate --all --strict --json` (with this change present, after authoring) | **60** length warnings, **2** placeholder warnings, `22 passed, 8 failed` out of 30 items |
| the three capabilities' own readings after authoring | `2`, `4`, `2` length findings — unchanged, because the rewrites are archive-time deltas |
| `python3 -m unittest discover -t . -s tests` | recorded under task 7.1 |
| `python3 scripts/generate-phase-agents.py --check` | recorded under task 7.2 |

The delta semantics this design relies on (one delta per requirement; scenario loss as
an ERROR; the 10-delta advisory appearing only at archive) were measured by batch 1 in a
disposable project outside this repository and are not re-derived here.
