# Design: replace-plan-compile-dependency-with-readonly-validation

## Context

See `proposal.md` — Why. The current state that shapes this design:

- `opsx-plan compile` is an execution path, not a check. It assembles a prompt,
  spawns a client with a resolved `controller` model, extracts TOML from the
  model's answer, then loads the result as a manifest. The loaded manifest
  requires `implement_invoke`, `review_invoke`, and `archive_invoke`, so a
  structural question — "is this slug duplicated?" — is answered only by a
  process that needs a model, a subprocess, and a manifest schema.
- Four instruction families depend on it today: the OpenCode `/opsx-plan`
  command, `core/plan-authoring.md` plus its adapter copies, the Claude authoring
  skill and `opsx-plan-author` agent (with a plugin copy), and the Codex
  authoring skill (with plugin copies). Two agent bodies also depend on it:
  `opsx-orchestrator`'s split requirement and `opsx-split-materializer`'s
  "Commit and verify" section, which returns `blocked` when the compiler is
  absent.
- The plan that governs this change is itself a plan document,
  `openspec/plans/agent-first-architecture-overhaul-plan.md`. It is the
  highest-fidelity sample of the format the validator must accept: frontmatter
  with `acceptance` and `human_gates`, eight phases' worth of change blocks, a
  required `## Capability Ownership` section carrying a disposition table, and
  the closing sections.
- OpenSpec strict validation rejects a capability spec whose requirement set is
  empty, and the archive flow does not delete a synced capability directory.
  That constrains how a capability can be "retired" here (decision D7).

## Goals / Non-Goals

**Goals**

- One stdlib, read-only structural validator that answers, without a model, a
  subprocess, a cache, or an output file, whether a plan document has the shape
  the model-level orchestrator, the split materializer, and the change writer
  rely on.
- Every instruction source this change owns names that validator and no longer
  requires compilation for authoring or split proof.
- The surviving Markdown semantics stay normatively recorded: phases, exact slugs
  and dependencies, acceptance and per-node overrides, `human_gates`,
  scope/out-of-scope, executable success parameters, authorized splits and
  obligation maps, completion criteria.

**Non-Goals**

- Deleting the compiler, the manifest, or any runtime module. That is the gated
  retirement change.
- A second plan representation, a parsed plan cache, a lock file, a run ledger, a
  TOML emitter, or any execution behavior. The validator has no output artifact
  other than diagnostics.
- Changing split authority, eligibility, freeze, or binding semantics.
- Installing the validator. The inventory change owns installation, presence
  checks, and the out-of-checkout smoke test.

## Decisions

### D1. The validator contract

**Input.** Exactly one positional argument: the path to a plan document. No
flags. Any other invocation — no argument, more than one argument, a path that is
missing, a directory, or a file that cannot be decoded as UTF-8 — is a usage
error.

**Behavior.** Read the file once, parse it structurally, and emit diagnostics.
The parser is a small stdlib reader for the documented shape, not a general YAML
or Markdown implementation: frontmatter scalars and block sequences, the
documented `split_authorizations` mapping shape, ATX `##`/`###` headings, and
per-change `**Field:**` paragraphs. It never interprets prose.

**Diagnostics.** One line per failure on stdout:

```
<plan-path>:<line>: <CODE>: <message>
```

`<message>` names the offending slug, edge, gate, section, or split field and
says what the validator expected. Lines are sorted by line number, then code, so
two runs over one document produce byte-identical output. A document with no
diagnostic prints nothing.

**Exit codes.**

| Code | Meaning |
|---|---|
| `0` | The document satisfies every check; no diagnostic printed |
| `1` | At least one diagnostic was printed |
| `2` | Usage or I/O error: no path, more than one path, missing path, unreadable path, undecodable content |

`1` and `2` are deliberately distinct so a caller can tell "this plan is wrong"
from "I could not run the check", and so a self-check can report an unavailable
entry point honestly rather than as an authoring defect.

