# Tasks: condense-plan-run-observability-specs

Every task is a checkbox. This change is authored, not implemented, so every box
is left `- [ ]`; the implementer ticks a box only after running its `Verify`
command and observing the stated result. `Observable result:` is what the command
must show, and `Verify:` is the command that shows it. Section 9 is archiver-owned
and stays open through implementation.

## 1. Baseline record

- [x] 1.1 Record the corpus baseline at
  `8bda87ed5b9ec4367714ccd76fba73dab090df60`, before this change's directory
  exists.
  - Observable result: `19` requirement-length findings across 2 capabilities
    (`plan-run-observability` 9, `reviewer-corrective-handoff` 10), `1`
    placeholder-`Purpose` finding, `27 passed` and `2 failed` of 29 items.
  - Verify:
    `openspec validate --all --strict --json | python3 -c "import json,sys,collections; d=json.load(sys.stdin); l=collections.Counter(); p=[]; [ (l.update([i['id']]) if 'very long' in s['message'] else None, p.append(i['id']) if 'placeholder' in s['message'] else None) for i in d['items'] for s in i.get('issues',[]) ]; print(sum(l.values()), len(l), dict(l), len(p), d['summary']['totals']['passed'], d['summary']['totals']['failed'], d['summary']['totals']['items'])"`
    prints `19 2 {'plan-run-observability': 9, 'reviewer-corrective-handoff': 10} 1 27 2 29`.

- [x] 1.2 Record the capability's findings and the nine live body lengths under the
  validator's own extraction.
  - Observable result: length findings at `requirements[0] [1] [2] [7] [8] [9]
    [10] [14] [15]` and the placeholder at `overview` line 4; live lengths
    `1991 1139 862 1005 675 717 1018 748 807` (8,962), and the seven untouched
    lengths `267 214 400 290 277 486 482`.
  - Verify:
    `openspec validate plan-run-observability --type spec --json | python3 -c "import json,sys; d=json.load(sys.stdin); print([i['path'] for i in d['items'][0]['issues']])"`
    lists the nine `requirements[n]` paths and `overview`.

- [x] 1.3 Record the seven requirements this change does not touch and their
  scenario count.
  - Observable result: indices `3, 4, 5, 6, 11, 12, 13` with 11 `#### Scenario:`
    blocks between them, none of which may appear in the delta.
  - Verify: the `t4` line of task 5.1 reads `t4 untouched 7 requirements 11
    scenarios; in delta: 0 requirements 0 scenarios`.

## 2. MODIFIED requirement bodies — one delta each

Each task keeps the live requirement's name, its first behaviour, and all of its
existing scenarios; the scenarios are copied from the live file, not retyped.

- [x] 2.1 `Pricing catalog stores versioned model pricing entries` (index 0,
  1991 → 257): keeps the file location, the `[catalog]` metadata section, and the
  `[[entries]]` array; drops the field list (now two ADDED requirements), the
  field-optionality markers (now `A0b`), the billing-mode rules (`A0c`), and the
  `effective_date` precedence (`A0d`); retains 3 scenarios.
  - Observable result: the body is 257 characters and every one of its three live
    scenarios is present byte-identically.
  - Verify: task 5.1's `t1` line reads `257 1991 3 ok`.

- [x] 2.2 `Pricing catalog loader validates entries at load time` (index 1, 1139 →
  455): keeps the load-time parse-and-validate duty with the required-field,
  `billing_mode`, and `currency` conditions; drops the rate conditions (now
  `A1a`), the subscription and date conditions (`A1b`), and the error's content
  (`A1c`); retains 4 scenarios.
  - Observable result: the body is 455 characters and its four live scenarios are
    present byte-identically.
  - Verify: task 5.1's `t1` line reads `455 1139 4 ok`.

- [x] 2.3 `Pricing catalog resolver returns typed results for known and unknown
  models` (index 2, 862 → 481): keeps the return union, the latest-`effective_date`
  tie-break, and both `reason` values; drops the `ResolvedPrice` field set (now
  `A2a`) and the `UnresolvedPrice` field set (`A2b`); retains 3 scenarios.
  - Observable result: the body is 481 characters, contains `SHALL return` and
    `SHALL be`, and its three live scenarios are present byte-identically.
  - Verify: task 5.1's `t1` line reads `481 862 3 ok`.

