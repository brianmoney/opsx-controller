# Tasks: condense-reviewer-corrective-handoff-specs

Every task is a checkbox. This change is authored, not implemented, so every box
is left `- [ ]`; the implementer ticks a box only after running its `Verify`
command and observing the stated result. `Observable result:` is what the command
must show, and `Verify:` is the command that shows it. Section 9 is
archiver-owned, holds the series exit gate, and stays open through implementation.

## 1. Baseline record

- [x] 1.1 Record the corpus baseline at
  `34025125335776e444377b79860325aff13913e6`, before this change's directory
  existed.
  - Observable result: `10` requirement-length findings in **1** capability
    (`reviewer-corrective-handoff`), `0` placeholder-`Purpose` findings, `28
    passed` and `1 failed` of 29 items.
  - Verify:
    `openspec validate --all --strict --json | python3 -c "import json,sys,collections; d=json.load(sys.stdin); l=collections.Counter(); p=[]; [ (l.update([i['id']]) if 'very long' in s['message'] else None, p.append(i['id']) if 'placeholder' in s['message'] else None) for i in d['items'] for s in i.get('issues',[]) ]; print(sum(l.values()), len(l), dict(l), len(p), d['summary']['totals']['passed'], d['summary']['totals']['failed'], d['summary']['totals']['items'])"`
    prints `10 1 {'reviewer-corrective-handoff': 10} 0 28 1 29` (with this change's
    delta present the same command prints `30` items and `29 1`, which task 7.1
    records).

- [x] 1.2 Record the capability's findings and the ten live body lengths under the
  validator's own extraction.
  - Observable result: `Requirement text is very long` at `requirements[0]` through
    `requirements[9]` and no other issue; live lengths
    `3569 846 1287 758 1537 1692 2261 1474 1027 979` (15,430); 10 requirements and
    54 `#### Scenario:` blocks; no placeholder.
  - Verify:
    `openspec validate reviewer-corrective-handoff --type spec --json | python3 -c "import json,sys; d=json.load(sys.stdin); i=d['items'][0]; print(i['valid'], [x['path'] for x in i['issues']], [x['level'] for x in i['issues']])"`
    prints `True ['requirements[0]', … 'requirements[9]'] ['WARNING', …]`, and
    `grep -c '^#### Scenario:' openspec/specs/reviewer-corrective-handoff/spec.md`
    prints `54`, and `grep -c '^### Requirement:' openspec/specs/reviewer-corrective-handoff/spec.md`
    prints `10`.

- [x] 1.3 Record that the capability has no requirement outside this change's
  ownership and no placeholder `Purpose`, so no `openspec/specs/` edit belongs to
  this change.
  - Observable result: ten requirements, ten owned indices, zero untouched
    requirements, zero placeholder findings, and `openspec/specs/` unmodified in
    `git status`.
  - Verify:
    `git status --porcelain -uall -- openspec/specs | wc -l` prints `0`, and task
    5.1's `t4` line reads `t4 owned names 10 of 10; untouched 0`.

## 2. MODIFIED requirement bodies — one delta each

Each task keeps the live requirement's name, its first behaviour, and all of its
existing scenarios; the scenarios are copied from the live file, not retyped.

- [x] 2.1 `Failed reviews produce a self-contained corrective handoff` (index 0,
  3569 → 313): keeps the handoff's existence, its four labeled sections, and the
  empty-only-on-pass rule; drops the section duties (`A0a`), the failing-case proof
  (`A0b`), the reviewer's inspection (`A0c`), deferral disclosure and non-waiver
  (`A0d`, `A0e`), classification and precedence (`A0f`), handoff admission
  (`A0g`), out-of-scope routing (`A0h`), the structured array and identity (`A0i`,
  `A0j`), locus grammar (`A0k`), array presence (`A0l`), and prose precedence
  (`A0m`); retains all 10 scenarios.
  - Observable result: the body is 313 characters and every one of its ten live
    scenarios is present byte-identically.
  - Verify: task 5.1's `t1` line reads `313 3569 10 ok Failed reviews produce a self-contained corrective handoff`.

- [x] 2.2 `Retry implementers execute the reviewer corrective handoff` (index 1,
  846 → 201): keeps the highest-priority scope duty; drops the blocked-result rule
  (`A1a`), root-cause correction and recurrence reassessment (`A1b`), and the
  reviewer's closure verification (`A1c`); retains 3 scenarios.
  - Observable result: the body is 201 characters and its three live scenarios are
    present byte-identically.
  - Verify: task 5.1's `t1` line reads `201 846 3 ok Retry implementers execute the reviewer corrective handoff`.