**Non-capabilities.** The validator writes no file (no `/tmp` output, no
manifest, no cache), keeps no state between runs, dispatches nothing, spawns no
subprocess, opens no network connection, and materialises no authoritative or
secondary copy of the plan. It imports only the standard library and never
imports the deterministic runtime (`orchestrator`, `lib.orchestrator`, or
`lib.supervisor`). Two runs leave the worktree unchanged.

### D2. Why `scripts/plan_validator.py` plus a thin `scripts/opsx-validate`

The plan requires a stdlib module that the inventory change can install as data
next to an executable entry point. The split follows the repository's existing
shape (`scripts/generate-phase-agents.py` is a module with a CLI entry): the
module holds the parse, the checks, and `main(argv)`; `scripts/opsx-validate` is
a short `#!/usr/bin/env python3` shim that resolves `plan_validator.py`, delegates
`main`, and returns its exit code. A missing module is reported by the shim as a
usage error naming the missing path, not as an import traceback.

The shim resolves the module in this order, relative to its own resolved path:
its own directory (the checkout `scripts/` layout), then
`../lib/opsx-controller/plan_validator.py` (the global installed layout
`~/.local/bin/opsx-validate` with
`~/.local/lib/opsx-controller/plan_validator.py`), then `../lib/plan_validator.py`
(the project installed layout `.opsx-controller/bin/opsx-validate` with
`.opsx-controller/lib/plan_validator.py`). Those two installed layouts are the
paths the plan's inventory change creates; declaring the search order here keeps
the entry point working in all three layouts without this change installing
anything.

### D3. Why a new entry point named `opsx-validate`, not `opsx-plan`

`opsx-plan` is the deterministic controller CLI. Reusing its name would (a) make
an installed `opsx-plan` ambiguous between two contracts, (b) invite the
validator to grow subcommands until it becomes the runtime again, and (c) leave
instructions unable to say "this step needs no deterministic runtime" truthfully.
A distinct name states the contract: read one plan, report its shape, exit. The
name also gives the retirement change a clean line to delete `opsx-plan` on
without touching `opsx-validate`, which the inventory change retains as a
supported artifact.

### D4. Complete check table

`<line>` is the line of the offending heading, change field, frontmatter key, or
split field.

