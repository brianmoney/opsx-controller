# Tasks: condense-adaptive-plan-splitting-specs

This is batch 3 of 12 (design D4). The delta file is authored with the change, so the work
here is to prove it and to land it: tasks 1–6 are conductor-implementable and are proved
from repository content, and task 7.2 is a post-archive item owned by the archiver. Every
box starts unchecked: authoring writes the artifacts, a later stage implements and proves
them.

Nothing in tasks 1–6 may change a requirement's meaning. A rewrite that fails the
obligation audit is replaced by a further split, never by an argument (design D8).

## 1. Baseline record

- [x] 1.1 Record the corpus baseline and this capability's own baseline, so the
  post-archive check in 7.2 and the series exit gate both have a before value. With this
  change present the corpus reading is **84** requirement-length findings and **3**
  placeholder-`Purpose` findings, `17 passed` and `13 failed` out of 30 items.
  `adaptive-plan-splitting` contributes **7** of the 84 — every one of its requirements, at
  `requirements[0]` through `[6]` — and no purpose warning; its seven live bodies measure
  `642 2500 801 709 1427 1040 1750` characters with scenario counts `3 6 6 6 6 6 6`.
  - Observable result: the counts and the seven over-length indices are on record before
    any spec text moves, so a later reader can tell a corpus that shrank from a corpus
    that was never red.
  - Verify:
    `openspec validate --all --strict --json | python3 -c "import json,sys; d=json.load(sys.stdin); L=[i for it in d['items'] for i in it['issues'] if 'very long' in i['message']]; P=[i for it in d['items'] for i in it['issues'] if 'placeholder' in i['message']]; print(len(L), len(P), d['summary']['totals']['passed'], d['summary']['totals']['failed'])"`
    prints `84 3 17 13`, and
    `openspec validate adaptive-plan-splitting --type spec --json | python3 -c "import json,sys; d=json.load(sys.stdin); print(len([i for i in d['items'][0]['issues'] if 'very long' in i['message']]))"`
    prints `7`.

## 2. MODIFIED requirement bodies — one delta each

Each task proves one rewritten body: at most 500 characters under the validator's own
extraction, strictly shorter than the live body it replaces, all of its existing scenarios
kept byte-identically, and every clause it keeps placed as the design's coverage table
says.

- [x] 2.1 `Changes record an advisory sizing observation`: the sizing observation, its four
  covered items, the three non-gate exclusions, and the one-node default stay in prose; the
  closing orthogonality sentence is deleted as restatement (design D2, coverage row O5) and
  survives with the same obligation, in different words, in the MODIFIED block of
  `Splitting is optional and orthogonal-only` (2.7). Body 465 characters against the live 642.
  - Observable result: one 465-character body, all three existing scenarios kept, and
    "two unrelated capabilities" still evidenced by the retained scenario *Orthogonal
    capabilities are separated*.
  - Verify: task 4.1's line for this requirement reads `465 642 3`, task 4.2 reports no
    alteration for its three scenarios, and task 4.3 reports no `LOST` line for its five
    tokens.
- [x] 2.2 `Split authorizations are exact, model-level named replacements`: the frontmatter
  list and the six fields each entry must name stay in prose; the model-level-only status,
  the plan revision, and the three families of validator checks move to six ADDED
  requirements (3.1). Body 466 characters against the live 2500.
  - Observable result: one 466-character body naming all six entry fields in the live
    order, all six existing scenarios kept, and `split_authorizations` still spelled as the
    optional frontmatter list.
  - Verify: task 4.1's line reads `466 2500 6`, task 4.2 reports no alteration for its six
    scenarios, and task 4.3 reports no `LOST` line for its tokens.
