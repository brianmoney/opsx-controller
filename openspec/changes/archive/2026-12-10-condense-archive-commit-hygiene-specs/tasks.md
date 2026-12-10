# Tasks: condense-archive-commit-hygiene-specs

This is batch 4 of 12 (design D4). The delta file is authored with the change, so the work
here is to prove it and to land it: tasks 1–6 are conductor-implementable and are proved
from repository content, and task 7.2 is a post-archive item owned by the archiver. Every
box starts unchecked: authoring writes the artifacts, a later stage implements and proves
them.

Nothing in tasks 1–6 may change a requirement's meaning. A rewrite that fails the
obligation audit is replaced by a further split, never by an argument (design D8).

## 1. Baseline record

- [x] 1.1 Record the corpus baseline and this capability's own baseline, so the
  post-archive check in 7.2 and the series exit gate both have a before value. With this
  change present the corpus reading is **77** requirement-length findings and **3**
  placeholder-`Purpose` findings, `18 passed` and `12 failed` out of 30 items.
  `archive-commit-hygiene` contributes **8** of the 77, at `requirements[0]`, `[1]`, `[2]`,
  `[5]`, `[6]`, `[7]`, `[8]` and `[9]`, and carries no purpose warning; those eight live
  bodies measure `758 583 1089 519 770 642 1383 898` characters. Indices 3 (445) and 4
  (393) are under the limit and are not rewritten.
  - Observable result: the counts and the eight over-length indices are on record before
    any spec text moves, so a later reader can tell a corpus that shrank from a corpus
    that was never red.
  - Verify:
    `openspec validate --all --strict --json | python3 -c "import json,sys; d=json.load(sys.stdin); L=[i for it in d['items'] for i in it['issues'] if 'very long' in i['message']]; P=[i for it in d['items'] for i in it['issues'] if 'placeholder' in i['message']]; print(len(L), len(P), d['summary']['totals']['passed'], d['summary']['totals']['failed'], len(d['items']))"`
    prints `77 3 18 12 30`, and
    `openspec validate archive-commit-hygiene --type spec --json | python3 -c "import json,sys; d=json.load(sys.stdin); print(len([i for i in d['items'][0]['issues'] if 'very long' in i['message']]), len([i for i in d['items'][0]['issues'] if 'placeholder' in i['message']]), [i['path'] for i in d['items'][0]['issues'] if 'very long' in i['message']])"`
    prints `8 0 ['requirements[0]', 'requirements[1]', 'requirements[2]', 'requirements[5]', 'requirements[6]', 'requirements[7]', 'requirements[8]', 'requirements[9]']`.

## 2. MODIFIED requirement bodies — one delta each

Each task proves one rewritten body: at most 500 characters under the validator's own
extraction, strictly shorter than the live body it replaces, all of its existing scenarios
kept byte-identically, and every clause it keeps placed as the design's coverage table
says.

- [x] 2.1 `The change directory is inside the explicit archive commit scope`: the scope
  composition — the two archive paths plus the two existing member classes — stays in
  prose; the narrowness guarantee and the out-of-scope/unstaged rule move to one ADDED
  requirement (3.1). Body 372 characters against the live 758.
  - Observable result: one 372-character body naming both archive paths and both existing
    members in the live order, and both existing scenarios kept.
  - Verify: task 4.1's line for this requirement reads `372 758 2`, task 4.2 reports no
    alteration for its two scenarios, and task 4.3 prints no `LOST:` line.
- [x] 2.2 `The pre-commit staged-set inspection requires the deletion`: the two-direction
  staged-set verification stays in prose **with its `MUST`**; the fail-closed response and
  the untracked-directory no-block rule move to one ADDED requirement (3.2). Body 237
  characters against the live 583.
  - Observable result: one 237-character body that still states the `git diff --cached`
    inspection, the exclusion direction, and `MUST be present` for a tracked change
    directory, with both existing scenarios kept.
  - Verify: task 4.1's line reads `237 583 2`, task 4.2 reports no alteration, and task 4.4
    reports a delta `MUST` count of 1.