| # | Check | Failure code | Example diagnostic subject |
|---|---|---|---|
| 1 | Frontmatter block present and parseable | `FRONTMATTER_MISSING`, `FRONTMATTER_MALFORMED` | the missing or unparseable key |
| 2 | Documented section set present: `## Purpose`, `## Capability Ownership`, at least one `## Phase N:` containing at least one `### Change:` block, `## Recommended Sequence`, `## Overall Completion Criteria`, `## Explicit Non-Goals`, `## Suggested Manual Gates` | `SECTION_MISSING` | the section name |
| 3 | No documented section repeats | `SECTION_DUPLICATE` | the repeated section name and both lines |
| 4 | `## Capability Ownership` accepted with or without a disposition table; an empty section is valid | — (never a failure) | — |
| 5 | Every `### Change:` heading has an exact, backticked, kebab-case slug | `CHANGE_HEADING_MALFORMED` | the heading line |
| 6 | Change slugs are unique across the document | `CHANGE_SLUG_DUPLICATE` | the duplicated slug |
| 7 | Every change sits inside a phase block; no phase has zero change blocks | `CHANGE_OUTSIDE_PHASE`, `PHASE_WITHOUT_CHANGES` | the change slug or phase heading |
| 8 | Each change body carries `**Purpose:**`, `**Depends on:**`, `**Capability:**`/`**Capabilities:**`, `**Scope:**`, `**Out of scope:**`, `**Success parameters:**` once each, with at most one `**Acceptance:**` | `CHANGE_FIELD_MISSING`, `CHANGE_FIELD_DUPLICATE` | the field name and change slug |
| 9 | Every backticked slug in a `**Depends on:**` paragraph resolves to a change in the document | `DEPENDENCY_UNKNOWN` | the dependency slug and its dependent |
| 10 | Every `Phase N` reference resolves to a declared phase | `DEPENDENCY_PHASE_UNKNOWN` | the phase number and its dependent |
| 11 | The dependency graph is acyclic, including self-dependency | `DEPENDENCY_CYCLE` | the cycle's slug list |
| 12 | `human_gates` is a list and every entry is an exact kebab-case slug that resolves to a `### Change:` heading; a non-scalar, non-slug, or unresolved entry is a diagnostic and is never silently dropped | `HUMAN_GATE_UNKNOWN`, `FRONTMATTER_MALFORMED` | the gate slug or the malformed entry |
| 13 | `human_gates` has no duplicate entry | `HUMAN_GATE_DUPLICATE` | the repeated slug |
| 14 | Plan `acceptance` is a scalar in `poc`/`phase`/`release`; absent resolves to `poc`; a list or mapping value is a diagnostic; every node `**Acceptance:**` is a scalar in the same domain | `ACCEPTANCE_INVALID` | the key, value, and the change slug for a node override |
| 15 | Each split entry names a parent that is a declared `### Change:` heading, and exactly one entry exists per parent slug | `SPLIT_PARENT_UNKNOWN`, `SPLIT_PARENT_DUPLICATE` | the split index, the parent slug, and both lines for a duplicate |
| 16 | `children` is present and non-empty, holds at least two entries, and every child is an exact kebab-case slug, unique inside the entry, not equal to its parent, and declared by no other entry | `SPLIT_CHILD_INVALID` | the split index and the defective child list |
| 17 | `child_dependencies` and `obligation_map` are mappings keyed by exactly that entry's children, and each `child_dependencies` value is a scalar or a list of slugs — a nested mapping or other non-list value is a diagnostic, never an empty list | `SPLIT_FIELD_INVALID` | the split index, the foreign or missing child key, or the malformed value |
| 18 | No split child depends on the parent | `SPLIT_DEPENDENCY_ON_PARENT` | the split index and child |
| 19 | Every split dependency resolves to a declared change or an authorized child | `SPLIT_DEPENDENCY_UNKNOWN` | the split index and dependency slug |
| 20 | Every backticked predecessor in the parent's `**Depends on:**` paragraph appears in at least one declared child's `child_dependencies` list | `SPLIT_PREDECESSOR_DROPPED` | the split index and the dropped predecessor slug |
| 21 | The graph with the parent replaced by the children is acyclic, where each remaining change's edges include both exact slugs and `Phase N` edges (the children take the parent's place in its phase) | `SPLIT_CYCLE` | the split index and the cycle |
| 22 | Every `obligation_map` identifier appears verbatim in the parent change's own `**Scope:**` or `**Success parameters:**` text | `SPLIT_OBLIGATION_UNKNOWN` | the split index, the child, and the identifier |
| 23 | No obligation identifier appears under two children | `SPLIT_OBLIGATION_DUPLICATE` | the split index and the identifier |
| 24 | No child has an empty obligation list | `SPLIT_OBLIGATION_EMPTY` | the split index and the child |
| 25 | `aggregate_exit` is non-empty after trimming; an unquoted value that parses to null or carries only a comment counts as empty, while a quoted scalar is always literal content | `SPLIT_AGGREGATE_EXIT_EMPTY` | the split index |
| 26 | A required split field is present and well formed (`parent`, `children`, `child_dependencies`, `obligation_map`, `aggregate_exit`) | `SPLIT_FIELD_MISSING` | the split index and field name |
| 27 | A present `split_authorizations` field is a list of mappings; a non-empty scalar or a mapping is a diagnostic, while an omitted, empty, or explicitly null field means no entries | `FRONTMATTER_MALFORMED` | the field name and the found shape |

### D4a. Obligation totality: what the plan alone proves

The amended plan defines this change's split obligation in these words, which are
the authority for this section:

> split-authorization exactness (parent, exact children, remapped dependencies,
> every mapped parent obligation resolved to exactly one child and traceable to
> the parent's own text, non-empty aggregate exit; completeness of the obligation
> map is a review judgment, not a validator proof)

