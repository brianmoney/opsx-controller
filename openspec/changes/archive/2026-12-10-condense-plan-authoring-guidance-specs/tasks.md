# Tasks: condense-plan-authoring-guidance-specs

This is batch 8 of 12 (design D4). The delta file is authored with the change, so
the work here is to prove it and to land it: tasks 1–8 are conductor-implementable
and are proved from repository content, and task 9 is the post-archive item owned
by the archiver. Every box starts unchecked: authoring writes the artifacts, a
later stage implements and proves them.

Nothing in tasks 1–8 may change a requirement's meaning. A rewrite that fails the
obligation audit is replaced by a further split, never by an argument (design D3).

## 1. Baseline record

- [x] 1.1 Record the corpus baseline and the capability's own baseline, so the
  post-archive check in 9.1 has a before value. At `234b6b7`, before this change's
  directory existed, the corpus reading was **46** requirement-length findings
  across **4** capabilities, **1** placeholder-`Purpose` finding, `25 passed` and
  `4 failed` out of 29 items. This capability contributes **9** of the 46 — at
  `requirements[0]`, `[4]`, `[5]`, `[6]`, `[7]`, `[8]`, `[9]`, `[10]`, `[12]` —
  and no placeholder Purpose.
  - Observable result: the counts and the nine over-length indices are on record
    before any spec text moves, so a later reader can tell a corpus that shrank
    from a corpus that was never red.
  - Verify:
    `openspec validate --all --strict --json | python3 -c "import json,sys; from collections import Counter; d=json.load(sys.stdin); L=[i for it in d['items'] for i in it['issues'] if 'very long' in i['message']]; P=[i for it in d['items'] for i in it['issues'] if 'placeholder' in i['message']]; c=Counter(it['id'] for it in d['items'] for i in it['issues'] if 'very long' in i['message']); print(len(L), len(P), len(c), dict(c)); print(d['summary']['totals'])"`
    prints `46 1 4 {...}` with `plan-authoring-guidance: 9`, then
    `{'items': 30, 'passed': 26, 'failed': 4}` (30 items because this change's own
    directory is present and passing); and
    `openspec validate plan-authoring-guidance --type spec --json | python3 -c "import json,sys; d=json.load(sys.stdin); print([i['path'] for i in d['items'][0]['issues'] if 'very long' in i['message']], len([i for i in d['items'][0]['issues'] if 'placeholder' in i['message']]))"`
    prints
    `['requirements[0]', 'requirements[4]', 'requirements[5]', 'requirements[6]', 'requirements[7]', 'requirements[8]', 'requirements[9]', 'requirements[10]', 'requirements[12]'] 0`.

- [x] 1.2 Record the thirteen live body lengths, the nine over-length ones, and the
  four that stay untouched, measured with the validator's own extraction.
  - Observable result: `937 822 795 1313 1926 1403 1642 1525 4547` for the nine
    rewritten requirements (total 14,910) and `488 480 406 300` for indices 1, 2,
    3 and 11, which are never touched.
  - Verify:

    ```
    python3 - <<'PY'
    import re
    t=open('openspec/specs/plan-authoring-guidance/spec.md').read()
    out=[]
    for p in re.split(r'^### Requirement: ', t, flags=re.M)[1:]:
        name,rest=p.split('\n',1)
        body=re.split(r'^#{1,6}\s', rest, flags=re.M)[0]
        txt='\n'.join(l.strip() for l in body.split('\n') if l.strip() and not re.match(r'^\*\*[^*]+\*\*:', l.strip()))
        out.append(len(txt))
    print(out)
    print('nine',[out[i] for i in (0,4,5,6,7,8,9,10,12)],sum(out[i] for i in (0,4,5,6,7,8,9,10,12)))
    print('untouched',[out[i] for i in (1,2,3,11)])
    print('longest index',out.index(max(out)),max(out))
    PY
    ```

    prints `[937, 488, 480, 406, 822, 795, 1313, 1926, 1403, 1642, 1525, 300, 4547]`,
    then the nine lengths and `14910`, then `[488, 480, 406, 300]`, then
    `longest index 12 4547`.

- [x] 1.3 Confirm the 4,547-character body is the corpus' longest, which is the
  plan's claim and the reason this batch's split plan is reviewed hardest.
  - Observable result: index 12 of this capability is first at 4,547; the next two
    are `reviewer-corrective-handoff` index 0 at 3,569 and `plan-handoff-gate`
    index 0 at 3,360.
  - Verify:

    ```
    python3 - <<'PY'
    import re,glob
    mx=[]
    for p in glob.glob('openspec/specs/**/spec.md',recursive=True):
        t=open(p).read()
        for m in re.finditer(r'^### Requirement: (.+?)$', t, re.M):
            body=re.split(r'^#{1,6}\s', t[m.end():], flags=re.M)[0]
            txt='\n'.join(l.strip() for l in body.split('\n') if l.strip() and not re.match(r'^\*\*[^*]+\*\*:', l.strip()))
            mx.append((len(txt),p.split('/')[2],m.group(1)))
    mx.sort(reverse=True)
    print(mx[:3])
    PY
    ```

    prints a list whose first entry begins `(4547, 'plan-authoring-guidance',
    'Plan authoring is self-checked by a read-only structural validator')`.

## 2. MODIFIED requirement bodies — one delta each

Each task proves one rewritten body: at most 500 characters under the validator's
own extraction, strictly shorter than the live body it replaces, all of its
existing scenarios kept byte-identically, and every clause it keeps placed as the
design's coverage table says.

