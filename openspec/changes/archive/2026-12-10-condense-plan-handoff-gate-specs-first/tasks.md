# Tasks: condense-plan-handoff-gate-specs-first

This is batch 9 of 12 (design D4) and the first of the two changes that share
`plan-handoff-gate`. The delta file is authored with the change, so the work here
is to prove it and to land it: tasks 1–8 are conductor-implementable and are
proved from repository content, and task 9 is the post-archive item owned by the
archiver. Every box starts unchecked: authoring writes the artifacts, a later
stage implements and proves them.

Nothing in tasks 1–8 may change a requirement's meaning. A rewrite that fails the
obligation audit is replaced by a further split, never by an argument (design D3).

**The ownership boundary, stated once so every task can be checked against it.**
This change rewrites exactly live indices **0, 1, 2, 3, 4, 5, 6, 7, 8 and 9** —
ten requirements, the one-change ceiling. `condense-plan-handoff-gate-specs-second`
owns 10, 11, 12, 13, 14, 15, 17 and 19 — eight findings. Indices 16 (203
characters) and 18 (498) are under the limit and are rewritten by neither change.

## 1. Baseline record

- [x] 1.1 Record the corpus baseline and the capability's own baseline, so the
  post-archive check in 9.1 has a before value. At `4d94cba`, before this change's
  directory existed, the corpus reading was **37** requirement-length findings
  across **3** capabilities, **1** placeholder-`Purpose` finding, `26 passed` and
  `3 failed` out of 29 items. This capability contributes **18** of the 37 and no
  placeholder Purpose.
  - Observable result: the counts and the eighteen over-length indices are on
    record before any spec text moves, so a later reader can tell a corpus that
    shrank from a corpus that was never red.
  - Verify:
    `openspec validate --all --strict --json | python3 -c "import json,sys; from collections import Counter; d=json.load(sys.stdin); L=[i for it in d['items'] for i in it['issues'] if 'very long' in i['message']]; P=[i for it in d['items'] for i in it['issues'] if 'placeholder' in i['message']]; c=Counter(it['id'] for it in d['items'] for i in it['issues'] if 'very long' in i['message']); print(len(L), len(P), len(c), dict(c)); print(d['summary']['totals'])"`
    prints `37 1 3 {'plan-handoff-gate': 18, 'plan-run-observability': 9, 'reviewer-corrective-handoff': 10}`,
    then `{'items': 30, 'passed': 27, 'failed': 3}` (30 items because this change's
    own directory is present and passing); and
    `openspec validate plan-handoff-gate --type spec --json | python3 -c "import json,sys; d=json.load(sys.stdin); print([i['path'] for i in d['items'][0]['issues'] if 'very long' in i['message']]); print(len([i for i in d['items'][0]['issues'] if 'placeholder' in i['message']]))"`
    prints the eighteen paths `requirements[0]` … `[15]`, `[17]`, `[19]` and `0`.

- [x] 1.2 Record the twenty live body lengths, the eighteen over-length ones, and
  the two that stay untouched, measured with the validator's own extraction.
  - Observable result: `600 1144 3360 2108 1797 588 1065 651 887 536 1539 1231 668
    1575 992 623 203 835 498 602` for indices 0–19; the eighteen over-length
    indices are `0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 17 19`; indices 16 (203) and
    18 (498) are under 500.
  - Verify:

    ```
    python3 - <<'PY'
    import re
    t=open('openspec/specs/plan-handoff-gate/spec.md').read()
    out=[]
    for p in re.split(r'^### Requirement: ', t, flags=re.M)[1:]:
        name,rest=p.split('\n',1)
        body=re.split(r'^#{1,6}\s', rest, flags=re.M)[0]
        txt='\n'.join(l.strip() for l in body.split('\n') if l.strip() and not re.match(r'^\*\*[^*]+\*\*:', l.strip()))
        out.append(len(txt))
    print(out)
    print('over',[i for i,v in enumerate(out) if v>500])
    print('under',[(i,out[i]) for i,v in enumerate(out) if v<=500])
    PY
    ```

    prints the twenty lengths, then
    `over [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17, 19]`, then
    `under [(16, 203), (18, 498)]`.

- [x] 1.3 Record which ten indices this change owns and which eight it leaves, and
  prove the ten it owns are contiguous and first.
  - Observable result: `owned [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]`,
    `companion [10, 11, 12, 13, 14, 15, 17, 19]`, `under_limit [16, 18]`,
    `partition ok 10 8 2`.
  - Verify: the last task in this file's section 5 runs this check as part of one
    command; the assertion is that the three lists partition `range(20)` and that
    `len(owned) == 10`.

## 2. MODIFIED requirement bodies — one delta each

Each task proves one rewritten body: at most 500 characters under the validator's
own extraction, strictly shorter than the live body it replaces, all of its existing
scenarios kept byte-identically, and every clause it keeps placed as the design's
coverage table says.

- [x] 2.1 *A change is not complete until the handoff is verified* (index 0): the
  verify-before-dispatch duty, the do-not-complete/do-not-start rule, the recorded
  result, and the no-premature-all-clear rule stay in prose. Body 397 against the
  live 600. This is the change's only condensation-only rewrite; its third and
  fourth live sentences move to requirements 2 and 3 (design D3 item 1).
  - Observable result: one 397-character body naming the verification order, the
    completion rule, the ledger and final-report record, and “no open blockers”,
    with both existing scenarios kept.
  - Verify: task 4.1's line reads `397 600 2`; task 4.2 reports `altered 0`; task
    4.6 prints no `LOST:` line for the index-0 tokens.

- [x] 2.2 *The contract covers the approved model-level standalone route* (index
  1): both approved forms and the standalone's same-stages/no-manifest/no-split/
  no-plan rule stay; the single-authority prohibition, the tier resolution, and the
  gate floor move to two ADDED requirements (3.1). Body 396 against the live 1144.
  - Observable result: one 396-character body naming the named-plan route, both
    `START_CHANGE`/`CHANGE` invocation forms, and the four standalone exemptions,
    with all four existing scenarios kept.
  - Verify: task 4.1's line reads `396 1144 4`; task 4.2 reports `altered 0`; task
    4.6 prints no `LOST:` line for the index-1 tokens.

- [x] 2.3 *`poc` and `phase` use the archiver clean-HEAD record* (index 2): the
  no-separate-dispatch rule and the archiver's return duty stay; seven behaviours
  move to eight ADDED requirements (3.2). Body 257 against the live 3360.
  - Observable result: one 257-character body stating the `poc`/`phase` delivery
    form, the tier composition relocated from index 0, and the one-archiver
    return duty, with all seven existing scenarios kept.
  - Verify: task 4.1's line reads `257 3360 7`; task 4.2 reports `altered 0`; task
    4.6 prints no `LOST:` line for the index-2 tokens; task 4.7 shows every one of
    the record's field groups with a locus.