Both halves of that sentence are normative: the second half bounds what the
validator may claim, and does not relax what an authorization requires. The
validator's only input is the plan document, so its obligation checks are defined
over data the document actually carries — the parent change's own `**Scope:**`,
`**Success parameters:**`, and `**Depends on:**` paragraphs — and no new plan
field is introduced.

**The validator proves** (D4 checks 15–27):

- exactly one `split_authorizations` entry per parent slug, and that parent is a
  `### Change:` heading;
- `children` present and non-empty, at least two entries, every child an exact
  kebab-case slug, unique inside the entry, not equal to its parent, and no child
  reused across entries;
- `child_dependencies` keys exactly the declared children and every value is a
  list of slugs, every value resolves to a declared change or a declared child,
  the child graph is acyclic, and every backticked predecessor in the parent's
  `**Depends on:**` paragraph survives on at least one child;
- each `obligation_map` key is a declared child, every mapped obligation
  identifier appears verbatim in the parent change's own `**Scope:**` or
  `**Success parameters:**` text, and each identifier is assigned to exactly one
  child, with no child's obligation list empty;
- `aggregate_exit` is non-empty after trimming, where an unquoted value that
  parses to null or carries only a comment counts as empty and a quoted scalar is
  always literal content.

A child named by a preauthorization does not yet exist in the document — the
materializer creates it when the entry is selected — so check 16 verifies the
slug *form* and uniqueness of each child rather than requiring a `### Change:`
heading for it. That is also why check 19 accepts a dependency that resolves
either to a declared change or to an authorized child.

Every malformed shape is reported, never swallowed: a scalar or mapping
`split_authorizations` (check 27), a non-scalar `acceptance` (check 14), a
`human_gates` entry that is not a resolvable slug (check 12), and a
`child_dependencies` value that is neither a scalar nor a list (check 17) each
produce a diagnostic. Reading such a value as "absent" would erase a declared
authorization, gate, tier, or edge while reporting a clean plan.

**The validator does not prove, and SHALL NOT be documented as proving:**

- **That no obligation in the parent's prose was left unmapped** — that every
  obligation the parent's prose expresses is named in the map. The document marks
  no obligation spans, and "requirement, finding, success parameter, or deferral"
  is a semantic classification of prose, not a lexical one. Completeness of the
  obligation map is therefore a review judgment: `opsx-orchestrator` makes it when
  it selects an entry and `opsx-split-materializer` makes it when it materializes
  one. The validator proves only that every obligation that *is* mapped is real
  and is resolved to exactly one child.
- **Which child needs which predecessor** — the validator proves a predecessor
  edge is not silently dropped from the child graph (at least one child keeps
  it); whether each individual child needs it remains a judgment.
- **Successor rewiring** — "every existing successor depends on all children" is
  only true after the materializer rewrites the plan, so it is verified by the
  materializer against the approved map, not inferred from the pre-selection
  document.

This is a narrowing of what the validator *claims to prove*, not of what an
authorization *requires*. The requirement is unchanged: an entry is valid only
when every parent obligation appears in exactly one child's map, and a validator
pass remains necessary and not sufficient for split authority. The completeness
judgment stays with `opsx-orchestrator` when it selects an entry and with
`opsx-split-materializer` when it materializes one. `adaptive-plan-splitting` and
`plan-authoring-guidance` state the same split in the same terms as the amended
plan, and each carries one scenario for the provable half and one for the
judgment-only half, so no surface claims the validator proves obligation-map
completeness.

Because an obligation identifier must be text the parent already contains,
authors satisfy the check by naming each obligation with the wording that appears
in the parent's `**Scope:**` or `**Success parameters:**` paragraph; the
reference documents that convention alongside the split shape.

### D4b. Baseline test modifications

`tests/adapters/test_adaptive_plan_splitting.py` is a **change-1 frozen
baseline**. It was created and frozen by the archived change
`preserve-native-orchestrator-contracts` (commit `8dfef51`), whose design says
verbatim: "Later changes consume the suite as-is and must not modify it to pass —
a needed modification is evidence that behaviour changed and must be reported,
not silenced."