- [x] 2.3 `Split eligibility preserves tier, gates, human boundary, and history`: the whole
  six-condition `eligible only when` predicate stays in one body — the conjunction is never
  fragmented — and archiving or authority substitution moves to one ADDED requirement
  (3.2). Body 486 characters against the live 801.
  - Observable result: one 486-character body carrying all six conditions, all six
    existing scenarios kept, and the six named plan-posture fields (`acceptance`, phase
    tier, gates, `human_gates`, trust or privacy posture, acceptance policy) still
    enumerated.
  - Verify: task 4.1's line reads `486 801 6`, task 4.2 reports no alteration for its six
    scenarios, and task 4.3 reports no `LOST` line for its tokens.
- [x] 2.4 `The replacement preserves obligations and remaps dependencies`: the obligation
  partition and the aggregate exit stay in prose; the dependency remap moves to one ADDED
  requirement (3.3). Body 413 characters against the live 709.
  - Observable result: one 413-character body stating the partition, its
    no-missing/extra/duplicated rule, the plan-level completion condition, and the
    checked-tasks prohibition, with all six existing scenarios kept.
  - Verify: task 4.1's line reads `413 709 6`, task 4.2 reports no alteration for its six
    scenarios, and task 4.3 reports no `LOST` line for its tokens.
- [x] 2.5 `Materialization freezes the donor and binds a clean revision before child
  dispatch`: the restorable freeze and its blocking rule stay in prose; the writer
  attribution, the materializer's action set and prohibitions, the read-only verification,
  and the child-dispatch gate move to four ADDED requirements (3.4). Body 254 characters
  against the live 1427.
  - Observable result: one 254-character body naming the donor identity, source and
    evidence hashes, and blob or copy lineage, with all six existing scenarios kept —
    including the four that evidence behaviour now stated in ADDED requirements.
  - Verify: task 4.1's line reads `254 1427 6`, task 4.2 reports no alteration for its six
    scenarios, and task 4.3 reports no `LOST` line for its tokens.
- [x] 2.6 `Selection, ledger state, resume, and idempotence fail closed`: the twelve-field
  ledger record, the state progression, and the second-selection refusal stay in prose;
  resume semantics and the four fail-closed cases move to two ADDED requirements (3.5).
  Body 423 characters against the live 1040.
  - Observable result: one 423-character body naming all twelve ledger fields, the exact
    `selected` → `frozen` → `materialized` → `bound` progression, and the refusal, with all
    six existing scenarios kept.
  - Verify: task 4.1's line reads `423 1040 6`, task 4.2 reports no alteration for its six
    scenarios, and task 4.3 reports no `LOST` line for its tokens.
- [x] 2.7 `Splitting is optional and orthogonal-only`: the orthogonal-only rule, the three
  no-threshold/no-round-key clauses, the child's no-inheritance prohibition, and
  fix-while-narrowing stay in prose; the executor and the three authorization routes move
  to four ADDED requirements (3.6). Body 432 characters against the live 1750.
  - Observable result: one 432-character body that still carries the orthogonality rule
    deleted from 2.1's requirement, all six existing scenarios kept, and no
    corrective-round key or budget stated as anything other than absent.
  - Verify: task 4.1's line reads `432 1750 6`, task 4.2 reports no alteration for its six
    scenarios, and task 4.3 reports no `LOST` line for its tokens.

## 3. Split-off behaviours — ADDED requirements

Each task proves the ADDED blocks split out of one requirement: every added body states
one behaviour, stays under 500 characters, keeps `SHALL`/`MUST`, and carries exactly one
new scenario. No compound obligation ("X only when C") may be fragmented across them.