- [x] 2.3 `Plan-level reviews use an adversarial coverage matrix the reviewer
  derives` (index 2, 1287 → 427): keeps the test-and-report duty, the derivation
  source, the missing-matrix prohibition, and the generic-checklist prohibition;
  drops the orchestrator's role (`A2a`) and the five case classes (`A2b`–`A2f`);
  retains 5 scenarios.
  - Observable result: the body is 427 characters, carries one `SHALL NOT` for the
    missing-matrix rule and one for the generic checklist, and its five live
    scenarios are present byte-identically.
  - Verify: task 5.1's `t1` line reads `427 1287 5 ok Plan-level reviews use an adversarial coverage matrix the reviewer derives`.

- [x] 2.4 `Reviewers report coverage for every required case` (index 3, 758 →
  210): keeps the three-term result with evidence and the citation rule; drops the
  uncovered disposition (`A3a`), the anti-rerun rule (`A3b`), and the
  single-record rule (`A3c`); retains 3 scenarios.
  - Observable result: the body is 210 characters and its three live scenarios are
    present byte-identically.
  - Verify: task 5.1's `t1` line reads `210 758 3 ok Reviewers report coverage for every required case`.

- [x] 2.5 `The reviewer adjudicates the persisted-field inventory` (index 4, 1537
  → 430): keeps the adjudication of every row and the forward-pass of
  `field_inventory[]`; drops the implementer's row (`A4a`), the orchestrator's
  handover (`A4b`), redaction (`A4c`), the missing-row severity (`A4d`), the
  unverified disposition (`A4e`), and the outside-scope omission (`A4f`); retains 4
  scenarios.
  - Observable result: the body is 430 characters and its four live scenarios are
    present byte-identically.
  - Verify: task 5.1's `t1` line reads `430 1537 4 ok The reviewer adjudicates the persisted-field inventory`.

- [x] 2.6 `Post-archive findings are carry-forward items, not reopened changes`
  (index 5, 1692 → 433): keeps the trigger and all eight record fields; drops the
  emitting-surface duty (`A5a`), the no-reopen prohibition (`A5b`), the no-fix
  verdict prohibition (`A5c`), the newly-exposed rule (`A5d`), the later-worker
  non-repair rule (`A5e`), and the unchanged coverage duty (`A5f`); retains 6
  scenarios.
  - Observable result: the body is 433 characters and names the archived change,
    the active change, the locus, observed and required behavior, evidence,
    impact, and the later-change effect; its six live scenarios are present
    byte-identically.
  - Verify: task 5.1's `t1` line reads `433 1692 6 ok Post-archive findings are carry-forward items, not reopened changes`.

- [x] 2.7 `The first review is full-scope and every re-review covers the regression
  surface` (index 6, 2261 → 312): keeps the full-scope reading set and the
  enumerate-everything duty; drops the fresh-reviewer rule (`A6a`), the frozen diff
  (`A6b`), the native body's source (`A6c`), the re-review's regression reading
  (`A6d`), the escalation rule (`A6e`), the late-finding rule (`A6f`), and
  severity stability (`A6g`); retains 8 scenarios.
  - Observable result: the body is 312 characters and its eight live scenarios are
    present byte-identically.
  - Verify: task 5.1's `t1` line reads `312 2261 8 ok The first review is full-scope and every re-review covers the regression surface`.

- [x] 2.8 `Prior blockers close only through a stable identity and structured
  evidence` (index 7, 1474 → 267): keeps the stable `blocker_id` and its
  derivation; drops the empty first-review array (`A7a`), the closure record
  (`A7b`), what is not closure (`A7c`), and the fail-closed consumption (`A7d`);
  retains 4 scenarios.
  - Observable result: the body is 267 characters and its four live scenarios are
    present byte-identically.
  - Verify: task 5.1's `t1` line reads `267 1474 4 ok Prior blockers close only through a stable identity and structured evidence`.