- [x] 2.4 `Plan-level metrics include completion and cost breakdown` (index 7,
  1005 → 398): keeps the five plan counts and the `from telemetry and state`
    source; drops the two rates (now `A7a`), the three sums (`A7b`), and the three
  cost breakdown counts (`A7c`); retains 2 scenarios.
  - Observable result: the body is 398 characters and its two live scenarios are
    present byte-identically.
  - Verify: task 5.1's `t1` line reads `398 1005 2 ok`.

- [x] 2.5 `Change-level metrics derive status from state and telemetry together`
  (index 8, 675 → 421): keeps the derivation rule and the four status conditions;
  drops the 13 per-change metric fields (now `A8a`); retains 3 scenarios.
  - Observable result: the body is 421 characters, names all four statuses, and
    its three live scenarios are present byte-identically.
  - Verify: task 5.1's `t1` line reads `421 675 3 ok`.

- [x] 2.6 `Cost aggregates separate estimated from unresolved and unknown costs`
  (index 9, 717 → 368): keeps the estimated-versus-unresolved separation and the
  zero-cost contribution rules, with `SHALL NOT contribute` intact; drops the
  unknown-identity separation (now `A9a`) and the average denominator (`A9b`);
  retains 3 scenarios.
  - Observable result: the body is 368 characters, carries one `SHALL NOT`, and
    its three live scenarios are present byte-identically.
  - Verify: task 5.1's `t1` line reads `368 717 3 ok`.

- [x] 2.7 `Model-combination leaderboard groups by stage role` (index 10, 1018 →
  461): keeps all four groupings including the full-combination triple; drops the
  eight entry figures (now `A10a`) and the admission rule (`A10b`); retains 3
  scenarios, including the one that names `implementer_model`, `reviewer_model`,
  and `archiver_model`.
  - Observable result: the body is 461 characters and its three live scenarios are
    present byte-identically.
  - Verify: task 5.1's `t1` line reads `461 1018 3 ok`.

- [x] 2.8 `Supervisor-family role usage is excluded from the legacy model
  leaderboard projection` (index 14, 748 → 355): keeps the five role names, the
  exclusion, its input-stream application, and `SHALL NOT change its grouping,
  attribution, or placeholder semantics`; drops the visibility sentence (now
  `A14a`) and the unchanged-entry sentence (`A14b`); deletes
  `which remain governed by their existing requirements` as a restatement (design
  D2); retains 3 scenarios.
  - Observable result: the body is 355 characters, carries one `SHALL NOT`, and
    its three live scenarios are present byte-identically.
  - Verify: task 5.1's `t1` line reads `355 748 3 ok`.

- [x] 2.9 `Offline metrics aggregation carries no supervisor-ledger dependency`
  (index 15, 807 → 330): keeps offline usability, the on-disk input basis, the
  `lib.supervisor` import prohibition, and the no-ledger-read rule; drops the
  not-reported figures with the tolerated store (now `A15a`) and the read-only
  rule (`A15b`); retains 3 scenarios.
  - Observable result: the body is 330 characters and its three live scenarios are
    present byte-identically.
  - Verify: task 5.1's `t1` line reads `330 807 3 ok`.

## 3. Split-off behaviours — ADDED requirements

Each ADDED requirement states one complete behaviour, has its own subject, and
carries exactly one new scenario.

- [x] 3.1 Index 0 yields four: `Pricing entries carry six required fields` (498),
  `Pricing entries may also carry rate, subscription, and note fields` (489),
  `Billing mode decides which pricing fields must be populated` (291), and `The
  latest effective date is the current pricing entry` (172).
  - Observable result: four bodies at those lengths, each with one scenario, and
    the six required field names plus the seven optional field names all present.
  - Verify: task 5.1's `t1 summary` reads `ADDED 21` and its per-body listing shows
    `498 489 291 172` for this index; `grep -c 'SHALL accept'` on the delta file
    returns `1`.