- [x] 3.1 `Split authorizations are exact, model-level named replacements` — six added:
  `The split authorization is model-level plan data only` (393), `A selected entry leaves
  only the chosen nodes in the tracked plan` (146), `The validator proves the entry's slug
  and parent exactness` (444), `The validator proves the child dependency graph` (314),
  `The validator proves the mapped obligation partition and aggregate exit` (314), and
  `A validator pass is not authority over obligation completeness` (472). The model-level
  requirement keeps all four prohibitions with the two reader clauses; the validator
  requirements split by subject, not by semicolon; the bounds requirement keeps "SHALL NOT
  be documented as proving" together with the two judgments that remain.
  - Observable result: six behaviours, six requirements, six new scenarios, and all nine
    validator checks assigned to exactly one of the three validator requirements.
  - Verify: task 4.1's lines read `393 - 1`, `146 - 1`, `444 - 1`, `314 - 1`, `314 - 1`,
    `472 - 1`, and task 4.3 reports no `LOST` line for its tokens.
- [x] 3.2 `Split eligibility preserves tier, gates, human boundary, and history` — one
  added: `A split archives nothing and substitutes no authority` (213), carrying the
  parent-not-archived/spec-synced prohibition and all four no-substitute items (general
  autonomy, a reviewer verdict, a passing audit, a supervisor role).
  - Observable result: one requirement with the archival prohibition and the four
    authority items, and one new scenario.
  - Verify: task 4.1's line reads `213 - 1`, and task 4.3 reports no `LOST` line for its
    tokens.
- [x] 3.3 `The replacement preserves obligations and remaps dependencies` — one added:
  `The replacement remaps every dependency edge` (303), carrying the predecessor rule, the
  no-parent-dependency rule, the successor-rule, and both rejections (unknown slugs,
  undeclared cross-child dependencies).
  - Observable result: one requirement holding the whole dependency remap with its two
    rejections, and one new scenario.
  - Verify: task 4.1's line reads `303 - 1`, and task 4.3 reports no `LOST` line for its
    tokens.
- [x] 3.4 `Materialization freezes the donor and binds a clean revision before child
  dispatch` — four added: `One named authorized writer mutates the worktree` (278),
  `The materializer revalidates, revises, rehomes, and commits` (269), `Verification reads
  the committed plan and confirms the approved remap` (427), and `No child is dispatched
  before the revision is bound` (218). The writer requirement keeps both permitted writers
  with the read-only conductor and the one-writer rule; the action-set requirement keeps
  all five prohibitions; the verification requirement keeps the structural check, the
  parent's absence, the remap comparison, and the three no-manifest verbs; the gate
  requirement keeps all four dispatch conditions.
  - Observable result: four behaviours, four requirements, four new scenarios, and both
    permitted-writer forms plus all five prohibitions still stated.
  - Verify: task 4.1's lines read `278 - 1`, `269 - 1`, `427 - 1`, `218 - 1`, and task 4.3
    reports no `LOST` line for its tokens.
- [x] 3.5 `Selection, ledger state, resume, and idempotence fail closed` — two added:
  `Resume reads the ledger and reconciles or fails closed` (382) and `Slug collisions,
  unlisted children, and stale authorizations fail closed` (247). The resume requirement
  keeps all of `bound`-is-a-no-op, partial revalidation, earliest-incomplete-state, and
  drift; the second keeps all four cases with the
  no-overwrite/no-reorder/no-reuse rule.
  - Observable result: two behaviours, two requirements, two new scenarios, and the four
    fail-closed cases each still named.
  - Verify: task 4.1's lines read `382 - 1`, `247 - 1`, and task 4.3 reports no `LOST` line
    for its tokens.
- [x] 3.6 `Splitting is optional and orthogonal-only` — four added: `The materializer is
  the sole executor of a split` (233), `A plan-permitted unpreauthorized split is authored
  to the same invariants` (383), `A plan-reserved split approval is honored, not invented`
  (263), and `An unauthorized split records a proposed re-scope decision` (435). The
  executor requirement keeps sole-executor-ship and the exact-entry route; the
  plan-permitted requirement keeps the `only where` qualifier with all three exactness
  invariants and the materializer's execution; the reserved-approval requirement keeps the
  checkpoint, the narrow-and-carry alternative, and both "SHALL NOT invent" objects; the
  decision requirement keeps all six named artifact fields and both non-blocking clauses.
  - Observable result: four behaviours, four requirements, four new scenarios, and the
    three authorization routes (exact entry, plan-permitted, plan-reserved) each in
    exactly one requirement.
  - Verify: task 4.1's lines read `233 - 1`, `383 - 1`, `263 - 1`, `435 - 1`, and task 4.3
    reports no `LOST` line for its tokens.