- [x] 2.9 `Reviewers judge the slice's accepted success parameters` (index 8, 1027
  → 241): keeps the judge-only duty and the no-expansion prohibition; drops the
  outside-scope rule with its blocking mirror (`A8a`), the evidence-format
  preference (`A8b`), the equivalent proof (`A8c`), and faithfulness (`A8d`);
  retains 5 scenarios.
  - Observable result: the body is 241 characters, carries one `SHALL NOT`, and
    its five live scenarios are present byte-identically.
  - Verify: task 5.1's `t1` line reads `241 1027 5 ok Reviewers judge the slice's accepted success parameters`.

- [x] 2.10 `The reviewer owns coverage and separates current-slice failures from
  adjacent scope` (index 9, 979 → 211): keeps the derivation duty and the
  orchestrator's two prohibitions; drops the scoped entry (`A9a`), the gap
  dispositions (`A9b`), and the no-promotion rule (`A9c`); retains 6 scenarios.
  - Observable result: the body is 211 characters, carries one `SHALL NOT`, and
    its six live scenarios are present byte-identically.
  - Verify: task 5.1's `t1` line reads `211 979 6 ok The reviewer owns coverage and separates current-slice failures from adjacent scope`.

## 3. Split-off behaviours — ADDED requirements

Each ADDED requirement states one complete behaviour, has its own subject, and
carries exactly one new scenario.

- [x] 3.1 Index 0 yields thirteen: *Each handoff section carries its stated duty*
  (417), *A blocking finding names its requirement and a concrete failing case*
  (250), *The reviewer inspects the execution path behind a finding* (186),
  *Accepted deferrals are disclosed outside the corrective handoff* (250), *A
  deferral label waives no accepted obligation* (140), *Every finding is classified
  from two supplied fields* (288), *Only introduced-by-diff findings enter the
  corrective handoff* (288), *Other classifications are returned in the
  out-of-scope array* (282), *The findings array mirrors the prose handoff* (324),
  *A blocker id is a stable identity for the defect* (155), *Locus entries are
  repository-root-relative paths* (293), *A passing verdict returns an empty
  findings array* (203), *The prose handoff remains the implementer's corrective
  input* (150).
  - Observable result: thirteen bodies at those lengths, each with one scenario,
    and the four section labels plus the six structured entry fields all present.
  - Verify: task 5.1's `t1` per-index line reads
    `i0 [313, 417, 250, 186, 250, 140, 288, 288, 282, 324, 155, 293, 203, 150]`,
    and its `t8` line reads `t8 a0i missing [] a7b missing [] m5 missing []`.

- [x] 3.2 Index 1 yields three: *A contradictory or unsafe correction yields a
  blocked result* (214), *A retry corrects the root cause and reassesses a
  recurrence* (278), *The reviewer verifies closure of the retried correction*
  (150).
  - Observable result: three bodies at those lengths, each with one scenario;
    `LATEST_FIX_PROMPT` and `blocked result` both present.
  - Verify: task 5.1's `t1` per-index line reads
    `i1 [201, 214, 278, 150]`.

- [x] 3.3 Index 2 yields six: *The orchestrator supplies scope and never the
  matrix* (232), *Expected read errors are required matrix cases* (205), *Invalid
  parameters and cache-key collisions are required cases* (194), *The maximum
  allowed size is a required case* (113), *Cache and concurrency invariants are
  required cases* (144), *Next-phase compatibility is a required matrix case*
  (107).
  - Observable result: six bodies at those lengths, each carrying `where
    applicable` and its own instance list; permission denied, unreadable file,
    malformed persisted state, missing state, the three envelope terms,
    single-flight, stale-while-revalidate, no-write, and no-subprocess all present.
  - Verify: task 5.1's `t1` per-index line reads
    `i2 [427, 232, 205, 194, 113, 144, 107]`.

- [x] 3.4 Index 3 yields three: *An uncovered required case is blocking or a
  follow-up* (160), *Re-running the writer's tests is not coverage* (107), *One
  coverage record, referenced but never duplicated* (296).
  - Observable result: three bodies at those lengths; the last carries three
    `SHALL NOT` clauses (generate, copy or re-state, keep a second record).
  - Verify: task 5.1's `t1` per-index line reads `i3 [210, 160, 107, 296]`.

- [x] 3.5 Index 4 yields six: *The implementer returns a row per persisted field*
  (221), *The orchestrator passes the inventory without regenerating it* (102),
  *The reviewer redacts a value it may not echo* (124), *A missing accepted-surface
  row is a tier-blocking finding* (385), *An unverified row is blocking or an
  advisory, never a pass* (176), *A missing row outside accepted parameters is
  adjacent scope* (117).
  - Observable result: six bodies at those lengths; the six row values, the four
    adjudication states, `critical` at `poc` and `phase`, the tier's blocking
    severity at `release`, `blocking_count`, and `adjacent_scope` all present.
  - Verify: task 5.1's `t1` per-index line reads
    `i4 [430, 221, 102, 124, 385, 176, 117]`.

- [x] 3.6 Index 5 yields six: *Every emitting surface carries the carry-forward
  fields* (324), *A carry-forward item reopens nothing* (166), *No corrective
  verdict targets an archived change* (115), *A newly exposed or worsened defect
  belongs to the active change* (209), *Later workers do not repair prior archived
  findings* (342), *Carry-forward classification changes no coverage duty* (213).
  - Observable result: six bodies at those lengths; `opsx-change-writer`,
    `opsx-implementer`, `including changes 2 and 3`, and the
    `independently requires the behavior` exception all present.
  - Verify: task 5.1's `t1` per-index line reads
    `i5 [433, 324, 166, 115, 209, 342, 213]`.

- [x] 3.7 Index 6 yields seven: *Every review uses a fresh independent reviewer*
  (127), *A review is bound to a frozen diff* (255), *The native reviewer body has
  one authored source* (447), *A re-review reads the regression surface, not only
  the correction* (280), *Escalation to full scope needs a changed accepted
  surface* (133), *A late finding from unchanged evidence is a process defect*
  (421), *Severity is stable for a defect class across rounds* (166).
  - Observable result: seven bodies at those lengths; `REVIEWED_REVISION`,
    `core/phase-agents/review.md`, `core/phase-agents/reviewer.md`,
    `scripts/generate-phase-agents.py`, and `SHALL NOT by itself extend the fix
    cycle` all present.
  - Verify: task 5.1's `t1` per-index line reads
    `i6 [312, 127, 255, 447, 280, 133, 421, 166]`.

- [x] 3.8 Index 7 yields four: *The first review has no prior blockers to close*
  (100), *A re-review reports one closure entry per prior blocker* (484), *No
  severity downgrade, rename, or split is closure* (219), *The orchestrator fails
  closed on an incomplete closure record* (349).
  - Observable result: four bodies at those lengths; all six closure-record fields
    present in the second, and `SHALL NOT archive` plus the residual-blocker
    reporting in the fourth.
  - Verify: task 5.1's `t1` per-index line reads `i7 [267, 100, 484, 219, 349]`,
    and its `t8` line confirms six closure fields.

- [x] 3.9 Index 8 yields four: *Behavior outside the accepted parameters is a new
  slice* (230), *An evidence-format preference does not block* (254), *An
  equivalent proof replaces a missing preferred artifact* (152), *Faithfulness
  still blocks regardless of ceremony* (145).
  - Observable result: four bodies at those lengths; the five evidence-format
    instances (log shape, transcript style, preferred artifact type, evidence field
    ordering, preferred command spelling) all present.
  - Verify: task 5.1's `t1` per-index line reads `i8 [241, 230, 254, 152, 145]`.

- [x] 3.10 Index 9 yields three: *Each derived case has one scoped coverage entry*
  (280), *A current-slice gap blocks and an adjacent gap does not* (349), *A
  coverage gap is never promoted by a later slice* (153).
  - Observable result: three bodies at those lengths; the three terms of `scope`,
    the three of `result`, and the `adjacent unless required now` condition all
    present.
  - Verify: task 5.1's `t1` per-index line reads `i9 [211, 280, 349, 153]`.

## 4. No `openspec/specs/` edit

- [x] 4.1 Confirm this change needs no main-spec edit, because the capability's
  `## Purpose` is written prose and not the archive placeholder.
  - Observable result: `openspec/specs/reviewer-corrective-handoff/spec.md` is
    unmodified, and its `## Purpose` is the two-sentence definition, not a `TBD`
    line.
  - Verify: `git status --porcelain -uall -- openspec/specs | wc -l` prints `0`,
    and `openspec validate reviewer-corrective-handoff --type spec --json | grep -c
    placeholder` prints `0` (that command exits `1` because it matched nothing,
    which is the pass condition here).