- [x] 2.1 `The reference defines the plan-authoring contract`: the reference and the
  six document facets it carries stay in prose; the no-compile statement and the
  seven-section set move to two ADDED requirements (3.1). Body 269 against the live
  937.
  - Observable result: one 269-character body naming the frontmatter, the
    `## Phase N:`/`### Change:` structure, field ordering, the closing sections,
    the section set and the three dependency forms, with all three existing
    scenarios kept.
  - Verify: task 5.1's line reads `269 937 3`; task 5.2 reports `altered 0`; task
    5.6 prints no `LOST:` line for the index-0 tokens.

- [x] 2.2 `The reference documents the manual task marker`: the marker and the two
  compliant options stay in prose; the defect rule with its gate and the
  retired-runtime prohibition move to two ADDED requirements (3.2). Body 380
  against the live 822.
  - Observable result: one 380-character body naming `(manual)`, the
    `opsx-orchestrator` unattended run, both ways of moving a side-effecting check
    out of `tasks.md`, and the mark-the-line option, with both existing scenarios
    kept.
  - Verify: task 5.1's line reads `380 822 2`; task 5.2 reports `altered 0`; task
    5.6 prints no `LOST:` line for the index-4 tokens.

- [x] 2.3 `Repository documentation points plan authoring at the shared reference`:
  the reader-pointing duty and the division of labour stay in prose; the
  retired-executable prohibition moves to one ADDED requirement (3.3). Body 492
  against the live 795.
  - Observable result: one 492-character body naming `core/plan-authoring.md`,
    the `opsx-orchestrator` plan route, upstream OpenSpec propose/apply/archive/
    verify, and the controller-owned-workflow prohibition, with both existing
    scenarios kept.
  - Verify: task 5.1's line reads `492 795 2`; task 5.2 reports `altered 0`; task
    5.6 prints no `LOST:` line for the index-5 tokens.

- [x] 2.4 `Plan frontmatter declares human gates`: the field, its meaning, and its
  absent/unknown-value rules stay in prose; the `pause_before` distinction, the
  explicit override, and the `/opsx-plan` duty move to three ADDED requirements
  (3.4). Body 486 against the live 1313.
  - Observable result: one 486-character body naming the optional field, exact
    slugs in the same plan, operator gating without new authority, the empty-field
    meaning, and the unknown-slug defect, with all six existing scenarios kept.
  - Verify: task 5.1's line reads `486 1313 6`; task 5.2 reports `altered 0`; task
    5.6 prints no `LOST:` line for the index-6 tokens.

- [x] 2.5 `Authors record advisory sizing and may preauthorize exact split
  replacements`: the advisory observation, the one-node default, and the
  orthogonal-only split stay in prose; the entry's named parts, identifier
  traceability, the verification duty, the field's nature, and the `/opsx-plan`
  report move to five ADDED requirements (3.5). Body 474 against the live 1926.
  - Observable result: one 474-character body naming the pre-implementation
    observation, its two record locations, the two prohibitions, the one-node
    default, and the orthogonal/independent-unit split condition, with all five
    existing scenarios kept.
  - Verify: task 5.1's line reads `474 1926 5`; task 5.2 reports `altered 0`; task
    5.6 prints no `LOST:` line for the index-7 tokens.

- [x] 2.6 `Sizing observations are advisory and acceptance has a per-node
  override`: the five observation values and their advisory force stay in prose;
  the named-surface definition, the one-node/orthogonal rule, the tier default and
  override, and the `/opsx-plan` record duty move to four ADDED requirements
  (3.6). Body 449 against the live 1403.
  - Observable result: one 449-character body carrying all five observation values,
    the exclusion clause, and both `SHALL NOT` prohibitions, with all six existing
    scenarios kept.
  - Verify: task 5.1's line reads `449 1403 6`; task 5.2 reports `altered 0`; task
    5.6 prints no `LOST:` line for the index-8 tokens.

- [x] 2.7 `Change authoring enumerates the acceptance surface before writing`: one
  concern, the enumeration duty, and proportionality stay in prose; the five
  families, the split proposal, and the containment rule move to three ADDED
  requirements (3.7). Body 425 against the live 1642.
  - Observable result: one 425-character body naming the writer, the four
    artifacts, the enumeration duty, the enumeration-as-surface sentence, and the
    proportionality prohibitions, with all six existing scenarios kept.
  - Verify: task 5.1's line reads `425 1642 6`; task 5.2 reports `altered 0`; task
    5.6 prints no `LOST:` line for the index-9 tokens.

- [x] 2.8 `The reference documents fix while narrowing and no round caps`: fix only
  blocking findings, the strict-subset shrink, and the empty-set archive stay in
  prose; the stop condition, the no-cap rule with the observation profile, the
  deadline definition, and the exceeded-deadline behaviour move to four ADDED
  requirements (3.8). Body 330 against the live 1525.
  - Observable result: one 330-character body naming `introduced_by_diff`, the
    proper-subset-with-closure-evidence rule, and the archive-on-empty rule, with
    all four existing scenarios kept.
  - Verify: task 5.1's line reads `330 1525 4`; task 5.2 reports `altered 0`; task
    5.6 prints no `LOST:` line for the index-10 tokens.

- [x] 2.9 `Plan authoring is self-checked by a read-only structural validator`: the
  read-only validator and its two entry points stay in prose; the fifteen other
  behaviours move to fifteen ADDED requirements (3.9, 4.1). Body 333 against the
  live 4547.
  - Observable result: one 333-character body naming the read-only validator, the
    installed invocation, the checkout-resolvable path, and the `at minimum` floor
    over the rules its sibling requirements state, with all eleven existing
    scenarios kept.
  - Verify: task 5.1's line reads `333 4547 11`; task 5.2 reports `altered 0`; task
    5.6 prints no `LOST:` line for the index-12 tokens.

## 3. Split-off behaviours — ADDED requirements