- [x] 3.2 Index 1 yields three: `Rate fields are validated for presence and sign`
  (318), `Subscription and date fields are validated` (311), and `A catalog load
  error names the failing entry and rule` (129).
  - Observable result: three bodies at those lengths, each with one scenario, and
    the four per-mtok rate names plus `effective_date` present.
  - Verify: task 5.1's `t1` bodies for index 1 read `318 311 129`, and its `t5`
    line counts 13 coverage rows for this requirement.

- [x] 3.3 Index 2 yields two: `A resolved price carries every field of its entry`
  (230) and `An unresolved price carries the lookup and its reason` (99).
  - Observable result: two bodies at those lengths; the first names `provider`,
    `model_id`, `display_name`, `billing_mode`, `currency`, the per-mtok rates,
    the subscription fields, `effective_date`, and `notes`; the second names
    `provider`, `model_id`, and `reason`.
  - Verify: task 5.1's `t5` line counts 13 coverage rows for index 2, and the
    `t1` bodies read `230 99`.

- [x] 3.4 Index 7 yields three: `Plan-level rates are derived from the counts or
  are none` (253), `Plan-level sums cover duration, tokens, and estimated cost`
  (317), and `Plan-level cost breakdown counts the three cost statuses` (142).
  - Observable result: three bodies at those lengths; `completion_rate` and
    `success_rate` keep their formulas and their `None` rules, and
    `total_duration_ms`, `total_tokens`, `total_estimated_cost`, and the three
    breakdown names all appear.
  - Verify: task 5.1's `t1` bodies for index 7 read `253 317 142`, and its `t5`
    line counts 12 rows.

- [x] 3.5 Index 8 yields one: `Per-change metrics carry thirteen named fields`
  (249).
  - Observable result: one body at that length naming all 13 fields, and the
    backticked-name count in it is `13`.
  - Verify: `python3 -c "import re;s=open('openspec/changes/condense-plan-run-observability-specs/specs/plan-run-observability/spec.md').read();b=s.split('### Requirement: Per-change metrics carry thirteen named fields')[1].split('#### Scenario')[0];print(len(re.findall(r'`[a-z_]+`',b)))"`
    prints `13`.

- [x] 3.6 Index 9 yields two: `An unknown model identity is separated from
  unresolved pricing` (198) and `Cost averages divide only by records with
  estimated cost` (155).
  - Observable result: two bodies at those lengths; the first names
    `model.provider` and `model.model_id`; the second states the denominator and
    the `None` case.
  - Verify: task 5.1's `t1` bodies for index 9 read `198 155`, and the `t8` line
    keeps `SHALL NOT` at `4`.

