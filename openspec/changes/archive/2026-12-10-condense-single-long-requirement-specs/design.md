# Design: condense-single-long-requirement-specs

## Context

Finding F1 of `reconcile-agent-first-documentation-and-verify-execution` (archived
2026-12-10, `acceptance.md` § "Finding F1") records that `openspec validate --all
--strict` fails across pre-existing specs after the CLI moved from 1.9.0 to 2.3.0,
with `openspec/specs/` untouched, and defers the repair to a follow-up change.
This is that follow-up for eight of the 22 affected capabilities.

Facts established while authoring this change, at `d699b35`, all reproduced by the
commands recorded under *Authoring-time verification record* below:

- **The CLI is 2.3.0.** `openspec --version` → `2.3.0`, exit `0`.
- **The corpus fails one warning class plus a second, smaller one.**
  `openspec validate --all --strict` → exit `1`,
  `Totals: 8 passed, 22 failed (30 items)`; `... --json` shows **98**
  requirement-length warnings across 22 capabilities, and **5** placeholder-Purpose
  warnings (`claude-code-plan-authoring`, `phase-agent-generation`,
  `plan-manifest-lifecycle`, `plan-operator-cli`, `plan-run-observability`). Before
  this change existed the same command read `7 passed, 22 failed (29 items)`; the
  extra pass and the extra item are this change.
- **The threshold is a constant, not configuration.**
  `MAX_REQUIREMENT_TEXT_LENGTH = 500` in
  `~/.npm-global/lib/node_modules/@fission-ai/openspec/dist/core/validation/constants.js`.
  The only supported configuration surfaces are `openspec/config.yaml`
  (`schema`, `context`, advisory per-artifact `rules`) and the global config
  (profile, delivery, workflows, telemetry, `skillsScope`); `openspec validate
  --help` offers `--all/--changes/--specs/--archived/--report/--type/--strict/
  --json/--concurrency/--no-interactive/--store` and no ignore, threshold,
  downgrade, or `--no-strict` option. There is **no project knob** that relaxes,
  downgrades, or ignores the rule.
- **"Requirement text" is the prose before the first `####` header.**
  `extractRequirementBody` (`core/parsers/requirement-text.js`) stops at the first
  header line, skips blank lines, and drops `**Metadata**:` lines when other body
  text remains. So moving detail into a scenario genuinely reduces the measured
  length, and re-wrapping the same words does not.
- **A MODIFIED delta that is still too long is not reported.** The delta-path
  check warns only when the replacement is over 500 **and** longer than the
  current body (`validator.js`, MODIFIED branch). The unconditional check runs on
  the main spec, i.e. after archive. A batch that is "green" by
  `openspec validate <slug> --strict` can still land a 520-character body. This
  change therefore measures lengths explicitly; it does not trust its own
  validation result for that property.
- **Scenario loss is an ERROR the CLI enforces.** A MODIFIED block that omits a
  scenario name the current spec still has fails validation, e.g.
  `MODIFIED "Alpha behaviour" omits scenario(s) the current spec still has:
  "Second case"`. Scenario names are therefore a hard invariant, and the CLI is
  the proof.
- **A delta is one requirement, not one capability section.**
  `ChangeParser.parseSpecDeltas` pushes one delta per ADDED/MODIFIED/REMOVED
  requirement (and one per RENAME); `openspec show <change> --json --deltas-only`
  reports `deltaCount: 11` for a change whose single capability file holds eleven
  requirements. The received assumption that a delta is a capability section is
  wrong, and it matters to D3/D4.
- **The 10-delta hint is unreachable from `validate`.** `ChangeSchema` caps
  `deltas` at `MAX_DELTAS_PER_CHANGE = 10`, but `openspec validate` calls
  `validateChangeDeltaSpecs` and never `validateChange`, so it never constructs
  `ChangeSchema`. `openspec archive` does call `validateChange` and prints
  `Proposal warnings in proposal.md (non-blocking): ⚠ Consider splitting changes
  with more than 10 deltas`, then archives and exits `0`. Measured at
  `/tmp/opencode/ostest` with an 11-requirement change.
- **Over-length counts (this batch).** Original body lengths measured with the
  validator's own extraction: `adapter-aware-plan-compilation` 841,
  `bounded-compile-prompt-context` 581, `dsh-adapter` 1757,
  `durable-plan-supervision` 840, `orchestrator-module-layout` 608,
  `per-change-conclusion-command` 905, `plan-manifest-lifecycle` 513,
  `plan-operator-cli` 559.