- [x] 2.3 `Archiver definitions stay consistent across adapters`: the consistency rule and
  the three covered definition surfaces stay in prose; the five-path retirement inventory
  and the single-reference clause move to two ADDED requirements (3.3). Body 457
  characters against the live 1089.
  - Observable result: one 457-character body that still names
    `adapters/opencode/agents/opsx-archiver.md`, its
    `agent-templates/opsx-archiver.md.tmpl`, and `core/phase-agents/archiver.md` as the
    surfaces covered, with both existing scenarios kept.
  - Verify: task 4.1's line reads `457 1089 2`, task 4.2 reports no alteration, and task
    4.3 prints no `LOST:` line for the three OpenCode paths.
- [x] 2.4 `An archive-only commit is not completion`: condensed in place; nothing is split
  out, because its two sentences state one classification and the reporting consequences
  that follow from it. Body 479 characters against the live 519.
  - Observable result: one 479-character body that still states `implementation_paths` is
    zero, accepted source outside `HEAD`, the handoff-ready classification, the express
    artifacts-only exception, durable recording, and the three `SHALL NOT` reports with
    their waiver condition.
  - Verify: task 4.1's line reads `479 519 2`, task 4.2 reports no alteration, and task 4.4
    reports five `SHALL` and three `SHALL NOT` for this requirement's delta block.
- [x] 2.5 `The dated archive directory is staged and committed with the archive commit`:
  the staging duty and the no-untracked/no-ignored prohibition stay in prose; the
  destination probe and the force-added-directory exemption move to two ADDED
  requirements (3.4). Body 231 characters against the live 770.
  - Observable result: one 231-character body that still names the dated archive path and
    both halves of the staging duty, with both existing scenarios kept — including the one
    that evidences the probe moved out.
  - Verify: task 4.1's line reads `231 770 2`, task 4.2 reports no alteration, and task 4.3
    prints no `LOST:` line.
- [x] 2.6 `An archive commit is required evidence of completion`: the evidence rule, both
  failure conditions, and the fail-not-done consequence stay in prose; the ignore-state
  derivation moves to one ADDED requirement (3.5). Body 311 characters against the live
  642.
  - Observable result: one 311-character body naming `archive(<change>):`, `HEAD`
    reachability, and `fail the change rather than mark it done`, with both existing
    scenarios kept.
  - Verify: task 4.1's line reads `311 642 2`, task 4.2 reports no alteration, and task 4.3
    prints no `LOST:` line.
- [x] 2.7 `The retained archive tree is tracked and readable from a fresh clone`: the
  tracking duty, the back-fill, and fresh-clone readability stay in prose; the
  non-uniform inventory, additive history, and the not-gitignored/run-state rule move to
  three ADDED requirements (3.6). Body 376 characters against the live 1383.
  - Observable result: one 376-character body that still states the retained-tree duty,
    both commit duties, and fresh-clone readability, with all three existing scenarios
    kept.
  - Verify: task 4.1's line reads `376 1383 3`, task 4.2 reports no alteration, and task 4.3
    prints no `LOST:` line.
- [x] 2.8 `The archive commit includes the change-directory deletion and the dated archive
  destination`: the deletion-staging duty and its no-unstaged prohibition stay in prose;
  the `git ls-files` probe with the no-`git add -A` rule and the unconditional
  dated-destination staging move to two ADDED requirements (3.7). Body 260 characters
  against the live 898.
  - Observable result: one 260-character body that still names
    `openspec/changes/<change>/`, the tracked-at-archive-time qualifier, and the
    no-unstaged-consequence prohibition, with all three existing scenarios kept.
  - Verify: task 4.1's line reads `260 898 3`, task 4.2 reports no alteration, and task 4.3
    prints no `LOST:` line.

## 3. Split-off behaviours — ADDED requirements

Each task proves the ADDED blocks split out of one requirement: every added body states
one behaviour, stays under 500 characters, keeps `SHALL`/`MUST`, and carries exactly one
new scenario. No compound obligation ("X only when C") may be fragmented across them, and
no added body may lean on an antecedent that lives only in a sibling requirement.

- [x] 3.1 `The change directory is inside the explicit archive commit scope` — one added:
  `Widening the archive commit scope does not relax narrowness` (338), carrying the
  no-relaxation prohibition, the four-class out-of-scope definition, and the
  untracked-stays-unstaged rule.
  - Observable result: one requirement holding the whole narrowness guarantee, and one new
    scenario naming a path in none of the four member classes.
  - Verify: task 4.1's line reads `338 - 1`, and task 4.3 prints no `LOST:` line.