## 5. Delta hygiene — one combined verification script

The script below is this change's single combined verification instrument for
tasks 5.1–5.5. It prints nine labelled blocks (`t1`–`t9`) and exits non-zero if
any check fails. Run it from the repository root by copying the block into a
shell; it is a single unindented heredoc so the copy runs as written.

```bash
python3 - <<'ENDS'
import re, sys
LIVE='openspec/specs/reviewer-corrective-handoff/spec.md'
DELTA='openspec/changes/condense-reviewer-corrective-handoff-specs/specs/reviewer-corrective-handoff/spec.md'
DESIGN='openspec/changes/condense-reviewer-corrective-handoff-specs/design.md'
OWNED=list(range(10))
EXPECT_ROWS=[47,12,30,15,34,24,37,25,15,12]
EXPECT_DELTAS=[14,4,7,4,7,7,8,5,5,4]
fails=[]
def fail(m):
    fails.append(m); print('FAIL '+m)

def parse(path):
    reqs=[];cur=None;scen=None
    for line in open(path).read().split('\n'):
        if line.startswith('### Requirement: '):
            cur={'name':line[len('### Requirement: '):].strip(),'body':[],'scen':{}};reqs.append(cur);scen=None;continue
        if line.startswith('## '):
            cur=None;scen=None;continue
        if line.startswith('#### Scenario: '):
            scen=line.strip(); cur['scen'][scen]=[line]; continue
        if cur is None: continue
        if scen:
            if line.strip(): cur['scen'][scen].append(line)
        else: cur['body'].append(line)
    return reqs

def blen(lines):
    ext=[b.strip() for b in lines if b.strip() and not re.match(r'^\*\*[^*]+\*\*:',b.strip())]
    return len('\n'.join(ext))

def body(r): return r['body']
def txt(r): return ' '.join('\n'.join(r['body']).split())

lr=parse(LIVE); dr=parse(DELTA)
live_names={r['name'] for r in lr}
mods=[r for r in dr if r['name'] in live_names]
adds=[r for r in dr if r['name'] not in live_names]

# t1: length gate, MODIFIED vs live, per index
print('== t1 length gate (delta live scenarios name) ==')
maxb=0
for i in OWNED:
    name=lr[i]['name']
    m=[x for x in mods if x['name']==name][0]
    d=blen(body(lr[i])); dv=blen(body(m)); maxb=max(maxb,dv)
    ok = dv<=500 and dv<d
    print(f'{dv} {d} {len(m["scen"])} {"ok" if ok else "FAIL"} {name}')
    if not ok: fail(f't1 index {i}: delta {dv} live {d}')
for r in adds:
    dv=blen(body(r)); maxb=max(maxb,dv)
    if dv>500: fail(f't1 ADDED over 500: {r["name"]} {dv}')
k=0
for i,c in enumerate(EXPECT_DELTAS):
    m=[x for x in mods if x['name']==lr[i]['name']][0]
    g=adds[k:k+c-1]; k+=c-1
    print(f'i{i} {[blen(body(m))]+[blen(body(x)) for x in g]}')
if k!=len(adds): fail('t1 ADDED bodies are not grouped by the per-index counts')
print(f't1 summary: bodies {len(dr)} max {maxb} MODIFIED {len(mods)} ADDED {len(adds)} deltas {len(dr)}')
if len(dr)!=65 or len(mods)!=10 or len(adds)!=55: fail('t1 delta counts')

# t2: shape
print('== t2 shape ==')
for r in dr:
    s=txt(r)
    if not re.search(r'\b(SHALL|MUST)\b',s): fail(f't2 no SHALL/MUST: {r["name"]}')
    if len(r['scen'])<1: fail(f't2 no scenario: {r["name"]}')
    if r in adds and len(r['scen'])!=1: fail(f't2 ADDED not exactly 1 scenario: {r["name"]}')
print(f't2 summary: every body has SHALL/MUST and a scenario; {len(adds)} ADDED bodies each have exactly one')

# t3: scenario preservation
print('== t3 scenario preservation ==')
lsc={}
for r in lr:
    for k,v in r['scen'].items(): lsc[k]='\n'.join(v)
dsc={}
for r in dr:
    for k,v in r['scen'].items(): dsc[k]='\n'.join(v)
missing=[k for k in lsc if k not in dsc]
altered=[k for k in lsc if k in dsc and dsc[k]!=lsc[k]]
new=[k for k in dsc if k not in lsc]
print(f't3 live {len(lsc)} delta {len(dsc)} preserved {len(lsc)-len(missing)-len(altered)} missing {len(missing)} altered {len(altered)} added {len(new)}')
if missing or altered: fail(f't3 missing={missing} altered={altered}')
if len(lsc)!=54 or len(new)!=55: fail('t3 scenario counts')

# t4: ownership
print('== t4 ownership ==')
print(f't4 owned names {len(mods)} of {len(lr)}; untouched {len(lr)-len(mods)}')
if len(mods)!=len(lr) or len(lr)!=10: fail('t4 not every live requirement is rewritten')
dupe=[n for n in {r['name'] for r in dr} if sum(1 for r in dr if r['name']==n)>1]
print(f't4 duplicate requirement names {dupe}')
if dupe: fail(f't4 duplicate names {dupe}')

# t5: coverage rows
print('== t5 coverage rows ==')
t=open(DESIGN).read()
cov=t.split('## Obligation coverage')[1].split('## Clauses deliberately not carried')[0]
sections=re.split(r'\n### Coverage: requirement ',cov)[1:]
ids_per=[];used=set()
for s in sections:
    rows=re.findall(r'^\| (O\d+) \|(.*?)\|\s*$',s,re.M)
    ids_per.append(len(rows))
    for rid,rest in rows:
        for tok in re.findall(r'`(M\d|A\d[a-z])`',rest): used.add(tok)
    ids=[r[0] for r in rows]
    if ids!=[f'O{i}' for i in range(1,len(rows)+1)]: fail(f't5 non-contiguous ids in section {len(ids_per)}')
print(f't5 rows per requirement {ids_per} total {sum(ids_per)} expected {EXPECT_ROWS} total {sum(EXPECT_ROWS)}')
if ids_per!=EXPECT_ROWS: fail('t5 row counts differ from the clause inventory')
locus={'M%d'%i for i in OWNED}
for i,c in enumerate(EXPECT_DELTAS):
    for j in range(c-1): locus.add('A%d%s'%(i,chr(ord('a')+j)))
bad=sorted(x for x in used if x not in locus)
print(f't5 distinct loci cited {len(used)} unresolved {bad}')
if bad: fail(f't5 loci with no delta block {bad}')

# t6: addressed indices and post-archive shape
print('== t6 addressed indices and post-archive shape ==')
covered=[i for i in OWNED if lr[i]['name'] in {r['name'] for r in dr}]
print(f't6 addressed {covered}')
if covered!=OWNED: fail('t6 addressed index set')
reqs_after=len(lr)-len(OWNED)+len(dr)
scen_after=sum(len(r['scen']) for r in lr)-len(lsc)+len(dsc)
over=[r['name'] for r in dr if blen(body(r))>500]
print(f't6 post-archive requirements {reqs_after} scenarios {scen_after} bodies over 500 {len(over)} remaining findings {len(over)}')
if reqs_after!=65 or scen_after!=109: fail('t6 post-archive shape')
if over: fail('t6 a body would still carry a length finding')

# t7: modals
print('== t7 modals ==')
def modal(s):
    return (len(re.findall(r'\bSHALL\b(?!\s+NOT)',s)),len(re.findall(r'\bSHALL NOT\b',s)),
            len(re.findall(r'\bMUST\b(?!\s+NOT)',s)),len(re.findall(r'\bMUST NOT\b',s)),
            len(re.findall(r'\bMAY\b',s)))
lv=(0,0,0,0,0);dv=(0,0,0,0,0)
for r in lr: lv=tuple(x+y for x,y in zip(lv,modal(txt(r))))
for r in dr: dv=tuple(x+y for x,y in zip(dv,modal(txt(r))))
print(f't7 live (SHALL, SHALL NOT, MUST, MUST NOT, MAY) {lv} delta {dv}')
if dv[1]!=lv[1] or dv[2:]!=lv[2:]: fail('t7 a prohibition, MUST, or MAY count changed')
if dv[0]-lv[0]!=4: fail('t7 SHALL delta is not the four lead restatements')

# t8: named field groups
print('== t8 named fields ==')
def find(n):
    return [r for r in dr if r['name']==n][0]
a0i=find('The findings array mirrors the prose handoff')
six=['blocker_id','severity','locus','statement','introduced_by_diff','adjacent_scope']
a7b=find('A re-review reports one closure entry per prior blocker')
c6=['blocker_id','state','closure_evidence','superseded_by','severity_before','severity_now']
m5=find('Post-archive findings are carry-forward items, not reopened changes')
a5a=find('Every emitting surface carries the carry-forward fields')
c8=['archived change','active change','locus','observed','required','evidence','impact','later-change effect']
print(f't8 a0i missing {[x for x in six if x not in txt(a0i)]} a7b missing {[x for x in c6 if x not in txt(a7b)]} m5+a5a missing {[x for x in c8 if x not in txt(m5)+" "+txt(a5a)]}')
if [x for x in six if x not in txt(a0i)]+[x for x in c6 if x not in txt(a7b)]+[x for x in c8 if x not in txt(m5)+" "+txt(a5a)]: fail('t8 a named field is missing')
cases=['Expected read errors are required matrix cases','Invalid parameters and cache-key collisions are required cases','The maximum allowed size is a required case','Cache and concurrency invariants are required cases','Next-phase compatibility is a required matrix case']
wa=[c for c in cases if 'where applicable' not in txt(find(c))]
print(f't8 case bodies without where applicable {wa}')
if wa: fail('t8 a case class lost where applicable')

# t9: fences
print('== t9 fences ==')
fences=sum(1 for line in open(DELTA) if line.strip().startswith('```'))
print(f't9 fenced blocks {fences}')
if fences: fail('t9 fenced block present, extraction basis changes')