- [x] 3.7 Index 10 yields two: `A leaderboard entry reports its identifiers and
  seven figures` (190) and `A full-combination entry needs a completed change and
  three identities` (305).
  - Observable result: two bodies at those lengths; the first names
    `change_count`, `success_rate`, `first_pass_rate`, `average_rounds`,
    `average_duration_ms`, `average_tokens`, and `average_cost`; the second keeps
    `only completed changes` and `all three model identities known` in one body.
  - Verify: task 5.1's `t6` line reads `t6 A10a missing [] triple missing [] D4
    missing []`.

- [x] 3.8 Index 14 yields two: `Supervisor-family usage stays visible outside the
  leaderboard` (142) and `A change with no supervisor records keeps its
  leaderboard entry` (178).
  - Observable result: two bodies at those lengths; the first carries `SHALL
    remain visible` and `only the legacy model leaderboard projection excludes
    it`; the second carries `SHALL NOT alter`.
  - Verify: task 5.1's `t8` line reports `SHALL NOT` as `4` live and `4` delta.

- [x] 3.9 Index 15 yields two: `Absent ledger figures are reported as not reported`
  (365) and `Aggregation writes no telemetry, state, or ledger file` (110).
  - Observable result: two bodies at those lengths; the first keeps `not reported
    rather than as zero` and `without reading it` in one body; the second carries
    `SHALL NOT create, modify, or delete`.
  - Verify: task 5.1's `t8` line keeps `SHALL NOT` at `4`, and `grep -c
    "not reported rather than as zero"` on the delta file returns `1`.

## 4. Placeholder `Purpose` — direct main-spec edit

- [x] 4.1 Replace the `TBD - created by archiving change
  2026-07-05-define-plan-run-telemetry-schema. Update Purpose after archive.`
  Purpose in `openspec/specs/plan-run-observability/spec.md` with a Purpose of at
  least 50 characters that states what the capability now constrains: a versioned
  TOML pricing catalog validated at load time and resolved into typed prices, and
  a read-only metrics aggregation over the plan's telemetry and state that reports
  plan, change, stage, cost, and model-combination figures with warnings, needs no
  supervisor, and reports reserved figures as not reported. Leave `## Requirements`
  byte-identical: the delta carries the bodies. This is not a delta, because 2.3.0
  reads a delta `## Purpose` only when the capability is created (design D6).
  - Observable result: the capability has a written 532-character Purpose, no
    placeholder warning remains, and `## Requirements` is untouched so the delta
    still applies. The check is deliberately narrow: the capability still exits `1`
    from `--strict` until the nine over-length live bodies are replaced at archive,
    and that is expected, not a failure of this task.
  - Verify (pre-archive, placeholder absence only):
    `openspec validate plan-run-observability --type spec --strict 2>&1 | grep -c 'Purpose section is still a placeholder'`
    prints `0` (that command exits `1` because it matched nothing, which is the
    pass condition here); `git diff --numstat -- openspec/specs/plan-run-observability/spec.md`
    prints `7	1`; and `git diff -U0 -- openspec/specs/plan-run-observability/spec.md`
    shows the seven added lines and the one removed line inside the `## Purpose`
    hunk, with no hunk touching `## Requirements`. The full strict pass for the
    capability is task 9.1, after archive.

## 5. Delta hygiene — one combined verification script

The script below is this change's single combined verification instrument for
tasks 5.1–5.3. It prints eight labelled blocks (`t1`–`t8`) and exits non-zero if
any check fails. Run it from the repository root by copying the block into a
shell; it is a single unindented heredoc so the copy runs as written.