This change modifies that file in seven hunks. **The modification is reported
here; it is not silent.** Every hunk is a direct consequence of the sanctioned
compile→validator document change: hunks 1, 2, 4, 6, and 7 narrow or re-word a
documentation anchor this change edits, and hunks 3, 5, and 7 add four new
assertions pinning the validator and the completeness judgment to those same
surfaces. No deterministic split-fixture behaviour assertion was touched.

| # | Test | Modified assertion | Sanctioned change that forced it |
|---|---|---|---|
| 1 | `test_reference_defines_exact_and_model_level_semantics` | `"adds no compiled-manifest key, and opsx-plan compile does not read it"` → `"adds no compiled-manifest key"` | `core/plan-authoring.md` no longer states that `opsx-plan compile` does not read `split_authorizations` (the compile step is no longer described at all) |
| 2 | `test_reference_preserves_obligations_and_dependencies` | `"... appears in exactly one child's obligation_map"` → `"... is named in exactly one child's obligation_map"` | The operator-authorized plan amendment restates obligation totality as "every mapped parent obligation resolved to exactly one child and traceable to the parent's own text" |
| 3 | `test_reference_preserves_obligations_and_dependencies` | **added** `"Completeness of the obligation map is a review judgment, not a validator proof"` | D4a: the reference must record the provable-versus-judgment split the amended plan requires |
| 4 | `test_command_states_no_manifest_or_conditional_surface` | `"adds no compiled-manifest key, opsx-plan compile does not read it"` → `"adds no compiled-manifest key"` | `adapters/opencode/commands/opsx-plan.md` drops the compiler reference (`tasks.md` 3.1) |
| 5 | `test_command_states_no_manifest_or_conditional_surface` | **added** `"checked by the read-only structural validator"` | Same command now names the validator as the split check (`tasks.md` 3.1) |
| 6 | `test_no_child_starts_before_a_clean_bound_revision` | `"compiled graph and hash are verified"` → `"validated node/edge set and plan hash are verified"` | `adapters/opencode/agents/opsx-orchestrator.md` split requirement (`tasks.md` 3.5) |
| 7 | `test_selected_plan_is_unconditional_and_verified` | `"verifying the compiled node set ..."` → `"verifying the validated node set ..."`; **added** `"opsx-validate"` and `"does not replace your own judgment on obligation completeness"` | `adapters/opencode/agents/opsx-split-materializer.md` Commit and verify section (`tasks.md` 3.6) |

Two facts this record states explicitly:

- **No deterministic split-fixture behaviour assertion was touched.** The
  `SplitEligibilityTransitionTests` cases over `tests/adapters/split_fixture.py`
  — eligibility, remap, freeze, binding, ledger, and the two authority paths —
  are byte-identical to the frozen baseline. Every modified assertion is
  documentation-anchored: it reads a markdown instruction surface this change
  edits.
- **No existing assertion was removed.** Hunks 1, 2, 4, and 6 narrow or re-word a
  phrase because the underlying document phrase changed; hunks 3, 5, and 7 add
  anchors. The frozen suite still asserts every split rule it asserted before.

Reverting these edits instead would leave the suite asserting that
`core/plan-authoring.md` and the two agent bodies still describe `opsx-plan
compile`, which this change deliberately removes — the suite would fail against
the accepted instruction surface. That is precisely the "behaviour changed and
must be reported" case the baseline design names, so the edits stand and this
subsection is the report.

### D5. Instruction migration order and exact replacements

The constraint is an intent, not a Git ceremony: **no instruction source may
name a tool that does not exist in the working tree.** A change produces one
commit, at archive time, and the implementer does not commit mid-change, so no
authorized intermediate commit exists and none is required.

The ordering that protects the intent, inside one round:

- the validator source (`scripts/plan_validator.py`, `scripts/opsx-validate`) and
  its tests land first, and the validator test suite passes;
- only after those tests pass are the instruction sources below edited;
- the archiver's single archive commit then contains both, ordered
  validator-first, so "the validator is committed before any instruction points
  at it" is satisfied by one commit whose earlier content is the validator.