print('== result ==')
if fails:
    print('FAILED %d check(s)'%len(fails)); sys.exit(1)
print('ok: 65 delta requirements <=500 chars, 10 MODIFIED shorter than live, 54 scenarios byte-identical, 55 added, 251 coverage rows, post-archive 65/109 with 0 remaining findings')
ENDS
```

- [x] 5.1 Run the combined script above and read its output.
  - Observable result: `t1 summary` reads `bodies 65 max 484 MODIFIED 10 ADDED
    55 deltas 65`; `t2` reports every body has `SHALL`/`MUST` and a scenario, with
    exactly one scenario per ADDED body; `t3` reads `live 54 delta 109 preserved
    54 missing 0 altered 0 added 55`; `t4` reads `owned names 10 of 10; untouched
    0` with no duplicate name; `t5` reports rows
    `[47, 12, 30, 15, 34, 24, 37, 25, 15, 12]` total `251` against the same
    expected list and no unresolved locus; `t6` prints `addressed [0, 1, 2, 3, 4,
    5, 6, 7, 8, 9]`, requirements `65`, scenarios `109`, and `remaining findings
    0`; `t7` prints `(89, 33, 0, 0, 2)` live and `(93, 33, 0, 0, 2)` delta; `t8`
    prints three empty missing lists and an empty `where applicable` list; `t9`
    prints `fenced blocks 0`; the final line starts `ok:` and the exit status is
    `0`.
  - Verify:
    `bash -c "$(sed -n '/^```bash$/,/^```$/p' openspec/changes/condense-reviewer-corrective-handoff-specs/tasks.md | sed '1d;$d')"; echo $?`
    prints the nine blocks, the `ok:` line, and `0`.
  - Length and shape are checked here because `openspec validate <slug> --strict`
    does not report an over-long MODIFIED replacement that is shorter than the
    current body (design, Context).

- [x] 5.2 Confirm the qualifier tokens that carry obligation survive the rewrite.
  - Observable result: every token prints a non-zero count.
  - Verify:
    `for t in 'only for a passing verdict' 'every blocking' 'not merely task labels' 'including as a' 'including changes 2 and 3' 'independently requires the behavior' 'exactly one entry per prior blocking' 'only when the corrective diff changed' 'not only the default size' 'not only findings visible in the stated diff' 'review only the last correction' 'by a session the writer spawned' 'by itself extend the fix cycle' 'dispatched tier' 'blocking severity at `release`' 'repository-root-relative' 'where applicable' 'current-slice' 'adjacent'; do printf '%s %s\n' "$(grep -c "$t" openspec/changes/condense-reviewer-corrective-handoff-specs/specs/reviewer-corrective-handoff/spec.md)" "$t"; done`
    prints `1` or more for each token.

- [x] 5.3 Confirm the modal record in design D6 matches the script.
  - Observable result: D6's live row reads `89 | 33 | 0 | 0 | 2` and its delta row
    `93 | 33 | 0 | 0 | 2`, equal to the `t7` tuples, and its per-requirement rows
    report index 2 as the only `SHALL` increase (`5 → 9`).
  - Verify: `grep -c '| delta (65 bodies) | 93 | 33 | 0 | 0 | 2 |' openspec/changes/condense-reviewer-corrective-handoff-specs/design.md`
    prints `1`, and the script's `t7` line prints the same two tuples.

- [x] 5.4 Confirm the coverage tables' ladders and totals match design D5 and D7.
  - Observable result: D5's per-index counts `14, 4, 7, 4, 7, 7, 8, 5, 5, 4` sum
    to `65`; D5's total row reads `15,430`, `3,045`, `12,464`, `65`, `15,509`,
    `+79`; D7 names `A0f`, `A0g`, `A0h`, `A4d`, `A4f`, `M5`, `A8a`, `M7`, `A7a`,
    `A7b`, `A7c`, `A7d`, `A1c`, `A6d`, `A6e`, `A6f`, `A6g`, `A1b`.
  - Verify: `grep -c '| \*\*Total\*\* | \*\*15,430\*\* | \*\*3,045\*\* | \*\*55 bodies, 12,464\*\* | \*\*65\*\* | \*\*15,509\*\* | \*\*+79\*\* |' openspec/changes/condense-reviewer-corrective-handoff-specs/design.md`
    prints `1`.

- [x] 5.5 Confirm the index-0 structural inventory is clause-complete.
  - Observable result: D2's fourteen clusters' clause counts read
    `3 + 8 + 3 + 2 + 2 + 3 + 5 + 3 + 4 + 2 + 2 + 5 + 3 + 2 = 47`, exactly the
    coverage table's 47 rows for index 0, and every id `O1`–`O47` appears once.
  - Verify: the script's `t5` line reports `47` for index 0, and
    `grep -c '| O47 |' openspec/changes/condense-reviewer-corrective-handoff-specs/design.md`
    prints `1`.

## 6. Change gate

- [x] 6.1 Validate this change strictly.
  - Observable result: exit `0` and the message
    `Change 'condense-reviewer-corrective-handoff-specs' is valid`.
  - Verify: `openspec validate condense-reviewer-corrective-handoff-specs --strict; echo $?`.

- [x] 6.2 Confirm the delta count and the per-index split, and that the per-index
  counts sum exactly to `deltaCount`.
  - Observable result: `deltaCount 65`, `ADDED` 55, `MODIFIED` 10, and the
    per-index counts `14 + 4 + 7 + 4 + 7 + 7 + 8 + 5 + 5 + 4 = 65`.
  - Verify:
    `openspec show condense-reviewer-corrective-handoff-specs --json --deltas-only | python3 -c "import json,sys,collections; d=json.load(sys.stdin); ds=d.get('deltas') or d.get('deltasOnly') or []; print('deltaCount', len(ds)); print(collections.Counter(x.get('operation') for x in ds))"`
    prints `deltaCount 65` and `Counter({'ADDED': 55, 'MODIFIED': 10})`, and
    `grep -c '^### Requirement:' openspec/changes/condense-reviewer-corrective-handoff-specs/specs/reviewer-corrective-handoff/spec.md`
    prints `65`.

## 7. Repository gates

- [x] 7.1 Re-run the corpus gate and record the after-shape.
  - Observable result: exit `1` (expected until this change archives), `10`
    requirement-length findings in 1 capability with
    `reviewer-corrective-handoff` at `10`, `0` placeholder findings, and the item
    count one higher than the baseline because this change's item now exists.
  - Verify: the task 1.1 command prints
    `10 1 {'reviewer-corrective-handoff': 10} 0 29 1 30`.

- [x] 7.2 Confirm the capability is still red only from its ten live bodies.
  - Observable result: exit `1` with exactly ten
    `Requirement text is very long` warnings and no placeholder warning.
  - Verify:
    `openspec validate reviewer-corrective-handoff --type spec --strict 2>&1 | grep -c 'Requirement text is very long'`
    prints `10`, and `openspec validate reviewer-corrective-handoff --type spec --strict 2>&1 | grep -c 'Purpose section is still a placeholder'`
    prints `0` (that command exits `1` because it matched nothing).

- [x] 7.3 Run the Python suite.
  - Observable result: exit `0`, `OK`.
  - Verify: `python3 -m unittest discover -t . -s tests; echo $?`.

- [x] 7.4 Run the phase-agent drift check.
  - Observable result: exit `0` and `ok: 8 generated file(s) up to date`.
  - Verify: `python3 scripts/generate-phase-agents.py --check; echo $?`.

## 8. Delivery scope

- [x] 8.1 Confirm the change touched no path outside its own directory.
  - Observable result: nothing under `openspec/specs/`, `openspec/plans/`,
    `openspec/changes/archive/`, `core/`, `adapters/`, `scripts/`, `lib/`,
    `tests/` or `install.sh` is modified; the change directory's five files
    (`proposal.md`, `design.md`, `tasks.md`, `.openspec.yaml`, and the spec delta)
    are untracked; the sibling change
    `openspec/changes/adopt-openspec-2-compatibility/` is unchanged.
  - Verify:
    `git status --porcelain -uall -- openspec/specs openspec/plans openspec/changes/archive core adapters scripts lib tests install.sh openspec/changes/adopt-openspec-2-compatibility`
    prints no `M` line at all, and
    `git status --porcelain -uall -- openspec/changes/condense-reviewer-corrective-handoff-specs | wc -l`
    prints `5`.

- [x] 8.2 Confirm nothing is staged.
  - Observable result: nothing staged and no commit created by this change.
  - Verify: `git diff --cached --name-only | wc -l` prints `0`, and
    `git log --oneline -1` still names the baseline commit.

## 9. The series gate — post-archive, archiver-owned, stays open

- [x] 9.1 After this change archives, prove the corpus gate is green and record
  its exact output. The archiver owns this task; it is not an implementation step
  and it is expected to stay unchecked until the archive commit exists. This task
  is the plan's Overall Completion Criteria, not a per-batch check: batches 1–11
  cleared the other 21 capabilities, and this batch holds the last 10 findings.
  - Observable result: `openspec validate reviewer-corrective-handoff --type spec
    --strict` exits `0` with no length finding and no placeholder;
    `reviewer-corrective-handoff` holds **65** requirements and **109** `####
    Scenario:` blocks; `openspec validate --all --strict` exits **0** with **0**
    requirement-length findings and **0** placeholder-`Purpose` findings across the
    corpus. The item count and the passed/failed pair are recorded exactly as the
    command prints them at that commit — this task does not predict them, because
    the corpus total is the series' result and the archive is what changes it.
  - Verify:
    `openspec validate reviewer-corrective-handoff --type spec --strict; echo $?`;
    `openspec spec show reviewer-corrective-handoff --json 2>/dev/null | python3 -c "import json,sys; d=json.load(sys.stdin); print(len(d['requirements']))"`;
    `grep -c '^#### Scenario:' openspec/specs/reviewer-corrective-handoff/spec.md`;
    and `openspec validate --all --strict; echo $?`.
  - Evidence (archiver, post-archive at the archive commit): record the exit code
    and message of `openspec validate --all --strict`, the `Totals:` line it
    prints, the requirement and scenario counts above, and a
    `openspec validate --all --strict --json` tally showing `0` length findings and
    `0` placeholder findings.
  - Observed (archiver, post-archive, `HEAD` `3402512` + this archive commit):
    `openspec validate reviewer-corrective-handoff --type spec --strict` exited
    `0` and printed `Specification 'reviewer-corrective-handoff' is valid`.
    `openspec validate --all --strict` exited `0` and printed
    `Totals: 29 passed, 0 failed (29 items)` with no `✗` and no `⚠` line.
    `openspec validate --all --strict --json` reported
    `{"totals":{"items":29,"passed":29,"failed":0}}`
    (`spec`: 28/28, `change`: 1/1) with `0` requirement-length findings and `0`
    placeholder-`Purpose` findings. The merged capability holds **65**
    requirements (`openspec spec show ... --json`) and **109** `#### Scenario:`
    blocks; its longest requirement body measures 484 characters and no body
    exceeds 500.