- [x] 2.4 *`release` uses a fresh independent audit* (index 3): the dispatch,
  freshness, session-separation, no-spawn, and read-only rules stay; six behaviours
  move to six ADDED requirements (3.3). Body 290 against the live 2108.
  - Observable result: one 290-character body stating the fresh read-only dispatch
    and the auditor's independence and prohibitions, with all three existing
    scenarios kept.
  - Verify: task 4.1's line reads `290 2108 3`; task 4.2 reports `altered 0`; task
    4.6 prints no `LOST:` line for the index-3 tokens.

- [x] 2.5 *The handoff verifies a reproducible HEAD* (index 4): the
  tracked-worktree check stays as the first named check; the other eight check
  bodies move to eight ADDED requirements (3.4). Body 118 against the live 1797.
  - Observable result: one 118-character body stating the worktree cleanliness
    check and its two allowed exceptions, with all ten existing scenarios kept.
  - Verify: task 4.1's line reads `118 1797 10`; task 4.2 reports `altered 0`;
    task 4.6 prints no `LOST:` line for the index-4 tokens.

- [x] 2.6 *Evidence manifests are read from HEAD* (index 5): the read-from-`HEAD`
  rule, the missing-worktree-copy case, and the blocked worktree-only case stay;
  the member schema and malformed classification move to one ADDED requirement
  (3.5). Body 283 against the live 588.
  - Observable result: one 283-character body naming `HEAD` as the only read
    source, the missing copy, and the blocked worktree-only manifest, with all
    three existing scenarios kept.
  - Verify: task 4.1's line reads `283 588 3`; task 4.2 reports `altered 0`; task
    4.6 prints no `LOST:` line for the index-5 tokens.

- [x] 2.7 *Handoff repair is scoped and re-audited at release* (index 6): the
  owner routing, the plan-level collision rule, and the out-of-plan stop stay; the
  repair phases, the writer's conduct, and the fresh audit move to three ADDED
  requirements (3.6). Body 451 against the live 1065.
  - Observable result: one 451-character body naming `repair.owner`,
    `resolve-slug-collision`, `operator-decision`, and the three routing outcomes,
    with all three existing scenarios kept.
  - Verify: task 4.1's line reads `451 1065 3`; task 4.2 reports `altered 0`; task
    4.6 prints no `LOST:` line for the index-6 tokens.

- [x] 2.8 *Archive-only completion blocks the next change* (index 7): the
  zero-implementation-path rule, the archived-but-not-delivered treatment, and the
  stop stay; the waiver and the no-silent-rewrite rules move to two ADDED
  requirements (3.7). Body 236 against the live 651.
  - Observable result: one 236-character body stating that a zero-path archive is
    not handoff-ready and that the run stops before the next change, with both
    existing scenarios kept.
  - Verify: task 4.1's line reads `236 651 2`; task 4.2 reports `altered 0`; task
    4.6 prints no `LOST:` line for the index-7 tokens.

- [x] 2.9 *Orchestrator-owned changes continue autonomously* (index 8): the
  end-to-end drive and the no-already-answered-question rule stay; the recorded
  decision set and the stop list move to two ADDED requirements (3.8). Body 331
  against the live 887.
  - Observable result: one 331-character body naming the human-gate-set boundary,
    the four internal decision classes it must not ask about, and the
    already-determined rule, with both existing scenarios kept.
  - Verify: task 4.1's line reads `331 887 2`; task 4.2 reports `altered 0`; task
    4.6 prints no `LOST:` line for the index-8 tokens.

- [x] 2.10 *Commits and amendments are local to the run* (index 9): commit
  authority through the workers, the accepted-scope content rule, and the
  no-push/no-PR/no-upstream prohibition stay; the rewrite and amend limits move to
  one ADDED requirement (3.9). Body 327 against the live 536.
  - Observable result: one 327-character body naming the archiver and hygiene
    workers, the accepted archive scope and handoff repairs, and the five local-only
    prohibitions, with both existing scenarios kept.
  - Verify: task 4.1's line reads `327 536 2`; task 4.2 reports `altered 0`; task
    4.6 prints no `LOST:` line for the index-9 tokens.

## 3. Split-off behaviours — ADDED requirements

Each ADDED requirement states one complete, independently meaningful behaviour, is
readable without its siblings, and carries exactly one new scenario. Every body is
at most 500 characters under the validator's own extraction (task 4.1).

- [x] 3.1 Index 1's two split-off behaviours: *The model-level orchestrator is the
  contract’s only execution authority* (342) and *The effective acceptance tier
  resolves node, invocation, plan, then `poc`* (397).
  - Observable result: an authority rule naming the four deleted executable routes,
    and a four-leg tier resolution with the mandatory-gate floor; two new scenarios
    (*A deleted executable is not execution authority*, *Resolution falls through to
    the plan value*).
  - Verify: task 4.1 prints `342` and `397` for these names with `-` in the live
    column; task 4.5 prints both first clauses for the reviewer's read.

- [x] 3.2 Index 2's seven split-off behaviours, eight bodies: *The implementation
  set is explicit and proved per path* (283), *The implementation-path proof fails
  closed on a source defect* (469), *The archiver dispatch passes an explicit
  `PLAN_PATH` and `ACCEPTED_PLAN`* (415), *The plan proof records and compares the
  accepted plan entry at `HEAD`* (450), *The orchestrator verifies the returned
  proof, not a claim* (343), *Ancestor-committed source is accepted without a
  re-commit* (302), *A frozen uncommitted candidate is accepted through its
  snapshot identity* (258), *The record is measured at one verified final `HEAD`*
  (427).
  - Observable result: every one of index 2's 31 clauses has a locus (task 4.7's
    table), and eight new scenarios: *The record proves each accepted path against
    final HEAD*, *An artifact-paths-only archive without a source record blocks*,
    *The auditor receives the same plan inputs as the archiver*, *A named plan with
    no accepted entry blocks*, *A claim or a path’s existence is not proof*,
    *Ancestor-committed source is still listed and proved*, *A snapshot identity that
    does not reproduce is rejected*, *The record’s proof and worktree status name one
    HEAD*.
  - Verify: task 4.1 prints these eight lengths with `-` in the live column; task
    4.3 reports requirement 2 as `rows 38 clauses 31 scenarios 7`.

- [x] 3.3 Index 3's six split-off behaviours: *The release auditor reads the
  accepted source and evidence at `HEAD`* (344), *The release audit reports exactly
  nine named checks* (305), *The audit report has exactly four keys and no shadow
  verdict* (273), *The release proof is per path and by content* (414),
  *Qualification evidence is bound through the committed manifest* (249), *A
  post-archive content mismatch is a freeze violation, not a repair* (229).
  - Observable result: the nine check names, the four report keys, the per-path
    proof, the manifest binding, and the freeze-violation rule each stated once; six
    new scenarios, one per body.
  - Verify: task 4.1 prints these six lengths with `-` in the live column; task 4.3
    reports requirement 3 as `rows 20 clauses 17 scenarios 3`.