An instruction edit is never made against a working tree where
`scripts/opsx-validate` is absent or its tests fail; that is the whole of the
ordering rule. A separate mid-change commit is neither required nor authorized for
this change: the only committer is `opsx-archiver` producing the single archive
commit (or `opsx-repo-hygiene` for a handoff repair), never the implementer.

In that order, apply these replacements so no instruction ever names a missing
tool:

1. `adapters/opencode/commands/opsx-plan.md` — the `Compile self-check:` block
   becomes `Validator self-check:`: run `scripts/opsx-validate <doc>` from the
   repository checkout, or `opsx-validate <doc>` when the entry point is on
   `PATH`; fix every diagnostic and re-run until it exits zero; never invoke a
   `~/.local/bin/opsx-plan` executable; if neither entry point resolves, report
   that the plan was authored but not validated. The frontmatter description
   drops "that `opsx-plan compile` can convert into a runnable plan manifest" in
   favour of "that the read-only validator accepts". Self-verification step 6 and
   the final-response bullets report the validator result instead of the compile
   result, and the `opsx-plan run <plan> --dry-run` reminder is replaced by a
   statement that no compile or dry-run step is required.
2. `core/plan-authoring.md` — the intro states that the Markdown document is the
   direct input to the model-level orchestrator; the `## Document Structure`
   intro drops "compilable" and the compiler reader; `## Machine-Read Compile
   Convention` becomes the validator-checked structural rules (exact slugs,
   dependency existence and acyclicity, phase membership, the section set,
   acceptance domains, human gates, split exactness); `## Capability Ownership`
   is stated to be required in every implementation plan with an optional
   disposition table; the dependency forms drop `deferred` and the independence
   wording that only existed to suppress compiler edges; `## Self-Verification`
   steps 3 and 4 become the validator self-check and the honest unavailable
   report; `## TOML Manifest Authoring` and its `opsx-plan-manifest` pointer are
   deleted.
3. `adapters/claude-code/skills/opsx-plan/SKILL.md`,
   `adapters/claude-code/agents/opsx-plan-author.md`, and
   `plugins/opsx-controller/skills/opsx-plan/SKILL.md` — the skill description
   and the agent body replace the compile self-check with the same validator
   self-check (entry point resolution, diagnostic fixing, honest unavailable
   report) and stop saying that only a Claude Code-backed compile is a truthful
   success report. The agent's numbered step 14/15/16 sequence becomes the
   validator resolution, run, fix, and report sequence.
4. `adapters/codex-cli/skills/opsx-plan/SKILL.md`, then regenerate the Codex
   plugin bundle with `bash adapters/codex-cli/install.sh --plugin` so
   `adapters/codex-cli/plugin/skills/opsx-plan/SKILL.md` and
   `adapters/codex-cli/plugin/opsx-controller/plan-authoring.md` match their
   sources. The `Compile self-check:` section becomes the validator self-check;
   the "no compile adapter" report becomes "no validator entry point resolves";
   the final-response bullets report the validator result and state that no
   compile adapter and no Codex plan-run adapter is needed for authoring.
5. `adapters/opencode/agents/opsx-orchestrator.md` — the split requirement's
   item 6 becomes: run `opsx-validate <PLAN_PATH>` (or `scripts/opsx-validate`
   from the checkout) at the committed revision, verifying the validated node set
   is exactly the chosen nodes, the parent is absent, and every edge matches the
   approved map. The "Do not dispatch any child until …" sentence says the
   validated node/edge set and hash are verified, not a compiled graph.
6. `adapters/opencode/agents/opsx-split-materializer.md` — the Commit and verify
   bullet that runs `opsx-plan compile … --force` becomes
   `opsx-validate <PLAN_PATH>`, with the same node/parent/edge assertions and
   `blocked` when the entry point does not resolve; the output contract's
   `graph.compile_exit` becomes `graph.validate_exit`.

No instruction in that set may keep a fallback compile requirement. The
installed copies under `~/.config/opencode/` are not edited: they take effect
only after a reinstall and a fresh session, which the plan's sequence marks.

### D6. Spec-delta shape

