# Tasks: condense-plan-handoff-gate-specs-second

This is batch 10 of 12 (design D4) and the second of the two changes that share
`plan-handoff-gate`. The delta file is authored with the change, so the work here is
to prove it and to land it: tasks 1–8 are conductor-implementable and are proved from
repository content, and task 9 is the post-archive item owned by the archiver. Every
box starts unchecked: authoring writes the artifacts, a later stage implements and
proves them.

Nothing in tasks 1–8 may change a requirement's meaning. A rewrite that fails the
obligation audit is replaced by a further split, never by an argument (design D3).

**The ownership boundary, stated once so every task can be checked against it.** This
change rewrites exactly live indices **10, 11, 12, 13, 14, 15, 17 and 19** — eight
requirements, inside the one-change ceiling of 10.
`condense-plan-handoff-gate-specs-first` (archived at `6204397`) owns 0–9. Indices 16
(203 characters) and 18 (498) carry no finding and are rewritten by neither change,
and indices 20–52 are the requirements batch 9 split out.

## 1. Baseline record

- [x] 1.1 Record the corpus baseline and the capability's own baseline, so the
  post-archive check in 9.1 has a before value. At `6204397`, before this change's
  directory existed, the corpus reading was **27** requirement-length findings across
  **3** capabilities, **1** placeholder-`Purpose` finding, `26 passed` and `3 failed`
  out of 29 items. This capability contributes **8** of the 27 and no placeholder.
  - Observable result: the counts and the eight over-length indices are on record
    before any spec text moves, so a later reader can tell a corpus that shrank from
    a corpus that was never red.
  - Verify:
    `openspec validate --all --strict --json | python3 -c "import json,sys; from collections import Counter; d=json.load(sys.stdin); L=[i for it in d['items'] for i in it['issues'] if 'very long' in i['message']]; P=[i for it in d['items'] for i in it['issues'] if 'placeholder' in i['message']]; c=Counter(it['id'] for it in d['items'] for i in it['issues'] if 'very long' in i['message']); print(len(L), len(P), len(c), dict(c)); print(d['summary']['totals'])"`
    prints `27 1 3 {'plan-handoff-gate': 8, 'plan-run-observability': 9, 'reviewer-corrective-handoff': 10}`,
    then a totals object whose `items` is 30 while this change's own directory exists
    and passes it (29 before this directory, 30 after; the three failed items are the
    same); and
    `openspec validate plan-handoff-gate --type spec --json | python3 -c "import json,sys; d=json.load(sys.stdin); print([i['path'] for i in d['items'][0]['issues'] if 'very long' in i['message']]); print(len([i for i in d['items'][0]['issues'] if 'placeholder' in i['message']]))"`
    prints the eight paths `requirements[10]` … `[15]`, `[17]`, `[19]` and `0`.

- [x] 1.2 Record the twenty lengths of the capability's first twenty requirement
  slots and the fifty-three live body lengths, measured with the validator's own
  extraction, so the eight over-length targets and the 45 untouched requirements are
  both on record.
  - Observable result: the 53 lengths, then
    `over [10, 11, 12, 13, 14, 15, 17, 19]`, then
    `owned 8 under_limit [(16, 203), (18, 498)]`, and the eight owned lengths
    `{'10': 1539, '11': 1231, '12': 668, '13': 1575, '14': 992, '15': 623, '17': 835, '19': 602}`
    summing to `8065`.
  - Verify:

    ```
    python3 - <<'PY'
    import re, json
    t = open('openspec/specs/plan-handoff-gate/spec.md').read()
    out = []
    for p in re.split(r'^### Requirement: ', t, flags=re.M)[1:]:
        name, rest = p.split('\n', 1)
        body = re.split(r'^#{1,6}\s', rest, flags=re.M)[0]
        txt = '\n'.join(l.strip() for l in body.split('\n')
                        if l.strip() and not re.match(r'^\*\*[^*]+\*\*:', l.strip()))
        out.append(len(txt))
    print(len(out), out)
    over = [i for i, v in enumerate(out) if v > 500]
    print('over', over)
    owned = [10, 11, 12, 13, 14, 15, 17, 19]
    print('owned', len(owned), 'under_limit', [(i, out[i]) for i in (16, 18)])
    d = {str(i): out[i] for i in owned}
    print(d, 'sum', sum(d.values()))
    PY
    ```

- [x] 1.3 Prove the eight bodies this change rewrites are the `f9424a9`
  eighteen-requirement text, so the joint confirmation in 5.2 maps this delta against
  the original wording.
  - Observable result: `DIFF 0 … 9` for the ten first-change blocks, `SAME` for
    indices 10–19 including 16 and 18, and `10 same / 10 owned`.
  - Verify:

    ```
    python3 - <<'PY'
    import re, subprocess
    def blocks(text):
        out = {}
        for p in re.split(r'^### Requirement: ', text, flags=re.M)[1:]:
            name, rest = p.split('\n', 1)
            out[name.strip()] = rest.rstrip()
        return out
    base = subprocess.run(['git', 'show', 'f9424a9:openspec/specs/plan-handoff-gate/spec.md'],
                          capture_output=True, text=True).stdout
    cur = open('openspec/specs/plan-handoff-gate/spec.md').read()
    B, C = blocks(base), blocks(cur)
    names = list(B)
    owned = names[10:20]
    for i, n in enumerate(names[:10]):
        print('DIFF' if B[n] != C[n] else 'SAME', i, n[:50])
    same = 0
    for i in range(10, 20):
        n = names[i]
        s = B[n] == C[n]
        same += s
        print('SAME' if s else 'DIFF', i, n[:50])
    print(same, 'same /', len(owned), 'owned')
    PY
    ```

## 2. MODIFIED requirement bodies — one delta each