- [x] 3.2 `The pre-commit staged-set inspection requires the deletion` — one added:
  `A missing deletion blocks only a tracked change directory` (268), carrying the
  fail-closed response, the blocked-JSON/`status=archived` prohibition, and the
  untracked-directory no-block rule as one decision over the directory's tracked state.
  - Observable result: one requirement holding both outcomes of the inspection decision,
    and one new scenario for the untracked branch.
  - Verify: task 4.1's line reads `268 - 1`, and task 4.3 prints no `LOST:` line.
- [x] 3.3 `Archiver definitions stay consistent across adapters` — two added: `Retired
  archiver definitions carry no consistency obligation` (463), carrying all five retired
  paths with the templates-and-generator-entries qualifier and the no-obligation clause;
  and `The retained OpenCode definition is the single archiver definition` (193), carrying
  the single-reference clause.
  - Observable result: two behaviours, two requirements, two new scenarios, and all five
    retired paths each still named with their owner.
  - Verify: task 4.1's lines read `463 - 1` and `193 - 1`, and task 4.3 prints no `LOST:`
    line for the five retired paths.
- [x] 3.4 `The dated archive directory is staged and committed with the archive commit` —
  two added: `The destination probe decides tracked status before staging` (297),
  carrying the `git check-ignore` command, its timing, and the three consequences of a
  non-zero exit; and `A force-added dated directory needs no special handling` (247),
  carrying the exemption for a directory force-added under the previous policy.
  - Observable result: two behaviours, two requirements, two new scenarios, and the
    `git check-ignore` command quoted whole in exactly one of them.
  - Verify: task 4.1's lines read `297 - 1` and `247 - 1`, and task 4.3 prints no `LOST:`
    line.
- [x] 3.5 `An archive commit is required evidence of completion` — one added: `The
  evidence gate reads the ignore state, not current tracking` (357), carrying the
  ignore-rule question, its independence from current tracking, and the
  never-a-corroborating-signal consequence.
  - Observable result: one requirement holding the derivation of the evidence answer, and
    one new scenario reading the gate from the ignore rule.
  - Verify: task 4.1's line reads `357 - 1`, and task 4.3 prints no `LOST:` line.
- [x] 3.6 `The retained archive tree is tracked and readable from a fresh clone` — three
  added: `The retained inventory is not a uniform artifact set` (401), carrying the
  scoping sentence, all four inventory counts, and the no-fabrication rule; `Back-filled
  archived history is additive` (427), carrying additivity, the no-rewrite prohibition,
  and the 31-directory exclusion with retrievability; and `The archive tree is not
  gitignored and run state stays ignored` (178), carrying both ignore rules.
  - Observable result: three behaviours, three requirements, three new scenarios, and the
    four counts (46, 46, 42, 44) each still stated with the artifact it counts.
  - Verify: task 4.1's lines read `401 - 1`, `427 - 1` and `178 - 1`, and task 4.3 prints
    no `LOST:` line for the four counts, the three `f44cb3a` references, and both ignore
    rules.
- [x] 3.7 `The archive commit includes the change-directory deletion and the dated archive
  destination` — two added: `The tracked-state probe decides whether a deletion is staged`
  (367), carrying the `git ls-files` command, the never-committed case, and the
  no-`git add -A` rule with its pathspec failure; and `The dated destination is staged
  even for an untracked change directory` (233), carrying unconditional staging and the
  no-empty-commit rule.
  - Observable result: two behaviours, two requirements, two new scenarios, and the
    `git add -A` prohibition still bound to the `fatal: pathspec ...` reason it prevents.
  - Verify: task 4.1's lines read `367 - 1` and `233 - 1`, and task 4.3 prints no `LOST:`
    line.

## 4. Delta hygiene — length, shape, scenario preservation, obligation tokens, modals

