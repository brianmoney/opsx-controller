# Design: condense-adapter-model-configuration-specs

## Context

Finding F1 of `reconcile-agent-first-documentation-and-verify-execution` records that
`openspec validate --all --strict` fails across pre-existing specs after the CLI moved
from 1.9.0 to 2.3.0, with `openspec/specs/` untouched, and defers the repair to a
follow-up series. `condense-single-long-requirement-specs` (batch 1) established the
procedure, the proof obligations, and the artifact shape this change follows. This is
batch 2 of 12, for `adapter-model-configuration` — the capability that states how a
`(adapter, role)` model is resolved, where that configuration lives, and how an install
fails closed when it cannot resolve a required role.

Facts established while authoring this change, at `6c4111a`, all reproduced by the
commands recorded under *Authoring-time verification record* below:

- **The CLI is 2.3.0**, the version that made requirement length a strict-mode failure,
  and the threshold is a constant (`MAX_REQUIREMENT_TEXT_LENGTH = 500`), not project
  configuration. Batch 1 established both by reading the installed package and its
  `validate --help`; no option relaxes, downgrades, or ignores the rule.
- **The capability carries six of the corpus' 90 remaining length findings.**
  `openspec validate adapter-model-configuration --type spec --strict` → exit `1`, with
  `Requirement text is very long` at `requirements[0]`, `[2]`, `[3]`, `[5]`, `[6]` and
  `[7]`. The requirement order is the file's order: index 0 is *Model resolution follows
  a defined precedence order*, 1 *Model resolution degrades safely on missing or
  malformed input*, 2 *Resolved identifiers are validated against adapter identifier
  syntax*, 3 *Resolved models are activated for the whole orchestrator process*, 4
  *Unresolved roles fail closed before dispatch*, 5 *Adapter installers resolve models
  through the resolver*, 6 *Model configuration resolves without the deterministic
  runner*, 7 *Model selection is stored per adapter and per role for the native roles*.
  Indices 1 (415 characters) and 4 (375) are under the limit and are untouched.
- **The six over-length bodies, measured with the validator's own extraction:** 1177,
  1682, 1040, 1931, 1517, 1782 characters — 9,129 in total, 2.1× to 3.9× the limit. All
  eight bodies in the file total 9,919.
- **"Requirement text" is the prose before the first `####` header.** It is the
  newline-joined, individually stripped, non-empty body lines, with `**Metadata**:`-style
  lines dropped when other body text remains. Parsing the live file with the CLI's
  `MarkdownParser` reproduces exactly the six indices above and the six lengths above,
  so moving detail into a scenario lowers the measured length and re-wrapping does not.
  Line breaks count one character each, which is why every rewritten body below is
  wrapped at roughly 82–88 columns rather than one paragraph per line.
- **A delta is one requirement, not one capability section** (batch 1, measured), so this
  change's delta count is its MODIFIED+ADDED requirement count: 22.
- **A MODIFIED block that drops a scenario the main spec still has is an ERROR**, and a
  MODIFIED body over 500 characters is only warned about when it is *longer* than the
  live body. Neither check would catch a 497-character body that lost a clause or a
  520-character body that is shorter than its 1040-character predecessor, so this change
  measures both properties itself.
- **The corpus baseline moved by batch 1, not by this change.**
  `openspec validate --all --strict` → exit `1`, `Totals: 15 passed, 14 failed (29 items)`
  before this change existed and `16 passed, 14 failed (30 items)` with it — the extra
  pass and item are this change. `--json` reports **90** requirement-length findings
  across 14 capabilities (this one included) and **3** placeholder-`Purpose` findings,
  down from 98 and 5 at batch 1's authoring; the difference is batch 1's eight cleared
  bodies and two replaced Purposes. This capability contributes its 6 and no placeholder
  Purpose.
- **Scenario inventory:** 49 `#### Scenario:` blocks in the capability — 44 inside the
  six rewritten requirements (6, 8, 5, 7, 11, 7) and 5 inside the two untouched ones.
- **Size ratio against batch 1:** batch 1 rewrote 6,604 characters into 15 deltas (440
  characters per delta); this change rewrites 9,129 characters into 22 deltas (415 per
  delta). The delta density is the same; the batch is larger because its requirements are
  longer, not because it splits more finely.

Overlap with `adopt-openspec-2-compatibility`: the operator ruled on 2026-12-10 that this
series supersedes that change's spec-rewrite tasks 5.1–5.22 in full, and that this series
archives first. That change is another owner's untracked work; nothing here edits it, and
this design does not restate the ruling's consequences beyond noting that this batch's
MODIFIED blocks are written against the live text at `6c4111a`.

## Goals / Non-Goals

**Goals:**

- Make all eight requirement bodies of `adapter-model-configuration` readable to 2.3.0 at
  ≤500 characters each, with no obligation, enumerated item, named evidence field, scope
  qualifier, or scenario name lost.
- Prove clause by clause that the ladder, the two file locations, the seeding rule, the
  file-outranks-environment precedence, and both non-zero exit meanings survive intact.
- Leave the corpus strictly monotone: after this change archives, this capability
  contributes zero length findings, and no other capability changes.

**Non-Goals:**