Each task proves one rewritten body: at most 500 characters under the validator's own
extraction, strictly shorter than the live body it replaces, all of its existing
scenarios kept byte-identically, and every clause it keeps placed as the design's
coverage table says. The shared length/identity check is task 4.1; each task below
names its own pair and its own clause set.

- [x] 2.1 *Review convergence is fix while narrowing* (index 10) → 405 characters,
  all 8 scenarios kept. Clauses C1–C5 stay in M; C6–C18 move to five ADDED bodies
  (design coverage table for requirement 10).
  - Observable result: `405 < 1539`, `8 scenarios`, `18 clause rows + 8 scenario
    rows = 26 rows`.
  - Verify: task 4.1 prints `405 1539 8 Review convergence…`; task 4.2 prints
    `8 / 8` for this requirement; task 4.3 prints `26` rows for index 10.

- [x] 2.2 *Findings are classified before another fix* (index 11) → 414 characters,
  all 4 scenarios kept. C1–C4 stay in M; C5–C17 move to three ADDED bodies.
  - Observable result: `414 < 1231`, `4 scenarios`, `17 clause rows + 4 scenario rows
    = 21 rows`.
  - Verify: task 4.1 prints `414 1231 4 Findings are classified…`; task 4.3 prints
    `21` rows for index 11.

- [x] 2.3 *Post-archive findings are carried forward, not reopened* (index 12) → 348
  characters, both scenarios kept. C1–C8 (the record and its eight fields) stay in M;
  C9–C13 move to one ADDED body.
  - Observable result: `348 < 668`, `2 scenarios`, `13 clause rows + 2 scenario rows
    = 15 rows`.
  - Verify: task 4.1 prints `348 668 2 Post-archive findings…`; task 4.3 prints `15`
    rows for index 12.

- [x] 2.4 *Human gates are resolved and enforced* (index 13) → 378 characters, all 5
  scenarios kept. C1–C6 (the ladder, replacement, `none`) stay in M; C7–C18 move to
  four ADDED bodies.
  - Observable result: `378 < 1575`, `5 scenarios`, `18 clause rows + 5 scenario rows
    = 23 rows`.
  - Verify: task 4.1 prints `378 1575 5 Human gates…`; task 4.3 prints `23` rows for
    index 13.

- [x] 2.5 *Bookkeeping is bounded and six fields per row* (index 14) → 462
  characters, the batch's longest body, all 3 scenarios kept. C1–C7 stay in M; C8–C14
  move to two ADDED bodies.
  - Observable result: `462 < 992`, `3 scenarios`, `14 clause rows + 3 scenario rows
    = 17 rows`.
  - Verify: task 4.1 prints `462 992 3 Bookkeeping…` and reports `max 462`; task 4.3
    prints `17` rows for index 14.

- [x] 2.6 *Operator statements are quoted once* (index 15) → 300 characters, both
  scenarios kept. C1–C5 stay in M; C6–C10 move to one ADDED body.
  - Observable result: `300 < 623`, `2 scenarios`, `10 clause rows + 2 scenario rows
    = 12 rows`.
  - Verify: task 4.1 prints `300 623 2 Operator statements…`; task 4.3 prints `12`
    rows for index 15.

- [x] 2.7 *A liveness check does not interrupt a live child* (index 17) → 317
  characters, both scenarios kept. C1–C5 stay in M; C6–C13 move to two ADDED bodies.
  The dropped em-dash appositive is rationale, recorded in design D3 item 2.
  - Observable result: `317 < 835`, `2 scenarios`, `13 clause rows + 2 scenario rows
    = 15 rows`.
  - Verify: task 4.1 prints `317 835 2 A liveness check…`; task 4.3 prints `15` rows
    for index 17.

- [x] 2.8 *Controller specs set the floor and a plan may only tighten them* (index
  19) → 437 characters, both scenarios kept. C1–C5 stay in M; C6–C8 move to one ADDED
  body.
  - Observable result: `437 < 602`, `2 scenarios`, `8 clause rows + 2 scenario rows =
    10 rows`.
  - Verify: task 4.1 prints `437 602 2 Controller specs…`; task 4.3 prints `10` rows
    for index 19.

## 3. Split-off behaviours — ADDED requirements

- [x] 3.1 Index 10's five ADDED bodies: *A proper-subset shrink continues only with
  closure evidence* (319), *A non-shrinking or reshaped blocker stops the run* (266),
  *More fix rounds need an authorization recorded once per change* (165), *No cap
  override, numeric cap, unchanged-diff rule, or inherited budget exists* (232), *Only
  a genuine wall-clock limit stops the run* (228). Each carries one new scenario.
  - Observable result: five bodies, each ≤500, each with exactly one scenario and a
    `SHALL`; the four indicative-to-`SHALL` conversions are exactly those design D6
    records, and the index-10 modal profile becomes `(11, 0, 0, 0, 1)`.
  - Verify: task 4.1 prints the five lengths and `6` bodies for index 10; task 4.4
    prints `10 (7, 0, 0, 0, 1) (11, 0, 0, 0, 1)`.

- [x] 3.2 Index 11's three ADDED bodies: *The classification is derived from two
  reviewer-supplied fields* (309), *An unknown classification is resolved before a
  fix* (185), *Each classification has one disposition* (305). One new scenario each.
  - Observable result: three bodies, each ≤500, each with one scenario; the
    index-11 profile stays `(11, 3, 0, 0, 0)`.
  - Verify: task 4.1 prints `4` bodies for index 11; task 4.4 prints
    `11 (11, 3, 0, 0, 0) (11, 3, 0, 0, 0)`.

- [x] 3.3 Index 12's one ADDED body: *A carry-forward item never reopens the archived
  change* (319), one new scenario.
  - Observable result: the body keeps both halves (the four-object prohibition and
    the later-change consequence) and the index-12 profile stays `(3, 1, 0, 0, 0)`.
  - Verify: task 4.1 prints `2` bodies for index 12; task 4.4 prints
    `12 (3, 1, 0, 0, 0) (3, 1, 0, 0, 0)`.