```bash
python3 - <<'ENDS'
import re, sys
LIVE='openspec/specs/plan-run-observability/spec.md'
DELTA='openspec/changes/condense-plan-run-observability-specs/specs/plan-run-observability/spec.md'
DESIGN='openspec/changes/condense-plan-run-observability-specs/design.md'
OWNED=[0,1,2,7,8,9,10,14,15]
UNTOUCHED=[3,4,5,6,11,12,13]
EXPECT_ROWS=[22,13,13,12,19,7,15,9,8]
fails=[]
def fail(m):
    fails.append(m); print('FAIL '+m)

def parse(path):
    reqs=[];cur=None;scen=None
    for line in open(path).read().split('\n'):
        if line.startswith('### Requirement: '):
            cur={'name':line[len('### Requirement: '):].strip(),'body':[],'scen':{}};reqs.append(cur);scen=None;continue
        if line.startswith('#'):
            scen=None
            if line.startswith('#### Scenario: '):
                if cur is None: continue
                scen=line.strip(); cur['scen'][scen]=[line]
            continue
        if cur is None: continue
        if scen: cur['scen'][scen].append(line)
        else: cur['body'].append(line)
    return reqs

def clean(ls):
    ls=list(ls)
    while ls and ls[-1].strip()=='': ls.pop()
    while ls and ls[0].strip()=='': ls.pop(0)
    return ls

def blen(text):
    ext=[]
    for b in text.split('\n'):
        s=b.strip()
        if not s: continue
        if re.match(r'^\*\*[^*]+\*\*:',s): continue
        ext.append(s)
    return len('\n'.join(ext))

def body(r): return '\n'.join(clean(r['body']))

lr=parse(LIVE); dr=parse(DELTA)
live_by_name={r['name']:r for r in lr}
owned_names={lr[i]['name'] for i in OWNED}
mods=[r for r in dr if r['name'] in owned_names]
adds=[r for r in dr if r['name'] not in owned_names]

# t1: length gate, MODIFIED vs live
print('== t1 length gate (delta live scenarios name) ==')
maxb=0
for i in OWNED:
    n=lr[i]['name']; d=blen(body(live_by_name[n])); dv=blen(body([m for m in mods if m['name']==n][0]))
    maxb=max(maxb,dv)
    ok = dv<=500 and dv<d
    print(f'{dv:4d} {d:5d} {len([m for m in mods if m["name"]==n][0]["scen"]):2d} {"ok" if ok else "FAIL"} {n}')
    if not ok: fail(f't1 index {i}: delta {dv} live {d}')
for r in adds:
    dv=blen(body(r)); maxb=max(maxb,dv)
    if dv>500: fail(f't1 ADDED over 500: {r["name"]} {dv}')
print(f't1 summary: bodies {len(dr)} max {maxb} MODIFIED {len(mods)} ADDED {len(adds)} deltas {len(dr)}')
if len(dr)!=30 or len(mods)!=9 or len(adds)!=21: fail('t1 delta counts')

# t2: shape: SHALL/MUST and scenario
print('== t2 shape ==')
for r in dr:
    b=body(r); s=' '.join(b.split())
    if not re.search(r'\b(SHALL|MUST)\b',s): fail(f't2 no SHALL/MUST: {r["name"]}')
    if len(r['scen'])<1: fail(f't2 no scenario: {r["name"]}')
    if r in adds and len(r['scen'])!=1: fail(f't2 ADDED not exactly 1 scenario: {r["name"]}')
print(f't2 summary: every body has SHALL/MUST and a scenario; ADDED bodies each have exactly one ({len(adds)})')

# t3: scenario preservation
print('== t3 scenario preservation ==')
dsc={}
for r in dr:
    for k,v in r['scen'].items(): dsc[k]='\n'.join(clean(v))
lsc={}
for i in OWNED:
    for k,v in lr[i]['scen'].items(): lsc[k]='\n'.join(clean(v))
missing=[k for k in lsc if k not in dsc]
altered=[k for k in lsc if k in dsc and dsc[k]!=lsc[k]]
new=[k for k in dsc if k not in lsc]
print(f't3 live-owned {len(lsc)} delta {len(dsc)} preserved {len(lsc)-len(missing)-len(altered)} missing {len(missing)} altered {len(altered)} added {len(new)}')
if missing or altered: fail(f't3 missing={missing} altered={altered}')
if len(new)!=21: fail(f't3 added scenarios {len(new)}')

# t4: untouched
print('== t4 untouched requirements ==')
un_names={lr[i]['name'] for i in UNTOUCHED}
un_scen=sum(len(lr[i]['scen']) for i in UNTOUCHED)
leaked=[n for n in un_names if n in {r['name'] for r in dr}]
leaked_scen=[k for i in UNTOUCHED for k in lr[i]['scen'] if k in dsc]
print(f't4 untouched {len(un_names)} requirements {un_scen} scenarios; in delta: {len(leaked)} requirements {len(leaked_scen)} scenarios')
if leaked or leaked_scen: fail(f't4 untouched leaked {leaked} {leaked_scen}')

# t5: coverage rows
print('== t5 coverage rows ==')
txt=open(DESIGN).read()
cov=txt.split('## Obligation coverage')[1].split('## Clauses deliberately not carried')[0]
sections=re.split(r'\n### ',cov)[1:]
ids_per=[]
used_loci=set()
for s in sections:
    rows=re.findall(r'^\| (O\d+[a-z]?) \|(.*?)\|\s*$',s,re.M)
    ids_per.append(len(rows))
    for rid,rest in rows:
        for tok in re.findall(r'`(M\d+|A\d+[a-z])`',rest): used_loci.add(tok)
    ids=[r[0] for r in rows]
    exp=[f'O{i}' for i in range(1,len(rows)+1)]
    if ids!=exp: fail(f't5 non-contiguous ids in {s.splitlines()[0][:50]}: {ids}')
print(f't5 rows per requirement {ids_per} total {sum(ids_per)} expected {EXPECT_ROWS} total {sum(EXPECT_ROWS)}')
if ids_per!=EXPECT_ROWS: fail('t5 row counts differ from the clause inventory')
headers=set()
for line in open(DELTA).read().split('\n'):
    if line.startswith('### Requirement: '):
        headers.add(line)
delta_text=open(DELTA).read()
locus_names={'M%d'%i for i in OWNED}|{'A0a','A0b','A0c','A0d','A1a','A1b','A1c','A2a','A2b','A7a','A7b','A7c','A8a','A9a','A9b','A10a','A10b','A14a','A14b','A15a','A15b'}
bad=sorted(t for t in used_loci if t not in locus_names)
print(f't5 distinct loci cited {len(used_loci)} unresolved {bad}')
if bad: fail(f't5 loci with no delta block {bad}')
if 'not carried' not in cov: fail('t5 the not-carried row is missing')

# t6: leaderboard inventory
print('== t6 leaderboard entry fields ==')
fields=['change_count','success_rate','first_pass_rate','average_rounds','average_duration_ms','average_tokens','average_cost']
a10a=[r for r in adds if r['name']=='A leaderboard entry reports its identifiers and seven figures'][0]
b=body(a10a)
missing_f=[f for f in fields if not re.search(r'\b%s\b'%f,b)]
triple=['implementer_model','reviewer_model','archiver_model']
m10=[r for r in mods if r['name']=='Model-combination leaderboard groups by stage role'][0]
m10text=body(m10)+'\n'+'\n'.join('\n'.join(v) for v in m10['scen'].values())
missing_t=[t for t in triple if not re.search(r'\b%s\b'%t,m10text)]
d4=txt.split('### D4.')[1].split('### D5.')[0]
missing_d=[f for f in fields+triple if f not in d4]
print(f't6 A10a missing {missing_f} triple missing {missing_t} D4 missing {missing_d}')
if missing_f or missing_t or missing_d: fail('t6 leaderboard field inventory incomplete')

# t7: addressed indices and post-archive shape
print('== t7 addressed indices and post-archive shape ==')
covered=[i for i in OWNED if lr[i]['name'] in {r['name'] for r in dr}]
print(f't7 addressed {covered} untouched {UNTOUCHED}')
if covered!=OWNED: fail('t7 addressed index set')
reqs_after=len(lr)-len(OWNED)+len(dr)
scen_after=sum(len(r['scen']) for r in lr)-len(lsc)+len(dsc)
print(f't7 post-archive requirements {reqs_after} scenarios {scen_after} remaining findings 10 in 1 capability placeholders 0')
if reqs_after!=37 or scen_after!=59: fail('t7 post-archive shape')

# t8: modals and fences
print('== t8 modals and fences ==')
def modal(t):
    s=' '.join(t.split())
    return (len(re.findall(r'\bSHALL\b(?!\s+NOT)',s)),len(re.findall(r'\bSHALL NOT\b',s)),
            len(re.findall(r'\bMUST\b(?!\s+NOT)',s)),len(re.findall(r'\bMUST NOT\b',s)),
            len(re.findall(r'\bMAY\b',s)))
lv=(0,0,0,0,0); dv=(0,0,0,0,0)
for i in OWNED:
    a=modal(body(lr[i])); b2=modal(body([m for m in mods if m['name']==lr[i]['name']][0]))
    lv=tuple(x+y for x,y in zip(lv,a)); dv=tuple(x+y for x,y in zip(dv,b2))
for r in adds:
    dv=tuple(x+y for x,y in zip(dv,modal(body(r))))
print(f't8 live (SHALL, SHALL NOT, MUST, MUST NOT, MAY) {lv} delta {dv}')
if dv[1]<lv[1] or dv[2]<lv[2] or dv[3]<lv[3]: fail('t8 a prohibition or MUST was dropped')
fences=sum(1 for f in (DELTA,) for line in open(f) if line.strip().startswith('```'))
print(f't8 fenced blocks {fences}')
if fences: fail('t8 fenced block present, extraction basis changes')