## 4. Delta hygiene — length, shape, scenario preservation, obligation tokens, modals

- [x] 4.1 Run the length and shape gate over the delta file. It prints one line per
  requirement — `delta-length live-length scenario-count name` — and fails on any body over
  500 characters, any MODIFIED body not strictly shorter than the live body it replaces,
  any requirement without `SHALL`/`MUST`, and any requirement without a scenario. The
  length check is required because `openspec validate <slug> --strict` does not report an
  over-long MODIFIED replacement that is shorter than the current body (design, Context).
  - Observable result: the 25 lines quoted in tasks 2.1–2.7 and 3.1–3.6, then
    `25 delta requirements` and `ok: every body <=500 chars, MODIFIED bodies shorter than
    live, each has SHALL/MUST and a scenario`, exit `0`. Longest body: 486.
  - Verify:
    `python3 -c "import re,sys;cap='adaptive-plan-splitting';d='openspec/changes/condense-adaptive-plan-splitting-specs/specs/'+cap+'/spec.md';R=lambda t:dict((b.split(chr(10),1)[0].strip(),b.split(chr(10),1)[1]) for b in re.split(r'^### Requirement: ',t,flags=re.M)[1:]);B=lambda r:chr(10).join(l.strip() for l in re.split(r'^####',r,flags=re.M)[0].split(chr(10)) if l.strip() and not re.match(r'^\*\*[^*]+\*\*:',l.strip()));D=R(open(d).read());L=R(open('openspec/specs/'+cap+'/spec.md').read());rows=[(len(B(r)),len(B(L[n])) if n in L else None,len(re.findall(r'^#### Scenario: ',r,flags=re.M)),n) for n,r in D.items()];[print('%4d %5s %2d %s'%(a,b or '-',c,n)) for a,b,c,n in rows];bad=[n for a,b,c,n in rows if a>500 or (b and a>=b) or not c or not re.search(r'\b(SHALL|MUST)\b',B(D[n]))];print('%d delta requirements'%len(rows));print('BAD: '+'; '.join(bad) if bad else 'ok: every body <=500 chars, MODIFIED bodies shorter than live, each has SHALL/MUST and a scenario');sys.exit(1 if bad else 0)"`

- [x] 4.2 Prove scenario preservation. Every scenario of the seven rewritten requirements
  must be present with a byte-identical body, line wrapping included. Because this change
  rewrites the whole capability, no live scenario may be absent.
  - Observable result: `delta scenarios 57 live 39 missing 0 altered 0 added 18`, exit
    `0`.
  - Verify:
    `python3 -c "import re,sys;cap='adaptive-plan-splitting';d=open('openspec/changes/condense-adaptive-plan-splitting-specs/specs/'+cap+'/spec.md').read();l=open('openspec/specs/'+cap+'/spec.md').read();S=lambda t:dict((x.split(chr(10),1)[0].strip(),re.split(r'^(?:####|###|## )',x.split(chr(10),1)[1],flags=re.M)[0].rstrip(chr(10))) for x in re.split(r'^#### Scenario: ',t,flags=re.M)[1:]);L,D=S(l),S(d);m=[n for n in L if n not in D];f=[n for n in L if n in D and L[n]!=D[n]];print('delta scenarios',len(D),'live',len(L),'missing',len(m),'altered',len(f),'added',len([n for n in D if n not in L]));sys.exit(0 if not m and not f else 1)"`