- [x] 4.1 Run the length and shape gate over the delta file. It prints one line per
  requirement — `delta-length live-length scenario-count name` — and fails on any body over
  500 characters, any MODIFIED body not strictly shorter than the live body it replaces,
  any requirement without `SHALL`/`MUST`, and any requirement without a scenario. The
  length check is required because `openspec validate <slug> --strict` does not report an
  over-long MODIFIED replacement that is shorter than the current body (design, Context).
  - Observable result: the 20 lines quoted in tasks 2.1–2.8 and 3.1–3.7, then
    `20 delta requirements` and `ok: every body <=500 chars, MODIFIED bodies shorter than
    live, each has SHALL/MUST and a scenario`, exit `0`. Longest body: 479.
  - Verify:
    `python3 -c "import re,sys;cap='archive-commit-hygiene';d='openspec/changes/condense-archive-commit-hygiene-specs/specs/'+cap+'/spec.md';R=lambda t:dict((b.split(chr(10),1)[0].strip(),b.split(chr(10),1)[1]) for b in re.split(r'^### Requirement: ',t,flags=re.M)[1:]);B=lambda r:chr(10).join(l.strip() for l in re.split(r'^####',r,flags=re.M)[0].split(chr(10)) if l.strip() and not re.match(r'^\*\*[^*]+\*\*:',l.strip()));D=R(open(d).read());L=R(open('openspec/specs/'+cap+'/spec.md').read());rows=[(len(B(r)),len(B(L[n])) if n in L else None,len(re.findall(r'^#### Scenario: ',r,flags=re.M)),n) for n,r in D.items()];[print('%4d %5s %2d %s'%(a,b if b is not None else '-',c,n)) for a,b,c,n in rows];bad=[n for a,b,c,n in rows if a>500 or (b and a>=b) or not c or not re.search(r'\b(SHALL|MUST)\b',B(D[n]))];print('%d delta requirements'%len(rows));print('BAD: '+'; '.join(bad) if bad else 'ok: every body <=500 chars, MODIFIED bodies shorter than live, each has SHALL/MUST and a scenario');sys.exit(1 if bad else 0)"`

- [x] 4.2 Prove scenario preservation. Every scenario of the eight rewritten requirements
  must be present with a byte-identical body, line wrapping included. The only live
  scenarios expected to be absent from the delta are the four inside the two under-limit
  requirements, and the task fails if the missing set is anything else.
  - Observable result: `delta scenarios 30 live 22 missing 4 altered 0 added 12`, then the
    four names of the untouched requirements, exit `0`.
  - Verify:
    `python3 -c "import re,sys;cap='archive-commit-hygiene';d=open('openspec/changes/condense-archive-commit-hygiene-specs/specs/'+cap+'/spec.md').read();l=open('openspec/specs/'+cap+'/spec.md').read();S=lambda t:dict((x.split(chr(10),1)[0].strip(),re.split(r'^(?:####|###|## )',x.split(chr(10),1)[1],flags=re.M)[0].rstrip(chr(10))) for x in re.split(r'^#### Scenario: ',t,flags=re.M)[1:]);L,D=S(l),S(d);m=[n for n in L if n not in D];f=[n for n in L if n in D and L[n]!=D[n]];print('delta scenarios',len(D),'live',len(L),'missing',len(m),'altered',len(f),'added',len([n for n in D if n not in L]));print('missing:');[print(' -',n) for n in m];sys.exit(0 if not f and len(m)==4 else 1)"`