- Turning `openspec validate --all --strict` green. That is the series exit condition,
  reachable only after the last batch.
- Changing the ladder, the file locations, the seeding rule, either exit code,
  `lib/models/`, `scripts/models_config.py`, or the README section that documents them.
- Re-litigating what the requirements say. Where a clause is ambiguous or verbose but
  sound, it is preserved rather than clarified (D7).
- Fixing a defect noticed while reading: nothing in this capability's text was found
  defective, so nothing is carried forward on that account.

## Decisions

### D1. Condense first; split only at a behaviour boundary

Per requirement, in this order (the plan's Rewrite Discipline rules 1 and 2):

1. **Condense.** Rewrite to ≤500 characters by deleting restatement, duplicated rationale,
   and words that carry no obligation. No enumerated obligation is demoted into a scenario:
   the five-rung ladder, the six unsupported role keys, the two file locations, and the
   two exit conditions all stay in requirement prose, because a reader of a requirement
   must be able to see its own scope.
2. **Split.** If the condensed form still exceeds 500 characters because it states two or
   more independent behaviours, split at the behaviour boundary: the MODIFIED requirement
   keeps its original name, its first behaviour, and **all** of its existing scenarios (the
   CLI forbids otherwise); each additional behaviour becomes an ADDED requirement with its
   own name and one new scenario.

Applied here, condensation alone never sufficed: every one of the six bodies is more than
twice the limit, and each states between two and five behaviours. All six are therefore
split, into 2–5 deltas each. The boundaries chosen, and why each is a behaviour rather
than a paragraph:

| Requirement | Behaviour kept in MODIFIED | Behaviours split out |
|---|---|---|
| *Model resolution follows a defined precedence order* | the model ladder and the file-outranks-environment rule | what counts as absent and how absence/provenance are reported; the variant ladder |
| *Resolved identifiers are validated against adapter identifier syntax* | identifier syntax per adapter, report-every-role | a reported finding's consequences (no abort); variant pass-through; the advisory label set |
| *Resolved models are activated for the whole orchestrator process* | who activates, on which paths, what is exported, required vs optional | how long the exported values last, and the re-set exemption |
| *Adapter installers resolve models through the resolver* | where the value comes from and how the entry point is reached | resolve-before-write; seeding; the unresolved-role exit; the unreadable-file exit and the no-write guarantee |
| *Model configuration resolves without the deterministic runner* | the entry point's identity, surface, and dependencies | its output contract; its exit-status contract; its no-side-effect and seeding-write contract |
| *Model selection is stored per adapter and per role for the native roles* | the storage shape and the two locations | the unsupported-key surface; readability of a file that carries those keys; generic handling of optional and retired roles |

Two properties of the split matter and are checked in the coverage tables:

- **No compound obligation is fragmented.** "X only when C" forms stay whole: the seeding
  rule keeps its "only circumstance" clause in one requirement; the entry point's "export
  for a resolved unsupported role **only**" stays with the export contract; its
  "configuration-failure status **only for** A, B, or C" stays with "findings do not change
  the status"; the unsupported-key prohibition keeps all four of its "SHALL NOT" items
  together; and the five-clause readability promise for a file that defines them stays
  together.
- **The exit meanings are split one per requirement, not one per clause.** The two
  installer exits are `An unresolved required role fails the install closed` and `A
  configuration file the installer cannot read or parse fails it closed`. The no-write
  guarantee that applies to both ("A fail-closed install SHALL leave the entire install
  destination tree unchanged …") sits in the second of them, worded "on either condition"
  so its scope is not narrowed to the unreadable-file case; row O9 of the installer table
  records that relocation, and the preserved scenario *An existing incomplete
  configuration aborts before any install write* still evidences it for the first exit.

Rejected in D5: relocating a scope-defining enumeration into a scenario to avoid a split.

### D2. Normative force is preserved by construction, and proved clause by clause

Every rewritten requirement:

- contains `SHALL` or `MUST` in its body (checked by the hygiene gate);
- keeps at least one `#### Scenario:` block (checked by the CLI as
  `REQUIREMENT_NO_SCENARIOS`);
- keeps every existing scenario name with a byte-identical body (checked by the CLI as an
  ERROR on MODIFIED blocks, and independently by task 4.2);
- loses no obligation: every `SHALL`/`MUST` clause, every enumerated item inside one, and
  every named evidence field of the original appears either in the rewritten prose or in a
  scenario of the same requirement or of a named sibling delta.

**How a reviewer proves "no obligation lost", requirement by requirement:**

1. Read the original requirement in `git show 6c4111a:openspec/specs/adapter-model-configuration/spec.md`
   and number its normative clauses `O1…On`, where an enumerated item inside one clause is
   its own id (`O1a`, `O1b`, …).
2. Read the *Obligation coverage* tables below. Each row names one id, the original wording
   it abbreviates, and the locus that now carries it (`M ¶2`, `A "…" ¶1`, `S: …`).
3. For each row, check the locus actually carries that obligation. A row whose locus is a
   scenario must have the obligation in a `THEN`/`AND` step, not in the scenario's prose
   framing.
4. Run the obligation-token loop in `tasks.md` § 4.3: it asserts, mechanically, that a
   distinctive phrase from each original clause group survives somewhere in the delta file.
   It is a sample and cannot prove *meaning*; it proves that no clause group vanished
   silently, which is the failure mode a reader misses. The coverage tables, not the token
   lists, are the authority.
5. A clause with no row is a blocking review finding. A row that points at a locus which
   does not carry the clause is the same finding.

The tables are the review surface. The token commands exist so that "we checked" is not the
only evidence.

### D3. Six requirements in one change; 22 deltas, and why that is not overfill

The one-change budget is **at most 10 rewritten requirements**. This change rewrites six
and adds sixteen requirements, for 22 deltas.

The plan's design table estimated 12–16 deltas for this batch, written before these bodies
were read. The measured 22 is above that estimate and is recorded rather than hidden. The
reason is the bodies themselves: at 1,177–1,931 characters each they state 2–5 behaviours,
and the alternative to a third or fourth delta is either dropping a clause (forbidden by
rule 3) or demoting an obligation into a scenario (rejected in D5). Two examples of the
choice made in favour of fidelity:

- *Adapter installers resolve models through the resolver* carries five behaviours, so it
  becomes five requirements. Resolve-before-first-write was nearly folded into the
  sourcing body by compressing `rather than requiring any executable to be installed on
  PATH` down to `rather than an executable on PATH`; keeping the original wording and
  giving the ordering rule its own requirement was preferred, because the ordering rule is
  what makes a fail-closed install leave nothing behind.
- The two installer exits are separate requirements because they are two independent
  failure conditions with different diagnostics, and the plan names both as obligations the
  coverage table must account for.

The budget that matters is the requirement count (6 ≤ 10) and the reviewability of the
result; delta count is measured and reported (D4), not used as the budget.

### D4. The 10-delta advisory is recorded, not used as the budget

`MAX_DELTAS_PER_CHANGE = 10` lives in `ChangeSchema`, which `openspec validate` never
constructs (batch 1, measured), so `openspec validate <slug> --strict` will not mention it.
`openspec archive` does, and will print
`Proposal warnings in proposal.md (non-blocking): ⚠ Consider splitting changes with more
than 10 deltas`. Batch 1 recorded the same advisory for its 15 deltas with the reasoning
this change inherits: a delta is one requirement, so a split adds a delta that is not a new
review unit, and the unit a reviewer inspects is the requirement. The archiver records the
warning once, with this decision as its disposition, as an accepted advisory and not as a
finding.

### D5. Alternatives considered and rejected

- **Condense all six in place, one delta each.** Rejected: each body is 2.1×–3.9× the
  limit. Fitting one into 500 characters requires deleting either the variant ladder, the
  six unsupported key names, one of the two file locations, or an exit meaning — all
  enumerated obligations (rule 3).
- **Move the enumerations into scenarios.** Rejected: it separates a requirement from what
  it governs. A reader of *Adapter installers resolve models through the resolver* must see
  both exit conditions; a reader of *Model selection is stored per adapter and per role*
  must see all six unsupported keys. This is the silent meaning change rule 3 exists to
  prevent.
- **Split by paragraph rather than by behaviour.** Rejected: paragraph boundaries here are
  rhetorical, not behavioural (the installer body's three paragraphs are one sourcing
  behaviour plus one ordering behaviour), and a paragraph split would produce requirements
  that no scenario can illustrate.
- **Rewrite the main spec directly, with no delta.** Rejected: the archive is the durable
  record of which obligation moved where, and `openspec archive` is the merge path that
  proves the rebuilt spec still validates. A direct edit leaves no record and no CLI check.
- **Merge the two installer exits into one requirement inside the 500-character limit** by
  dropping "not only the agent artifacts" or the `PATH` phrasing. Rejected: both are scope
  qualifiers (`O9`, `O4`).
- **Change the constant or drop `--strict`.** Rejected in batch 1 for the series; it is not
  available to a single batch either, and `AGENTS.md` names `--strict` as *the* gate.

### D6. No placeholder `Purpose` here, so no direct main-spec edit in this batch

`adapter-model-configuration` opens with a written `## Purpose` and
`openspec validate adapter-model-configuration --type spec --strict` reports no
`Purpose section is still a placeholder` warning. The three remaining placeholder Purposes
in the corpus belong to `claude-code-plan-authoring`, `phase-agent-generation` and
`plan-run-observability`, and are owned by batches 5, 7 and 11. This change therefore makes
**no** direct edit under `openspec/specs/`: all of its effect arrives through its delta at
archive time.

### D7. Residual risk: a rewrite can change meaning, and the diff is reviewed for it

The irreducible risk is that condensed prose says something subtly different: a
`SHALL NOT` becomes a `SHALL`, an "or" list becomes "and", a scope qualifier ("for each of
the four required roles", "when present", "in both a configuration file and the ambient
environment") disappears, or an ambiguous clause is silently clarified.

Controls, in order:

1. **Verbatim preservation of names and evidence fields.** Every requirement name, scenario
   name, scenario body, role name, environment variable, file path, and exit condition is
   preserved byte for byte.
2. **No new `SHALL`.** A clause that was indicative in the original stays indicative. This
   change performs **no modal conversion at all** — not even the indicative-to-`SHALL`
   conversion batch 1 recorded for one split-off requirement. Two places where a conversion
   was tempting were reverted to the original mood instead: the seeding rule's "This is the
   only circumstance in which an installer causes a configuration file to be written"
   (indicative in the live text, still indicative) and "Aborting remains reserved for an
   unresolved required role or a configuration file that cannot be read or parsed" (same).
   Both live in requirements that already state `SHALL` clauses, so validation did not force
   a conversion.
3. **Polarity audit.** The reviewer diffs `SHALL`/`SHALL NOT` sentence by sentence, direction
   by direction, against the coverage tables.
4. **Enumeration audit.** The five ladder rungs (with rung 3 as its two sub-levels), the
   four required roles, the six unsupported keys, the two file locations, the two exit
   conditions, and the five members of the entry point's no-side-effect list are each
   matched one for one against the original.
5. **Scenario-name and scenario-body diff.** The CLI enforces the name invariant; task 4.2
   additionally asserts every preserved body is byte-identical.
6. **`git diff` shape after archive.** Exactly one file,
   `openspec/specs/adapter-model-configuration/spec.md`, with the `### Requirement:` and
   `#### Scenario:` headers unchanged except for the sixteen deliberate `## ADDED` blocks
   and the six rewritten bodies.

A rewrite that cannot pass 1–6 is reverted to a further split rather than argued through.

**Compression notes** — wording changed without a clause changing. Each row names the
coverage row that carries the obligation:

| Locus | Live wording | Delta wording | Why the obligation is unchanged |
|---|---|---|---|
| R0 ¶1 | "Resolution of a `(adapter, role)` pair SHALL apply the following sources" | "Resolution for a `(adapter, role)` pair SHALL apply these sources" | preposition and determiner only |
| R0 ¶1 | numbered list of five sources | run-in list of the same five, in the same order | every rung keeps its table, key, file, and order; rung 3 keeps both sub-levels; rung 5 keeps its `unresolved` label |
| R2 ¶1 | "A resolved identifier not containing `/`" | "A resolved identifier without `/`" | same predicate |
| R2 ¶1 | "because the Claude Code CLI rejects provider-prefixed identifiers" | "whose CLI rejects provider-prefixed identifiers" | same reason, attributed to the adapter named in the same sentence |
| R2 ¶1 | "because OpenCode requires the `provider/model` form" | "which requires the `provider/model` form" | same |
| R3 ¶1 | "SHALL be left unset when it does not [resolve]" | "unset otherwise" | the condition is the immediately preceding clause of the same sentence |
| R3 ¶1 | "the corresponding `OPSX_<ROLE>_MODEL` environment variables" | "each resolved value as its `OPSX_<ROLE>_MODEL` environment variable" | distributive form of the same role-to-variable mapping |
| R5 ¶1 | "obtain that value from … for the adapter being installed" | "take it from … for that adapter" | same source, same adapter |
| R5 ¶2 | "rather than requiring any executable to be installed on `PATH`" | "rather than requiring an executable on `PATH`" | same prohibition on a `PATH` dependency |
| R6 ¶1 | "distinct in name from the deterministic `opsx-plan` runtime" | "distinct in name from the `opsx-plan` runtime" | the identifier names one runtime in this repository, and the same body retains "no deterministic-runtime dependency" |
| R6 ¶1 | "that resolves and validates the four required roles for one adapter" | "resolving and validating one adapter's four required roles" | same roles, same adapter cardinality |
| R6 ¶2 | "rather than from a second implementation of the precedence ladder" | "not a second ladder implementation" | same prohibition |
| R7 ¶1 | "The system SHALL store model selection" | "Model selection SHALL be stored" | passive of the same obligation |
| R7 ¶1 | "keyed by adapter and by role" | "keyed by adapter and role" | conjunction ellipsis |
| R7 ¶1 | "an `[adapters.<adapter>]` table per adapter carrying zero or more role keys" | "`[adapters.<adapter>]` tables SHALL carry zero or more role keys" | "per adapter" is carried by the parameterised table name |
| R7 ¶1 | "role keys that apply to every adapter that does not override them" | "role keys for any adapter lacking an override" | same quantifier over the same set |

### D8. Completion and claim discipline

This change may claim exactly four things when implemented: its own
`openspec validate <slug> --strict` is `0`; every rewritten requirement is ≤500 characters
by the validator's own extraction and shorter than the body it replaces; the scenario set is
preserved byte-identically, with sixteen additions; and the Python suite plus the
phase-agent drift check still pass.

It may **not** claim `openspec validate --all --strict` green. That is the series exit
condition, and it stays red until the last batch lands. This change also does not claim that
`adapter-model-configuration` validates strictly *before* archive: its six over-length
bodies are still live until the delta merges, so the pre-archive check is scoped to this
change's own validity and to the delta's measured lengths, and the post-archive strict pass
for the capability is carried as an unchecked task (`tasks.md` 7.2) with the archiver as its
owner.

## Batch 2 dispositions

Lengths are the validator's extraction. "Existing scenarios" counts the scenarios inside
that requirement in the live spec; all of them stay in the MODIFIED block.

| Requirement | Live | Disposition | New bodies | Deltas | Existing scenarios kept + new |
|---|---|---|---|---|---|
| `Model resolution follows a defined precedence order` | 1177 | split, 2 behaviours out | 480 + 369 + 255 | 3 | 6 kept + 2 new |
| `Resolved identifiers are validated against adapter identifier syntax` | 1682 | split, 3 behaviours out | 493 + 343 + 261 + 492 | 4 | 8 kept + 3 new |
| `Resolved models are activated for the whole orchestrator process` | 1040 | split, 1 behaviour out | 498 + 406 | 2 | 5 kept + 1 new |
| `Adapter installers resolve models through the resolver` | 1931 | split, 4 behaviours out | 479 + 162 + 371 + 405 + 475 | 5 | 7 kept + 4 new |
| `Model configuration resolves without the deterministic runner` | 1517 | split, 3 behaviours out | 484 + 268 + 356 + 287 | 4 | 11 kept + 3 new |
| `Model selection is stored per adapter and per role for the native roles` | 1782 | split, 3 behaviours out | 497 + 398 + 381 + 399 | 4 | 7 kept + 3 new |
| **Total** | **9,129** | 6 requirements | 22 bodies, longest 498 | **22** | **44 kept + 16 new** |

## Obligation coverage (batch 2)

Each row is one normative clause of the main-spec requirement at `6c4111a`, or one
enumerated item inside such a clause, and the locus that now carries it. `M ¶n` is the
MODIFIED requirement's paragraph *n*; `A "…" ¶n` is an ADDED requirement's paragraph *n*;
`S:` is a retained scenario of the MODIFIED block.

### `Model resolution follows a defined precedence order` (1177 → 480 + 369 + 255)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1a | rung 1: `[adapters.<adapter>].<role>` in the repository-local configuration file | M ¶1 |
| O1b | rung 2: the same key in the user-global configuration file | M ¶1 |
| O1c | rung 3: `[defaults].<role>` in the repository-local file, then in the user-global file | M ¶1 |
| O1d | rung 4: the ambient `OPSX_<ROLE>_MODEL` environment variable | M ¶1 |
| O1e | rung 5: unresolved | M ¶1 |
| O1f | the ladder is applied "in order, highest precedence first" | M ¶1 |
| O2 | a configuration file value SHALL take precedence over the ambient environment variable for the same role | M ¶2, and S: "Configuration file overrides an exported environment variable" |
| O3 | the `<role>_variant` key SHALL be resolved through the same ladder in the same order, with `OPSX_<ROLE>_VARIANT` as its final source, so a file variant outranks an exported variant | A "Reasoning-variant resolution follows the same precedence ladder" ¶1. The two variant scenarios stay in M (S: "Variant values follow the same precedence ladder", S: "A variant is resolved from the ambient environment when no file entry exists") |
| O4 | a value that is empty or whitespace-only after trimming SHALL be treated as absent, in both a configuration file and the ambient environment | A "Absent values are unresolved and the resolved source is recorded" ¶1 |
| O5 | a role resolving to no value from any source SHALL be reported as unresolved rather than defaulted to an arbitrary model | same A ¶1, and S: "A role with no source is unresolved" |
| O6 | resolution SHALL record the source of each resolved value so that it can be reported to the operator | same A ¶1, and S: "The resolved source is recorded" (new) |

### `Resolved identifiers are validated against adapter identifier syntax` (1682 → 493 + 343 + 261 + 492)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the system SHALL validate resolved model identifiers against the identifier syntax the target adapter accepts, for each of the four required roles | M ¶1 |
| O2 | a resolved identifier containing `/` SHALL be invalid for `claude-code`, because that CLI rejects provider-prefixed identifiers | M ¶1 |
| O3 | a resolved identifier not containing `/` SHALL be invalid for `opencode`, which requires the `provider/model` form | M ¶1 |
| O4 | a variant label is a pass-through value: exported by the entry point, baked into the installed artifact verbatim, SHALL NOT be rejected, and SHALL NOT by itself make a role unresolved or change the exit status | A "Reasoning-variant labels are pass-through values" ¶1 |
| O5 | a label outside the documented known set SHALL be reported as an advisory finding naming the role and the label | A "The known variant label set is advisory, not an admission filter" ¶1 |
| O6 | that set SHALL be advisory only and SHALL NOT act as an admission filter, because variant vocabularies are provider- and model-specific and the installed OpenCode reviewer default `xhigh` is not listed | same A ¶1 |
| O7 | a label outside the set, including `xhigh`, SHALL resolve, SHALL be exported, and SHALL install without an error exit | same A ¶1, and S: "The shipped xhigh variant resolves and installs without error" |
| O8 | validation SHALL report every violating role rather than stopping at the first | M ¶1, and S: "Multiple violations are all reported" |
| O9 | a reported violation SHALL NOT by itself make the role unresolved and SHALL NOT by itself abort an installation | A "A reported violation does not abort an installation" ¶1 |
| O10 | aborting remains reserved for an unresolved required role or a configuration file that cannot be read or parsed, so a configuration that installs today SHALL NOT stop installing because of a reported identifier or variant finding | same A ¶1, and S: "A reported violation does not abort installation" |

### `Resolved models are activated for the whole orchestrator process` (1040 → 498 + 406)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | when the orchestrator constructs a plan configuration it SHALL resolve every role against that configuration's adapter | M ¶1 |
| O2 | SHALL export the resolved values as the corresponding `OPSX_<ROLE>_MODEL` environment variables for the remainder of the process | M ¶1 |
| O3 | the four required roles SHALL always be exported | M ¶1 |
| O4 | an optional role SHALL be exported when it resolves and left unset when it does not, so an unset optional role remains distinguishable from one configured empty | M ¶1, and S: "Resolved optional role is exported", S: "Unresolved optional role is left unset" |
| O5 | activation SHALL occur for every path that constructs a plan configuration, including plan-manifest loading and single-change execution | M ¶1, and S: "Single-change execution activates models" |
| O6 | exported values SHALL remain in effect for the whole process rather than scoped to individual subprocess invocations, so consumers after a stage complete observe the values the stage was dispatched with | A "Exported model values persist for the whole process" ¶1, and S: "Post-stage consumers observe the same values" |
| O7 | a value the orchestrator deliberately re-sets between stage dispatches SHALL be exempt, provided it is re-set deterministically before each dispatch that reads it | same A ¶1, and S: "A deliberately re-set value is exempt from process-lifetime scope" (new) |

### `Adapter installers resolve models through the resolver` (1931 → 479 + 162 + 371 + 405 + 475)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | an installer that bakes a model value into installed artifacts SHALL obtain it from the non-runner model-configuration entry point for the adapter being installed | M ¶1 |
| O2 | rather than reading `OPSX_*_MODEL` environment variables directly | M ¶1 |
| O3 | rather than invoking the deterministic `opsx-plan` runtime | M ¶1 |
| O4 | installers SHALL reach that entry point through the controller source tree rather than requiring any executable on `PATH`, so installing one adapter does not depend on another having been installed first | M ¶2, and S: "Installer does not require the orchestrator on PATH" |
| O5 | installers SHALL resolve and validate models before the first install write, so a configuration failure leaves no partially installed payload | A "Installers resolve models before the first install write" ¶1 |
| O6 | when no configuration file exists and the ambient environment supplies all four required `OPSX_<ROLE>_MODEL` values, the entry point SHALL seed the user-global file with exactly the four required roles and their resolved variants, and installation SHALL proceed; this is the only circumstance in which an installer causes a configuration file to be written | A "An installer seeds the configuration file only on a first run" ¶1 (the only-circumstance clause stays in the same requirement, indicative as in the original), and S: "A first run with no configuration seeds the four base roles" |
| O7 | when a required role is unresolved — no configuration file and an incomplete environment, or an existing file that does not define it — the installer SHALL exit non-zero with guidance naming the role and the configuration file to edit, SHALL leave the existing file byte-identical, and SHALL NOT install artifacts carrying an empty model value | A "An unresolved required role fails the install closed" ¶1, and S: "Installer fails closed on unresolved roles" |
| O8 | when a present configuration file cannot be read or parsed as TOML the installer SHALL likewise exit non-zero with a diagnostic naming that file, and SHALL leave the configuration file and the install destination byte-identical | A "A configuration file the installer cannot read or parse fails it closed" ¶1, and S: "An unreadable or unparseable configuration aborts before any install write" |
| O9 | a fail-closed install SHALL leave the entire install destination tree unchanged — every file it would have written, not only the agent artifacts — and SHALL create no artifact that did not exist there | A "A configuration file the installer cannot read or parse fails it closed" ¶2, worded "on either condition" so its scope still covers the unresolved-role exit of O7; relocated into the sibling delta rather than the one O7 lives in, because the no-write guarantee governs a failed install, not the resolution of a role. S: "An existing incomplete configuration aborts before any install write" still evidences it for the unresolved-role case |

### `Model configuration resolves without the deterministic runner` (1517 → 484 + 268 + 356 + 287)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the system SHALL provide a model-configuration entry point, distinct in name from the deterministic `opsx-plan` runtime, that resolves and validates the four required roles for one adapter with no plan, no manifest, and no deterministic-runtime dependency | M ¶1 |
| O2 | the entry point SHALL accept exactly one adapter selector and no other option | M ¶1. The status consequence of a bad invocation is scenario-only in the original and stays so (S: "Usage errors are distinguished from configuration failures"); no prose obligation was added here |
| O3 | SHALL take its resolution from the retained model-configuration package rather than a second implementation of the precedence ladder | M ¶1 |
| O4 | SHALL depend only on the standard library and that retained package | M ¶1 |
| O5 | SHALL NOT import, invoke, or embed the deterministic runtime | M ¶1 |
| O6 | on success SHALL emit shell-evaluable `export` statements for the four required roles and for every resolved variant | A "The entry point emits shell-evaluable export statements" ¶1, and S: "A complete environment with no file seeds and resolves" |
| O7 | SHALL emit an export for a resolved unsupported role only, so that an existing supervised installation keeps rendering identically | same A ¶1 (the "only" clause stays with O6) |
| O8 | SHALL NOT read a plan document, dispatch anything, spawn a subprocess, open a network connection, or keep state between runs | A "The entry point reads no plan and writes only the seeded file" ¶1 |
| O9 | SHALL fail with the configuration-failure status only for an unresolved required role, an incomplete environment with no configuration file, or a present configuration file it cannot read or parse | A "The entry point's exit status reports configuration failure only" ¶1 |
| O10 | identifier-syntax findings and variant labels outside the advisory documented set SHALL be reported and SHALL NOT change its exit status | same A ¶1 |
| O11 | when it seeds, it SHALL create exactly one file — the user-global configuration path — and SHALL write nothing inside the controller source tree | A "The entry point reads no plan and writes only the seeded file" ¶2, and S: "A seeding run writes exactly one file and nothing in the repository" |

### `Model selection is stored per adapter and per role for the native roles` (1782 → 497 + 398 + 381 + 399)

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | the system SHALL store model selection in a TOML configuration file keyed by adapter and by role, where the required roles are the four native roles `controller`, `implementer`, `reviewer`, `archiver` | M ¶1, and S: "The required role set is the four native roles" |
| O2 | an `[adapters.<adapter>]` table per adapter carrying zero or more role keys | M ¶1 ("per adapter" is carried by the parameterised table name) |
| O3 | a `[defaults]` table carrying role keys that apply to every adapter that does not override them | M ¶1, and S: "Adapter table overrides the defaults table", S: "Defaults table covers an adapter with no override" |
| O4 | the escalation and supervised keys `implementer_escalation`, `supervisor`, `supervised_author`, `acceptance_reviewer`, `fixer`, `verifier` SHALL NOT be part of the supported configuration surface | A "Optional, supervised, and escalation role keys are not a supported surface" ¶1 (all six named) |
| O5a | they SHALL NOT be required | same A ¶1 |
| O5b | they SHALL NOT be seeded by the installer-facing entry point | same A ¶1 |
| O5c | they SHALL NOT be validated by it | same A ¶1 |
| O5d | they SHALL NOT be presented as supported in the sample configuration file | same A ¶1, and S: "The sample configuration presents only the supported surface" (new) |
| O6 | a file defining any of those keys, or an `[allowlist]` table, SHALL remain readable | A "A configuration file carrying unsupported keys stays readable" ¶1 |
| O7 | resolution SHALL return a value for such a key through the same tables and key names as a required role | same A ¶1, and S: "An unsupported role key is readable and does not reject the file" |
| O8 | SHALL NOT reject the file for defining it | same A ¶1 |
| O9 | SHALL NOT raise for one that is unset | same A ¶1, and S: "Unset optional role is not an error" |
| O10 | a configuration that defines none of them SHALL resolve and dispatch exactly as before | same A ¶1, and S: "A file with only the four required roles behaves as before" (new) |
| O11 | optional and retired roles SHALL use the retained resolution machinery generically and only generically | A "Optional and retired roles are handled generically" ¶1 |
| O12 | a resolved optional role SHALL be exported as its `OPSX_<ROLE>_MODEL` variable | same A ¶1, and S: "A resolved retired role is exported generically" |
| O13 | an unresolved one SHALL be left explicitly unset, so an existing configuration keeps rendering identically | same A ¶1, and S: "An unresolved retired role is left explicitly unset" (new) |
| O14 | no requirement SHALL oblige an operator surface to list such a role | same A ¶1 |
| O15 | no dispatch SHALL consume one | same A ¶1 |
| O16 | the primary location SHALL be `~/.config/opsx-controller/models.toml` | M ¶1 |
| O17 | a repository-local `<repo>/.opsx-plan/models.toml` SHALL be honored as a machine-local override when present | M ¶1 |

### Clauses deliberately not carried

None. No live clause, enumerated item, scope qualifier, or named evidence field in these
six requirements is left without a locus. The compression notes in D7 list every wording
change that is not a one-for-one copy, and each carries the same obligation.

## Scenario preservation

Every `#### Scenario:` block that belongs to the six rewritten requirements is present in
the delta file with a byte-identical body (verified by task 4.2 and by the CLI's
`MODIFIED` scenario-loss ERROR). The five scenarios of the two untouched requirements do
not appear in the delta, correctly, because those requirements are not part of this change.

### `Model resolution follows a defined precedence order` — 6 existing, 0 added

| Scenario | Present verbatim |
|---|---|
| Configuration file overrides an exported environment variable | yes |
| Environment variable is used when no file entry exists | yes |
| Repository-local file overrides the user-global file | yes |
| A role with no source is unresolved | yes |
| Variant values follow the same precedence ladder | yes |
| A variant is resolved from the ambient environment when no file entry exists | yes |

### `Resolved identifiers are validated against adapter identifier syntax` — 8 existing, 0 added

| Scenario | Present verbatim |
|---|---|
| Provider-prefixed identifier is rejected for Claude Code | yes |
| Bare identifier is rejected for OpenCode | yes |
| Multiple violations are all reported | yes |
| A reported violation does not abort installation | yes |
| A variant label outside the accepted set is reported | yes |
| The shipped xhigh variant resolves and installs without error | yes |
| An unknown variant label is reported without failing resolution | yes |
| A non-string or empty variant value is absent rather than an error | yes |

### `Resolved models are activated for the whole orchestrator process` — 5 existing, 0 added

| Scenario | Present verbatim |
|---|---|
| Stage dispatch receives the adapter-specific model | yes |
| Post-stage consumers observe the same values | yes |
| Single-change execution activates models | yes |
| Resolved optional role is exported | yes |
| Unresolved optional role is left unset | yes |

### `Adapter installers resolve models through the resolver` — 7 existing, 0 added

| Scenario | Present verbatim |
|---|---|
| Installer bakes the adapter-specific model | yes |
| Installer does not require the orchestrator on PATH | yes |
| Installer fails closed on unresolved roles | yes |
| A first run with no configuration seeds the four base roles | yes |
| An existing incomplete configuration aborts before any install write | yes |
| An unreadable or unparseable configuration aborts before any install write | yes |
| A base-role change flows through to the rendered artifact | yes |

### `Model configuration resolves without the deterministic runner` — 11 existing, 0 added

| Scenario | Present verbatim |
|---|---|
| A complete environment with no file seeds and resolves | yes |
| An incomplete environment with no file fails closed | yes |
| An existing four-role configuration resolves unchanged | yes |
| An existing incomplete configuration fails closed and is left byte-identical | yes |
| Unsupported keys are read and do not reject the file | yes |
| Usage errors are distinguished from configuration failures | yes |
| An unreadable configuration file fails closed naming the file | yes |
| An unparseable configuration file fails closed naming the file | yes |
| A TOML-valid but structurally wrong configuration fails closed as unresolved | yes |
| A seeding run writes exactly one file and nothing in the repository | yes |
| A seeded configuration outranks a later environment change | yes |

### `Model selection is stored per adapter and per role for the native roles` — 7 existing, 0 added

| Scenario | Present verbatim |
|---|---|
| Distinct adapters resolve distinct identifiers for the same role | yes |
| Adapter table overrides the defaults table | yes |
| Defaults table covers an adapter with no override | yes |
| The required role set is the four native roles | yes |
| An unsupported role key is readable and does not reject the file | yes |
| Unset optional role is not an error | yes |
| A resolved retired role is exported generically | yes |

**Added scenarios (16), one per ADDED requirement:** *The resolved source is recorded*; *A
file variant outranks an exported variant*; *Only an unresolved role or an unreadable file
aborts an install*; *A variant label reaches the artifact as written*; *The installed xhigh
default is exported without an error exit*; *A deliberately re-set value is exempt from
process-lifetime scope*; *A configuration failure leaves nothing partially installed*; *An
existing configuration file is not seeded or rewritten*; *A fail-closed install creates
nothing in the destination*; *An unreadable configuration file stops the install before any
write*; *A resolved unsupported role is exported for rendering parity*; *An identifier
finding leaves the exit status alone*; *A run that does not seed writes nothing*; *The
sample configuration presents only the supported surface*; *A file with only the four
required roles behaves as before*; *An unresolved retired role is left explicitly unset*.

## Series allocation (batch 2 of 12)

| # | Change | Capability | Reqs | Deltas |
|---|---|---|---|---|
| 1 | `condense-single-long-requirement-specs` (archived 2026-12-10) | 8 capabilities | 8 | 15 (measured) |
| **2** | **this change** `condense-adapter-model-configuration-specs` | `adapter-model-configuration` | 6 | **22 (measured)** |

This batch does not change the plan's remaining allocation. It is the first batch whose
measured delta count exceeds the design table's estimate, and D3 records why.

## Authoring-time verification record

Run from the repository root at `6c4111a` unless stated. Exit codes are as observed;
nothing here is inferred.

| Command | Result |
|---|---|
| `openspec --version` | `2.3.0`, exit `0` |
| `openspec validate adapter-model-configuration --type spec --strict` | exit `1`, six `Requirement text is very long` warnings at `requirements[0]`, `[2]`, `[3]`, `[5]`, `[6]`, `[7]`; no placeholder-`Purpose` warning |
| body lengths via the CLI's `MarkdownParser` on the live file | `1177 415 1682 1040 375 1931 1517 1782`, scenario counts `6 3 8 5 2 7 11 7` |
| `openspec validate --all --strict` | exit `1`, `Totals: 15 passed, 14 failed (29 items)` before this change was added; `16 passed, 14 failed (30 items)` with it |
| `openspec validate --all --strict --json` | 90 requirement-length warnings, 3 placeholder-`Purpose` warnings |
| `openspec validate condense-adapter-model-configuration-specs --strict` | exit `0`, `Change 'condense-adapter-model-configuration-specs' is valid` |
| `openspec show condense-adapter-model-configuration-specs --json --deltas-only` | `deltaCount: 22` |
| per-body length extraction over the delta file (validator's parser) | 22 requirements, longest 498, every body ≤500 and every MODIFIED body shorter than its live body |
| scenario comparison live ↔ delta | 60 scenario blocks in the delta: 44 live blocks byte-identical, 16 added, 0 altered, 0 dropped from the six rewritten requirements |
| `python3 -m unittest discover -t . -s tests` | exit `0` |
| `python3 scripts/generate-phase-agents.py --check` | exit `0`, `ok: 8 generated file(s) up to date` |

The delta semantics this design relies on (one delta per requirement; scenario loss as an
ERROR; the 10-delta advisory appearing only at archive) were measured by batch 1 in a
disposable project outside this repository and are not re-derived here.