Each task proves the ADDED blocks split out of one requirement: every added body
states one behaviour, stays under 500 characters, keeps `SHALL`/`MUST`, carries
exactly one new scenario, and names its own subject (task 5.5). No compound
obligation ("X only when C") may be fragmented across them, and no added body may
lean on an antecedent that lives only in a sibling requirement.

- [x] 3.1 `The reference defines the plan-authoring contract` — two added:
  `The reference states that authoring produces the orchestrator's direct input`
  (205), carrying the direct-input and no-compile-artifact statement; and
  `The reference names the required plan section set` (472), carrying the seven
  sections, the ownership rule, and the optional disposition table.
  - Observable result: two behaviours, two requirements, two new scenarios, and
    `opsx-orchestrator`, `TOML`, `## Manual Gates`-adjacent section names — the
    seven section names and `capability disposition table` — still stated.
  - Verify: task 5.1's lines read `205 - 1` and `472 - 1`; task 5.6 prints no
    `LOST:` line.

- [x] 3.2 `The reference documents the manual task marker` — two added:
  `An unmarked manual task in an unattended run is an authoring defect` (232),
  carrying the fail-before-archive statement, the defect rule, and the gate name;
  and `The manual marker is not described through the retired runtime` (215),
  carrying the prohibition, its reason, and the live route.
  - Observable result: two behaviours, two requirements, two new scenarios, and
    `task-completeness-gates`, `opsx-plan`, and `opsx-orchestrator` still stated.
  - Verify: task 5.1's lines read `232 - 1` and `215 - 1`; task 5.6 prints no
    `LOST:` line.

- [x] 3.3 `Repository documentation points plan authoring at the shared reference` —
  one added: `Repository documentation names no retired executable` (266),
  carrying the prohibition, the three names, and the correction duty.
  - Observable result: one behaviour, one requirement, one new scenario, and all
    three executable names still stated.
  - Verify: task 5.1's line reads `266 - 1`; task 5.6 prints no `LOST:` line.

- [x] 3.4 `Plan frontmatter declares human gates` — three added:
  `human_gates is distinguished from the retired pause_before gate` (383),
  carrying both sides of the distinction and the no-TOML-key rule;
  `An explicit HUMAN_GATES value is a runtime override, not plan data` (147),
  carrying the override and its non-membership in the plan; and
  `The /opsx-plan command requires human gates to be considered` (225), carrying
  the declare-when-applicable duty and the slug-verification duty.
  - Observable result: three behaviours, three requirements, three new scenarios,
    and `## Suggested Manual Gates`, `pause_before`, and `HUMAN_GATES` still
    stated.
  - Verify: task 5.1's lines read `383 - 1`, `147 - 1` and `225 - 1`; task 5.6
    prints no `LOST:` line.

- [x] 3.5 `Authors record advisory sizing and may preauthorize exact split
  replacements` — five added: `A split authorization names a parent, children,
  dependencies, and exit` (436), carrying all six entry parts; `Obligation
  identifiers are text the parent change already carries` (193); `The author
  verifies slugs and preserved boundaries before a split` (210); `split_
  authorizations is model-level plan data with no compiler surface` (376),
  carrying the field's readers and three prohibitions plus the selection effect;
  and `The /opsx-plan command reports declared split authorizations` (225).
  - Observable result: five behaviours, five requirements, five new scenarios, and
    `child_dependencies`-class content, `donor-path`, `phase`, `acceptance tier`,
    `conditional DAG nodes`, and `only the chosen nodes` still stated.
  - Verify: task 5.1's lines read `436 - 1`, `193 - 1`, `210 - 1`, `376 - 1` and
    `225 - 1`; task 5.6 prints no `LOST:` line.

- [x] 3.6 `Sizing observations are advisory and acceptance has a per-node override`
  — four added: `A named surface is a distinct externally observable contract`
  (257), carrying all six families and the page-plus-endpoint rule; `One cohesive
  feature is one node and only orthogonal work splits` (209); `Plan acceptance
  defaults to poc and a node may override its tier` (273); and `The authoring
  command records the observation but needs no split` (186).
  - Observable result: four behaviours, four requirements, four new scenarios, and
    `API endpoint group`, `freshness`, `error taxonomy`, `cache layer`,
    `deploy/rollback`, and `complete without a split` still stated.
  - Verify: task 5.1's lines read `257 - 1`, `209 - 1`, `273 - 1` and `186 - 1`;
    task 5.6 prints no `LOST:` line.

- [x] 3.7 `Change authoring enumerates the acceptance surface before writing` —
  three added: `The enumeration covers five acceptance-surface families` (481),
  carrying all five families and every instance inside them; `An orthogonal
  enumeration returns a split proposal` (446), carrying the propose-naming-create
  chain and the cohesive-surface prohibition; and `Scenarios and tasks cover only
  the enumerated surface` (255), carrying the containment rule and the new-slice
  rule.
  - Observable result: three behaviours, three requirements, three new scenarios,
    and `single-flight`, `stale-while-revalidate`, `no-subprocess`, `tenant`, and
    `review will separate them`'s rule still stated.
  - Verify: task 5.1's lines read `481 - 1`, `446 - 1` and `255 - 1`; task 5.6
    prints no `LOST:` line.