- **The received per-capability counts are stale.** The brief for this change
  carried 103 requirements and `claude-code-plan-authoring` 4; the installed CLI
  reports 98, with `claude-code-plan-authoring` 3 (its `requirements[0]` is 384
  characters). Every count in this design comes from
  `openspec validate --all --strict --json`, not from the brief.

Overlap with `adopt-openspec-2-compatibility`: the untracked operator change
proposes the same corpus repair as its tasks 4–5, alongside CLI-baseline work, but
carries no spec delta for it (its only delta is
`specs/openspec-cli-compatibility/spec.md`). The operator ruled on 2026-12-10 that
this series supersedes those tasks in full; see *Series coordination* below for the
ruling, the ordering constraint, and what the sibling's owner must do. This change
does not edit that directory, and nothing here is reflected in it.

## Goals / Non-Goals

**Goals:**

- Make eight capabilities' requirement bodies readable to 2.3.0 at ≤500 characters
  each, with no obligation, enumerated item, named evidence field, or scenario
  name lost.
- Establish the rule and the proof procedure the other eleven batches reuse.
- Leave the corpus strictly monotone: after this change, those eight capabilities
  contribute zero length findings, and no other capability changes.

**Non-Goals:**

- Turning `openspec validate --all --strict` green. That is the series exit
  condition (D8), reachable only after the last batch.
- Changing any behaviour, code, installer, test, agent, or documentation.
- Re-litigating what the requirements say. Where a clause is ambiguous, it is
  preserved verbatim rather than clarified (D7).
- Repairing `adopt-openspec-2-compatibility`, or depending on it.

## Decisions

### D1. Condense first; split only at a behaviour boundary

Per requirement, in this order:

1. **Condense.** Rewrite the prose to ≤500 characters, deleting restatement,
   duplicated rationale, and words that carry no obligation, and moving an
   instance list into a scenario of the same requirement **only when the same list
   is already carried by that scenario** (so the move deletes duplication rather
   than demoting an obligation).
2. **Split.** If the condensed form still exceeds 500 characters because it states
   two or more independent behaviours, split at the behaviour boundary: the
   MODIFIED requirement keeps the original name, the first behaviour, and **all**
   existing scenarios (the CLI forbids otherwise); each additional behaviour
   becomes an ADDED requirement with its own name and at least one new scenario.

Applied to batch 1: three requirements condensed (`bounded-compile-prompt-context`
581→493, `plan-manifest-lifecycle` 513→484, `plan-operator-cli` 559→410) and five
split (`adapter-aware-plan-compilation`, `dsh-adapter`,
`durable-plan-supervision`, `orchestrator-module-layout`,
`per-change-conclusion-command`), for 15 deltas over 8 requirements.