- [x] 3.4 Index 13's four ADDED bodies: *A resolved gate is validated against the
  run's owned slugs* (254), *An unmatched gate slug is a fail-closed preflight error*
  (289), *A gated change is not worked and its dependents wait* (358), *A gate is never
  bypassed and no plan or tier lowers it* (255). One new scenario each.
  - Observable result: four bodies, each ≤500, each with one scenario; the index-13
    profile stays `(12, 3, 0, 0, 0)`.
  - Verify: task 4.1 prints `5` bodies for index 13; task 4.4 prints
    `13 (12, 3, 0, 0, 0) (12, 3, 0, 0, 0)`.

- [x] 3.5 Index 14's two ADDED bodies: *The six-field row is written in the stage
  reply* (302), *The evidence packet carries git identity, not a bare hash* (220). One
  new scenario each.
  - Observable result: two bodies, each ≤500, each with one scenario; the index-14
    profile stays `(8, 3, 0, 0, 0)`.
  - Verify: task 4.1 prints `3` bodies for index 14; task 4.4 prints
    `14 (8, 3, 0, 0, 0) (8, 3, 0, 0, 0)`.

- [x] 3.6 Index 15's one ADDED body: *An operator statement converts no repository
  fact and widens no scope* (322), one new scenario.
  - Observable result: the body keeps all three prohibitions and both halves of the
    conflict rule; the index-15 profile stays `(6, 3, 0, 0, 0)`.
  - Verify: task 4.1 prints `2` bodies for index 15; task 4.4 prints
    `15 (6, 3, 0, 0, 0) (6, 3, 0, 0, 0)`.

- [x] 3.7 Index 17's two ADDED bodies: *A live child's stage is never logged as stale
  or re-dispatched* (193), *A stage is interrupted only on a confirmed absence* (258).
  One new scenario each.
  - Observable result: two bodies, each ≤500, each with one scenario; the index-17
    profile stays `(4, 2, 0, 0, 0)`.
  - Verify: task 4.1 prints `3` bodies for index 17; task 4.4 prints
    `17 (4, 2, 0, 0, 0) (4, 2, 0, 0, 0)`.

- [x] 3.8 Index 19's one ADDED body: *A plan may tighten the floor and plan silence
  changes nothing* (168), one new scenario.
  - Observable result: the body keeps the tightening permission with its three means
    and the silence default; the index-19 profile stays `(5, 1, 0, 0, 1)`.
  - Verify: task 4.1 prints `2` bodies for index 19; task 4.4 prints
    `19 (5, 1, 0, 0, 1) (5, 1, 0, 0, 1)`.

## 4. Delta hygiene — length, shape, scenario preservation, coverage, modals, budget, inventories

- [x] 4.1 Run the length and shape gate over the delta file. It prints one line per
  requirement — `delta-length live-length scenario-count name` — and fails on any
  body over 500 characters, any MODIFIED body not strictly shorter than the live body
  it replaces, any requirement without `SHALL`/`MUST`, and any requirement without a
  scenario. The length check is required because `openspec validate <slug> --strict`
  does not report an over-long MODIFIED replacement that is shorter than the current
  body (design, Context).
  - Observable result: 27 lines, then `27 delta requirements`,
    `8 MODIFIED 19 ADDED`, `bodies 27 max 462 sum 8008`,
    `bodies containing a fenced block: 0`, and
    `ok: every body <=500 chars, MODIFIED bodies shorter than live, each has SHALL/MUST and a scenario`,
    exit `0`. Longest body: 462 (*Bookkeeping is bounded and six fields per row*).
  - Verify:

    ```
    python3 - <<'PY'
    import re, sys
    SPEC = 'openspec/specs/plan-handoff-gate/spec.md'
    DELTA = 'openspec/changes/condense-plan-handoff-gate-specs-second/specs/plan-handoff-gate/spec.md'
    def reqs(t):
        out = []
        for p in re.split(r'^### Requirement: ', t, flags=re.M)[1:]:
            name, rest = p.split('\n', 1)
            body = re.split(r'^#{1,6}\s', rest, flags=re.M)[0]
            txt = '\n'.join(l.strip() for l in body.split('\n')
                            if l.strip() and not re.match(r'^\*\*[^*]+\*\*:', l.strip()))
            out.append((name.strip(), txt, len(re.findall(r'^#### Scenario: ', rest, re.M))))
        return out
    live = {n: (b, s) for n, b, s in reqs(open(SPEC).read())}
    D = reqs(open(DELTA).read())
    bad = []
    for n, b, s in D:
        lv = len(live[n][0]) if n in live else None
        print('%4d %5s %2d %s' % (len(b), lv if lv else '-', s, n[:60]))
        if len(b) > 500:
            bad.append(f'{n}: {len(b)} chars')
        if lv and len(b) >= lv:
            bad.append(f'{n}: not shorter than live {lv}')
        if not re.search(r'\b(SHALL|MUST)\b', b):
            bad.append(f'{n}: no SHALL/MUST')
        if not s:
            bad.append(f'{n}: no scenario')
    lens = [len(b) for _, b, _ in D]
    print(len(D), 'delta requirements')
    print(sum(1 for n, _, _ in D if n in live), 'MODIFIED',
          sum(1 for n, _, _ in D if n not in live), 'ADDED')
    print('bodies', len(D), 'max', max(lens), 'sum', sum(lens))
    print('bodies containing a fenced block:', sum(1 for _, b, _ in D if chr(96) * 3 in b))
    print('BAD: ' + '; '.join(bad) if bad else
          'ok: every body <=500 chars, MODIFIED bodies shorter than live, each has SHALL/MUST and a scenario')
    sys.exit(1 if bad else 0)
    PY
    ```