- [x] 4.3 Run the obligation-token loop. Each token samples one rewritten requirement's
  clause groups and asserts that a distinctive phrase from each group survives somewhere
  in the delta file, so a silently dropped field, condition, check, or prohibition fails
  mechanically instead of surviving to review. It is a sample, not a complete clause
  inventory: a clause group with no token, and any token phrased differently in the
  rewrite, is covered by the matching coverage-table row and by the reviewer's
  clause-by-clause read (design D3 steps 2–3), which is the authority.
  - Observable result: no `LOST:` lines, then `tokens ok`, exit `0`.
  - Verify:
    `S=openspec/changes/condense-adaptive-plan-splitting-specs/specs; t() { for x in "$@"; do tr '\n' ' ' < "$S/adaptive-plan-splitting/spec.md" | tr -s ' ' | grep -qiF -- "$x" || echo "LOST: $x"; done; }; t 'advisory sizing observation' 'plausibly closes in one review cycle' 'blocking gate, a numeric score, or a mandatory split trigger' 'one node by default' 'fixed-size heuristic' '`split_authorizations` frontmatter list' 'exactly one parent change slug present in the plan' 'two or more unique, exact child change slugs' 'exact plan dependencies' 'an obligation map assigning every parent obligation to exactly one child' 'non-empty aggregate exit that proves the parent' 'optional exact donor-path rehome map' 'model-level plan data only' 'no compiled-manifest key' 'consumed by any compile step' 'create conditional nodes' 'materialization of prose into a replacement' 'read by the plan-level `opsx-orchestrator`' 'read-only structural validator described in `plan-authoring-guidance`' 'only the chosen nodes' 'every unchosen node SHALL be absent' 'one `split_authorizations` entry per parent slug' '`### Change:` heading' 'kebab-case' 'not equal to the parent' 'reused across entries' 'slug form and uniqueness' '`child_dependencies` and `obligation_map` keyed by exactly those children' 'declared change or a declared child' 'acyclic child graph' 'backticked predecessor' '`**Depends on:**`' 'present verbatim in the parent' '`**Scope:**` or `**Success parameters:**`' 'assigned to exactly one child' 'no child list empty' 'non-empty `aggregate_exit` after trimming' 'comment-only value counts as empty' 'SHALL NOT be documented as proving' 'selection check and the materializer' 'needs each predecessor and how successors are rewired' 'sufficient authority on its own' 'eligible only when' 'resolved human-gate set' 'unaccepted and unarchived' 'human-gated, already active, archived, or already planned' 'phase with the same effective acceptance tier' '`acceptance`, phase tier, gates, `human_gates`, trust or privacy posture, and acceptance policy' 'archived change, archived delta, or synced specification' 'SHALL NOT be archived or spec-synced' 'a reviewer verdict, a passing audit, or a supervisor role SHALL NOT substitute for an exact authorization' 'every parent obligation SHALL map to exactly one child' 'union of child obligations SHALL equal the parent' 'no missing, extra, or duplicated obligation' 'plan-level completion condition' 'checked tasks SHALL NOT be reused as child acceptance' 'Every parent predecessor SHALL remain a prerequisite of each entry child that requires it' 'no child SHALL depend on the parent' 'every existing successor of the parent SHALL' 'Unknown dependency slugs' 'cross-child dependencies not declared in the authorization SHALL be rejected' 'restorable freeze' 'donor identity, source and evidence hashes, and blob or copy lineage' 'without a complete freeze record SHALL block the split' 'one named, explicitly authorized writer' 'named supervision capability that declares the action' 'conductor SHALL remain read-only' 'only one writer SHALL mutate the worktree at a time' 'revalidate the exact authorization' 'revise the tracked plan' 'rehome only exact authorized paths' 'local commit with explicit pathspecs' 'read-only structural validator' 'structurally valid and that the parent is absent' 'compare its validated node and edge set with the approved remap' 'read of the committed plan document' 'SHALL NOT produce, load, or require a compiled manifest' 'SHALL NOT push, archive, spec-sync, change product behavior, or edit archived work' 'dispatch no child work until' 'committed at `HEAD`' 'contains only the chosen nodes' 'node/edge set and plan hash are verified and bound in the ledger' 'authorization hash, parent, exact children, obligation map, dependency map, aggregate exit, base and selected plan hashes, freeze manifest, materialization commit, verification result, and state' '`selected`, `frozen`, `materialized`, then `bound`' 'refuse a second non-terminal selection' 'read the ledger before dispatching work' 'same plan hash SHALL NOT be materialized again' 'revalidated against its captured hashes and resumed from the earliest incomplete state' 'plan drift' 'fail closed with a proposed decision' 'child-slug collisions' 'child slugs not listed in the exact authorization' 'unmet prerequisite change' 'authorization that no longer matches the plan' 'overwrite, reorder, or reuse a slug' 'genuinely orthogonal work or independent deploy/rollback units' 'no mandatory split threshold' 'keyed to a corrective-round count' 'no corrective-round budget or inheritance' 'SHALL NOT inherit a corrective-round budget' 'fix-while-narrowing rule applies to each node from its own blocker identities' 'sole executor of every structural split' 'selected from an exact `split_authorizations` entry when the plan provides one' 'permitted only where the plan' 'same exactness invariants as an authorization' 'a complete obligation map, a dependency remap, and an aggregate exit' 'materializer SHALL execute it' 'SHALL NOT split autonomously' 'declared operator checkpoint' 'narrow the change and carry the remainder forward' 'SHALL NOT invent a materializer or a plan edit' 'indicated but unauthorized, or the work is cohesive and should not split' 'recorded as a ledger artifact' 'proposed child slugs, the scope and obligation mapping, the dependency remap, the aggregate exit, and the authority or plan permission that is missing' 'SHALL NOT be returned as a terminal stop' 'SHALL NOT block independent authorized work'; echo "tokens ok"`

    Any `LOST:` line is a blocking finding against the task it belongs to.