Rejected in D5: relocating *scope-defining* enumerations into scenarios to avoid a
split. An enumeration that defines what a prohibition prohibits (the twelve absent
`opsx-plan` surfaces, the seven forbidden supervision surfaces, the seven retained
Python paths) stays in requirement prose, because a reader of the requirement must
be able to see its own scope. `plan-operator-cli` shows the line: its twelve-item
surface list stays in prose; the one *descriptive* sentence with no `SHALL`
("Plan-level orchestration is the model-level `opsx-orchestrator` route, and
per-change propose, apply, archive, and verify work is upstream OpenSpec") is
dropped from prose, and its two halves live in two places. The plan-level routing
half is stated by the preserved scenario *No operator CLI is required* ("the
documented route is the model-level orchestrator and the upstream OpenSpec
commands"). The per-change half — "per-change propose, apply, archive, and verify
work is upstream OpenSpec" — is **not** in that scenario; it is carried by this
batch's `per-change-conclusion-command` ADDED requirement *Per-change work and
model-level routes replace the conductor*, which states it as an obligation. The
sentence is therefore relocated across two deltas, not preserved verbatim inside
one, and the coverage table records both loci.

### D2. Normative force is preserved by construction, and proved clause by clause

Every rewritten requirement:

- contains `SHALL` or `MUST` in its body (checked);
- keeps at least one `#### Scenario:` block (checked by the CLI as
  `REQUIREMENT_NO_SCENARIOS`);
- keeps every existing scenario name verbatim (checked by the CLI as an ERROR on
  MODIFIED blocks);
- loses no obligation: every `SHALL`/`MUST` clause, every enumerated item inside
  one, and every named evidence field of the original appears either in the
  rewritten prose or in a scenario of the same requirement.

**How a reviewer proves "no obligation lost", requirement by requirement:**

1. Read the original requirement in `git show d699b35:openspec/specs/<cap>/spec.md`
   and number its normative clauses `O1…On`, where an enumerated item inside one
   clause is its own id (`O2a`, `O2b`, …).
2. Read the *Obligation coverage* tables below. Each row names one id, the original
   wording it abbreviates, and the locus that now carries it (`MODIFIED ¶2`,
   `ADDED "…" ¶1`, `Scenario: …`).
3. For each row, check the locus actually carries that obligation. A row whose
   locus is a scenario must have the obligation in a `THEN`/`AND` step, not in
   the scenario's prose framing.
4. Run the per-capability token command in `tasks.md`: it asserts, mechanically,
   that a distinctive phrase from each original clause group survives somewhere in
   the delta file. It is a sample and cannot prove *meaning*; it proves that no
   clause group vanished silently, which is the failure mode a reader misses. The
   coverage tables, not the token lists, are the authority.
5. A clause with no row is a blocking review finding. A row that points at a
   locus that does not carry the clause is the same finding.

The tables are the review surface. The token commands exist so that "we checked"
is not the only evidence.

### D3. Twelve changes, budgeted in requirements per change

The series covers 98 requirements over 22 capabilities. The batch budget is
**at most 10 rewritten requirements per change**, and **capabilities are kept
whole** except where one capability alone exceeds 10 (`plan-handoff-gate`, 18).

Batch 1 is the eight capabilities that carry exactly one over-length requirement.
**Seven of the eight are retirement or supersession statements**; the eighth,
`dsh-adapter`, is not. It is a live installer contract — two install modes with
their "nothing else" rule, `--verify` and `--dry-run` semantics, marker-based
removal of role files, reporting of unattributable artifacts, and the usage
failure — backed by a live `adapters/dsh/install.sh`. It is also the batch's
largest body (1757 characters) and its densest split (four deltas).

That is a feature of the batch, not an oversight. A batch of only retirement
statements would prove the procedure against prose that no running code
implements; carrying `dsh-adapter` here makes batch 1 exercise the
behaviour-boundary rule (D1.2) on text where the boundaries are real and a wrong
split would be visible to an implementer of that installer. The first change is
therefore a genuine probe of the procedure, not a trivial one, and it is the
reason the series can trust the same procedure on the behavioural capabilities in
batches 2–12.

| # | Change | Capabilities (over-length requirements) | Reqs |
|---|---|---|---|
| 1 | **this change** `condense-single-long-requirement-specs` | `adapter-aware-plan-compilation` (1), `bounded-compile-prompt-context` (1), `dsh-adapter` (1), `durable-plan-supervision` (1), `orchestrator-module-layout` (1), `per-change-conclusion-command` (1), `plan-manifest-lifecycle` (1) + Purpose, `plan-operator-cli` (1) + Purpose | 8 |
| 2 | `condense-adapter-model-configuration-specs` | `adapter-model-configuration` (6) | 6 |
| 3 | `condense-adaptive-plan-splitting-specs` | `adaptive-plan-splitting` (7) | 7 |
| 4 | `condense-archive-commit-hygiene-specs` | `archive-commit-hygiene` (8) | 8 |
| 5 | `condense-authoring-contract-specs` | `claude-code-plan-authoring` (3) + Purpose, `conductor-delegation-contract` (3), `task-completeness-gates` (3) | 9 |
| 6 | `condense-adapter-and-installer-specs` | `codex-cli-adapter` (2), `shared-orchestrator-installation` (4), `universal-installer` (2) | 8 |
| 7 | `condense-phase-agent-generation-specs` | `phase-agent-generation` (6) + Purpose | 6 |
| 8 | `condense-plan-authoring-guidance-specs` | `plan-authoring-guidance` (9) | 9 |
| 9 | `condense-plan-handoff-gate-specs-first` | `plan-handoff-gate` requirements 0–9 | 10 |
| 10 | `condense-plan-handoff-gate-specs-second` | `plan-handoff-gate` requirements 10–15, 17, 19 | 8 |
| 11 | `condense-plan-run-observability-specs` | `plan-run-observability` (9) + Purpose | 9 |
| 12 | `condense-reviewer-corrective-handoff-specs` | `reviewer-corrective-handoff` (10) | 10 |

98 requirements in total; the five placeholder Purposes are fixed by the batch
that owns each spec file (D6). Batches 9 and 10 are the only capability split, and
their requirement sets are disjoint, so they may archive in either order; they are
authored in order so that a single writer owns the file at a time.

Why "requirements per change" and not "deltas per change": see D4.

### D4. The 10-delta hint is measured, reported, and not used as the budget

The hint is real (`MAX_DELTAS_PER_CHANGE = 10`) but counts the wrong unit for this
work. Because a delta is one requirement (see Context), splitting a requirement
adds a delta that is not a new review unit, and this corpus needs 98 mandatory
MODIFIED deltas before any split. At batch 1's ratio of 1.9 deltas per
requirement, a 10-delta budget yields ~15 changes; at the 2.4 ratio the denser
capabilities imply, ~25. A 25-change programme for a length lint is not a plan
anyone executes; it is process theatre that also multiplies the number of archive
commits that rewrite spec prose.

So the budget is set on the unit a reviewer actually inspects — the requirement,
whose flawlessness must be proved clause by clause (D2) — at ≤10 per change. The
consequence is recorded rather than hidden:

- each batch's archive run will print
  `Proposal warnings in proposal.md (non-blocking): ⚠ Consider splitting changes
  with more than 10 deltas`;
- `openspec validate <slug> --strict` does not print it, because `validate` never
  builds `ChangeSchema`;
- the archiver records the warning once per batch, with this decision as its
  disposition, as an accepted advisory and not as a finding.

If a reviewer prefers the literal reading, the fallback is to re-cut at ≤10 deltas,
which produces ~25 changes with no change to the remark itself.

### D5. Alternatives considered and rejected

- **Drop `--strict` from repository policy.** Rejected. `AGENTS.md` names
  `openspec validate --all --strict` as *the* validation gate, and F1's disposition
  is explicitly to satisfy the rule rather than to weaken the gate. Dropping
  `--strict` would also silence every future strict finding — placeholder Purposes,
  missing scenarios, missing `SHALL` — to make one class pass. A policy change of
  that scope needs its own change with its own argument, not a side effect of a
  prose cleanup.
- **Pin the CLI below 2.3.0.** Rejected. It does not fix the corpus, it freezes the
  toolchain the repository is otherwise adopting (`adopt-openspec-2-compatibility`
  targets 2.3.0 as the baseline), and it would fail on a clean machine whose only
  available CLI is current. The 500-character rule is also a genuine readability
  constraint, not an accident.
- **Relocate scope-defining enumerations into scenarios** so each requirement
  needs only one delta. Rejected as the default (D1): it separates a prohibition
  from what it prohibits, and it is precisely the silent meaning change D7 exists
  to prevent. It remains available case by case, and is used only where the
  scenario already carries the list.
- **One 98-delta change.** Rejected: unreviewable, un-bisectable, and its archive
  commit rewrites 22 spec files at once, so a single bad rewrite could not be
  isolated without reverting all of it.
- **Rewrite the main specs directly, with no delta.** Rejected: the repository's
  durable change history is the archive, and `openspec archive` is the merge path
  that proves the rebuilt spec still validates. A direct edit leaves no record of
  which obligation changed and no CLI check that the result is well formed. The
  one exception the CLI itself mandates — a placeholder `## Purpose`, which a delta
  cannot replace (D6) — is a direct edit, called out as such in each batch.
- **Change the constant.** Impossible without patching the installed package; out
  of scope and hostile to every other OpenSpec project on the host.

### D6. Placeholder Purposes are a separate finding, fixed where the file is open

The five `Purpose section is still a placeholder` warnings are not part of F1's
length class, but they fail the same gate, and
`VALIDATION_MESSAGES.PURPOSE_IS_PLACEHOLDER` states that a `## Purpose` in a delta
is read only when the capability is created — so the repair must be a direct edit
to the main spec. Each is assigned to the batch that already rewrites that spec
file, so no file is opened by two changes: `plan-manifest-lifecycle` and
`plan-operator-cli` here; `claude-code-plan-authoring` in batch 5;
`phase-agent-generation` in batch 7; `plan-run-observability` in batch 11.

The replacement Purpose must be at least 50 characters, describe what the
capability is for, and must not read as a retirement note only — for the retired
capabilities it states what the capability now constrains, following the wording
already used by `adapter-aware-plan-compilation` and `dsh-adapter`.

### D7. Residual risk: a rewrite can change meaning, and the diff is reviewed for it

The irreducible risk is that condensed prose says something subtly different:
a `SHALL NOT` becomes a `SHALL`, an "or" list becomes "and", a scope qualifier
("for authoring or for split verification") disappears, or an ambiguous clause is
silently clarified.

Controls, in order:

1. **Verbatim preservation of ambiguity.** Where the original is ambiguous — e.g.
   `orchestrator-module-layout`'s "stdlib-only modules that import outside the
   repository" — the clause is carried verbatim. Clarifying it is a different
   change with its own justification.
2. **No word added that carries a new obligation.** Additions are limited to
   connective words; a new `SHALL` clause is never introduced. There is exactly
   one recorded exception, forced by the validator rather than chosen:
   `orchestrator-module-layout`'s ADDED requirement states the indicative "remain
   stdlib-only" as "SHALL remain", because a requirement body without `SHALL` or
   `MUST` fails strict validation. The obligation is the same one the original
   states; only its modal force is made explicit, and the coverage table records
   the conversion as its own row instead of leaving it in the diff.
3. **Polarity audit.** The reviewer diffs `SHALL`/`SHALL NOT`/`MUST`/`MUST NOT`
   sentence by sentence, direction by direction, against the coverage table.
4. **Enumeration audit.** Every item of a preserved enumeration is matched one for
   one; a shortened list is a blocking finding.
5. **Scenario-name diff.** The CLI enforces the invariant; the reviewer also reads
   the preserved scenario bodies for accidental edits (they should be byte-identical
   apart from whitespace).
6. **`git diff` shape.** After archive, `git diff <pre-archive> -- openspec/specs`
   must be exactly the eight files, with requirement names and scenario names
   unchanged at the `### Requirement:` / `#### Scenario:` level except for the five
   deliberate `## ADDED` blocks.

A rewrite that cannot pass 1–6 is reverted to a split rather than argued through.

### D8. Completion and claim discipline

This change may claim exactly four things when implemented: its own
`openspec validate <slug> --strict` is `0`; every rewritten requirement is ≤500
characters by the validator's own extraction; the scenario set is preserved; and
the Python suite plus the phase-agent drift check still pass.

It may **not** claim `openspec validate --all --strict` green. That is the series
exit condition, and it stays red until batch 12 lands, because the other 14
capabilities still carry 90 over-length requirements. `tasks.md` § 9 carries that
gate as a `(manual)` series task that must remain unchecked on this change and is
reported to the operator, not hidden.

## Series coordination: the operator's supersession ruling (2026-12-10)

**Operator decision, recorded 2026-12-10:** this series supersedes
`adopt-openspec-2-compatibility` tasks 5.1–5.22 **in full** — all 22 capabilities,
not only the eight in batch 1.

The reason is structural, not preferential. That change declares all 22
capabilities modified and intends to author the deltas at apply time; this series
carries the obligation audit, the coverage tables, and the length instrumentation
that make a rewrite checkable. Two independent delta sets for the same 98
requirements would be two different wordings of one contract, and nothing would
decide which is authoritative.

Consequences, stated as constraints on the sibling rather than as work done here:

- The sibling **keeps** its CLI-compatibility work (supported baseline, project-scope
  skills, implementer apply-guidance lookup, shipped guidance names, the 2.3.0
  validation documentation) and **must drop** its spec-rewrite tasks 5.1–5.22. Its
  Modified Capabilities list must shrink accordingly, to whatever its remaining
  deltas actually touch.
- Open coordination item the ruling does not name: the sibling's task 4.1 replaces
  the five placeholder Purposes by direct main-spec edit, which is the same work
  D6 assigns here to batches 1, 5, 7 and 11. Both cannot do it. This note flags it
  for the sibling's owner to resolve; it is not claimed as superseded by the
  5.1–5.22 ruling, and this change does not touch it.
- **Ordering constraint:** batch 1 of this series archives **before**
  `adopt-openspec-2-compatibility`.
- Why ordering matters: if the sibling lands first, it writes differently-worded
  bodies into these eight specs, and this batch's MODIFIED blocks — written against
  `d699b35` — would then replace them silently, with no record that two rewrites
  had occurred and no audit of the earlier wording.

**This change cannot edit the sibling.** It is another owner's untracked work, and
nothing here has been reflected there. The supersession takes effect only when the
sibling's owner acts on this decision; until then the sibling as written still
claims tasks 5.1–5.22. `tasks.md` 8.2 records the ruling as a coordination task for
that owner and does not attempt the edit.

## Batch 1 dispositions

Lengths are the validator's extraction. "Deltas" is the count of MODIFIED plus
ADDED requirements in that capability's delta file.

| Capability | Original | Disposition | New bodies | Deltas | Scenarios |
|---|---|---|---|---|---|
| `adapter-aware-plan-compilation` | 841 | split | 497 + 300 | 2 | 3 kept + 1 new |
| `bounded-compile-prompt-context` | 581 | condense | 493 | 1 | 3 kept |
| `dsh-adapter` | 1757 | split (4 behaviours) | 195 + 476 + 340 + 448 | 4 | 5 kept + 3 new |
| `durable-plan-supervision` | 840 | split | 419 + 420 | 2 | 2 kept + 1 new |
| `orchestrator-module-layout` | 608 | split | 297 + 309 | 2 | 2 kept + 1 new |
| `per-change-conclusion-command` | 905 | split | 471 + 433 | 2 | 3 kept + 1 new |
| `plan-manifest-lifecycle` | 513 | condense + Purpose | 484 | 1 | 2 kept |
| `plan-operator-cli` | 559 | condense + Purpose | 410 | 1 | 2 kept |

## Obligation coverage (batch 1)

Each row is one normative clause of the main-spec requirement at `d699b35`, or one
enumerated item inside such a clause, and the locus that now carries it. `M` is the
MODIFIED requirement's paragraph, `A "…"` is an ADDED requirement, `S:` a scenario.

### `adapter-aware-plan-compilation` — "The compile capability is superseded by read-only validation"

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | SHALL be treated as retired | M ¶1 |
| O2 | SHALL impose no obligation on plan authoring, plan review, or split verification | M ¶1 |
| O3a | no requirement SHALL mandate that a plan be compiled | M ¶1 "a compiled plan" |
| O3b | … that a TOML manifest be produced, loaded, or verified | M ¶1 |
| O3c | … that a compile adapter be selected | M ¶1 |
| O3d | … that a `controller` model or compile client be available | M ¶1 |
| O4a | exact and unique change slugs | A "Superseded structural checks…" ¶1 |
| O4b | resolvable dependencies | same |
| O4c | phase membership | same |
| O4d | a valid document shape | same |
| O4e | SHALL be checked by the stdlib read-only validator documented in `plan-authoring-guidance` | same |
| O4f | which reads a plan document and writes nothing | same |
| O5 | compiler remains present until the gated retirement change deletes it | M ¶2 |
| O6 | SHALL NOT be a prerequisite for authoring or split verification before then | M ¶2 |

### `bounded-compile-prompt-context` — "Prompt-bounding obligations are retired with the compile prompt"

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | SHALL be treated as retired | M ¶1 |
| O2 | no obligation on plan authoring, plan review, or split verification | M ¶1 |
| O3a | no requirement SHALL mandate a prompt budget | M ¶1 |
| O3b | … an example-selection order | M ¶1 |
| O3c | … an archived-plan exclusion | M ¶1 |
| O3d | … an argv-size guard | M ¶1 |
| O3e | rationale: no compile prompt is assembled or delivered | S: "No prompt is delivered to any process" (same wording in the original scenario) |
| O4 | validation SHALL be a direct read by the stdlib read-only validator in `plan-authoring-guidance` | M ¶2 |
| O5 | plan-archive size SHALL NOT affect authoring self-check cost or content | M ¶2 |

### `dsh-adapter` — "The dsh installer deploys authoring guidance only"

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | `install.sh` SHALL support `--global` | M ¶1 |
| O2 | `--global` installs the support README and `plan-authoring.md` to the global dsh support directory | M ¶1 |
| O3 | `--project <path>` installs the same two files to the project support directory | M ¶1 |
| O4 | … and nothing else, in either mode | M ¶1 |
| O5 | `--verify` / `--dry-run` modifiers apply to the selected mode | A "…verifies and previews…" ¶1 |
| O6 | `--verify` asserts retained present / retired absent, writes nothing | same |
| O7 | `--dry-run` reports what would be installed and removed, writes nothing | same |
| O8 | the adapter is authoring-only | A "The dsh adapter installs no executable artifact" ¶1 |
| O9a | SHALL NOT deploy a worker shim | same |
| O9b | … an `opsx-implementer` / `opsx-reviewer` / `opsx-archiver` role instruction file | same |
| O9c | … any other executable artifact | same |
| O9d | … including `plan_validator.py` and the `opsx-validate` entry point that `shared-orchestrator-installation` places for the adapters that install the shared payload | same |
| O9e | rationale: DSH execution unsupported; execution belongs to the OpenCode orchestrator | same ¶1 |
| O10 | SHALL remove a previously deployed role instruction file carrying the generator marker | A "…removes attributed role files only" ¶1 |
| O11 | SHALL report and leave in place one that does not carry it | same |
| O12a | rationale: the repository ships no shim source to re-render | same ¶1 |
| O12b | rationale: an installed shim carries no generator marker | same ¶1 |
| O13 | `--verify` SHALL report that path without failing | same ¶1 |
| O14 | `--verify` SHALL exit zero when the two retained authoring files are present | same ¶1 |
| O15 | SHALL fail with a usage message when no valid mode is provided | A "…verifies and previews…" ¶1 |

### `durable-plan-supervision` — "This capability is retired and imposes no obligation"

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | No requirement of this capability SHALL apply | M ¶1 |
| O2 | retired; no obligation on plan execution, review, archive, handoff, model configuration, installation, or documentation | M ¶1 |
| O3a | no requirement SHALL require a supervision ledger | M ¶1 |
| O3b | … a supervised job | M ¶1 |
| O3c | … a watchdog | M ¶1 |
| O3d | … a supervised service | M ¶1 |
| O3e | … a supervised agent | M ¶1 |
| O3f | … a broker-mediated approval | M ¶1 |
| O3g | … a supervision projection | M ¶1 |
| O4 | native execution authority is the OpenCode `opsx-orchestrator` | A "Native execution authority…" ¶1 |
| O5a–O5f | its run ledger, human gates, acceptance tiers, review convergence, split materialization, handoff record | same ¶1 |
| O6a–O6d | owned by `plan-handoff-gate`, `task-completeness-gates`, `adaptive-plan-splitting`, `reviewer-corrective-handoff` | same ¶1 |
| O7 | data already written to a supervisor store SHALL be left in place | same ¶1 |
| O8 | … and SHALL NOT be read as authority for a native run | same ¶1 |

### `orchestrator-module-layout` — "This capability is retired and imposes no obligation"

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | No requirement of this capability SHALL apply | M ¶1 |
| O2 | the deterministic entrypoint, runtime package, and supervisor package are deleted | M ¶1 |
| O3a | no requirement **derived from this capability** SHALL constrain module layout (the qualifier scopes O3b–O3e) | M ¶1 |
| O3b | … import direction | M ¶1 |
| O3c | … entrypoint surface | M ¶1 |
| O3d | … test mirroring | M ¶1 |
| O3e | … partial-install diagnosis | M ¶1 |
| O4a–O4g | the seven retained Python surfaces, named | A "Retained repository Python surfaces…" ¶1 |
| O5 | remain stdlib-only modules that import outside the repository | same (verbatim, including its ambiguity — D7.1) |
| O6 | covered by their own capabilities | same |
| O7 | modal conversion, recorded rather than silent: the original states this indicatively ("remain stdlib-only"), the delta states "SHALL remain stdlib-only" | same. Justification: strict validation fails a requirement body with no `SHALL`/`MUST`, so an ADDED requirement cannot carry the original's indicative mood. The obligation is unchanged — the same seven surfaces, the same stdlib-only property, the same ambiguity preserved — and only its modal force is made explicit, which is the one exception D7.2 records. |

### `per-change-conclusion-command` — "The `/opsx-ship` conductor is retired with no successor route"

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | SHALL be treated as retired | M ¶1 |
| O2a | no obligation to accept a change id | M ¶1 |
| O2b | … an ordered step list | M ¶1 |
| O2c | … a retry budget | M ¶1 |
| O2d | no obligation to drive a single change to conclusion in one invocation | M ¶1 |
| O3a–O3f | no supported entrypoint, installer inventory entry, skill, command, generated output, or live operator instruction SHALL install, invoke, or route `/opsx-ship` | M ¶2 |
| O4 | no compatibility alias, deprecation shim, or forwarding wrapper SHALL be provided | M ¶2 |
| O5 | per-change propose/apply/archive/verify SHALL be served by upstream OpenSpec commands and skills | A "Per-change work and model-level routes…" ¶1 |
| O6a | supported model-level route: a named Markdown implementation plan | same |
| O6b | … a standalone already-authored change, both driven by `opsx-orchestrator` | same |
| O7 | archived records, completed plans, historical notes SHALL retain wording and SHALL NOT be read as a supported route | same ¶1 |

### `plan-manifest-lifecycle` — "This capability is retired and imposes no obligation"

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | No requirement of this capability SHALL apply | ¶1 |
| O2a | no requirement SHALL require a TOML manifest to be produced | ¶1 |
| O2b | … archived | ¶1 |
| O2c | … loaded, verified, or kept in step with a Markdown plan | ¶1 |
| O2d | … a JSON execution state | ¶1 |
| O2e | … a supervisor-written completion record | ¶1 |
| O3 | a plan is a Markdown document authored to `core/plan-authoring.md`, validated read-only, read by `opsx-orchestrator` | ¶2 |
| O4 | historical manifest and state files SHALL be retained untouched | ¶2 |

### `plan-operator-cli` — "This capability is retired and imposes no obligation"

| Id | Original clause (abbreviated) | Locus |
|---|---|---|
| O1 | No requirement of this capability SHALL apply | ¶1 |
| O2 | there SHALL be no `opsx-plan` command surface | ¶1 |
| O3a–O3l | no subcommand, flag, exit-code contract, plan resolution order, batch gate, reset, log, model-inspection, doctor, notification, lock, or autopilot behaviour SHALL be required | ¶1 |
| O4 | no operator documentation SHALL describe one | ¶1 |
| O5 | SHALL NOT be reintroduced as an alias, a shim, or a compatibility wrapper | ¶2 |
| D1 | descriptive only, no `SHALL`: plan-level work is the `opsx-orchestrator` route, and per-change propose, apply, archive, and verify work is upstream OpenSpec | Two loci, not one: the plan-level routing half in S: "No operator CLI is required"; the per-change half in this batch's `per-change-conclusion-command` ADDED requirement "Per-change work and model-level routes replace the conductor" ¶1. It is not preserved verbatim inside this capability's delta. |

## Series allocation

Requirement counts per batch are the CLI's, not the brief's. The five `+ Purpose`
markers are the direct main-spec edits of D6.

| Batch | Reqs | Deltas (estimate) | Notes |
|---|---|---|---|
| 1 | 8 | 15 (measured) | the only batch whose delta count is known |
| 2 | 6 | 12–16 | `adapter-model-configuration` bodies reach 1931 |
| 3 | 7 | 12–16 | one body is 2500 |
| 4 | 8 | 12–16 | |
| 5 | 9 | 14–18 | includes one Purpose |
| 6 | 8 | 12–16 | |
| 7 | 6 | 12–16 | includes one Purpose |
| 8 | 9 | 16–20 | one body is 4547: expect 6+ deltas for it alone |
| 9 | 10 | 16–20 | |
| 10 | 8 | 12–16 | |
| 11 | 9 | 14–18 | includes one Purpose |
| 12 | 10 | 16–20 | |

Batch 8 is the one to re-examine first: a 4547-character body probably needs
splitting at more than one behaviour boundary, and if its batch cannot stay at ≤10
requirements it is re-cut into two before it is proposed, never overfilled.

## Authoring-time verification record

Run from the repository root at `d699b35` unless stated. Exit codes are as
observed; nothing here is inferred.

| Command | Result |
|---|---|
| `openspec --version` | `2.3.0`, exit `0` |
| `openspec validate --all --strict` | exit `1`, `Totals: 7 passed, 22 failed (29 items)` before this change was added; `8 passed, 22 failed (30 items)` with it |
| `openspec validate --all --strict --json` | exit `1`; 98 length warnings over 22 specs; 5 placeholder-Purpose warnings |
| `cat …/validation/constants.js` | `MAX_REQUIREMENT_TEXT_LENGTH = 500`, `MAX_DELTAS_PER_CHANGE = 10`, `MAX_WHY_SECTION_LENGTH = 1000` |
| `openspec validate --help` | no threshold, ignore, or downgrade option |
| `openspec validate <tmp-change> --strict` with 11 requirement deltas (in `/tmp/opencode/ostest`) | exit `0`, no delta-count message |
| `openspec archive <tmp-change> --yes` for the same change | exit `0`, prints `⚠ Consider splitting changes with more than 10 deltas` |
| `openspec validate <tmp-change> --strict` with a MODIFIED that drops a scenario | exit `1`, `ERROR … omits scenario(s) the current spec still has` |
| `node -e "ChangeSchema.safeParse(…)"` on the 11-delta change | `too_big` at path `deltas`, i.e. the limit lives in the schema the `validate` path never uses |
| `node …/check.mjs openspec/changes/condense-single-long-requirement-specs/specs/*/spec.md` | 15 requirements, longest 497, all `ok` |

The `/tmp/opencode/ostest` probes are disposable projects outside this repository;
they are how the delta semantics and the scenario-loss ERROR were established
rather than assumed.