- [x] 3.4 Index 4's eight split-off checks: *The `source-manifest-at-head` check
  proves each accepted path at `HEAD`* (339), *The `plan-at-head` check proves the
  named plan at `HEAD`* (338), *The `archive-commit-implementation-paths` check
  proves the source record* (178), *The `run-state-ignored` check keeps run state
  out of `HEAD`* (104), *The `evidence-at-head` check resolves committed evidence at
  `HEAD`* (134), *The `next-change-readiness` check admits an unauthored or active
  next change* (340), *The `local-only-delivery` check requires no remote* (259),
  *The `fresh-checkout-checks` check runs on a fresh checkout* (187).
  - Observable result: all nine named checks present, one per requirement, with the
    live closing paragraph's no-fallback rule joined to `plan-at-head` and the
    no-remote prohibition joined to `local-only-delivery`; eight new scenarios.
  - Verify: task 4.1 prints these eight lengths with `-` in the live column; task
    4.3 reports requirement 4 as `rows 29 clauses 19 scenarios 10`.

- [x] 3.5 Index 5's one split-off behaviour: *Every manifest member declares a
  non-empty path and digest* (328).
  - Observable result: the member schema, the four malformed classes, and the
    check-result/no-crash rule stated once, with the new scenario *A malformed member
    entry never passes*.
  - Verify: task 4.1 prints `328` for this name with `-` in the live column; task
    4.3 reports requirement 5 as `rows 9 clauses 6 scenarios 3`.

- [x] 3.6 Index 6's three split-off behaviours: *The hygiene writer repairs in
  phases* (270), *The hygiene writer’s repair conduct is bounded* (307), *A fresh
  audit follows every hygiene repair* (68).
  - Observable result: both phases and every listed action, the writer's five
    conduct rules, and the re-audit rule each stated once; three new scenarios.
  - Verify: task 4.1 prints these three lengths with `-` in the live column; task
    4.3 reports requirement 6 as `rows 15 clauses 12 scenarios 3`.

- [x] 3.7 Index 7's two split-off behaviours: *An operator waiver is recorded
  verbatim and converts nothing* (317), *Post-archive work never silently rewrites
  accepted source* (104).
  - Observable result: the waiver rule with its two prohibitions and its start
    condition, and the no-silent-rewrite rule with the new-commit consequence; two
    new scenarios.
  - Verify: task 4.1 prints these two lengths with `-` in the live column; task 4.3
    reports requirement 7 as `rows 10 clauses 8 scenarios 2`.

- [x] 3.8 Index 8's two split-off behaviours: *An orchestrator-owned change’s
  decisions are the orchestrator’s to record* (343), *The orchestrator stops only
  for a human-only decision* (208).
  - Observable result: the five-item decision set under its `at least` floor, and
    the six-term stop list; two new scenarios.
  - Verify: task 4.1 prints these two lengths with `-` in the live column; task 4.3
    reports requirement 8 as `rows 10 clauses 8 scenarios 2`.

- [x] 3.9 Index 9's one split-off behaviour: *Amending is limited to the worker’s
  own current-round commit* (241).
  - Observable result: the two rewrite/amend prohibitions and the amend limit stated
    once, with the new scenario *A commit with descendants is never amended*.
  - Verify: task 4.1 prints `241` for this name with `-` in the live column; task
    4.3 reports requirement 9 as `rows 8 clauses 6 scenarios 2`.

## 4. Delta hygiene — length, shape, scenario preservation, coverage, modals, readability, tokens, inventories