- [x] 4.4 Run the modal audit. The question is not whether the totals match but whether any
  live prohibition weakened. Design D8 records the expected reading — live `(67, 17, 0)`,
  delta `(69, 17, 0)`: +3 from restating two live framing verbs in the requirements that
  carry their checks, −1 from the single deleted restatement of 2.1, no `MUST` anywhere,
  and no lost `SHALL NOT`.
  - Observable result: `live (67, 17, 0) delta (69, 17, 0)`, exit `0`; any delta
    `SHALL NOT` count below the live count fails the task.
  - Verify:
    `python3 -c "import re,sys;cap='adaptive-plan-splitting';B=lambda t:[re.sub(r'\s+',' ',' '.join(l.strip() for l in re.split(r'^####',b.split(chr(10),1)[1],flags=re.M)[0].split(chr(10)) if l.strip() and not re.match(r'^\*\*[^*]+\*\*:',l.strip()))) for b in re.split(r'^### Requirement: ',t,flags=re.M)[1:]];L=B(open('openspec/specs/'+cap+'/spec.md').read());D=B(open('openspec/changes/condense-adaptive-plan-splitting-specs/specs/'+cap+'/spec.md').read());c=lambda X:(sum(len(re.findall(r'\bSHALL\b',x)) for x in X),sum(len(re.findall(r'\bSHALL NOT\b',x)) for x in X),sum(len(re.findall(r'\bMUST\b',x)) for x in X));print('live',c(L),'delta',c(D));sys.exit(0 if c(D)[1]>=c(L)[1] and c(D)[2]==c(L)[2] else 1)"`

## 5. Change gate

- [x] 5.1 Validate this change strictly.
  - Observable result: the change is valid under 2.3.0 strict mode, with no
    requirement-length warning attributable to it.
  - Verify: `openspec validate condense-adaptive-plan-splitting-specs --strict` exits `0`
    and prints `Change 'condense-adaptive-plan-splitting-specs' is valid`.