Two capabilities are retired and five amended; the rationale is in the proposal's
capability list. Two points are design-level:

- **Retirement keeps one requirement.** OpenSpec strict validation fails a spec
  with no requirement, and archiving a delta does not delete the capability
  directory. So each retired capability removes every existing requirement (with
  reason and migration) and gains exactly one supersession requirement that
  imposes no compile obligation and points at the validator. That leaves a
  truthful, valid, non-empty spec rather than an empty directory or a
  Purpose-only file still asserting the retired behavior.
- **`plan-manifest-lifecycle` narrows rather than disappears.** Every requirement
  that mandates a manifest, a derived manifest, the loader, or a manifest
  snapshot is removed. The plan-document retirement rule is rewritten so a
  historical manifest is retained as history and never produced or verified. The
  two requirements that never mention compilation — supervision storage leaving
  JSON execution state authoritative, and an interrupted supervised execution not
  recording a false completion — stay in place for the retirement change to
  retire with the supervisor.

### D7. Acceptance-surface enumeration

The change's acceptance surface is exactly this list; scenarios and tasks cover
only it.

**Error taxonomy.** The validator's terminal states are exit `0` (valid),
exit `1` (diagnostics), and exit `2` (usage/IO). The diagnostic codes in D4 are
the error taxonomy; each names its subject. Every code in D4's table has at least
one dedicated rejection fixture in `tasks.md` 2.2–2.8, and each split code in
check 15–26 has its own named case rather than relying on a neighbour that happens
to emit the same code — several fixtures legitimately emit more than one code, so
set equality between emitted codes and the declared constant set is necessary but
not sufficient. The coverage test therefore asserts both: the emitted code set
equals the module's declared code constant set, and a test parameter is enumerated
explicitly for every declared split diagnostic code, so a code cannot exist
without a case and the claim "every code is tested" is mechanically checked rather
than asserted in prose.

**Scope and registry cases.** Missing input path, extra argument, nonexistent
path, directory path, unreadable file, and undecodable bytes (all exit 2); a
valid document (exit 0); duplicate change slug; malformed and duplicate change
sections; a missing required section; missing or malformed frontmatter; a change
outside every phase and a phase with no change; an out-of-domain plan
`acceptance` and an out-of-domain node `**Acceptance:**`; a non-scalar plan
`acceptance` and a non-scalar node `**Acceptance:**`; an unknown dependency,
a dependency cycle, and a dependency on an undeclared phase; an unknown
`human_gates` slug, a `human_gates` entry that is not a resolvable slug, and a
valid gate resolution; and the split variants named in
D4 checks 15–27. Capability-name aliasing and a registry of "disabled" changes do
not apply: the document has no change registry, and a `deferred` marker is a
compile-only concept this change deliberately stops interpreting.

**Cache invariants.** Not applicable as a cache — the validator has no key, no
memo, and no reuse. What applies is the no-write, no-state, no-subprocess, and
repeatable-output invariant, asserted in two independent ways: a full worktree
manifest (recursive path → size → mtime over the repository root, excluding
nothing) plus `git status --porcelain --ignored`, captured before and after two
consecutive runs and required to be byte-identical; and a static scan of the
module's syntax tree with an **allowlist** over imports, so an unlisted module —
`subprocess`, `pty`, `multiprocessing`, `commands`, `asyncio`, any process- or
network-capable module — fails the test rather than needing to appear on a
denylist. The honest limit is recorded in D7's guards and in the task: a
static-plus-manifest check reduces but does not prove the absence of writes.

**Parity checks.** Every owned self-check surface (OpenCode command, shared
reference, Claude skill and agent, Claude plugin skill, Codex skill and its
regenerated plugin copies) must name the same two invocation forms
(`opsx-validate <plan>`, `scripts/opsx-validate <plan>`) and the same exit
contract. The split instruction and the materializer verification must name the
same command. A single parity test asserts that no owned instruction source
contains a compile self-check requirement and that every one names the validator.
A second parity test asserts the two invocation forms agree: for the valid plan
and for every rejection fixture, `python3 scripts/opsx-validate <plan>` and the
executable `./scripts/opsx-validate <plan>` produce the same stdout and the same
exit code.