- [x] 4.3 Run the obligation-token loop. Each token samples one rewritten requirement's
  clause groups and asserts that a distinctive phrase from each group survives somewhere
  in the delta file, so a silently dropped path, count, command, or prohibition fails
  mechanically instead of surviving to review. It is a sample, not a complete clause
  inventory: a clause group with no token, and any token phrased differently in the
  rewrite, is covered by the matching coverage-table row and by the reviewer's
  clause-by-clause read (design D3 steps 2–3), which is the authority.
  - Observable result: no `LOST:` lines, then `tokens ok`, exit `0`.
  - Verify:
    `S=openspec/changes/condense-archive-commit-hygiene-specs/specs; t() { for x in "$@"; do tr '\n' ' ' < "$S/archive-commit-hygiene/spec.md" | tr -s ' ' | grep -qiF -- "$x" || echo "LOST: $x"; done; }; t 'each archiver SHALL name the explicit archive commit scope' 'created or updated by delta sync' 'controller-owned archive-scope evidence' 'SHALL NOT relax the narrowness guarantee' 'remain out of scope' 'SHALL remain unstaged' 'git diff --cached' 'no staged path outside the explicit archive set' 'MUST be present for the change directory tracked before the move' 'SHALL fail closed with blocked JSON' 'rather than create the commit or report `status=archived`' 'has nothing to delete' 'SHALL NOT block the archive' 'Every installed `opsx-archiver` definition SHALL carry the same change-directory staging rule' 'no supported surface can archive while another leaves a dirty tree' 'the only installed execution archiver' 'adapters/opencode/agents/opsx-archiver.md' 'adapters/opencode/agent-templates/opsx-archiver.md.tmpl' 'core/phase-agents/archiver.md' 'with the controller-round distribution, including their templates and generator entries' 'adapters/claude-code/agents/opsx-archiver.md' 'adapters/codex-cli/agents/opsx-archiver.toml' 'adapters/codex-cli/plugin/agents/opsx-archiver.toml' 'plugins/opsx-controller/agents/opsx-archiver.md' 'adapters/dsh/agents/opsx-archiver.md' 'No requirement SHALL oblige a retired copy to stay consistent' 'the single archiver definition this repository installs' 'every other archiver definition was checked against' '`implementation_paths` is zero' 'while accepted source remains outside `HEAD`' 'as not handoff-ready' 'expressly scoped with no source' 'SHALL record the archive as durable' 'SHALL NOT report the change delivered' 'SHALL NOT start the next change' 'no open blockers' 'unless the operator explicitly waives continuation and the waiver is recorded' 'SHALL stage the dated archive directory' 'SHALL NOT leave it as an untracked or ignored worktree path' 'git check-ignore --no-index -q openspec/changes/archive/' 'before staging' 'A non-zero exit means the destination is tracked' 'belongs in the archive commit' 'an archive that leaves it unstaged is a defect' 'force-added under the previous policy' 'no exclude rule, no special staging, and no migration' 'required evidence that a change was durably archived' 'or its recorded commit is not reachable from `HEAD`' 'SHALL fail the change rather than mark it done' 'is covered by an ignore rule' 'independent of what is tracked today' "This repository's destination is not ignored" 'never downgraded to a corroborating signal' 'SHALL track the retained archive tree' 'at the time of the back-fill SHALL be committed' 'created after this requirement takes effect SHALL be committed with its archive commit' 'readable from a fresh clone without the working tree that archived it' 'not to a uniform artifact set' 'retained inventory at `b3d8e82` is 46 dated directories' 'all carrying `proposal.md` and `tasks.md`' '42 carrying `design.md`' '44 carrying `.openspec.yaml`' 'SHALL NOT fabricate a missing artifact' 'no reader may infer that every dated directory holds every artifact type' 'The 31 dated directories deleted from `HEAD` by `f44cb3a` are outside this requirement' 'remain retrievable from `f44cb3a^`' 'neither restores them nor claims they are unrecoverable' 'SHALL NOT be gitignored' 'Run state SHALL remain ignored' 'ephemeral per-run and machine-local surfaces, not history' 'Back-filled archived history SHALL be additive' 'SHALL NOT rewrite, amend, or drop existing history' 'SHALL remain readable exactly as committed' 'SHALL stage the removal of `openspec/changes/<change>/`' 'when the change directory is tracked at archive time' 'SHALL NOT leave that deletion as an unstaged worktree modification' 'git ls-files -- openspec/changes/<change>' 'lists no files the directory was never committed' 'there is no deletion to stage' 'SHALL NOT run `git add -A` on that pathspec' 'fatal: pathspec ... did not match any files' 'SHALL be staged whether or not the change directory was tracked' 'because the destination is tracked' 'always has something to stage' 'no archived change may end with an empty commit'; echo tokens ok`

    Any `LOST:` line is a blocking finding against the task it belongs to.

- [x] 4.4 Run the modal audit. The question is not whether the totals match but whether any
  live prohibition weakened, and whether any modality moved between requirements. Design
  D8 records the expected reading — the eight rewritten requirements carry live
  `(35 SHALL, 11 SHALL NOT, 1 MUST)` and the delta carries `(35, 11, 1)` in the same
  per-requirement distribution; the two untouched requirements keep `(6, 1, 0)` in the
  live file, so the whole capability still reads `41 / 12 / 1` after archive.
  - Observable result: `live (41, 12, 1) delta (35, 11, 1)`, then
    `live rewritten (35, 11, 1) untouched (6, 1, 0)`, exit `0`; any delta profile unequal
    to the live rewritten profile fails the task.
  - Verify:
    `python3 -c "import re,sys;cap='archive-commit-hygiene';B=lambda t:[re.sub(r'\s+',' ',' '.join(l.strip() for l in re.split(r'^####',b.split(chr(10),1)[1],flags=re.M)[0].split(chr(10)) if l.strip() and not re.match(r'^\*\*[^*]+\*\*:',l.strip()))) for b in re.split(r'^### Requirement: ',t,flags=re.M)[1:]];L=B(open('openspec/specs/'+cap+'/spec.md').read());D=B(open('openspec/changes/condense-archive-commit-hygiene-specs/specs/'+cap+'/spec.md').read());c=lambda X:(sum(len(re.findall(r'\bSHALL\b',x)) for x in X),sum(len(re.findall(r'\bSHALL NOT\b',x)) for x in X),sum(len(re.findall(r'\bMUST\b',x)) for x in X));print('live',c(L),'delta',c(D));print('live rewritten',c(L[:3]+L[5:]),'untouched',c(L[3:5]));sys.exit(0 if c(D)==c(L[:3]+L[5:]) else 1)"`