print('== result ==')
if fails:
    print('FAILED %d check(s)'%len(fails)); sys.exit(1)
print('ok: 30 delta requirements <=500 chars, MODIFIED shorter than live, scenarios byte-identical, coverage rows match the clause inventory, post-archive shape 37/59')
ENDS
```

- [x] 5.1 Run the combined script above and read its output.
  - Observable result: `t1 summary` reads `bodies 30 max 498 MODIFIED 9 ADDED 21
    deltas 30`; `t2` reports every body has `SHALL`/`MUST` and a scenario, with
    exactly one scenario per ADDED body; `t3` reads `live-owned 27 delta 48
    preserved 27 missing 0 altered 0 added 21`; `t4` reads `0 requirements 0
    scenarios` for the untouched set in the delta; `t5` reports rows
    `[22, 13, 13, 12, 19, 7, 15, 9, 8]` total `118` against the same expected list,
    `30` distinct loci cited and `[]` unresolved; `t6` prints three empty missing
    lists; `t7` prints the nine addressed indices, the seven untouched ones,
    requirements `37` and scenarios `59`; `t8` prints `(38, 4, 0, 0, 1)` live and
    `(44, 4, 0, 0, 2)` delta with `fenced blocks 0`; the final line starts `ok:` and
    the exit status is `0`.
  - Verify: `bash -c "$(sed -n '/^```bash$/,/^```$/p' openspec/changes/condense-plan-run-observability-specs/tasks.md | sed '1d;$d')"; echo $?`
    prints the eight blocks, the `ok:` line, and `0`.
  - Length and shape are checked here because `openspec validate <slug> --strict`
    does not report an over-long MODIFIED replacement that is shorter than the
    current body (design, Context).

- [x] 5.2 Confirm the qualifier tokens that carry obligation survive the rewrite.
  - Observable result: every token prints a non-zero count, and no line prints
    `0`.
  - Verify:
    `for t in 'at minimum' 'non-null' 'only completed changes' 'all three' 'not reported rather than as zero' 'SHALL NOT contribute' 'SHALL NOT change' 'SHALL NOT alter' 'without reading it' 'lib.supervisor' 'supervision ledger' 'effective_date' 'subscription_period'; do printf '%s %s\n' "$(grep -c "$t" openspec/changes/condense-plan-run-observability-specs/specs/plan-run-observability/spec.md)" "$t"; done`
    prints `1` or more for each token.

- [x] 5.3 Confirm the modal record in design D3 matches the script.
  - Observable result: D3's live row reads `38 | 4 | 0 | 0 | 1` and its delta row
    `44 | 4 | 0 | 0 | 2`, equal to the `t8` tuples, and its nine per-requirement
    rows each report the same live and delta `SHALL NOT`.
  - Verify: `grep -c '| delta (30 bodies) | 44 | 4 | 0 | 0 | 2 |' openspec/changes/condense-plan-run-observability-specs/design.md`
    prints `1`, and the script's `t8` line prints the same two tuples.

## 6. Change gate

- [x] 6.1 Validate this change strictly.
  - Observable result: exit `0` and the message
    `Change 'condense-plan-run-observability-specs' is valid`.
  - Verify: `openspec validate condense-plan-run-observability-specs --strict; echo $?`.

- [x] 6.2 Confirm the delta count and the per-index split, and that the per-index
  counts sum exactly to `deltaCount`.
  - Observable result: `deltaCount 30`, `ADDED 21`, `MODIFIED 9`, and the
    per-index counts `5 + 4 + 3 + 4 + 2 + 3 + 3 + 3 + 3 = 30`.
  - Verify:
    `openspec show condense-plan-run-observability-specs --json --deltas-only | python3 -c "import json,sys,collections; d=json.load(sys.stdin); ds=d.get('deltas') or d.get('deltasOnly') or []; print('deltaCount', len(ds)); print(collections.Counter(x.get('operation') for x in ds))"`
    and `grep -c '^### Requirement:' openspec/changes/condense-plan-run-observability-specs/specs/plan-run-observability/spec.md`
    prints `30`.

## 7. Repository gates

- [x] 7.1 Re-run the corpus gate and record the after-shape.
  - Observable result: exit `1` (expected until batch 12 lands), `19`
    requirement-length findings across 2 capabilities with
    `plan-run-observability` still at `9`, and `0` placeholder findings.
  - Verify: the task 1.1 command prints
    `19 2 {'plan-run-observability': 9, 'reviewer-corrective-handoff': 10} 0 28 2 30`.

- [x] 7.2 Confirm the capability is still red only from its nine live bodies and no
  longer from a placeholder.
  - Observable result: exit `1` with exactly the nine owned
    `Requirement text is very long` warnings and no placeholder warning.
  - Verify:
    `openspec validate plan-run-observability --type spec --strict 2>&1 | grep -c 'Requirement text is very long'`
    prints `9`, and `openspec validate plan-run-observability --type spec --strict 2>&1 | grep -c 'Purpose section is still a placeholder'`
    prints `0`.

- [x] 7.3 Run the Python suite.
  - Observable result: exit `0`, `OK`.
  - Verify: `python3 -m unittest discover -t . -s tests; echo $?`.

- [x] 7.4 Run the phase-agent drift check.
  - Observable result: exit `0` and `ok: 8 generated file(s) up to date`.
  - Verify: `python3 scripts/generate-phase-agents.py --check; echo $?`.

## 8. Delivery scope

- [x] 8.1 Confirm the change touched no path outside its own directory and the one
  `## Purpose` block.
  - Observable result: the only tracked modification under `openspec/specs/`,
    `openspec/plans/`, `openspec/changes/archive/`, `core/`, `adapters/`,
    `scripts/`, `lib/`, `tests/` and `install.sh` is
    `M openspec/specs/plan-run-observability/spec.md`; the change directory's five
    files are untracked; the sibling change
    `openspec/changes/adopt-openspec-2-compatibility/` is unchanged.
  - Verify:
    `git status --porcelain -uall -- openspec/specs openspec/plans openspec/changes/archive core adapters scripts lib tests install.sh openspec/changes/adopt-openspec-2-compatibility`
    prints one `M` line for the capability spec and nothing else, and
    `git status --porcelain -uall -- openspec/changes/condense-plan-run-observability-specs | wc -l`
    prints `5`.