- [x] 4.1 Run the length and shape gate over the delta file. It prints one line per
  requirement — `delta-length live-length scenario-count name` — and fails on any
  body over 500 characters, any MODIFIED body not strictly shorter than the live
  body it replaces, any requirement without `SHALL`/`MUST`, and any requirement
  without a scenario. The length check is required because `openspec validate
  <slug> --strict` does not report an over-long MODIFIED replacement that is
  shorter than the current body (design, Context).
  - Observable result: 43 lines, then `43 delta requirements`,
    `10 MODIFIED 33 ADDED`, `bodies 43 max 469 sum 12651`,
    `bodies containing a fenced block: 0`, and
    `ok: every body <=500 chars, MODIFIED bodies shorter than live, each has SHALL/MUST and a scenario`,
    exit `0`. Longest body: 469 (*The implementation-path proof fails closed on a
    source defect*).
  - Verify:

    ```
    python3 - <<'PY'
    import re,sys
    SPEC='openspec/specs/plan-handoff-gate/spec.md'
    DELTA='openspec/changes/condense-plan-handoff-gate-specs-first/specs/plan-handoff-gate/spec.md'
    def reqs(t):
        out=[]
        for p in re.split(r'^### Requirement: ', t, flags=re.M)[1:]:
            name,rest=p.split('\n',1)
            body=re.split(r'^#{1,6}\s', rest, flags=re.M)[0]
            text='\n'.join(l.strip() for l in body.split('\n') if l.strip() and not re.match(r'^\*\*[^*]+\*\*:', l.strip()))
            out.append((name.strip(),text,len(re.findall(r'^#### Scenario: ',rest,re.M))))
        return out
    live={n:(b,s) for n,b,s in reqs(open(SPEC).read())}
    D=reqs(open(DELTA).read()); bad=[]
    for n,b,s in D:
        ln=live.get(n); lv=len(ln[0]) if ln else None
        print('%4d %5s %2d %s'%(len(b), lv if lv else '-', s, n[:60]))
        if len(b)>500: bad.append(f'{n}: {len(b)} chars')
        if lv and len(b)>=lv: bad.append(f'{n}: not shorter than live {lv}')
        if not re.search(r'\b(SHALL|MUST)\b', b): bad.append(f'{n}: no SHALL/MUST')
        if not s: bad.append(f'{n}: no scenario')
    lens=[len(b) for _,b,_ in D]
    print(len(D),'delta requirements')
    print(sum(1 for n,_,_ in D if n in live),'MODIFIED',sum(1 for n,_,_ in D if n not in live),'ADDED')
    print('bodies',len(D),'max',max(lens),'sum',sum(lens))
    print('bodies containing a fenced block:',sum(1 for _,b,_ in D if '```' in b))
    print('BAD: '+'; '.join(bad) if bad else 'ok: every body <=500 chars, MODIFIED bodies shorter than live, each has SHALL/MUST and a scenario')
    sys.exit(1 if bad else 0)
    PY
    ```

- [x] 4.2 Prove scenario preservation. Every scenario of the ten rewritten
  requirements must be present with a byte-identical block, line wrapping included.
  The only live scenarios expected to be absent are the 31 inside the eight
  companion-owned and two under-limit requirements, and the task fails if the
  missing set is anything else, if a rewritten requirement lost one of its own, or
  if any delta scenario name repeats.
  - Observable result: `live 69 delta 71 preserved 38 altered 0 added 33`, no
    duplicate names, then the 31 missing names, exit `0`.
  - Verify:

    ```
    python3 - <<'PY'
    import re,sys
    from collections import Counter
    SPEC='openspec/specs/plan-handoff-gate/spec.md'
    DELTA='openspec/changes/condense-plan-handoff-gate-specs-first/specs/plan-handoff-gate/spec.md'
    def blocks(t):
        return [m.group(0).rstrip('\n') for m in re.finditer(r'^#### Scenario:.*?(?=^#{1,6}\s|\Z)', t, flags=re.M|re.S)]
    LB=blocks(open(SPEC).read()); DB=blocks(open(DELTA).read())
    name=lambda b: b.split('\n',1)[0][len('#### Scenario: '):].strip()
    LN={name(b):b for b in LB}; DN={name(b):b for b in DB}
    names=[name(b) for b in DB]
    dup={k:v for k,v in Counter(names).items() if v>1}
    alt=[k for k in DN if k in LN and DN[k]!=LN[k]]
    add=[k for k in DN if k not in LN]
    miss=[k for k in LN if k not in DN]
    print('live',len(LN),'delta',len(DN),'preserved',len([k for k in DN if k in LN]),'altered',len(alt),'added',len(add))
    print('duplicate names:',dup)
    print('missing:',len(miss))
    for m in miss: print('  -',m)
    ok = not alt and not dup and len(add)==33 and len(miss)==31
    print('ok: only the companion-owned and under-limit requirements\' scenarios are absent' if ok else 'BAD')
    sys.exit(0 if ok else 1)
    PY
    ```

- [x] 4.3 Prove the coverage tables are complete and consistent: one row per live
  clause, the per-requirement row counts equal the stated 160 total (122 clauses +
  38 scenarios), and every clause row's locus names a sentence that exists in the
  delta file.
  - Observable result: ten `<N> — *<name>* rows C clauses S scenarios` lines
    matching design's stated counts (8, 13, 38, 20, 29, 9, 15, 10, 10, 8), then
    `160 rows 122 clauses 38 scenarios`, then
    `0 loci naming a missing requirement or sentence`, exit `0`.
  - Verify:

    ```
    python3 - <<'PY'
    import re,sys
    d=open('openspec/changes/condense-plan-handoff-gate-specs-first/design.md').read()
    delta=open('openspec/changes/condense-plan-handoff-gate-specs-first/specs/plan-handoff-gate/spec.md').read()
    def bodies(t):
        out={}
        for p in re.split(r'^### Requirement: ', t, flags=re.M)[1:]:
            n,rest=p.split('\n',1)
            b=re.split(r'^#{1,6}\s', rest, flags=re.M)[0]
            out[n.strip()]=' '.join(l.strip() for l in b.split('\n') if l.strip() and not re.match(r'^\*\*[^*]+\*\*:', l.strip()))
        return out
    B=bodies(delta)
    sent={k:len(re.split(r'(?<=\.)\s+',v)) for k,v in B.items()}
    secs=re.split(r'^### Coverage: requirement ', d, flags=re.M)[1:]
    tot=c=s=0; bad=[]
    for sec in secs:
        head=sec.split('\n',1)[0]
        reqname=re.search(r'\*([^*]+)\*', head).group(1)
        rows=re.findall(r'^\| (C\d+|S\d+) \|', sec, re.M)
        cl=[r for r in rows if r.startswith('C')]; sc=[r for r in rows if r.startswith('S')]
        tot+=len(rows); c+=len(cl); s+=len(sc)
        print('%s rows %d clauses %d scenarios %d'%(head.split(' (')[0],len(rows),len(cl),len(sc)))
        if reqname not in sent: bad.append('missing MAIN '+reqname)
        for m in re.finditer(r'^\| C\d+ \|[^|]*\| ([^|]+) \|', sec, re.M):
            cell=m.group(1).strip()
            mm=re.match(r'M s(\d+)$', cell)
            if mm:
                if int(mm.group(1))>sent.get(reqname,0): bad.append(reqname[:30]+' M s'+mm.group(1))
                continue
            for name,sn in re.findall(r'A "([^"]+)" s(\d+)', cell):
                if name not in sent: bad.append('missing req '+name[:40])
                elif int(sn)>sent[name]: bad.append(name[:40]+' s%s > %s'%(sn,sent[name]))
    print(tot,'rows',c,'clauses',s,'scenarios')
    print(len(bad),'loci naming a missing requirement or sentence',bad[:5])
    sys.exit(1 if (tot,c,s)!=(160,122,38) or bad else 0)
    PY
    ```

- [x] 4.4 Run the modal audit. The question is not whether a total matches but
  whether any live prohibition weakened, and whether any modality moved between
  requirements. Design D6 records the expected reading: ten groups, no conversion,
  two counted restatements of a governing lead `SHALL`, one elliptical merge. The
  counts are, in order, `SHALL` (including `SHALL NOT`), the `SHALL NOT` subset, the
  `MUST` (including `MUST NOT`), the `MUST NOT` subset, and `MAY`, counted over
  whitespace-normalised text so wrapping cannot change a count.
  - Observable result: ten `req N live … delta …` lines whose `SHALL NOT`, `MUST`,
    `MUST NOT` and `MAY` columns are equal in every group, then
    `total live (81, 13, 0, 0, 0) delta (91, 13, 0, 0, 0)`, then
    `ok: no SHALL NOT, MUST, or MUST NOT moved; the two SHALL differences are the recorded restatements and one merge`,
    exit `0`.
  - Verify:

    ```
    python3 - <<'PY'
    import re,sys
    SPEC='openspec/specs/plan-handoff-gate/spec.md'
    DELTA='openspec/changes/condense-plan-handoff-gate-specs-first/specs/plan-handoff-gate/spec.md'
    def reqs(t):
        out={}
        for p in re.split(r'^### Requirement: ', t, flags=re.M)[1:]:
            name,rest=p.split('\n',1)
            body=re.split(r'^#{1,6}\s', rest, flags=re.M)[0]
            out[name.strip()]=re.sub(r'\s+',' ',' '.join(l.strip() for l in body.split('\n') if l.strip() and not re.match(r'^\*\*[^*]+\*\*:', l.strip())))
        return out
    def cnt(t):
        return (len(re.findall(r'\bSHALL\b',t)),len(re.findall(r'\bSHALL NOT\b',t)),
                len(re.findall(r'\bMUST\b',t)),len(re.findall(r'\bMUST NOT\b',t)),
                len(re.findall(r'\bMAY\b',t)))
    L=reqs(open(SPEC).read()); D=reqs(open(DELTA).read())
    G=[('A change is not complete until the handoff is verified',[]),
    ('The contract covers the approved model-level standalone route',['The model-level orchestrator is the contract\u2019s only execution authority','The effective acceptance tier resolves node, invocation, plan, then `poc`']),
    ('`poc` and `phase` use the archiver clean-HEAD record',['The implementation set is explicit and proved per path','The implementation-path proof fails closed on a source defect','The archiver dispatch passes an explicit `PLAN_PATH` and `ACCEPTED_PLAN`','The plan proof records and compares the accepted plan entry at `HEAD`','The orchestrator verifies the returned proof, not a claim','Ancestor-committed source is accepted without a re-commit','A frozen uncommitted candidate is accepted through its snapshot identity','The record is measured at one verified final `HEAD`']),
    ('`release` uses a fresh independent audit',['The release auditor reads the accepted source and evidence at `HEAD`','The release audit reports exactly nine named checks','The audit report has exactly four keys and no shadow verdict','The release proof is per path and by content','Qualification evidence is bound through the committed manifest','A post-archive content mismatch is a freeze violation, not a repair']),
    ('The handoff verifies a reproducible HEAD',['The `source-manifest-at-head` check proves each accepted path at `HEAD`','The `plan-at-head` check proves the named plan at `HEAD`','The `archive-commit-implementation-paths` check proves the source record','The `run-state-ignored` check keeps run state out of `HEAD`','The `evidence-at-head` check resolves committed evidence at `HEAD`','The `next-change-readiness` check admits an unauthored or active next change','The `local-only-delivery` check requires no remote','The `fresh-checkout-checks` check runs on a fresh checkout']),
    ('Evidence manifests are read from HEAD',['Every manifest member declares a non-empty path and digest']),
    ('Handoff repair is scoped and re-audited at release',['The hygiene writer repairs in phases','The hygiene writer\u2019s repair conduct is bounded','A fresh audit follows every hygiene repair']),
    ('Archive-only completion blocks the next change',['An operator waiver is recorded verbatim and converts nothing','Post-archive work never silently rewrites accepted source']),
    ('Orchestrator-owned changes continue autonomously',['An orchestrator-owned change\u2019s decisions are the orchestrator\u2019s to record','The orchestrator stops only for a human-only decision']),
    ('Commits and amendments are local to the run',['Amending is limited to the worker\u2019s own current-round commit'])]
    bad=[]; tl=[0]*5; td=[0]*5
    for main,added in G:
        lc=cnt(L[main]); dc=cnt(D[main])
        for a in added: dc=tuple(x+y for x,y in zip(dc,cnt(D[a])))
        print(main[:44],'live',lc,'delta',dc)
        if lc[1:5]!=dc[1:5]: bad.append(main[:30])
        tl=[x+y for x,y in zip(tl,lc)]; td=[x+y for x,y in zip(td,dc)]
    print('total live',tuple(tl),'delta',tuple(td))
    print('ok: no SHALL NOT, MUST, or MUST NOT moved; the two SHALL differences are the recorded restatements and one merge' if not bad else 'BAD: '+'; '.join(bad))
    sys.exit(1 if bad else 0)
    PY
    ```

- [x] 4.5 Prove that every ADDED requirement reads on its own. Batches 3, 4, 6, 7
  and 8 were each flagged for an added body whose antecedent lived only in a
  sibling; the mechanical part of this task is that no added body opens with a bare
  demonstrative or a bare "It" and that each names its own subject in its first
  clause. The printed first clauses are for the reviewer's read, because "readable
  alone" is a judgment, not a regex.
  - Observable result: thirty-three rows, then
    `ok: every ADDED body names its own subject: 33`, exit `0`. The smallest bodies
    (*A fresh audit follows every hygiene repair*, 68; *The `run-state-ignored` check
    keeps run state out of `HEAD`*, 104; *Post-archive work never silently rewrites
    accepted source*, 104) each name their own subject.
  - Verify:

    ```
    python3 - <<'PY'
    import re,sys
    DELTA='openspec/changes/condense-plan-handoff-gate-specs-first/specs/plan-handoff-gate/spec.md'
    part=open(DELTA).read().split('## ADDED Requirements',1)[1]
    pronouns=re.compile(r'^(These|Those|They|Both|It|That|Such|The above|This)\b')
    bad=[]; n=0
    for p in re.split(r'^### Requirement: ', part, flags=re.M)[1:]:
        name,rest=p.split('\n',1); name=name.strip(); n+=1
        body=re.split(r'^#{1,6}\s', rest, flags=re.M)[0]
        text=re.sub(r'\s+',' ',' '.join(l.strip() for l in body.split('\n') if l.strip() and not re.match(r'^\*\*[^*]+\*\*:', l.strip())))
        first=text.split(' SHALL ')[0][:64]
        print(f'  {name[:52]:54s} | {first}')
        if pronouns.match(text): bad.append(f'{name}: opens with a bare pronoun')
    print('ok: every ADDED body names its own subject: %d'%n if not bad else 'BAD: '+'; '.join(bad))
    sys.exit(1 if bad else 0)
    PY
    ```

- [x] 4.6 Run the obligation-token loops, one block per rewritten requirement.
  Each loop samples the original clauses: it asserts that a distinctive phrase from
  each clause group survives somewhere in the delta file, so a silently dropped
  path, field, count, or prohibition fails mechanically instead of surviving to
  review. It is a sample, not a complete clause inventory: a clause group with no
  token, and any token phrased differently in the rewrite, is covered by the
  matching coverage-table row and by the reviewer's clause-by-clause read (design
  D3), which is the authority.
  - Observable result: no `LOST:` lines, then `tokens ok`, exit `0`.
  - Verify:

    ```
    S=openspec/changes/condense-plan-handoff-gate-specs-first/specs/plan-handoff-gate/spec.md
    n=0
    t() { for x in "$@"; do tr '\n' ' ' < "$S" | tr -s ' ' | grep -qF -- "$x" || { echo "LOST: $x"; n=$((n+1)); }; done; }
    t 'verify the handoff after each change is archived' 'SHALL not mark the change complete' 'verified handoff result in the run ledger' 'no open blockers'
    t 'both forms of the approved model-level path' 'START_CHANGE: <change-id>' 'no compiled manifest, no mandatory split' 'only execution authority this contract names' '`opsx-watch-plan`' '`/opsx-ship` are deleted' 'then the plan frontmatter’s `acceptance` value' 'SHALL NOT remove a mandatory gate' 'operator convenience SHALL lower a mandatory or human gate'
    t 'no separate verification-only dispatch' 'clean-`HEAD` record' '`BASE_REV + DIFF_ID`' 'explicit, non-empty `implementation_paths`' 'path, mode, type, and blob identity' 'intentional deletion' 'git ls-tree HEAD -- <PLAN_PATH>' 'tracked worktree status measured' 'archive commit and its identity' 'exactly `PLAN_PATH: none`' '`ACCEPTED_PLAN` carrying the accepted plan tree entry' 'absent field SHALL NOT be treated as standalone' 'release auditor SHALL receive the same explicit' 'not from a claim, a path’s mere existence, or ancestry' 'derived from the actual reviewed artifacts' 'bound to an immutable reviewed revision' 'a different blob is a content change, not a pass' 'without an amend or a re-commit' 'one particular commit object holds the bytes' 'listed and proved' 'recorded blob ids plus a diff identity at `BASE`' 'any different revision or content SHALL be rejected' 'omitted or empty set while accepted source differs from the archive parent' 'unrecorded intentional deletion' 'only artifact paths' 'apart from explicitly allowed paths' 'not in the final `HEAD` lineage' 'carrying no accepted entry'
    t 'fresh, read-only `opsx-integration-auditor`' 'different session from the change writer' 'SHALL not be spawned by them' 'archive lineage, and the qualification evidence at `HEAD`' 'same explicit `PLAN_PATH` and `ACCEPTED_PLAN` as the archiver' 'exactly nine checks' '`tracked-tree-clean`' '`source-manifest-at-head`' '`plan-at-head`, not applicable when no plan is named' '`archive-commit-implementation-paths`' '`run-state-ignored`' '`evidence-at-head`' '`next-change-readiness`' '`local-only-delivery`' '`fresh-checkout-checks`' 'exactly four top-level keys' 'no separate verdict field and no shadow verdict' 'per path and by content' 'ancestry alone never proves content' 'bound through the committed evidence manifest' 'unqualified, never passed' 'SHALL NOT be routed to a repair writer as a commit' 'accepted and observed object ids' 'only a new reviewed change may address it'
    t 'tracked worktree is clean except for explicitly allowed' 'path existence or ancestry alone is never proof' 'the plan the next change will read' 'a standalone run has no plan-at-`HEAD` requirement' 'SHALL never fall back to a different plan' 'archive lineage contains the explicit accepted implementation paths' 'artifacts-only change is expressly scoped' 'run-local state such as `.opsx-run/`' 'committed evidence manifests resolve at `HEAD`' 'dead paths are reported as unqualified evidence' 'planned slug is free, already holds that same planned change' 'carries only an archived directory' 'recorded as an accepted deferral' 'own artifacts are not required at `HEAD`' 'delivery is local' 'existing upstream informational only' 'SHALL NOT require a remote branch, a configured upstream, a push, or a pull request' 'fresh checkout can run the change’s focused checks'
    t 'read from `HEAD`, never from the worktree' 'worktree copy is missing' 'scoped repair to commit it, never as a pass' 'a non-empty string `path` and a non-empty string `sha256`' 'missing key, empty string, `null`, or non-string value' 'classified as malformed' 'never a crash and never a silent pass'
    t 'split them by `repair.owner`' 'only with the repository repairs whose owner' 'plan-reachable `resolve-slug-collision`' 'SHALL NOT start or author the colliding change' '`operator-decision` stop' 'safe baseline' '`.opsx-run/` ignore entry' 'adds or supersedes evidence, updates manifests and checksums' 'records what remains unqualified' 'repairable evidence blocker SHALL NOT prevent' 'stage explicit pathspecs' 'refuse to invent scope' 'preserve historical originals byte-for-byte' 'never change product behavior' 'amend only a commit it created in the current round while that commit is still `HEAD`' 'fresh audit SHALL follow every hygiene repair'
    t 'implementation-path set is zero, while accepted source remains outside `HEAD`' 'archived but not delivered' 'stop before the next change' 'recorded verbatim' 'SHALL NOT be converted into a claim' 'new authority to commit and a fresh handoff verification passes' 'silently rewrite accepted or prior source, and a correction is a new commit'
    t 'not in the resolved human-gate set' 'internal repository, evidence, commit, or intake decisions' 'SHALL decide and record at least' 'commit boundaries including local amendments of its own commits' 'whether the next change’s authoring may start' 'the change artifacts, the audit, or the acceptance tier' 'SHALL stop only for a human gate, an unmet dependency, a plan/artifact contradiction, a safety or credential exposure, a handoff blocker with no scoped repair, or another human-only decision'
    t 'commit authority through its archiver and hygiene workers' 'accepted archive scope and the handoff repairs' 'SHALL NOT push, create a remote branch, open a pull request, merge a pull request, or require a remote upstream' 'SHALL NOT rewrite commits they do not own' 'SHALL NOT amend a commit that has descendants' 'same worker in the current round'
    if [ "$n" -eq 0 ]; then echo "tokens ok"; else echo "LOST $n token(s)"; exit 1; fi
    ```

    Any `LOST:` line is a blocking finding against the task it belongs to.

- [x] 4.7 Prove the two inventories the plan's Scope names. Every handoff-record
  field the ten live requirements name and every gate obligation must appear in the
  delta with a locus in design D8, and no field named in design's inventory may be
  absent from the delta file.
  - Observable result: `field rows 25, gate rows 30`,
    `field tokens present 18/18`, `unresolved gate loci 0`, then
    `ok: every inventory field and every gate obligation has a delta locus`, exit
    `0`.
  - Verify:

    ```
    python3 - <<'PY'
    import re,sys
    D=open('openspec/changes/condense-plan-handoff-gate-specs-first/design.md').read()
    S=open('openspec/changes/condense-plan-handoff-gate-specs-first/specs/plan-handoff-gate/spec.md').read()
    inv=D.split('**Handoff-record field inventory.**',1)[1].split('**Gate-obligation inventory.**',1)[0]
    gates=D.split('**Gate-obligation inventory.**',1)[1].split('## Obligation coverage',1)[0]
    frows=[l for l in inv.split('\n') if l.startswith('| ') and not l.startswith('| Field')]
    grows=[l for l in gates.split('\n') if l.startswith('| ') and not l.startswith('| Gate obligation') and not l.startswith('| *') and not l.startswith('| ---')]
    fields=['`HEAD`','`BASE_REV + DIFF_ID`','`implementation_paths`','`PLAN_PATH`','`PLAN_PATH: none`','`ACCEPTED_PLAN`','`git ls-tree HEAD -- <PLAN_PATH>`','`repair.owner`','`resolve-slug-collision`','`operator-decision`','`status`','`checks`','`blockers`','`next_action`','`sha256`','`.opsx-run/`','`BASE`','`path`']
    missing=[f for f in fields if f not in S]
    print('field rows %d, gate rows %d'%(len(frows),len(grows)))
    print('field tokens present %d/%d'%(len(fields)-len(missing),len(fields)), missing)
    names=set(re.findall(r'^### Requirement: (.+)$', S, re.M))
    bad=[]
    for g in grows:
        if re.search(r'MODIFIED index \d+ s', g): continue
        refs=re.findall(r'A \*([^*]+)\*', g)
        if not refs:
            bad.append('no locus: '+g[:50]); continue
        for r in refs:
            r=r.strip()
            if r.endswith('\u2026'):
                pre=r[:-1].strip()
                if not any(n.startswith(pre) for n in names): bad.append('unresolved: '+pre[:40])
            elif r not in names:
                bad.append('unresolved: '+r[:40])
    print('unresolved gate loci',len(bad),bad[:4])
    ok = not missing and len(frows)==25 and len(grows)==30 and not bad
    print('ok: every inventory field and every gate obligation has a delta locus' if ok else 'BAD')
    sys.exit(0 if ok else 1)
    PY
    ```

## 5. Ownership boundary and post-archive arithmetic

- [x] 5.1 Prove that exactly ten live finding indices are addressed and exactly
  eight remain, and compute the post-archive shape. The addressed set is the set of
  live requirement indices whose names appear as MODIFIED in the delta; it must be
  `0–9`. The remaining set is the live over-length set minus it.
  - Observable result: `owned [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]`,
    `companion [10, 11, 12, 13, 14, 15, 17, 19]`, `under_limit [16, 18]`,
    `partition ok 10 8 2`, `post-archive requirements 53`,
    `post-archive findings 8`, exit `0`.
  - Verify:

    ```
    python3 - <<'PY'
    import re,sys
    SPEC='openspec/specs/plan-handoff-gate/spec.md'
    DELTA='openspec/changes/condense-plan-handoff-gate-specs-first/specs/plan-handoff-gate/spec.md'
    def reqs(t):
        out=[]
        for p in re.split(r'^### Requirement: ', t, flags=re.M)[1:]:
            n,rest=p.split('\n',1)
            body=re.split(r'^#{1,6}\s', rest, flags=re.M)[0]
            txt='\n'.join(l.strip() for l in body.split('\n') if l.strip() and not re.match(r'^\*\*[^*]+\*\*:', l.strip()))
            out.append((n.strip(),len(txt)))
        return out
    L=reqs(open(SPEC).read()); D=reqs(open(DELTA).read())
    names=[n for n,_ in L]; live=dict(L)
    over=[i for i,(n,l) in enumerate(L) if l>500]
    mod=[names.index(n) for n,_ in D if n in live]
    owned=sorted(mod); comp=[i for i in over if i not in owned]
    under=[i for i in range(len(L)) if i not in over]
    print('owned',owned); print('companion',comp); print('under_limit',under)
    ok = owned==list(range(10)) and len(comp)==8 and sorted(owned+comp+under)==list(range(len(L)))
    print('partition ok',len(owned),len(comp),len(under) if ok else 'BAD PARTITION')
    added=len(D)-len(owned)
    print('post-archive requirements',len(L)-len(owned)+len(D))
    print('post-archive findings',len(comp))
    sys.exit(0 if ok else 1)
    PY
    ```

- [x] 5.2 Prove the delta touches no requirement outside this change's ownership.
  The delta file must carry exactly the ten MODIFIED names of indices 0–9 and no
  MODIFIED name of any other requirement, and no requirement of the eight
  companion-owned or two under-limit indices may appear in any delta operation.
  - Observable result: `10 MODIFIED names, all in indices 0-9`, `0 out-of-scope
  names`, `33 ADDED names, 0 colliding with a live name`, exit `0`.
  - Verify:

    ```
    python3 - <<'PY'
    import re,sys
    SPEC='openspec/specs/plan-handoff-gate/spec.md'
    DELTA='openspec/changes/condense-plan-handoff-gate-specs-first/specs/plan-handoff-gate/spec.md'
    live=[n.strip() for n in re.findall(r'^### Requirement: (.+)$', open(SPEC).read(), re.M)]
    txt=open(DELTA).read()
    mod=[n.strip() for n in re.findall(r'^### Requirement: (.+)$', txt.split('## ADDED Requirements')[0], re.M)]
    add=[n.strip() for n in re.findall(r'^### Requirement: (.+)$', txt.split('## ADDED Requirements')[1], re.M)]
    idx=[live.index(n) for n in mod]
    print('%d MODIFIED names, all in indices 0-9'%len(mod) if sorted(idx)==list(range(10)) else 'BAD: '+str(idx))
    out=[n for n in mod+add if n in live[10:]]
    print('%d out-of-scope names'%len(out), out)
    print('%d ADDED names, %d colliding with a live name'%(len(add),len([n for n in add if n in live])))
    sys.exit(0 if sorted(idx)==list(range(10)) and not out and len(add)==33 else 1)
    PY
    ```

## 6. Change gate

- [x] 6.1 Validate this change strictly.
  - Observable result: the change is valid under 2.3.0 strict mode, with no
    requirement-length warning attributable to it.
  - Verify: `openspec validate condense-plan-handoff-gate-specs-first --strict`
    exits `0` and prints
    `Change 'condense-plan-handoff-gate-specs-first' is valid`.

- [x] 6.2 Report the delta count and its split.
  - Observable result: `deltaCount 43`, then `ADDED 33` and `MODIFIED 10`, and no
    `REMOVED` or `RENAMED` delta.
  - Verify:
    `openspec show condense-plan-handoff-gate-specs-first --json --deltas-only | python3 -c "import json,sys; from collections import Counter; d=json.load(sys.stdin); print('deltaCount', d['deltaCount']); print(dict(Counter(x['operation'] for x in d['deltas'])))"`
    prints `deltaCount 43` and `{'ADDED': 33, 'MODIFIED': 10}`.

## 7. Repository gates

- [x] 7.1 Run the Python suite. A prose-only change must not move it, and no test
  may reference this capability's requirement text.
  - Observable result: `OK`, exit `0`, the same result recorded at `4d94cba`,
    because nothing executable moved.
  - Verify: `python3 -m unittest discover -t . -s tests` exits `0`; and
    `grep -rl 'plan-handoff-gate' tests/ | wc -l` prints `0` if no test names this
    capability, or names the files so their result can be reported rather than
    assumed.

- [x] 7.2 Check the generated phase agents for drift. This change edits no
  canonical body, template, or committed output, so `--check` is the proof that
  none moved.
  - Observable result: `ok: 8 generated file(s) up to date`, exit `0`, and no file
    modified in `git status --porcelain -uall -- core/phase-agents adapters scripts`.
  - Verify: `python3 scripts/generate-phase-agents.py --check` exits `0`; and
    `git status --porcelain -uall -- core/phase-agents adapters scripts | wc -l`
    prints `0`.

- [x] 7.3 Record the pre-archive corpus reading and prove this batch touched no
  `openspec/specs/` file and no plan. The ten over-length live bodies cannot shrink
  until the delta merges, so the pre-archive reading must be unchanged.
  - Observable result: the corpus still reports **37** requirement-length findings
    across 3 capabilities with **1** placeholder and `27 passed / 3 failed` out of
    30 items; `plan-handoff-gate` still reports its own 18; and
    `git status --porcelain -uall -- openspec/specs openspec/plans` prints nothing.
  - Verify:
    `openspec validate --all --strict --json | python3 -c "import json,sys; from collections import Counter; d=json.load(sys.stdin); L=[i for it in d['items'] for i in it['issues'] if 'very long' in i['message']]; P=[i for it in d['items'] for i in it['issues'] if 'placeholder' in i['message']]; c=Counter(it['id'] for it in d['items'] for i in it['issues'] if 'very long' in i['message']); print(len(L), len(P), len(c)); print(d['summary']['totals'])"`
    prints `37 1 3` and `{'items': 30, 'passed': 27, 'failed': 3}`; and
    `openspec validate plan-handoff-gate --type spec --json | python3 -c "import json,sys; d=json.load(sys.stdin); print(len([i for i in d['items'][0]['issues'] if 'very long' in i['message']]))"`
    prints `18`; and
    `git status --porcelain -uall -- openspec/specs openspec/plans | wc -l` prints
    `0`.

## 8. Delivery scope

- [x] 8.1 Confirm the authored set and the untouched surfaces. Authoring adds only
  `openspec/changes/condense-plan-handoff-gate-specs-first/**` (`.openspec.yaml`,
  `proposal.md`, `design.md`, `tasks.md`, and one
  `specs/plan-handoff-gate/spec.md` file). There is **no** `openspec/specs/` edit in
  this batch: this capability has no placeholder `Purpose`. Implementation adds the
  rewritten spec through `openspec archive`. Nothing under `lib/`, `scripts/`,
  `tests/`, `adapters/`, `install.sh`, `core/`, `openspec/plans/`,
  `openspec/changes/archive/`, or any other capability may change. The only other
  entries are the pre-existing user-owned untracked `.opsx-controller/` and the five
  files under `openspec/changes/adopt-openspec-2-compatibility/`, which this change
  does not touch. The archive run will print
  `Proposal warnings in proposal.md (non-blocking): ⚠ Consider splitting changes with more than 10 deltas`
  because this batch carries 43 deltas; design D5 records that advisory as accepted
  for the series and it is not a finding.
  - Observable result: the change cannot have altered any sibling change, the
    authored set is exactly this change's five files, and nothing is staged.
  - Verify:
    `git status --porcelain -uall -- openspec/specs openspec/plans openspec/changes/archive lib scripts tests adapters install.sh core`
    prints nothing;
    `git status --porcelain -uall -- openspec/changes/condense-plan-handoff-gate-specs-first | wc -l`
    prints `5`; and `git diff --cached --name-only` prints nothing.

## 9. Post-archive — archiver-owned, stays open

- [x] 9.1 _Left open: post-archive item, owned by the archiver; the ten
  over-length live bodies cannot shrink until the delta merges._ After archive,
  prove that exactly this batch's ten findings cleared and the eight companion-owned
  findings remain, and that the capability's requirement count grew by the 33 added
  requirements.
  - Observable result: `openspec validate plan-handoff-gate --type spec --strict`
    still exits non-zero — the capability is **not** strict-valid after this batch,
    and must not be — reporting exactly **8** `Requirement text is very long`
    warnings, at `requirements[10]`, `[11]`, `[12]`, `[13]`, `[14]`, `[15]`, `[17]`
    and `[19]`; the capability's requirement count is **53** (20 − 10 replaced + 10
    MODIFIED + 33 ADDED); and the corpus JSON reports **27** requirement-length
    findings across **3** capabilities (`plan-handoff-gate` 8,
    `plan-run-observability` 9, `reviewer-corrective-handoff` 10), with **1**
    placeholder finding, and totals of `27 passed, 2 failed (29 items)` — 30 items
    before archive includes this change's own passing directory, which leaves the
    item set on archive; the merged spec still mentions `opsx-ship` exactly **2**
    times, so
    `tests/adapters/test_retired_ship_surfaces.py::test_plan_handoff_gate_keeps_its_two_route_exclusions`
    still passes.
  - Verify:
    `openspec validate plan-handoff-gate --type spec --json | python3 -c "import json,sys; d=json.load(sys.stdin); print([i['path'] for i in d['items'][0]['issues'] if 'very long' in i['message']])"`
    prints
    `['requirements[10]', 'requirements[11]', 'requirements[12]', 'requirements[13]', 'requirements[14]', 'requirements[15]', 'requirements[17]', 'requirements[19]']`;
    and
    `openspec validate --all --strict --json | python3 -c "import json,sys; from collections import Counter; d=json.load(sys.stdin); L=[i for it in d['items'] for i in it['issues'] if 'very long' in i['message']]; P=[i for it in d['items'] for i in it['issues'] if 'placeholder' in i['message']]; c=Counter(it['id'] for it in d['items'] for i in it['issues'] if 'very long' in i['message']); print(len(L), len(P), len(c), dict(c)); print(d['summary']['totals'])"`
    prints `27 1 3 {...}` with `plan-handoff-gate: 8`,
    `plan-run-observability: 9`, `reviewer-corrective-handoff: 10` and totals
    `{'items': 29, 'passed': 27, 'failed': 2}`; and
    `python3 -c "print(len([1 for l in open('openspec/specs/plan-handoff-gate/spec.md') if l.startswith('### Requirement: ')]))"`
    prints `53`; and
    `python3 -c "print(sum(1 for l in open('openspec/specs/plan-handoff-gate/spec.md') if l.startswith('#### Scenario: ')))"`
    prints `102`; and
    `grep -c 'opsx-ship' openspec/specs/plan-handoff-gate/spec.md` prints `2`; and
    `python3 -m unittest tests.adapters.test_retired_ship_surfaces -v 2>&1 | tail -3`
    reports `OK`.
  - Evidence (archiver, post-archive): the eight-index warning list above, exit
    non-zero as expected; corpus `27 1 3` with the three capability counts; the
    capability spec file is the only `openspec/specs/` path in the archive commit,
    and the archive commit stages this change's directory deletion with it
    (`archive-commit-hygiene`'s *The dated archive directory is staged and committed
    with the archive commit*).
  - Observed (archiver run, post-archive): `openspec validate plan-handoff-gate
    --type spec --strict` exits 1 with exactly **8** `Requirement text is very long`
    warnings at `requirements[10]`, `[11]`, `[12]`, `[13]`, `[14]`, `[15]`, `[17]`
    and `[19]` — this batch's ten findings cleared and the companion's eight remain —
    with 53 merged requirements, 102 scenarios and `opsx-ship` exactly 2 times at
    lines 13 and 649. Corpus `openspec validate --all --strict --json` reports the
    tuple `27 1 3` (`plan-handoff-gate` 8, `plan-run-observability` 9,
    `reviewer-corrective-handoff` 10) with **1** placeholder finding, and totals
    `{'items': 29, 'passed': 26, 'failed': 3}`.
  - Superseded prediction: the pre-written totals of `27 passed, 2 failed (29 items)`
    above did **not** reproduce. The observed totals are `26 passed, 3 failed
    (29 items)`; the three red items are `plan-handoff-gate`,
    `plan-run-observability` and `reviewer-corrective-handoff`, each red only for
    over-length requirement text. This line supersedes that prediction; the finding
    counts, the index set and the placeholder count reproduced as written.