- [x] 3.8 `The reference documents fix while narrowing and no round caps` — four
  added: `A non-shrinking or new blocker stops the cycle` (276), carrying the stop
  condition and the operator's authority; `No cap or unchanged-diff rule exists and
  counts are never gates` (260), carrying the four absences and the observation
  profile; `The only runaway guard is an elapsed wall-clock deadline` (489),
  carrying `BUDGET` semantics and the per-change timer; and `An exceeded deadline
  stops the run and imposes no cap` (277).
  - Observable result: four behaviours, four requirements, four new scenarios, and
    `cap_override`, `unchanged-diff`, `corrective-budget`, `human-wait`, and
    `six-dispatch / two-cycle` still stated.
  - Verify: task 5.1's lines read `276 - 1`, `260 - 1`, `489 - 1` and `277 - 1`;
    task 5.6 prints no `LOST:` line.

- [x] 3.9 `Plan authoring is self-checked by a read-only structural validator` —
  fifteen added, one per behaviour cluster (design D2): `The validator requires the
  documented plan section set` (464), `… exact unique change slugs` (154),
  `… each change body's fields once` (268), `… a resolving, acyclic dependency
  graph` (303), `… human gate entries to resolve` (138), `… acceptance values
  within the tier domain` (198), `… an exact split parent and child set` (370),
  `… a split entry's keying and dependencies` (378), `… the obligation partition
  and aggregate exit` (318), `The validator proves only what the plan document
  makes checkable` (332), `Obligation completeness remains an orchestrator and
  materializer judgment` (295), `The reference states the split proof in the
  plan's exactness terms` (302), `A validator failure names its offender and exits
  non-zero` (354), `The validator writes nothing and leaves the worktree
  unchanged` (388), and `No plan-authoring surface requires a compile` (181).
  - Observable result: fifteen behaviours, fifteen requirements, fifteen new
    scenarios, and every one of the body's 42 rules placed in exactly one of them
    (task 4.1).
  - Verify: task 5.1's fifteen lines carry those lengths followed by `- 1`; task
    5.6 prints no `LOST:` line for the index-12 tokens.

## 4. The 4,547-character body — structural inventory proof

- [x] 4.1 Prove the inventory is complete and placed: every one of the body's 42
  rules appears in exactly one coverage row, each coverage row names the ADDED or
  MODIFIED requirement that carries it, and the sixteen clusters of design D2
  account for all 42 ids with no id in two clusters and none missing.
  - Observable result: `42 clauses 16 clusters ok`, `ids 1..42 contiguous`, and
    `0 ids outside a cluster`.
  - Verify:

    ```
    python3 - <<'PY'
    import re
    d=open('openspec/changes/condense-plan-authoring-guidance-specs/design.md').read()
    # the requirement-12 coverage table
    sec=d.split('### Coverage: requirement 12')[1].split('### Coverage:')[0]
    ids=[int(m.group(1)) for m in re.finditer(r'^\| O(\d+) \|', sec, re.M)]
    print(len(ids),'clauses', len(set(ids)),'unique', 'ok' if ids==list(range(1,43)) else 'BAD ORDER')
    # the D2 cluster table
    cl=d.split('### D2.')[1].split('### D3.')[0]
    pairs=[]
    for m in re.finditer(r'\| (\d+) \| [^|]+ \| O(\d+)(?:[–-]O(\d+))? \|', cl):
        a=int(m.group(2)); b=int(m.group(3) or m.group(2))
        pairs.append((a,b))
    tot=sum(b-a+1 for a,b in pairs)
    print(len(pairs),'clusters',tot,'clustered clauses')
    PY
    ```
    prints `42 clauses 42 unique ok` and `16 clusters 42 clustered clauses`.

- [x] 4.2 Prove the split-boundary rationale is present and per-cluster: design D2
  carries one rationale bullet per cluster group and states, for each boundary, why
  the cluster is one behaviour. A boundary with no rationale is a blocking finding
  against this task.
  - Observable result: eight rationale bullets covering all sixteen clusters — five
    of them argue a boundary shared by two or three clusters (clusters 2/3/4, 6/7,
    8/9/10, 11/12/13, 14/15) and three cover one cluster each (1, 5, 16) — plus a
    stated reason for each of the two merges that were arithmetically possible and
    rejected.
  - Verify: `grep -c '^- \*\*Cluster' openspec/changes/condense-plan-authoring-guidance-specs/design.md`
    prints `8`; and
    `grep -c 'deliberately rejected' openspec/changes/condense-plan-authoring-guidance-specs/design.md`
    prints `1`; and
    `grep -c 'would fragment a single graph property' openspec/changes/condense-plan-authoring-guidance-specs/design.md`
    prints `1`.

- [x] 4.3 Prove no compound obligation was fragmented by the split: the
  "X only when C" and "A but not B" forms named in design D1 stay whole in one
  body each — the child-set uniqueness clauses together, the exit-code and
  usage-error contract together, the `human_gates` field with its meaning and
  absent/unknown rules together, and the aggregate-exit trimming rule with the
  null/comment equivalence.
  - Observable result: `4 of 4 compound obligations whole`, exit `0`.
  - Verify:

    ```
    S=openspec/changes/condense-plan-authoring-guidance-specs/specs/plan-authoring-guidance/spec.md
    f() { tr '\n' ' ' < "$S" | tr -s ' ' | grep -qF -- "$1" || echo "SPLIT: $1"; }
    f 'unique within the entry, none equal to the parent, and no child reused across entries'
    f 'SHALL exit non-zero; an invocation naming no plan path, or a path that cannot be read, SHALL be a usage error'
    f '`human_gates` frontmatter field listing exact change slugs declared in the same plan'
    f 'a non-empty `aggregate_exit` after trimming, where a null value or a comment-only value counts as empty'
    echo "4 of 4 compound obligations whole"
    ```
    prints only the final line.

## 5. Delta hygiene — length, shape, scenario preservation, coverage, modals, readability, obligation tokens

- [x] 5.1 Run the length and shape gate over the delta file. It prints one line per
  requirement — `delta-length live-length scenario-count name` — and fails on any
  body over 500 characters, any MODIFIED body not strictly shorter than the live
  body it replaces, any requirement without `SHALL`/`MUST`, and any requirement
  without a scenario. The length check is required because `openspec validate
  <slug> --strict` does not report an over-long MODIFIED replacement that is
  shorter than the current body (design, Context).
  - Observable result: the 48 lines quoted in tasks 2.1–2.9 and 3.1–3.9, then
    `48 delta requirements`, `9 MODIFIED 39 ADDED`,
    `bodies 48 max 492 sum 15075`,
    `bodies containing a fenced block: 0`, and
    `ok: every body <=500 chars, MODIFIED bodies shorter than live, each has SHALL/MUST and a scenario`,
    exit `0`. Longest body: 492.
  - Verify:

    ```
    python3 - <<'PY'
    import re,sys
    SPEC='openspec/specs/plan-authoring-guidance/spec.md'
    DELTA='openspec/changes/condense-plan-authoring-guidance-specs/specs/plan-authoring-guidance/spec.md'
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
        print('%4d %5s %2d %s'%(len(b), lv if lv else '-', s, n[:66]))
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