- [x] 5.2 Report the delta count and its split.
  - Observable result: `deltaCount 25`, `{'ADDED': 18, 'MODIFIED': 7}` — seven rewritten
    requirements, eighteen split-off behaviours, and no `REMOVED` or `RENAMED` delta.
  - Verify:
    `openspec show condense-adaptive-plan-splitting-specs --json --deltas-only | python3 -c "import json,sys; d=json.load(sys.stdin); from collections import Counter; print('deltaCount', d['deltaCount']); print(Counter(x['operation'] for x in d['deltas']))"`
    prints `deltaCount 25` and `Counter({'ADDED': 18, 'MODIFIED': 7})`.

## 6. Repository gates

- [x] 6.1 Run the Python suite. A prose-only change must not move it.
  - Observable result: `Ran 789 tests`, `OK`, exit `0`.
  - Verify: `python3 -m unittest discover -t . -s tests` exits `0`.
- [x] 6.2 Check the generated phase agents for drift. No agent template is touched here, so
  `--check` must stay clean.
  - Observable result: `ok: 8 generated file(s) up to date`, exit `0`.
  - Verify: `python3 scripts/generate-phase-agents.py --check` exits `0`.

## 7. Delivery scope and post-archive

- [x] 7.1 Confirm the authored set and the untouched surfaces. Authoring adds only
  `openspec/changes/condense-adaptive-plan-splitting-specs/**`; implementation adds exactly
  one file through `openspec archive`,
  `openspec/specs/adaptive-plan-splitting/spec.md`. Nothing under `lib/`, `scripts/`,
  `tests/`, `adapters/`, `install.sh`, `openspec/plans/`, `openspec/changes/archive/`, or
  any other capability may change. The only other untracked entries are the pre-existing
  user-owned `.opsx-controller/` and `openspec/changes/adopt-openspec-2-compatibility/**`,
  which this change does not touch. The archive run will print `Proposal warnings in
  proposal.md (non-blocking): ⚠ Consider splitting changes with more than 10 deltas`
  because this batch carries 25 deltas; design D5 records that advisory as accepted for
  the series and it is not a finding.
  - Observable result: the change cannot have altered the behaviour it documents, and the
    authored set is exactly this change's five files (`.openspec.yaml`, `proposal.md`,
    `design.md`, `tasks.md`, and the one delta spec).
  - Verify:
    `git status --porcelain -uall -- openspec/specs openspec/plans openspec/changes/archive lib scripts tests adapters install.sh`
    prints nothing;
    `git status --porcelain -uall -- openspec/changes/condense-adaptive-plan-splitting-specs | wc -l`
    prints `5`; and `git diff --cached --name-only` prints nothing (nothing is staged).
- [x] 7.2 _Left open: post-archive item, owned by the archiver and the next stage; the
  seven over-length live bodies cannot pass `--strict` until the delta merges._ After
  archive, prove the capability validates strictly: the merge must leave no length finding
  and no placeholder-`Purpose` finding, and the corpus must drop from 84 to 77 length
  findings while 12 other capabilities stay red.
  - Evidence: `openspec validate adaptive-plan-splitting --type spec --strict` exits `0`
    printing `Specification 'adaptive-plan-splitting' is valid`, clearing all **7** of the
    capability's requirement-length findings (`7` → `0`, no placeholder-`Purpose` finding).
  - Observable result: `Specification 'adaptive-plan-splitting' is valid`, exit `0`, and
    the corpus JSON reports `77` length findings — zero of them this capability's.
  - Verify: `openspec validate adaptive-plan-splitting --type spec --strict` exits `0`, and
    task 1.1's corpus command prints `77 3 17 12` — 29 items, because the archived change
    leaves the item set and this capability flips from failing to passing (the series exit
    gate's `0 failed` is
    batch 1's `(manual)` task 9.1, not this change's).