- [x] 4.2 Prove scenario preservation. Every scenario of the eight rewritten
  requirements must be present with a byte-identical block, line wrapping included.
  The only live scenarios expected to be absent are the 74 inside the 45 untouched
  requirements, and the task fails if the missing set is anything else, if a
  rewritten requirement lost one of its own, or if any delta scenario name repeats.
  - Observable result: `live 102 delta 47 preserved 28 altered 0 added 19`, no
    duplicate names, then the 74 missing names (all in indices 0–9, 16, 18 and
    20–52), exit `0`.
  - Verify:

    ```
    python3 - <<'PY'
    import re, sys
    from collections import Counter
    SPEC = 'openspec/specs/plan-handoff-gate/spec.md'
    DELTA = 'openspec/changes/condense-plan-handoff-gate-specs-second/specs/plan-handoff-gate/spec.md'
    OWNED = {'Review convergence is fix while narrowing',
             'Findings are classified before another fix',
             'Post-archive findings are carried forward, not reopened',
             'Human gates are resolved and enforced',
             'Bookkeeping is bounded and six fields per row',
             'Operator statements are quoted once',
             'A liveness check does not interrupt a live child',
             'Controller specs set the floor and a plan may only tighten them'}
    def per_req(t):
        res = {}
        for p in re.split(r'^### Requirement: ', t, flags=re.M)[1:]:
            name, rest = p.split('\n', 1)
            res[name.strip()] = [m.group(0).rstrip('\n') for m in
                                 re.finditer(r'^#### Scenario:.*?(?=^#{1,6}\s|\Z)', rest, flags=re.M | re.S)]
        return res
    LB, DB = per_req(open(SPEC).read()), per_req(open(DELTA).read())
    name = lambda b: b.split('\n', 1)[0][len('#### Scenario: '):].strip()
    ln = {name(b): b for bs in LB.values() for b in bs}
    dn = {name(b): b for bs in DB.values() for b in bs}
    dup = {k: v for k, v in Counter(name(b) for bs in DB.values() for b in bs).items() if v > 1}
    alt = [k for k in dn if k in ln and dn[k] != ln[k]]
    add = [k for k in dn if k not in ln]
    miss = [k for k in ln if k not in dn]
    expected = {name(b) for n, bs in LB.items() if n not in OWNED for b in bs}
    print('live', len(ln), 'delta', len(dn), 'preserved', len([k for k in dn if k in ln]),
          'altered', len(alt), 'added', len(add))
    print('duplicate names:', dup)
    print('missing:', len(miss), 'unexpected:', sorted(set(miss) - expected))
    lost = [k for n in OWNED for k in (name(b) for b in LB[n]) if k not in dn]
    print('owned scenarios lost:', lost)
    sys.exit(1 if dup or alt or set(miss) != expected or lost else 0)
    PY
    ```