- [x] 5.2 Prove scenario preservation. Every scenario of the nine rewritten
  requirements must be present with a byte-identical block, line wrapping
  included. The only live scenarios expected to be absent are the 10 inside the four
  untouched requirements, and the task fails if the missing set is anything else or
  if any delta scenario name repeats.
  - Observable result: `live 55 delta 84 preserved 45 altered 0 added 39`, no
    duplicate names, then the ten names of the untouched requirements, exit `0`.
  - Verify:

    ```
    python3 - <<'PY'
    import re,sys
    from collections import Counter
    SPEC='openspec/specs/plan-authoring-guidance/spec.md'
    DELTA='openspec/changes/condense-plan-authoring-guidance-specs/specs/plan-authoring-guidance/spec.md'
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
    print('missing:',miss)
    ok = not alt and not dup and len(add)==39 and len(miss)==10
    print('ok: only the four untouched requirements\' scenarios are absent' if ok else 'BAD')
    sys.exit(0 if ok else 1)
    PY
    ```

- [x] 5.3 Prove the coverage tables are complete and consistent: one row per live
  clause, the per-requirement row counts equal the stated 210 total (165 clauses +
  45 scenarios), and every clause row's locus names a requirement or sentence that
  exists in the delta file.
  - Observable result: nine `req N rows C clauses S scenarios` lines matching
    design's stated counts, then `210 rows 165 clauses 45 scenarios`, then
    `0 loci naming a missing requirement`, exit `0`.
  - Verify:

    ```
    python3 - <<'PY'
    import re,sys
    d=open('openspec/changes/condense-plan-authoring-guidance-specs/design.md').read()
    delta=open('openspec/changes/condense-plan-authoring-guidance-specs/specs/plan-authoring-guidance/spec.md').read()
    names=set(n.strip() for n in re.findall(r'^### Requirement: (.+)$', delta, re.M))
    secs=re.split(r'^### Coverage: ', d, flags=re.M)[1:]
    tot=c=s=0; bad=[]
    for sec in secs:
        head=sec.split('\n',1)[0]
        rows=re.findall(r'^\| (O\d+|S\d+) \|', sec, re.M)
        cl=[r for r in rows if r.startswith('O')]; sc=[r for r in rows if r.startswith('S')]
        tot+=len(rows); c+=len(cl); s+=len(sc)
        print(head[:44],'rows',len(rows),'clauses',len(cl),'scenarios',len(sc))
        for m in re.finditer(r'^\| O\d+ \|.*?\| (?:M s[\d–-]+|A "([^"]+)" s[\d–-]+) \|', sec, re.M):
            if m.group(1) and m.group(1) not in names: bad.append(m.group(1))
    print(tot,'rows',c,'clauses',s,'scenarios')
    print(len(bad),'loci naming a missing requirement')
    sys.exit(1 if (tot,c,s)!=(210,165,45) or bad else 0)
    PY
    ```