**Guards.** No authentication, tenant, or rate limit applies. The guard is
read-only containment: the validator never writes, never executes, never mutates
the plan it reads, and never loads the deterministic runtime. The guard is proved
by the worktree manifest plus the import allowlist described above, and it
inspects both read/fd surfaces: no `open(` call carries a write mode and no
`os.open` call carries `O_WRONLY`, `O_RDWR`, `O_CREAT`, `O_TRUNC`, or `O_APPEND`
as an `os.O_*` attribute or a bare integer flag, with `os` alias imports rejected
so the scan cannot be skipped silently. Its limit is stated rather than implied: a
static scan plus a before/after worktree manifest reduces, but does not prove, the
absence of writes — a write performed by an allowed module through an unanalysed
path, or an `os.open` whose flags are computed at runtime or reached through
`getattr`, would not be caught. It is not a sandbox, and no surface may claim the
validator was proved to write nothing.

## Risks / Trade-offs

- **Validator drift from the real file format.** The reference and the validator
  are two descriptions of one shape, and they can diverge. → The validator's
  required-section and field constants are the single source; a test reads
  `core/plan-authoring.md` and asserts every documented section and change-body
  field name appears in the validator's constants, and the overhaul plan itself
  is exercised as a valid input.
- **Over-strict rejection of legitimate plans.** A structural reader can reject a
  plan a human considers fine. → Unknown frontmatter keys are tolerated, the
  `## Capability Ownership` table is optional, an absent `acceptance` resolves to
  `poc`, only exact backticked slugs and `Phase N` create edges, no prose is
  interpreted, and diagnostics are advisory output rather than a gate on
  authoring.
- **A split rule that reads parent prose can misfire.** Two D4a rules compare an
  entry against the parent change's own text: an obligation identifier must
  appear verbatim in its `**Scope:**` or `**Success parameters:**`, and a
  predecessor must survive on at least one child. Both can reject an entry a
  materializer would accept. → The comparison is plain substring containment over
  two named paragraphs, the reference documents the convention so an author can
  satisfy it deliberately, and the rules are stated as approximations in
  `plan-authoring-guidance`: completeness and per-child predecessor need stay a
  materializer judgment, so a validator pass is necessary and not sufficient for
  split authority.
- **Growth into a manifest or execution engine.** The motivating temptation is
  real: a validator that already parses the plan is one step from emitting TOML
  or resolving models. → The non-capabilities are stated in the design and in the
  spec requirement, the entry point has no flags or subcommands, and installing,
  scheduling, and executing are owned elsewhere.
- **Instructions take effect late.** Edited agent bodies are not what a running
  session reads. → The plan sequence requires a reinstall and a fresh session
  before the updated split requirement or materializer verification is used, and
  this change states that unchanged installed copies under `~/.config/opencode/`
  are not edited.

## Migration Plan

No deployment and no runtime change. Apply in the order of D5: the validator and
its tests land and their suite passes first, then the instruction sources are
edited, then the seven spec deltas. The archiver produces the single commit at
archive time containing all of it, ordered validator-first; no mid-change commit
is required, and no instruction edit is made while the validator is absent or
failing. Rollback is reverting this change's commit; because no production
runtime module or installer changes, rollback has no operational effect beyond
restoring the previous instruction text. Until the inventory change installs the
entry point, every instruction resolves `scripts/opsx-validate` from the
repository checkout; after installation, the same instructions use `opsx-validate`
on `PATH`, and no requirement text changes at that point.

## Open Questions

- Adapter project-guidance snippets
  (`adapters/*/templates/project/*.snippet.md`) and
  `adapters/opencode/support/opsx-controller-state-README.md` still mention
  `opsx-plan` and compile self-checking. They are documentation surfaces that
  change 7 (runtime removal) and change 8 (documentation reconciliation) own, so
  this change leaves them and its parity check covers only the instruction
  sources it owns. Confirm that ownership rather than widening this change.