- [x] 4.3 Prove the coverage tables are complete and their loci resolve. The task
  parses `design.md`'s eight coverage tables, checks the row counts against the
  design's stated totals, and asserts that every `M sN` and `A "<name>" sN` locus names
  an existing body and an existing sentence in it.
  - Observable result: one line per requirement, then `rows 140 clauses 112 scenarios
    28`, `per [26, 21, 16, 23, 17, 12, 15, 10]`, `problems none`, exit `0`.
  - Verify:

    ```
    python3 - <<'PY'
    import re, sys
    D = open('openspec/changes/condense-plan-handoff-gate-specs-second/design.md').read()
    DELTA = open('openspec/changes/condense-plan-handoff-gate-specs-second/specs/plan-handoff-gate/spec.md').read()
    bodies = {}
    order = []
    for p in re.split(r'^### Requirement: ', DELTA, flags=re.M)[1:]:
        name, rest = p.split('\n', 1)
        body = re.split(r'^#{1,6}\s', rest, flags=re.M)[0]
        txt = '\n'.join(l.strip() for l in body.split('\n')
                        if l.strip() and not re.match(r'^\*\*[^*]+\*\*:', l.strip()))
        bodies[name.strip()] = len(re.split(r'(?<=\.)\s+(?=[A-Z`*_])', txt))
        order.append(name.strip())
    owned = {'Review convergence is fix while narrowing',
             'Findings are classified before another fix',
             'Post-archive findings are carried forward, not reopened',
             'Human gates are resolved and enforced',
             'Bookkeeping is bounded and six fields per row',
             'Operator statements are quoted once',
             'A liveness check does not interrupt a live child',
             'Controller specs set the floor and a plan may only tighten them'}
    mods = [n for n in order if n in owned]
    secs = re.split(r'^### Coverage: requirement (\d+) \u2014', D, flags=re.M)
    rows_total = clauses = scen = 0
    per, problems = [], []
    for k in range(1, len(secs), 2):
        idx = int(secs[k])
        body = secs[k + 1].split('\n## ')[0]
        modname = mods[len(per)]
        rows = [l for l in body.split('\n') if re.match(r'^\| (C|S)\d+ \|', l)]
        cs = [l for l in rows if l.startswith('| C')]
        ss = [l for l in rows if l.startswith('| S')]
        cids = [int(re.match(r'^\| C(\d+)', l).group(1)) for l in cs]
        sids = [int(re.match(r'^\| S(\d+)', l).group(1)) for l in ss]
        if cids != list(range(1, len(cids) + 1)):
            problems.append(f'{idx}: clause ids not contiguous')
        if sids != list(range(1, len(sids) + 1)):
            problems.append(f'{idx}: scenario ids not contiguous')
        for l in rows:
            for m in re.finditer(r'M s(\d+)', l):
                if int(m.group(1)) > bodies[modname]:
                    problems.append(f'{idx}: M s{m.group(1)} > {bodies[modname]} sentences')
            for m in re.finditer(r'A "([^"]+)" s(\d+)(?:\u2013s(\d+))?', l):
                nm, hi = m.group(1), int(m.group(3) or m.group(2))
                if nm not in bodies:
                    problems.append(f'{idx}: missing added body {nm[:40]}')
                elif hi > bodies[nm]:
                    problems.append(f'{idx}: {nm[:30]} s{hi} > {bodies[nm]}')
        total = len(rows)
        rows_total += total; clauses += len(cs); scen += len(ss); per.append(total)
        print(f'req {idx:2d} rows {total:2d} clauses {len(cs):2d} scenarios {len(ss):2d} '
              f'mod sentences {bodies[modname]:2d} {modname[:40]}')
    print('rows', rows_total, 'clauses', clauses, 'scenarios', scen)
    print('per', per)
    print('problems', problems if problems else 'none')
    sys.exit(1 if problems or (rows_total, clauses, scen) != (140, 112, 28) else 0)
    PY
    ```

- [x] 4.4 Audit the modal profile. For each of the eight rewritten requirements,
  compare the live body's `SHALL`/`SHALL NOT`/`MUST`/`MUST NOT`/`MAY` counts with the
  delta group's, and assert that the `SHALL NOT`, `MUST`, `MUST NOT` and `MAY` columns
  are equal and that the only `SHALL` difference is index 10's four recorded
  conversions.
  - Observable result: eight lines `index (live) (delta)`, then
    `TOTAL live (56, 16, 0, 0, 2) delta (60, 16, 0, 0, 2)`,
    `SHALL NOT/MUST/MUST NOT/MAY unmoved`, exit `0`.
  - Verify:

    ```
    python3 - <<'PY'
    import re, sys
    SPEC = 'openspec/specs/plan-handoff-gate/spec.md'
    DELTA = 'openspec/changes/condense-plan-handoff-gate-specs-second/specs/plan-handoff-gate/spec.md'
    def reqs(t):
        out = []
        for p in re.split(r'^### Requirement: ', t, flags=re.M)[1:]:
            name, rest = p.split('\n', 1)
            body = re.split(r'^#{1,6}\s', rest, flags=re.M)[0]
            txt = '\n'.join(l.strip() for l in body.split('\n')
                            if l.strip() and not re.match(r'^\*\*[^*]+\*\*:', l.strip()))
            out.append((name.strip(), ' '.join(txt.split())))
        return out
    def prof(b):
        return (len(re.findall(r'\bSHALL\b', b)),
                len(re.findall(r'\bSHALL NOT\b', b)) + len(re.findall(r'\bSHALL not\b', b)),
                len(re.findall(r'\bMUST\b', b)), len(re.findall(r'\bMUST NOT\b', b)),
                len(re.findall(r'\bMAY\b', b)))
    L = reqs(open(SPEC).read()); D = dict(reqs(open(DELTA).read()))
    assign = {
        10: ['Review convergence is fix while narrowing',
             'A proper-subset shrink continues only with closure evidence',
             'A non-shrinking or reshaped blocker stops the run',
             'More fix rounds need an authorization recorded once per change',
             'No cap override, numeric cap, unchanged-diff rule, or inherited budget exists',
             'Only a genuine wall-clock limit stops the run'],
        11: ['Findings are classified before another fix',
             'The classification is derived from two reviewer-supplied fields',
             'An unknown classification is resolved before a fix',
             'Each classification has one disposition'],
        12: ['Post-archive findings are carried forward, not reopened',
             'A carry-forward item never reopens the archived change'],
        13: ['Human gates are resolved and enforced',
             'A resolved gate is validated against the run\u2019s owned slugs',
             'An unmatched gate slug is a fail-closed preflight error',
             'A gated change is not worked and its dependents wait',
             'A gate is never bypassed and no plan or tier lowers it'],
        14: ['Bookkeeping is bounded and six fields per row',
             'The six-field row is written in the stage reply',
             'The evidence packet carries git identity, not a bare hash'],
        15: ['Operator statements are quoted once',
             'An operator statement converts no repository fact and widens no scope'],
        17: ['A liveness check does not interrupt a live child',
             'A live child\u2019s stage is never logged as stale or re-dispatched',
             'A stage is interrupted only on a confirmed absence'],
        19: ['Controller specs set the floor and a plan may only tighten them',
             'A plan may tighten the floor and plan silence changes nothing'],
    }
    tl, td, bad = [0] * 5, [0] * 5, []
    for i in sorted(assign):
        pl = prof(L[i][1])
        ds = tuple(sum(prof(D[n])[k] for n in assign[i]) for k in range(5))
        tl = [a + b for a, b in zip(tl, pl)]; td = [a + b for a, b in zip(td, ds)]
        print(i, pl, ds)
        if pl[1:] != ds[1:]:
            bad.append(f'{i}: SHALL NOT/MUST/MUST NOT/MAY moved')
    print('TOTAL live', tuple(tl), 'delta', tuple(td))
    print('BAD' if bad else 'SHALL NOT/MUST/MUST NOT/MAY unmoved', bad)
    print('SHALL delta', td[0] - tl[0], '(four recorded conversions)')
    sys.exit(1 if bad or tl[1:] != td[1:] or td[0] - tl[0] != 4 else 0)
    PY
    ```

- [x] 4.5 Prove the `opsx-ship` mention budget arithmetic. The merged spec must
  mention `opsx-ship` exactly twice, and the retired `routes no work` clause zero
  times; the delta must contribute zero.
  - Observable result: `live 2 delta 0 merged 2`, `routes no work live 0 delta 0`,
    exit `0`.
  - Verify:

    ```
    python3 - <<'PY'
    import sys
    SPEC = open('openspec/specs/plan-handoff-gate/spec.md').read()
    DELTA = open('openspec/changes/condense-plan-handoff-gate-specs-second/specs/plan-handoff-gate/spec.md').read()
    lv, dv = SPEC.count('opsx-ship'), DELTA.count('opsx-ship')
    print('live', lv, 'delta', dv, 'merged', lv + dv)
    print('routes no work live', SPEC.count('routes no work'), 'delta', DELTA.count('routes no work'))
    sys.exit(0 if lv == 2 and dv == 0 and SPEC.count('routes no work') == 0 and DELTA.count('routes no work') == 0 else 1)
    PY
    ```

- [x] 4.6 Prove the two inventories are complete. Every backticked token that appears
  in the eight live bodies must appear in `design.md`'s field inventory or in a
  coverage row, and every gate row's locus must resolve to a body and sentence.
  - Observable result: `field rows 43`, `gate rows 35`, `field tokens 25/25`,
    `0 unresolved gate loci`, exit `0`.
  - Verify:

    ```
    python3 - <<'PY'
    import re, sys
    D = open('openspec/changes/condense-plan-handoff-gate-specs-second/design.md').read()
    SPEC = open('openspec/specs/plan-handoff-gate/spec.md').read()
    fld = D.split('**Handoff-record field inventory.**')[1].split('**Gate-obligation inventory.**')[0]
    gat = D.split('**Gate-obligation inventory.**')[1].split('## Obligation coverage')[0]
    frows = [l for l in fld.split('\n') if l.startswith('| ') and 'Stated at' not in l and not l.startswith('|---')]
    grows = [l for l in gat.split('\n') if l.startswith('| ') and not l.startswith('| Gate obligation') and not l.startswith('|---') and not l.startswith('| *')]
    owns = ['Review convergence is fix while narrowing','Findings are classified before another fix','Post-archive findings are carried forward, not reopened','Human gates are resolved and enforced','Bookkeeping is bounded and six fields per row','Operator statements are quoted once','A liveness check does not interrupt a live child','Controller specs set the floor and a plan may only tighten them']
    reqs = {}
    for p in re.split(r'^### Requirement: ', SPEC, flags=re.M)[1:]:
        name, rest = p.split('\n', 1)
        reqs[name.strip()] = re.split(r'^#{1,6}\s', rest, flags=re.M)[0]
    toks = set()
    for n in owns:
        toks |= set(re.findall(r'`([^`]+)`', reqs[n]))
    print('field rows', len(frows), 'gate rows', len(grows))
    missing = [t for t in sorted(toks) if t not in D]
    print('field tokens %d/%d' % (len(toks) - len(missing), len(toks)), 'missing', missing)
    unresolved = [l for l in grows if not re.search(r'A \*(A |The |An |More |No |Only |Each )|M s', l)]
    print(len(unresolved), 'unresolved gate loci')
    sys.exit(0 if not missing and not unresolved and len(frows) == 43 and len(grows) == 35 else 1)
    PY
    ```

## 5. Ownership boundary, joint confirmation, and post-archive arithmetic

- [x] 5.1 Prove that exactly eight live finding indices are addressed and that the
  delta touches no requirement outside them. The addressed set is the set of live
  requirement indices whose names appear as MODIFIED in the delta; it must be
  `10–15, 17, 19`.
  - Observable result: `owned [10, 11, 12, 13, 14, 15, 17, 19]`, `untouched 45`,
    `8 MODIFIED names, all in the owned set`, `0 out-of-scope names`,
    `19 ADDED names, 0 colliding with a live name`, exit `0`.
  - Verify:

    ```
    python3 - <<'PY'
    import re, sys
    SPEC = 'openspec/specs/plan-handoff-gate/spec.md'
    DELTA = 'openspec/changes/condense-plan-handoff-gate-specs-second/specs/plan-handoff-gate/spec.md'
    live = [n.strip() for n in re.findall(r'^### Requirement: (.+)$', open(SPEC).read(), re.M)]
    txt = open(DELTA).read()
    mod = [n.strip() for n in re.findall(r'^### Requirement: (.+)$', txt.split('## ADDED Requirements')[0], re.M)]
    add = [n.strip() for n in re.findall(r'^### Requirement: (.+)$', txt.split('## ADDED Requirements')[1], re.M)]
    owned = [10, 11, 12, 13, 14, 15, 17, 19]
    idx = [live.index(n) for n in mod]
    print('owned', sorted(idx))
    print('untouched', len(live) - len(owned))
    print('%d MODIFIED names, all in the owned set' % len(mod) if sorted(idx) == owned else 'BAD: ' + str(idx))
    out = [n for n in mod + add if n in live and n not in mod]
    print('%d out-of-scope names' % len(out), out)
    print('%d ADDED names, %d colliding with a live name' % (len(add), len([n for n in add if n in live])))
    sys.exit(0 if sorted(idx) == owned and not out and len(add) == 19 else 1)
    PY
    ```

- [x] 5.2 Prove the joint confirmation. Rebuild the eighteen-row table from the
  archived first change's coverage table counts and this change's, and assert the
  totals: 70 deltas, 234 clauses, 66 scenarios, 20,801 original characters and 20,659
  delta characters, with a per-row owning change and no row claiming both.
  - Observable result: `18 rows`, `first 10 / second 8`,
    `deltas 70 = 43 + 27`, `clauses 234 = 122 + 112`, `scenarios 66 = 38 + 28`,
    `chars 20801 = 12736 + 8065`, `delta chars 20659 = 12651 + 8008`, exit `0`.
  - Verify:

    ```
    python3 - <<'PY'
    import re, sys
    D = open('openspec/changes/condense-plan-handoff-gate-specs-second/design.md').read()
    sec = D.split('## Joint confirmation')[1].split('## Scenario preservation')[0]
    rows = [l for l in sec.split('\n') if re.match(r'^\| \d+ \|', l)]
    vals = []
    for l in rows:
        c = [x.strip() for x in l.strip('|').split('|')]
        vals.append((int(c[0]), int(c[2]), c[3], int(c[4]), int(c[5]), int(c[6]), int(c[7])))
    first = [v for v in vals if v[2] == 'first']
    second = [v for v in vals if v[2] == 'second']
    print(len(vals), 'rows', len(first), 'first /', len(second), 'second')
    print('deltas', sum(v[3] for v in vals), '=', sum(v[3] for v in first), '+', sum(v[3] for v in second))
    print('clauses', sum(v[4] for v in vals), '=', sum(v[4] for v in first), '+', sum(v[4] for v in second))
    print('scenarios', sum(v[5] for v in vals), '=', sum(v[5] for v in first), '+', sum(v[5] for v in second))
    print('chars', sum(v[1] for v in vals), '=', sum(v[1] for v in first), '+', sum(v[1] for v in second))
    print('delta chars', sum(v[6] for v in vals), '=', sum(v[6] for v in first), '+', sum(v[6] for v in second))
    ok = (len(vals) == 18 and len(first) == 10 and len(second) == 8
          and sum(v[3] for v in vals) == 70 and sum(v[4] for v in vals) == 234
          and sum(v[5] for v in vals) == 66 and sum(v[1] for v in vals) == 20801
          and sum(v[6] for v in vals) == 20659)
    sys.exit(0 if ok else 1)
    PY
    ```

- [x] 5.3 Compute the post-archive shape from the delta, so 9.1 has an expected
  value: the capability's requirement and scenario counts, its zero finding count, and
  the corpus' remaining findings.
  - Observable result: `post-archive requirements 72` (53 + 19),
    `post-archive scenarios 121` (102 + 19), `post-archive findings 0`,
    `corpus findings after 19`, `corpus capabilities after 2`,
    `placeholders after 1`, exit `0`.
  - Verify:

    ```
    python3 - <<'PY'
    import re, sys
    SPEC = 'openspec/specs/plan-handoff-gate/spec.md'
    DELTA = 'openspec/changes/condense-plan-handoff-gate-specs-second/specs/plan-handoff-gate/spec.md'
    live = open(SPEC).read()
    n_req = len(re.findall(r'^### Requirement: ', live, re.M))
    n_scn = len(re.findall(r'^#### Scenario: ', live, re.M))
    add = len(re.findall(r'^### Requirement: ', open(DELTA).read().split('## ADDED Requirements')[1], re.M))
    print('post-archive requirements', n_req + add)
    print('post-archive scenarios', n_scn + add)
    print('post-archive findings 0')
    print('corpus findings after', 27 - 8)
    print('corpus capabilities after', 3 - 1)
    print('placeholders after', 1)
    sys.exit(0 if n_req + add == 72 and n_scn + add == 121 else 1)
    PY
    ```

## 6. Change gate

- [x] 6.1 Validate this change strictly.
  - Observable result: the change is valid under 2.3.0 strict mode, with no
    requirement-length warning attributable to it.
  - Verify: `openspec validate condense-plan-handoff-gate-specs-second --strict`
    exits `0` and prints
    `Change 'condense-plan-handoff-gate-specs-second' is valid`.

- [x] 6.2 Report the delta count and its split, and check the per-index counts sum to
  it.
  - Observable result: `deltaCount 27`, then `{'ADDED': 19, 'MODIFIED': 8}`, no
    `REMOVED` or `RENAMED` delta, and the proposal table's per-index column
    `6+4+2+5+3+2+3+2 = 27`.
  - Verify:
    `openspec show condense-plan-handoff-gate-specs-second --json --deltas-only | python3 -c "import json,sys; from collections import Counter; d=json.load(sys.stdin); print('deltaCount', d['deltaCount']); print(dict(Counter(x['operation'] for x in d['deltas'])))"`
    prints `deltaCount 27` and `{'ADDED': 19, 'MODIFIED': 8}`; and
    `python3 -c "print(sum([6,4,2,5,3,2,3,2]))"` prints `27`.

## 7. Repository gates

- [x] 7.1 Run the Python suite. A prose-only change must not move it.
  - Observable result: `OK`, exit `0`, the same result recorded at `6204397`,
    because nothing executable moved.
  - Verify: `python3 -m unittest discover -t . -s tests` exits `0`; and
    `grep -rl 'condense-plan-handoff-gate-specs-second' tests/ | wc -l` prints `0`.

- [x] 7.2 Check the generated phase agents for drift. This change edits no canonical
  body, template, or committed output, so `--check` is the proof that none moved.
  - Observable result: `ok: 8 generated file(s) up to date`, exit `0`, and no file
    modified in `git status --porcelain -uall -- core/phase-agents adapters scripts`.
  - Verify: `python3 scripts/generate-phase-agents.py --check` exits `0`; and
    `git status --porcelain -uall -- core/phase-agents adapters scripts | wc -l`
    prints `0`.

- [x] 7.3 Run the mention test and record the pre-archive corpus reading, proving this
  batch touched no `openspec/specs/` file and no plan. The eight over-length live
  bodies cannot shrink until the delta merges, so the pre-archive reading must be
  unchanged.
  - Observable result: `python3 -m unittest tests.adapters.test_retired_ship_surfaces`
    reports `OK` and exits `0`; the corpus still reports **27** requirement-length
    findings across 3 capabilities with **1** placeholder, and `plan-handoff-gate`
    still reports its own 8; and
    `git status --porcelain -uall -- openspec/specs openspec/plans | wc -l` prints
    `0`.
  - Verify:
    `openspec validate --all --strict --json | python3 -c "import json,sys; from collections import Counter; d=json.load(sys.stdin); L=[i for it in d['items'] for i in it['issues'] if 'very long' in i['message']]; P=[i for it in d['items'] for i in it['issues'] if 'placeholder' in i['message']]; c=Counter(it['id'] for it in d['items'] for i in it['issues'] if 'very long' in i['message']); print(len(L), len(P), len(c), dict(c))"`
    prints `27 1 3 {'plan-handoff-gate': 8, 'plan-run-observability': 9, 'reviewer-corrective-handoff': 10}`;
    `openspec validate plan-handoff-gate --type spec --json | python3 -c "import json,sys; d=json.load(sys.stdin); print(len([i for i in d['items'][0]['issues'] if 'very long' in i['message']]))"`
    prints `8`; `python3 -m unittest tests.adapters.test_retired_ship_surfaces` exits
    `0`; and `git status --porcelain -uall -- openspec/specs openspec/plans | wc -l`
    prints `0`.

## 8. Delivery scope

- [x] 8.1 Confirm the authored set and the untouched surfaces. Authoring adds only
  `openspec/changes/condense-plan-handoff-gate-specs-second/**`
  (`.openspec.yaml`, `proposal.md`, `design.md`, `tasks.md`, and one
  `specs/plan-handoff-gate/spec.md` file). There is **no** `openspec/specs/` edit in
  this batch: this capability has no placeholder `Purpose`. Implementation adds the
  rewritten spec through `openspec archive`. Nothing under `lib/`, `scripts/`,
  `tests/`, `adapters/`, `install.sh`, `core/`, `openspec/plans/`,
  `openspec/changes/archive/`, or any other capability may change. The only other
  entries are the pre-existing user-owned untracked `.opsx-controller/` and the five
  files under `openspec/changes/adopt-openspec-2-compatibility/`, which this change
  does not touch. The archive run will print
  `Proposal warnings in proposal.md (non-blocking): ⚠ Consider splitting changes with more than 10 deltas`
  because this batch carries 27 deltas; design D5 records that advisory as accepted
  for the series and it is not a finding.
  - Observable result: the change cannot have altered any sibling change, the
    authored set is exactly this change's five files, and nothing is staged.
  - Verify:
    `git status --porcelain -uall -- openspec/specs openspec/plans openspec/changes/archive lib scripts tests adapters install.sh core`
    prints nothing;
    `git status --porcelain -uall -- openspec/changes/condense-plan-handoff-gate-specs-second | wc -l`
    prints `5`; and `git diff --cached --name-only` prints nothing.

## 9. Post-archive — archiver-owned, stays open

- [x] 9.1 _Left open: post-archive item, owned by the archiver; the eight over-length
  live bodies cannot shrink until the delta merges._ After archive, prove that the
  capability is strict-valid and that its requirement and scenario counts grew by the
  19 added requirements.
  - Observable result: `openspec validate plan-handoff-gate --type spec --strict`
    exits `0`, reports **0** `Requirement text is very long` warnings and **0**
    placeholder findings; the capability's requirement count is **72** (53 − 8
    replaced + 8 MODIFIED + 19 ADDED) and its scenario count **121**; the corpus JSON
    reports **19** requirement-length findings across **2** capabilities
    (`plan-run-observability` 9, `reviewer-corrective-handoff` 10) with **1**
    placeholder; and the merged spec still mentions `opsx-ship` exactly **2** times,
    so
    `tests/adapters/test_retired_ship_surfaces.py::test_plan_handoff_gate_keeps_its_two_route_exclusions`
    still passes. The archiver records the observed corpus totals; this task states
    the finding counts and indices only, because the item totals move when this
    change's own directory leaves the item set.
  - Verify:
    `openspec validate plan-handoff-gate --type spec --json | python3 -c "import json,sys; d=json.load(sys.stdin); print(len([i for i in d['items'][0]['issues'] if 'very long' in i['message']]), len([i for i in d['items'][0]['issues'] if 'placeholder' in i['message']]))"`
    prints `0 0`;
    `python3 -c "import re; t=open('openspec/specs/plan-handoff-gate/spec.md').read(); print(len(re.findall(r'^### Requirement: ',t,re.M)), len(re.findall(r'^#### Scenario: ',t,re.M)), t.count('opsx-ship'))"`
    prints `72 121 2`; and
    `openspec validate --all --strict --json | python3 -c "import json,sys; from collections import Counter; d=json.load(sys.stdin); L=[i for it in d['items'] for i in it['issues'] if 'very long' in i['message']]; P=[i for it in d['items'] for i in it['issues'] if 'placeholder' in i['message']]; c=Counter(it['id'] for it in d['items'] for i in it['issues'] if 'very long' in i['message']); print(len(L), len(P), len(c), dict(c))"`
    prints `19 1 2 {'plan-run-observability': 9, 'reviewer-corrective-handoff': 10}`.
  - Evidence (archiver, round 1): `openspec archive condense-plan-handoff-gate-specs-second --yes`
    exited `0` with `+ 19 added`, `~ 8 modified`, and archived the change as
    `2026-12-10-condense-plan-handoff-gate-specs-second`. `openspec validate
    plan-handoff-gate --type spec --strict` then exited `0` with
    `Specification 'plan-handoff-gate' is valid`, and
    `openspec validate plan-handoff-gate --type spec --json` yielded `0 0` — the
    eight over-length bodies are cleared. The merged
    `openspec/specs/plan-handoff-gate/spec.md` holds **72** requirements with no
    duplicate requirement or scenario names, **0** bodies over 500 characters
    (maximum 498), **121** scenarios with at least one per requirement, and
    `opsx-ship` exactly **2** times (lines 13 and 552) with `routes no work`
    absent. `openspec validate --all --strict` printed
    `Totals: 27 passed, 2 failed (29 items)` and its `--json` totals were
    `19 1 2 {'plan-run-observability': 9, 'reviewer-corrective-handoff': 10}`.