- [x] 8.2 Confirm nothing is staged and the spec diff is confined to `## Purpose`.
  - Observable result: nothing staged; `git diff --numstat` on the capability spec
    is `7 1`.
  - Verify: `git diff --cached --name-only | wc -l` prints `0`, and
    `git diff --numstat -- openspec/specs/plan-run-observability/spec.md` prints
    `7	1`.

## 9. Post-archive — archiver-owned, stays open

- [x] 9.1 After this change archives, confirm the capability is green and record
  the corpus shape. The archiver owns this task; it is not an implementation step
  and it is expected to stay unchecked until the archive commit exists.
  - Observable result: `openspec validate plan-run-observability --type spec
    --strict` exits `0` with no length finding and no placeholder;
    `plan-run-observability` holds **37** requirements and **59** `#### Scenario:`
    blocks; `openspec validate --all --strict --json` reports **10**
    requirement-length findings in **1** capability
    (`reviewer-corrective-handoff`, indices are that capability's and are not
    restated here) and **0** placeholder findings, with the placeholder count down
    from 1 at this change's start; the delta's nine owned indices
    (`0, 1, 2, 7, 8, 9, 10, 14, 15`) report no warning. The passed/failed item pair
    of the corpus command is deliberately not predicted here — batch 12 has not
    landed, so the corpus gate is still red and this change does not claim it.
  - Verify:
    `openspec validate plan-run-observability --type spec --strict; echo $?`;
    `openspec spec show plan-run-observability --json 2>/dev/null | python3 -c "import json,sys; d=json.load(sys.stdin); print(len(d['requirements']))"`;
    and the task 1.1 command for the corpus shape.
  - Evidence (archiver, post-archive at this commit): `openspec validate
    plan-run-observability --type spec --strict` exited `0` with `Specification
    'plan-run-observability' is valid` and zero length and zero placeholder
    findings; the merged spec holds **37** requirements and **59** `####
    Scenario:` blocks with no duplicate names and no requirement-body over 500
    (file maximum 498); `openspec validate --all --strict` reported `Totals: 28
    passed, 1 failed (29 items)` with **10** requirement-length findings in **1**
    capability (`reviewer-corrective-handoff`) and **0** placeholder findings.