## 5. Change gate

- [x] 5.1 Validate this change strictly.
  - Observable result: the change is valid under 2.3.0 strict mode, with no
    requirement-length warning attributable to it.
  - Verify: `openspec validate condense-archive-commit-hygiene-specs --strict` exits `0`
    and prints `Change 'condense-archive-commit-hygiene-specs' is valid`.
- [x] 5.2 Report the delta count and its split.
  - Observable result: `deltaCount 20`, `{'MODIFIED': 8, 'ADDED': 12}` — eight rewritten
    requirements, twelve split-off behaviours, and no `REMOVED` or `RENAMED` delta.
  - Verify:
    `openspec show condense-archive-commit-hygiene-specs --json --deltas-only | python3 -c "import json,sys; d=json.load(sys.stdin); from collections import Counter; print('deltaCount', d['deltaCount']); print(Counter(x['operation'] for x in d['deltas']))"`
    prints `deltaCount 20` and `Counter({'ADDED': 12, 'MODIFIED': 8})`.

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
  `openspec/changes/condense-archive-commit-hygiene-specs/**`; implementation adds exactly
  one file through `openspec archive`,
  `openspec/specs/archive-commit-hygiene/spec.md`. Nothing under `lib/`, `scripts/`,
  `tests/`, `adapters/`, `install.sh`, `openspec/plans/`, `openspec/changes/archive/`, or
  any other capability may change. The only other untracked entries are the pre-existing
  user-owned `.opsx-controller/` and `openspec/changes/adopt-openspec-2-compatibility/**`,
  which this change does not touch. The archive run will print `Proposal warnings in
  proposal.md (non-blocking): ⚠ Consider splitting changes with more than 10 deltas`
  because this batch carries 20 deltas; design D5 records that advisory as accepted for
  the series and it is not a finding.
  - Observable result: the change cannot have altered the behaviour it documents, and the
    authored set is exactly this change's five files (`.openspec.yaml`, `proposal.md`,
    `design.md`, `tasks.md`, and the one delta spec).
  - Verify:
    `git status --porcelain -uall -- openspec/specs openspec/plans openspec/changes/archive lib scripts tests adapters install.sh`
    prints nothing;
    `git status --porcelain -uall -- openspec/changes/condense-archive-commit-hygiene-specs | wc -l`
    prints `5`; and `git diff --cached --name-only` prints nothing (nothing is staged).
- [x] 7.2 _Left open: post-archive item, owned by the archiver and the next stage; the
  eight over-length live bodies cannot pass `--strict` until the delta merges._ After
  archive, prove the capability validates strictly: the merge must leave no length finding
  and no placeholder-`Purpose` finding, and the corpus must drop from 77 to 69 length
  findings while 11 other capabilities stay red.
  - Evidence: `openspec validate archive-commit-hygiene --type spec --strict` exits `0`
    printing `Specification 'archive-commit-hygiene' is valid`, clearing all **8** of the
    capability's requirement-length findings (`8` → `0`, no placeholder-`Purpose` finding).
  - Archived evidence: `openspec validate archive-commit-hygiene --type spec --strict` exited
    `0` on the merged spec; the capability's requirement-length findings went `8` → `0`.
  - Observable result: `Specification 'archive-commit-hygiene' is valid`, exit `0`, and the
    corpus JSON reports `69` length findings across 11 capabilities — zero of them this
    capability's.
  - Verify: `openspec validate archive-commit-hygiene --type spec --strict` exits `0`, and
    task 1.1's corpus command prints `69 3 18 11 29` — 29 items, because the archived change
    leaves the item set and this capability flips from failing to passing.