- [x] 5.4 Run the modal audit. The question is not whether a total matches but
  whether any live prohibition weakened, and whether any modality moved between
  requirements. Design D6 records the expected reading: nine groups, one recorded
  conversion, four recorded restatements of a governing lead `SHALL`, no
  re-anchoring. The counts are, in order, `SHALL` (including `SHALL NOT`), the
  `SHALL NOT` subset, `MUST` (including `MUST NOT`), the `MUST NOT` subset, and
  `MAY`, counted over whitespace-normalised text so wrapping cannot change a count.
  - Observable result: nine `req N live … delta …` lines whose `SHALL NOT`, `MUST`,
    `MUST NOT` and `MAY` columns are equal except index 10's `MAY`, then
    `total live (72, 14, 0, 0, 1) delta (86, 14, 0, 0, 2)`, then
    `ok: no SHALL NOT, MUST, or MUST NOT moved; SHALL differences are the recorded restatements and one conversion`,
    exit `0`.
  - Verify:

    ```
    python3 - <<'PY'
    import re,sys
    SPEC='openspec/specs/plan-authoring-guidance/spec.md'
    DELTA='openspec/changes/condense-plan-authoring-guidance-specs/specs/plan-authoring-guidance/spec.md'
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
    G=[('The reference defines the plan-authoring contract',["The reference states that authoring produces the orchestrator's direct input","The reference names the required plan section set"]),
    ('The reference documents the manual task marker',['An unmarked manual task in an unattended run is an authoring defect','The manual marker is not described through the retired runtime']),
    ('Repository documentation points plan authoring at the shared reference',['Repository documentation names no retired executable']),
    ('Plan frontmatter declares human gates',['human_gates is distinguished from the retired pause_before gate','An explicit HUMAN_GATES value is a runtime override, not plan data','The /opsx-plan command requires human gates to be considered']),
    ('Authors record advisory sizing and may preauthorize exact split replacements',['A split authorization names a parent, children, dependencies, and exit','Obligation identifiers are text the parent change already carries','The author verifies slugs and preserved boundaries before a split','split_authorizations is model-level plan data with no compiler surface','The /opsx-plan command reports declared split authorizations']),
    ('Sizing observations are advisory and acceptance has a per-node override',['A named surface is a distinct externally observable contract','One cohesive feature is one node and only orthogonal work splits','Plan acceptance defaults to poc and a node may override its tier','The authoring command records the observation but needs no split']),
    ('Change authoring enumerates the acceptance surface before writing',['The enumeration covers five acceptance-surface families','An orthogonal enumeration returns a split proposal','Scenarios and tasks cover only the enumerated surface']),
    ('The reference documents fix while narrowing and no round caps',['A non-shrinking or new blocker stops the cycle','No cap or unchanged-diff rule exists and counts are never gates','The only runaway guard is an elapsed wall-clock deadline','An exceeded deadline stops the run and imposes no cap']),
    ('Plan authoring is self-checked by a read-only structural validator',['The validator requires the documented plan section set','The validator requires exact unique change slugs',"The validator requires each change body's fields once",'The validator requires a resolving, acyclic dependency graph','The validator requires human gate entries to resolve','The validator requires acceptance values within the tier domain','The validator requires an exact split parent and child set',"The validator requires a split entry's keying and dependencies",'The validator requires the obligation partition and aggregate exit','The validator proves only what the plan document makes checkable','Obligation completeness remains an orchestrator and materializer judgment',"The reference states the split proof in the plan's exactness terms",'A validator failure names its offender and exits non-zero','The validator writes nothing and leaves the worktree unchanged','No plan-authoring surface requires a compile'])]
    bad=[]; tl=[0]*5; td=[0]*5
    for i,(main,added) in zip([0,4,5,6,7,8,9,10,12],G):
        lc=cnt(L[main]); dc=cnt(D[main])
        for a in added: dc=tuple(x+y for x,y in zip(dc,cnt(D[a])))
        print(f'req {i} live {lc} delta {dc}')
        if lc[1:4]!=dc[1:4]: bad.append(f'req {i}: SHALL NOT/MUST subset moved {lc} -> {dc}')
        if i!=10 and lc[4]!=dc[4]: bad.append(f'req {i}: MAY moved {lc} -> {dc}')
        tl=[x+y for x,y in zip(tl,lc)]; td=[x+y for x,y in zip(td,dc)]
    print('total live',tuple(tl),'delta',tuple(td))
    print('ok: no SHALL NOT, MUST, or MUST NOT moved; SHALL differences are the recorded restatements and one conversion' if not bad else 'BAD: '+'; '.join(bad))
    sys.exit(1 if bad else 0)
    PY
    ```

- [x] 5.5 Prove that every ADDED requirement reads on its own. Batches 3, 4, 6 and
  7 were each flagged for an added body whose antecedent lived only in a sibling;
  the mechanical part of this task is that no added body opens with a bare
  demonstrative or a bare "It" and that each names its own subject in its first
  clause. The printed first clauses are for the reviewer's read, because "readable
  alone" is a judgment, not a regex.
  - Observable result: thirty-nine rows, then
    `ok: every ADDED body names its own subject`, exit `0`. The one body that opens
    with a definite description rather than a named surface is
    `Completeness of the obligation map, …`, which names its own subject
    (`Completeness of the obligation map`) rather than a sibling's.
  - Verify:

    ```
    python3 - <<'PY'
    import re,sys
    DELTA='openspec/changes/condense-plan-authoring-guidance-specs/specs/plan-authoring-guidance/spec.md'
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
    print(n,'added requirements')
    print('ok: every ADDED body names its own subject' if not bad else 'BAD: '+'; '.join(bad))
    sys.exit(1 if bad else 0)
    PY
    ```

- [x] 5.6 Run the obligation-token loops, one per rewritten requirement. Each loop
  samples the original clauses: it asserts that a distinctive phrase from each
  clause group survives somewhere in the delta file, so a silently dropped path,
  field, count, or prohibition fails mechanically instead of surviving to review. It
  is a sample, not a complete clause inventory: a clause group with no token, and
  any token phrased differently in the rewrite, is covered by the matching
  coverage-table row and by the reviewer's clause-by-clause read (design D3), which
  is the authority. 120 tokens: 9 + 9 + 7 + 10 + 16 + 14 + 15 + 15 + 25.
  - Observable result: no `LOST[...]` lines, then `120 tokens ok`, exit `0`.
  - Verify:

    ```
    S=openspec/changes/condense-plan-authoring-guidance-specs/specs/plan-authoring-guidance/spec.md
    t() { for x in "$@"; do tr '\n' ' ' < "$S" | tr -s ' ' | grep -qF -- "$x" || echo "LOST: $x"; done; }
    t 'client-neutral reference' 'required plan frontmatter' 'change-body field ordering' 'closing sections' 'three supported dependency forms' 'direct input to the model-level' 'no compile step, compiled manifest, or TOML artifact' '`## Capability Ownership`' 'capability disposition table inside it SHALL be optional'
    t '`(manual)` task marker' 'side-effecting live-runtime' 'operator follow-up in the proposal or design' 'covered by automated tests' 'unchecked automatable task fails the run before archive' 'authoring defect' 'deterministic `opsx-plan` run' 'model-level `opsx-orchestrator` route' '`task-completeness-gates`'
    t '`core/plan-authoring.md`' 'rather than restating the authoring convention or omitting the authoring path' 'model-level `opsx-orchestrator` route' 'per-change propose, apply, archive, and verify work to upstream OpenSpec' 'controller-owned per-change workflow' '`opsx-plan`, `opsx-run`, and `opsx-watch-plan`' 'corrected or deleted rather than left as a supported instruction'
    t '`human_gates` frontmatter field' 'exact change slugs declared in the same plan' 'operator-gated for a model-level plan run' 'without new operator authority' 'compiled-manifest gate placed through `## Suggested Manual Gates`' 'adds no TOML manifest key' 'absent or empty field' 'not a silently ignored entry' '`HUMAN_GATES` invocation value' '`### Change:` headings'
    t 'advisory sizing observation' 'blocking gate or a mandatory split trigger' 'one cohesive feature SHALL be one node by default' 'genuinely orthogonal capabilities or independent deploy/rollback units' '`split_authorizations` frontmatter list' 'two or more exact child slugs' "each child's dependencies" 'aggregate exit proving the parent' 'donor-path rehome map' '`**Scope:**` or `**Success parameters:**`' 'collide with active or archived changes' 'acceptance tier, gates, and human boundary' 'model-level plan data' 'no compiled-manifest key' 'conditional prose or conditional DAG nodes' 'only the chosen nodes'
    t 'advisory sizing observations' 'about three named surfaces' 'twelve tasks' 'one thousand changed production lines' 'excluding tests, fixtures, and docs' 'distinct externally observable contract' 'API endpoint group, a CLI command group, a page/UI route' 'freshness or persistence contract, an error taxonomy, or a cache layer' 'counts as both' 'SHALL NOT block authoring' 'Plan acceptance SHALL default to `poc`' 'applies to that node only' 'SHALL NOT lower a mandatory gate' 'complete without a split'
    t 'exactly one concern per change' 'acceptance surface the change' 'error class, envelope, and terminal state' 'missing, invalid, valid, disabled, aliased, duplicate, unauthorized' 'key composition, collision behavior' 'single-flight' 'stale-while-revalidate' 'no-write and no-subprocess rules' 'parity pair of surfaces that must agree' 'authentication, authorization, tenant' 'release-grade hardening' 'speculative cases the plan has not accepted' 'candidate child slugs and the surface each child would own' 'SHALL NOT author unrelated capabilities' 'new slice or an explicit accepted change to the plan'
    t 'fix only blocking `introduced_by_diff` findings' 'proper subset of the previous set with named closure evidence' 'empty set archives' 'downgraded blocker' 'residual, evidence, and operator options' 'MAY explicitly authorize more fix rounds' '`cap_override`' 'unchanged-diff rule' 'corrective-budget inheritance' 'elapsed wall-clock deadline' '`BUDGET` invocation value' 'excluding human-wait duration' 'per-change timer' 'never imposes a round or dispatch cap' 'six-dispatch / two-cycle clean-node profile'
    t 'read-only structural validator' '`opsx-validate <plan-path>`' '`scripts/opsx-validate <plan-path>`' '`## Phase N:` section containing at least one `### Change:` block' 'kebab-case change slug' '`**Out of scope:**`' '`Phase N` dependency reference' 'no cycle, including a change that depends on itself' '`human_gates` entry' '`poc`/`phase`/`release` domain' 'an absent `acceptance` field resolving to `poc`' 'no child reused across entries' 'no child to depend on the parent' 'kept by at least one child' 'no child list empty' 'comment-only value counts as empty' 'marks no obligation spans' 'necessary and not sufficient for split authority' 'traceable to the parent' 'naming the offending slug' 'usage error with a non-zero exit distinct from a validation failure' 'spawn no process' 'Python standard library' 'leave the repository worktree unchanged' 'compile adapter'
    echo "120 tokens ok"
    ```

    Any `LOST:` line is a blocking finding against the task it belongs to.

## 6. Change gate

- [x] 6.1 Validate this change strictly.
  - Observable result: the change is valid under 2.3.0 strict mode, with no
    requirement-length warning attributable to it.
  - Verify: `openspec validate condense-plan-authoring-guidance-specs --strict`
    exits `0` and prints
    `Change 'condense-plan-authoring-guidance-specs' is valid`.

- [x] 6.2 Report the delta count and its split.
  - Observable result: `deltaCount 48`, then two `(capability, operation)` entries —
    `plan-authoring-guidance` ADDED 39 and MODIFIED 9 — nine rewritten
    requirements, thirty-nine split-off behaviours, and no `REMOVED` or `RENAMED`
    delta.
  - Verify:
    `openspec show condense-plan-authoring-guidance-specs --json --deltas-only | python3 -c "import json,sys; from collections import Counter; d=json.load(sys.stdin); c=Counter((x.get('capability') or x.get('spec'), x['operation']) for x in d['deltas']); print('deltaCount', d['deltaCount']); print(dict(c))"`
    prints `deltaCount 48` and the two counts.

## 7. Repository gates

- [x] 7.1 Run the Python suite. A prose-only change must not move it, and no test
  may reference this capability's requirement text.
  - Observable result: `OK`, exit `0`, the same result recorded at `234b6b7`, this
    change's parent commit, because nothing executable moved.
  - Verify: `python3 -m unittest discover -t . -s tests` exits `0`; and
    `grep -rl 'plan-authoring-guidance' tests/ | wc -l` prints `0` if no test names
    this capability, or names the files so their result can be reported rather than
    assumed.

- [x] 7.2 Check the generated phase agents for drift. This change names
  `core/plan-authoring.md` and the validator in prose only and edits neither, so
  `--check` is the proof that no canonical body, template, or committed output
  moved.
  - Observable result: `ok: 8 generated file(s) up to date`, exit `0`, and no file
    modified in `git status --porcelain -uall -- core/phase-agents adapters scripts`.
  - Verify: `python3 scripts/generate-phase-agents.py --check` exits `0`; and
    `git status --porcelain -uall -- core/phase-agents adapters scripts | wc -l`
    prints `0`.

- [x] 7.3 Record the pre-archive corpus reading and prove this batch touched no
  `openspec/specs/` file and no plan. The nine over-length live bodies cannot shrink
  until the delta merges, so the pre-archive reading must be unchanged.
  - Observable result: the corpus still reports **46** requirement-length findings
    across 4 capabilities with **1** placeholder and `26 passed / 4 failed` out of
    30 items; `plan-authoring-guidance` still reports its own 9; and
    `git status --porcelain -uall -- openspec/specs openspec/plans` prints nothing.
  - Verify:
    `openspec validate --all --strict --json | python3 -c "import json,sys; from collections import Counter; d=json.load(sys.stdin); L=[i for it in d['items'] for i in it['issues'] if 'very long' in i['message']]; P=[i for it in d['items'] for i in it['issues'] if 'placeholder' in i['message']]; c=Counter(it['id'] for it in d['items'] for i in it['issues'] if 'very long' in i['message']); print(len(L), len(P), len(c)); print(d['summary']['totals'])"`
    prints `46 1 4` and `{'items': 30, 'passed': 26, 'failed': 4}`; and
    `openspec validate plan-authoring-guidance --type spec --json | python3 -c "import json,sys; d=json.load(sys.stdin); print(len([i for i in d['items'][0]['issues'] if 'very long' in i['message']]))"`
    prints `9`; and
    `git status --porcelain -uall -- openspec/specs openspec/plans | wc -l` prints
    `0`.

## 8. Delivery scope

- [x] 8.1 Confirm the authored set and the untouched surfaces. Authoring adds only
  `openspec/changes/condense-plan-authoring-guidance-specs/**` (`.openspec.yaml`,
  `proposal.md`, `design.md`, `tasks.md`, and one
  `specs/plan-authoring-guidance/spec.md` file). There is **no**
  `openspec/specs/` edit in this batch: unlike batches 1, 5 and 7, this capability
  has no placeholder `Purpose`. Implementation adds the rewritten spec through
  `openspec archive`. Nothing under `lib/`, `scripts/`, `tests/`, `adapters/`,
  `install.sh`, `core/`, `openspec/plans/`, `openspec/changes/archive/`, or any
  other capability may change. The only other entries are the pre-existing
  user-owned untracked `.opsx-controller/` and the five files under
  `openspec/changes/adopt-openspec-2-compatibility/`, which this change does not
  touch. The archive run will print
  `Proposal warnings in proposal.md (non-blocking): ⚠ Consider splitting changes with more than 10 deltas`
  because this batch carries 48 deltas; design D5 records that advisory as accepted
  for the series and it is not a finding.
  - Observable result: the change cannot have altered the behaviour it documents,
    the authored set is exactly this change's five files, and nothing is staged.
  - Verify:
    `git status --porcelain -uall -- openspec/specs openspec/plans openspec/changes/archive lib scripts tests adapters install.sh core`
    prints nothing;
    `git status --porcelain -uall -- openspec/changes/condense-plan-authoring-guidance-specs | wc -l`
    prints `5`; and `git diff --cached --name-only` prints nothing.

## 9. Post-archive — archiver-owned, stays open

- [x] 9.1 _Left open: post-archive item, owned by the archiver; the nine
  over-length live bodies cannot shrink until the delta merges._ After archive,
  prove the capability validates strictly and that the corpus lost exactly this
  batch's findings.
  - Observable result: `openspec validate plan-authoring-guidance --type spec
    --strict` exits `0` printing
    `Specification 'plan-authoring-guidance' is valid`, clearing all **9**
    requirement-length findings (`9` → `0`); the capability's requirement count is
    **52** (13 − 9 replaced + 9 MODIFIED + 39 ADDED); and the corpus JSON reports
    **37** requirement-length findings across **3** capabilities
    (`plan-handoff-gate` 18, `plan-run-observability` 9,
    `reviewer-corrective-handoff` 10) with **1** placeholder finding, and totals of
    `26 passed, 3 failed (29 items)` — 30 items before archive includes this
    change's own passing directory, which leaves the item set on archive.
  - Verify:
    `openspec validate plan-authoring-guidance --type spec --strict` exits `0`;
    and
    `openspec validate --all --strict --json | python3 -c "import json,sys; from collections import Counter; d=json.load(sys.stdin); L=[i for it in d['items'] for i in it['issues'] if 'very long' in i['message']]; P=[i for it in d['items'] for i in it['issues'] if 'placeholder' in i['message']]; c=Counter(it['id'] for it in d['items'] for i in it['issues'] if 'very long' in i['message']); print(len(L), len(P), len(c), dict(c)); print(d['summary']['totals'])"`
    prints `37 1 3 {...}` with the three capabilities above and totals
    `{'items': 29, 'passed': 26, 'failed': 3}`; and
    `python3 -c "print(len([1 for l in open('openspec/specs/plan-authoring-guidance/spec.md') if l.startswith('### Requirement: ')]))"`
    prints `52`.
  - Evidence (archiver, post-archive): `Specification 'plan-authoring-guidance' is
    valid`, exit `0`; corpus `37 1 3` with the three capabilities named; the
    capability spec file is the only `openspec/specs/` path in the archive commit,
    and the archive commit stages this change's directory deletion with it
    (`archive-commit-hygiene`'s *The dated archive directory is staged and committed
    with the archive commit*).
  - Observed (archiver run, post-archive): capability exit `0`,
    `26 passed, 3 failed (29 items)`, corpus `37 1 3` (`18`/`9`/`10`), **52**
    requirements, **94** scenarios, max body **492**. This change's directory was
    untracked (`git ls-files` printed nothing), so there was no deletion to stage;
    the commit was the merged `openspec/specs/plan-authoring-guidance/spec.md` plus
    the five files under the dated archive directory.
