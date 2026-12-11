# Tasks: condense-phase-agent-generation-specs

This is batch 7 of 12 (design D4). The delta file is authored with the change, so
the work here is to prove it and to land it: tasks 1–8 are conductor-implementable
and are proved from repository content, and task 9 is the post-archive item owned
by the archiver. Every box starts unchecked: authoring writes the artifacts, a
later stage implements and proves them.

Nothing in tasks 1–8 may change a requirement's meaning. A rewrite that fails the
obligation audit is replaced by a further split, never by an argument (design D3).

## 1. Baseline record

- [x] 1.1 Record the corpus baseline and the capability's own baseline, so the
  post-archive check in 9.1 has a before value. At `4c58158`, before this change's
  directory existed, the corpus reading was **52** requirement-length findings
  across **5** capabilities, **2** placeholder-`Purpose` findings, `24 passed` and
  `5 failed` out of 29 items. This capability contributes **6** of the 52 — at
  `requirements[0]`, `[1]`, `[2]`, `[4]`, `[5]`, `[6]` (live bodies
  `719 1359 949 855 1415 1981`) — and one placeholder Purpose. The under-limit
  requirement is index 3 (328 characters, two scenarios) and is not rewritten.
  - Observable result: the counts and the six over-length indices are on record
    before any spec text moves, so a later reader can tell a corpus that shrank
    from a corpus that was never red.
  - Verify:
    `openspec validate --all --strict --json | python3 -c "import json,sys; d=json.load(sys.stdin); L=[i for it in d['items'] for i in it['issues'] if 'very long' in i['message']]; P=[i for it in d['items'] for i in it['issues'] if 'placeholder' in i['message']]; print(len(L), len(P), d['summary']['totals']['passed'], d['summary']['totals']['failed'], len(d['items']))"`
    printed `52 2 24 5 29` at authoring time, and
    `openspec validate phase-agent-generation --type spec --json | python3 -c "import json,sys; d=json.load(sys.stdin); print([i['path'] for i in d['items'][0]['issues'] if 'very long' in i['message']], len([i for i in d['items'][0]['issues'] if 'placeholder' in i['message']]))"`
    prints `['requirements[0]', 'requirements[1]', 'requirements[2]', 'requirements[4]', 'requirements[5]', 'requirements[6]'] 1`.
    After the `Purpose` edit of task 4.1 the corpus command reads `52 1 25 5 30`
    — same length findings, one fewer placeholder, this change's own directory
    added to the item set and passing.

## 2. MODIFIED requirement bodies — one delta each

Each task proves one rewritten body: at most 500 characters under the validator's
own extraction, strictly shorter than the live body it replaces, all of its
existing scenarios kept byte-identically, and every clause it keeps placed as the
design's coverage table says.

- [x] 2.1 `One canonical instruction body per phase`: the one-authored-body rule
  with its three canonical paths and its five content classes stays in prose; the
  prohibition on independently authored adapter/plugin files and the propagation
  duty move to one ADDED requirement (3.1). Body 432 characters against the live
  719.
  - Observable result: one 432-character body naming
    `core/phase-agents/implementer.md`, `core/phase-agents/reviewer.md` and
    `core/phase-agents/archiver.md`, all five content classes, with both existing
    scenarios kept.
  - Verify: task 5.1's line reads `432 719 2`, task 5.2 reports no alteration for
    this requirement, and task 5.3 prints no `LOST:` line.
- [x] 2.2 `Adapter templates carry only client-specific surface`: what a template
  provides with its single placeholder, and the rule that client-specific surface
  appears only in its distribution's template, stay in prose; role rendering,
  per-client metadata preservation, and installed-name stability move to three
  ADDED requirements (3.2). Body 410 characters against the live 1359.
  - Observable result: one 410-character body naming client metadata, wrapper
    format, client-specific step text, the single placeholder, the four kinds of
    client-specific surface, and the canonical-body prohibition, with all three
    existing scenarios kept.
  - Verify: task 5.1's line reads `410 1359 3`, task 5.2 reports no alteration,
    and task 5.3 prints no `LOST:` line.
- [x] 2.3 `Deterministic generation with generated-file markers`: the stdlib
  generator, its determinism, and the generated-file header stay in prose; the
  declared per-distribution output set and its exclusions move to one ADDED
  requirement (3.3). Body 436 characters against the live 949.
  - Observable result: one 436-character body naming
    `scripts/generate-phase-agents.py`, byte-identical regeneration, no
    timestamps, stable ordering, and the header naming generator and canonical
    source, with all three existing scenarios kept.
  - Verify: task 5.1's line reads `436 949 3`, task 5.2 reports no alteration,
    and task 5.3 prints no `LOST:` line.
- [x] 2.4 `Authored and generated files are documented`: which files are authored,
  which are generated, the regeneration command, and the documented surface stay
  in prose; the native-role provenance statement and the command-surface
  prohibition move to two ADDED requirements (3.4). Body 298 characters against
  the live 855.
  - Observable result: one 298-character body naming authored sources, generated
    outputs, the regeneration command, twenty-four outputs and twenty-one
    `agent-templates/` wrappers, with both existing scenarios kept.
  - Verify: task 5.1's line reads `298 855 2`, task 5.2 reports no alteration,
    and task 5.3 prints no `LOST:` line.
- [x] 2.5 `Native role bodies have one authored source and preserve their content`:
  the one-authored-body rule with its six named bodies, generator rendering and
  the hand-edit prohibition stay in prose; content preservation with its scope
  limitation and the reviewer/review distinction move to two ADDED requirements
  (3.5). Body 481 characters against the live 1415.
  - Observable result: one 481-character body naming all six role files under
    `core/phase-agents/`, the frontmatter move,
    `scripts/generate-phase-agents.py`, and the hand-edit prohibition, with both
    existing scenarios kept.
  - Verify: task 5.1's line reads `481 1415 2`, task 5.2 reports no alteration,
    and task 5.3 prints no `LOST:` line.
- [x] 2.6 `Installed generated artifacts are the eight native agents`: the OpenCode
  installation of the eight named native agents and its supervised/retired-agent
  prohibition stay in prose; the non-OpenCode prohibitions, the exact
  OpenCode-only output set, the eight-to-eight render and drift check, and the
  skill allow-list move to four ADDED requirements (3.6). Body 439 characters
  against the live 1981.
  - Observable result: one 439-character body naming all eight `opsx-*` agent
    files, the `core/phase-agents/` source, the four supervised files and the
    retired per-change conductor agent, with all five existing scenarios kept.
  - Verify: task 5.1's line reads `439 1981 5`, task 5.2 reports no alteration,
    and task 5.3 prints no `LOST:` line.

## 3. Split-off behaviours — ADDED requirements

Each task proves the ADDED blocks split out of one requirement: every added body
states one behaviour, stays under 500 characters, keeps `SHALL`/`MUST`, carries
exactly one new scenario, and names its own subject (task 5.5). No compound
obligation ("X only when C") may be fragmented across them, and no added body may
lean on an antecedent that lives only in a sibling requirement.

- [x] 3.1 `One canonical instruction body per phase` — one added:
  `Adapter and plugin instruction files are generated from the canonical body`
  (270), carrying the no-independent-authoring prohibition and the
  edit-only-the-canonical-body propagation duty.
  - Observable result: one behaviour, one requirement, one new scenario, and both
    `SHALL NOT be authored independently` and `SHALL receive the change through
    generation` still stated.
  - Verify: task 5.1's line reads `270 - 1`; task 5.3 prints no `LOST:` line
    for `SHALL NOT be authored independently`.
- [x] 3.2 `Adapter templates carry only client-specific surface` — three added:
  `Role rendering is scoped to each distribution's templates` (326), carrying
  render-only-templated-roles, the five-family/OpenCode split, and the
  no-template-for-an-unrendered-role rule; `Templates preserve each client's
  metadata and wrapper format` (316), carrying the four client metadata sets;
  `Rendered artifacts keep their installed file name and destination` (304),
  carrying installed-name stability, the cross-reference, and the
  neither-adds-nor-removes limitation.
  - Observable result: three behaviours, three requirements, three new scenarios,
    and every metadata key still named: `{env:OPSX_*_MODEL}`,
    `{env:OPSX_*_VARIANT}`, `tools`, `model: inherit`, `effort`, `sandbox_mode`,
    `model_reasoning_effort`, `developer_instructions`.
  - Verify: task 5.1's lines read `326 - 1`, `316 - 1`, `304 - 1`; task 5.3
    prints no `LOST:` line.
- [x] 3.3 `Deterministic generation with generated-file markers` — one added:
  `The generator's output set is the declared per-distribution role set` (489),
  carrying per-distribution role selection, the twenty-four-output decomposition,
  the command/skill exclusion, and the `/opsx-ship` drift-check exclusion.
  - Observable result: one requirement holding all three output-set sentences and
    one new scenario naming the declared twenty-four.
  - Verify: task 5.1's line reads `489 - 1`; task 5.3 prints no `LOST:` line
    for `twenty-four outputs` or `/opsx-ship`.
- [x] 3.4 `Authored and generated files are documented` — two added:
  `Documentation states that the native roles are generated, not hand-authored`
  (344), carrying all six role names and the three prohibitions; and
  `Documentation names no command or skill surface as generated` (211), carrying
  the three excluded artifacts and the reason.
  - Observable result: two behaviours, two requirements, two new scenarios, and
    all six native role names still stated.
  - Verify: task 5.1's lines read `344 - 1` and `211 - 1`; task 5.3 prints no
    `LOST:` line for `core/commands/` or `command-templates/`.
- [x] 3.5 `Native role bodies have one authored source and preserve their content`
  — two added: `Native role bodies preserve their content and take on no shared
  phase requirements` (492), carrying the scope limitation, the two prohibitions,
  the preservation rule, and the two authorized restatements; and
  `The controller-round reviewer body stays distinct from the native reviewer body`
  (350), carrying both paths, the no-substitution rule, and the own-bodies rule.
  - Observable result: two behaviours, two requirements, two new scenarios, and
    both `orchestrator deny-surface clause` and `plan-authoring lookup clause`
    still stated.
  - Verify: task 5.1's lines read `492 - 1` and `350 - 1`; task 5.3 prints no
    `LOST:` line for `orchestrator.md` or `reviewer.md`.
- [x] 3.6 `Installed generated artifacts are the eight native agents` — four added:
  `No non-OpenCode distribution installs a generated execution agent` (432),
  carrying the general rule and the Claude, Codex, and dsh instances;
  `The generated output set is exactly the OpenCode native role set` (478),
  carrying the three deleted surfaces, `_SPECS`, and the not-rendered rule;
  `Generation renders and checks eight bodies, templates, and outputs` (314),
  carrying the eight-to-eight render, the drift check, and the derived count;
  `The installed orchestrator grants no retired skill` (280), carrying the
  allow-list rule and its two prohibitions.
  - Observable result: four behaviours, four requirements, four new scenarios, and
    `opsx-plan-author`, `.toml`, `_SPECS`, and `skill` allow-list each still
    stated.
  - Verify: task 5.1's lines read `432 - 1`, `478 - 1`, `314 - 1`, `280 - 1`;
    task 5.3 prints no `LOST:` line.

## 4. Placeholder `Purpose` — direct main-spec edit

- [x] 4.1 Replace the `TBD - created by archiving change
  add-phase-agent-generation. Update Purpose after archive.` Purpose in
  `openspec/specs/phase-agent-generation/spec.md` with a 476-character Purpose
  that states what the capability now constrains: one canonical, client-neutral
  body per controller-round phase and per native OpenCode role under
  `core/phase-agents/`, client-specific surface confined to adapter templates, a
  deterministic stdlib generator at `scripts/generate-phase-agents.py` that
  renders and drift-checks the declared output set, and installers that deploy
  only the generated native agent artifacts. Leave `## Requirements`
  byte-identical: the delta carries the bodies. This is not a delta, because 2.3.0
  reads a delta `## Purpose` only when the capability is created (design D8).
  - Observable result: the capability has a written 476-character Purpose, no
    placeholder warning remains, and `## Requirements` is untouched so the delta
    still applies. The check is deliberately narrow: the capability still exits
    `1` from `--strict` until the six over-length live bodies are replaced at
    archive, and that is expected, not a failure of this task.
  - Verify (pre-archive, placeholder absence only):
    `openspec validate phase-agent-generation --type spec --strict 2>&1 | grep -c 'Purpose section is still a placeholder'`
    prints `0` (that command exits `1` because it matched nothing, which is the
    pass condition here);
    `git diff --numstat -- openspec/specs/phase-agent-generation/spec.md` prints
    `7	1`; and
    `git diff -U0 -- openspec/specs/phase-agent-generation/spec.md` shows the
    seven added lines and the one removed line inside the `## Purpose` hunk
    (`@@ -4 +4,7 @@`), with no hunk touching `## Requirements`. The full strict pass
    for the capability is task 9.1, after archive.

## 5. Delta hygiene — length, shape, scenario preservation, obligation tokens, modals, readability

- [x] 5.1 Run the length and shape gate over the delta file. It prints one line
  per requirement — `delta-length live-length scenario-count name` — and fails on
  any body over 500 characters, any MODIFIED body not strictly shorter than the
  live body it replaces, any requirement without `SHALL`/`MUST`, and any
  requirement without a scenario. The length check is required because `openspec
  validate <slug> --strict` does not report an over-long MODIFIED replacement that
  is shorter than the current body (design, Context).
  - Observable result: the 19 lines quoted in tasks 2.1–2.6 and 3.1–3.6, then
    `19 delta requirements`, `bodies 19 max 492 sum 7102`, `bodies containing a
    fenced block: 0`, and `ok: every body <=500 chars, MODIFIED bodies shorter
    than live, each has SHALL/MUST and a scenario`, exit `0`. Longest body: 492.
  - Verify:

    ```
    python3 - <<'PY'
    import re,sys
    SPEC='openspec/specs/phase-agent-generation/spec.md'
    DELTA='openspec/changes/condense-phase-agent-generation-specs/specs/phase-agent-generation/spec.md'
    def reqs(t):
        out=[]
        for p in re.split(r'^### Requirement: ', t, flags=re.M)[1:]:
            name,rest=p.split('\n',1)
            body=re.split(r'^#{1,6}\s', rest, flags=re.M)[0]
            text='\n'.join(l.strip() for l in body.split('\n') if l.strip() and not re.match(r'^\*\*[^*]+\*\*:', l.strip()))
            scens=len(re.findall(r'^#### Scenario: ', rest, re.M))
            out.append((name.strip(),text,scens))
        return out
    live_of={n:b for n,b,_ in reqs(open(SPEC).read())}
    D=reqs(open(DELTA).read()); bad=[]
    for name,b,scens in D:
        ln=live_of.get(name)
        print('%4d %5s %2d %s' % (len(b), len(ln) if ln else '-', scens, name[:66]))
        if len(b)>500: bad.append(f'{name}: {len(b)} chars')
        if ln and len(b)>=len(ln): bad.append(f'{name}: not shorter than live {len(ln)}')
        if not re.search(r'\b(SHALL|MUST)\b', b): bad.append(f'{name}: no SHALL/MUST')
        if not scens: bad.append(f'{name}: no scenario')
    lens=[len(b) for _,b,_ in D]
    print('19 delta requirements')
    print('bodies',len(D),'max',max(lens),'sum',sum(lens))
    print('bodies containing a fenced block:',sum(1 for _,b,_ in D if '```' in b))
    print('BAD: '+'; '.join(bad) if bad else 'ok: every body <=500 chars, MODIFIED bodies shorter than live, each has SHALL/MUST and a scenario')
    sys.exit(1 if bad else 0)
    PY
    ```

- [x] 5.2 Prove scenario preservation. Every scenario of the six rewritten
  requirements must be present with a byte-identical body, line wrapping
  included. The only live scenarios expected to be absent are the 2 inside the
  untouched requirement 3, and the task fails if the missing set is anything else.
  - Observable result: `live 19 delta 30 preserved 17 altered 0 added 13`, then
    the two names of the untouched requirement's scenarios, exit `0`.
  - Verify:

    ```
    python3 - <<'PY'
    import re,sys
    SPEC='openspec/specs/phase-agent-generation/spec.md'
    DELTA='openspec/changes/condense-phase-agent-generation-specs/specs/phase-agent-generation/spec.md'
    def reqs(t):
        out={}
        for p in re.split(r'^### Requirement: ', t, flags=re.M)[1:]:
            name,rest=p.split('\n',1)
            out[name.strip()]=re.findall(r'^#### Scenario: .*?(?=^#{1,6}\s|\Z)', rest, flags=re.M|re.S)
        return out
    def S(t):
        d={}
        for m in re.finditer(r'^#### Scenario: .*?(?=^#{1,6}\s|\Z)', t, flags=re.M|re.S):
            blk=m.group(0).rstrip('\n')
            d[blk.split('\n',1)[0][len('#### Scenario: '):].strip()]=blk
        return d
    L=reqs(open(SPEC).read()); DD=reqs(open(DELTA).read())
    LS=S(open(SPEC).read()); DS=S(open(DELTA).read())
    mod={n for n in DD if n in L}
    expected_missing=set()
    for n,scens in L.items():
        if n not in mod:
            for blk in scens:
                expected_missing.add(blk.rstrip('\n').split('\n',1)[0][len('#### Scenario: '):].strip())
    miss=[k for k in LS if k not in DS]
    alt=[k for k in DS if k in LS and DS[k]!=LS[k]]
    add=[k for k in DS if k not in LS]
    print('live',len(LS),'delta',len(DS),'preserved',len([k for k in DS if k in LS]),'altered',len(alt),'added',len(add))
    print('missing:',miss)
    ok = not alt and set(miss)==expected_missing and len(add)==len([n for n in DD if n not in L])
    print('ok: only the untouched requirement\'s scenarios are absent' if ok else 'BAD')
    sys.exit(0 if ok else 1)
    PY
    ```

- [x] 5.3 Run the obligation-token loops, one per rewritten requirement. Each loop
  samples the original clauses: it asserts that a distinctive phrase from each
  clause **group** survives somewhere in the delta file, so a silently dropped
  path, count, command, or prohibition fails mechanically instead of surviving to
  review. It is a sample, not a complete clause inventory: a clause group with no
  token, and any token phrased differently in the rewrite, is covered by the
  matching coverage-table row and by the reviewer's clause-by-clause read (design
  D3 steps 2–3), which is the authority. 108 tokens: 12 + 23 + 13 + 13 + 18 + 29.
  - Observable result: no `LOST[...]` lines, then `tokens ok`, exit `0`.
  - Verify:

    ```
    S=openspec/changes/condense-phase-agent-generation-specs/specs/phase-agent-generation/spec.md
    t() { for x in "$@"; do tr '\n' ' ' < "$S" | tr -s ' ' | grep -qF -- "$x" || echo "LOST: $x"; done; }
    t 'exactly one authored, client-neutral instruction body per controller-round phase' 'core/phase-agents/implementer.md' 'core/phase-agents/reviewer.md' 'core/phase-agents/archiver.md' 'shared workflow' 'evidence-based completion and accepted deferral policy' 'manual-task rule' 'phase classification rules' 'machine-readable final-response contract' 'SHALL NOT be authored independently' 'SHALL require editing only the canonical body' 'SHALL receive the change through generation'
    t 'client metadata, wrapper format, and client-specific step text' 'single placeholder' 'render only the roles it provides templates for' 'five non-OpenCode template families' 'three controller-round phases' 'six native roles' 'SHALL NOT be required to provide a template' 'OpenCode frontmatter' 'permissions' '{env:OPSX_*_MODEL}' '{env:OPSX_*_VARIANT}' '`tools`' '`model: inherit`' '`effort`' '`sandbox_mode`' '`model_reasoning_effort`' '`developer_instructions`' 'dsh preamble with no frontmatter' 'installed file name and destination SHALL remain unchanged' 'installed generated-artifact requirement' 'neither adds nor removes an installed file' 'lookup path, tool identifier, agent file reference, or project-guidance filename' 'SHALL NOT appear in a canonical body'
    t 'stdlib generator' 'scripts/generate-phase-agents.py' 'byte-identical outputs' 'no timestamps' 'stable ordering' 'select the role set per distribution' 'twenty-four outputs' 'six distributions times three controller-round phases' 'six OpenCode-only native roles' 'slash-command, skill, or other surface family' '/opsx-ship' 'header naming the generator and the canonical source' 'generated rather than hand-edited'
    t 'authored canonical sources' 'generated outputs' 'command that regenerates them' 'twenty-four distributed phase-agent outputs' 'twenty-one `agent-templates/` wrappers' 'native conductor, change-author, reviewer, auditor, hygiene, and split-materializer' 'SHALL NOT describe those roles as hand-authored' 'port them to a canonical source' 'edit an adapter agent file directly' 'command-surface family' 'core/commands/' 'command-templates/' 'because the generator renders none'
    t 'per native OpenCode role' 'orchestrator.md' 'change-writer.md' 'review.md' 'integration-auditor.md' 'repo-hygiene.md' 'split-materializer.md' 'moved below its frontmatter' 'SHALL NOT be authored or edited by hand' 'records a source location and a generated inventory only' 'SHALL NOT add behavioral instruction' 'SHALL NOT impose the shared workflow' 'orchestrator deny-surface clause' 'plan-authoring` lookup clause' 'core/phase-agents/reviewer.md' 'SHALL be distinct from `core/phase-agents/review.md' 'Neither body SHALL be substituted' 'render them from their own bodies'
    t 'distribution SHALL install an execution agent other than the OpenCode native roles' 'eight native agent files' 'opsx-orchestrator' 'opsx-change-writer' 'opsx-review' 'opsx-integration-auditor' 'opsx-repo-hygiene' 'opsx-split-materializer' 'opsx-implementer' 'opsx-archiver' 'four supervised agent files' 'retired per-change conductor agent' 'opsx-plan-author' '`.toml`' 'committed plugin bundle SHALL carry no agent copy' 'dsh adapter SHALL install no' 'exactly the OpenCode native role set' 'controller-round reviewer body' 'controller-round distribution template' 'plugin execution-agent distribution' '_SPECS' 'not be rendered at all' 'eight canonical bodies through eight templates to eight committed outputs' 'report those eight outputs as up to date' 'derived from the declared distribution and role set' '`skill` allow-list' 'deny every skill by default' 'names no permission' 'add no new skill permission'
    echo "tokens ok"
    ```

    Any `LOST:` line is a blocking finding against the task it belongs to.

- [x] 5.4 Run the modal audit. The question is not whether a total matches but
  whether any live prohibition weakened, and whether any modality moved between
  requirements. Design D6 records the expected reading: each rewritten
  requirement's delta must reproduce that requirement's live modal profile, and
  the untouched requirement keeps its own. The counts are, in order, `SHALL`
  (including `SHALL NOT`), the `SHALL NOT` subset, `MUST` (including `MUST NOT`),
  the `MUST NOT` subset, and `MAY`, counted over whitespace-normalised text so
  wrapping cannot change a count.
  - Observable result: six `req N live rewritten (…) delta (…)` lines all equal,
    then `ok: every rewritten requirement's delta reproduces its live modal
    profile`, exit `0`. Total: live `(55, 10, 0, 0, 0)` and delta
    `(55, 10, 0, 0, 0)`. No conversion is recorded (design D6), so the live and
    delta `SHALL NOT` profiles must be equal rather than adjusted.
  - Verify:

    ```
    python3 - <<'PY'
    import re,sys
    SPEC='openspec/specs/phase-agent-generation/spec.md'
    DELTA='openspec/changes/condense-phase-agent-generation-specs/specs/phase-agent-generation/spec.md'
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
    groups=[['One canonical instruction body per phase',['Adapter and plugin instruction files are generated from the canonical body']],
     ['Adapter templates carry only client-specific surface',["Role rendering is scoped to each distribution's templates","Templates preserve each client's metadata and wrapper format",'Rendered artifacts keep their installed file name and destination']],
     ['Deterministic generation with generated-file markers',["The generator's output set is the declared per-distribution role set"]],
     ['Authored and generated files are documented',['Documentation states that the native roles are generated, not hand-authored','Documentation names no command or skill surface as generated']],
     ['Native role bodies have one authored source and preserve their content',['Native role bodies preserve their content and take on no shared phase requirements','The controller-round reviewer body stays distinct from the native reviewer body']],
     ['Installed generated artifacts are the eight native agents',['No non-OpenCode distribution installs a generated execution agent','The generated output set is exactly the OpenCode native role set','Generation renders and checks eight bodies, templates, and outputs','The installed orchestrator grants no retired skill']]]
    bad=[]; tot_l=[0]*5; tot_d=[0]*5
    for i,(main,added) in zip([0,1,2,4,5,6],groups):
        lc=cnt(L[main]); dc=(0,0,0,0,0)
        for n in [main]+added: dc=tuple(x+y for x,y in zip(dc,cnt(D[n])))
        print(f'req {i} live rewritten {lc} delta {dc}')
        if lc!=dc: bad.append(f'req {i}: delta {dc} != live {lc}')
        tot_l=[x+y for x,y in zip(tot_l,lc)]; tot_d=[x+y for x,y in zip(tot_d,dc)]
    print('total live',tuple(tot_l),'delta',tuple(tot_d))
    print('ok: every rewritten requirement\'s delta reproduces its live modal profile' if not bad else 'BAD: '+'; '.join(bad))
    sys.exit(1 if bad else 0)
    PY
    ```

- [x] 5.5 Prove that every ADDED requirement reads on its own. Batches 3, 4 and 6
  were each flagged for an added body whose antecedent lived only in a sibling;
  the mechanical part of this task is that no added body opens with a bare
  demonstrative and that each names its own subject in its first sentence. The
  printed first sentences are for the reviewer's read, because "readable alone" is
  a judgment, not a regex.
  - Observable result: thirteen rows, then
    `ok: every ADDED body opens with its own named subject`, exit `0`. The one
    self-referential opening is `Native role bodies preserve their content …`'s
    `This requirement records a source location and a generated inventory only`,
    which points at itself rather than at a sibling and imposes the scope
    limitation the live text states.
  - Verify:

    ```
    python3 - <<'PY'
    import re,sys
    DELTA='openspec/changes/condense-phase-agent-generation-specs/specs/phase-agent-generation/spec.md'
    part=open(DELTA).read().split('## ADDED Requirements',1)[1]
    pronouns=re.compile(r'^(These|Those|They|Both|It|That|Such|The above)\b')
    subject=re.compile(r'(requirement|distribution|generator|documentation|adapter|template|artifact|role|installer|body|output|OpenCode|Claude|Codex|dsh|reviewer|`)')
    bad=[]; n=0
    for p in re.split(r'^### Requirement: ', part, flags=re.M)[1:]:
        name,rest=p.split('\n',1); name=name.strip(); n+=1
        body=re.split(r'^#{1,6}\s', rest, flags=re.M)[0]
        text=re.sub(r'\s+',' ',' '.join(l.strip() for l in body.split('\n') if l.strip() and not re.match(r'^\*\*[^*]+\*\*:', l.strip())))
        first=text.split('. ')[0]
        print(f'  {name[:52]:54s} | {first[:70]}')
        if pronouns.match(text): bad.append(f'{name}: opens with a demonstrative')
        if not subject.search(first): bad.append(f'{name}: first sentence names no subject')
    print(n,'added requirements')
    print('ok: every ADDED body opens with its own named subject' if not bad else 'BAD: '+'; '.join(bad))
    sys.exit(1 if bad else 0)
    PY
    ```

## 6. Change gate

- [x] 6.1 Validate this change strictly.
  - Observable result: the change is valid under 2.3.0 strict mode, with no
    requirement-length warning attributable to it.
  - Verify: `openspec validate condense-phase-agent-generation-specs --strict`
    exits `0` and prints
    `Change 'condense-phase-agent-generation-specs' is valid`.
- [x] 6.2 Report the delta count and its split.
  - Observable result: `deltaCount 19`, then two `(capability, operation)` entries —
    `phase-agent-generation` ADDED 13 and MODIFIED 6 — six rewritten requirements,
    thirteen split-off behaviours, and no `REMOVED` or `RENAMED` delta.
  - Verify:
    `openspec show condense-phase-agent-generation-specs --json --deltas-only | python3 -c "import json,sys; from collections import Counter; d=json.load(sys.stdin); c=Counter((x.get('capability') or x.get('spec'), x['operation']) for x in d['deltas']); print('deltaCount', d['deltaCount']); print(dict(c))"`
    prints `deltaCount 19` and the two counts.

## 7. Repository gates

- [x] 7.1 Run the Python suite. A prose-only change must not move it, and no test
  may reference this capability's requirement text.
  - Observable result: `OK`, exit `0`, the same result recorded at `4c58158`, this
    change's parent commit, because nothing executable moved.
  - Verify: `python3 -m unittest discover -t . -s tests` exits `0`; and
    `grep -rl 'phase-agent-generation' tests/ | wc -l` prints `0` if no test names
    this capability, or names the files so their result can be reported rather
    than assumed.
- [x] 7.2 Check the generated phase agents for drift. This change touches the
  capability that governs the generator, so `--check` is the proof that the
  generator, the canonical bodies, the templates, and the committed outputs all
  still agree; `core/phase-agents/orchestrator.md` and
  `scripts/generate-phase-agents.py` are named by rewritten requirements but are
  not edited.
  - Observable result: `ok: 8 generated file(s) up to date`, exit `0`, and no
    canonical body, template, or generated output is modified in
    `git status --porcelain -uall -- core/phase-agents adapters scripts`.
  - Verify: `python3 scripts/generate-phase-agents.py --check` exits `0`; and
    `git status --porcelain -uall -- core/phase-agents adapters scripts | wc -l`
    prints `0`.
- [x] 7.3 Record the pre-archive corpus reading, so the post-archive reading in 9.1
  is comparable and the pre-archive red is attributable.
  - Observable result: the corpus still reports **52** requirement-length findings
    across 5 capabilities — the six are archive-time deltas and do not shrink the
    live spec — with **1** placeholder finding after task 4.1 and `25 passed / 5
    failed` out of 30 items; the capability still reports its own 6 length
    findings.
  - Verify:
    `openspec validate --all --strict --json | python3 -c "import json,sys; from collections import Counter; d=json.load(sys.stdin); L=[i for it in d['items'] for i in it['issues'] if 'very long' in i['message']]; P=[i for it in d['items'] for i in it['issues'] if 'placeholder' in i['message']]; c=Counter(it['id'] for it in d['items'] for i in it['issues'] if 'very long' in i['message']); print(len(L), len(P), d['summary']['totals']['passed'], d['summary']['totals']['failed'], len(d['items'])); print(len(c), dict(c))"`
    prints `52 1 25 5 30`, then `5 {...}` with
    `phase-agent-generation: 6`; and
    `openspec validate phase-agent-generation --type spec --json | python3 -c "import json,sys; d=json.load(sys.stdin); print(len([i for i in d['items'][0]['issues'] if 'very long' in i['message']]))"`
    prints `6`.

## 8. Delivery scope

- [x] 8.1 Confirm the authored set and the untouched surfaces. Authoring adds only
  `openspec/changes/condense-phase-agent-generation-specs/**` (`.openspec.yaml`,
  `proposal.md`, `design.md`, `tasks.md`, and one
  `specs/phase-agent-generation/spec.md` file), plus the one `## Purpose` block of
  `openspec/specs/phase-agent-generation/spec.md`. Implementation adds the
  rewritten spec through `openspec archive`. Nothing under `lib/`, `scripts/`,
  `tests/`, `adapters/`, `install.sh`, `core/phase-agents/`, `openspec/plans/`,
  `openspec/changes/archive/`, or any other capability may change. The only other
  entries are the pre-existing user-owned untracked `.opsx-controller/` and the
  five files under `openspec/changes/adopt-openspec-2-compatibility/`, which this
  change does not touch. The archive run will print `Proposal warnings in
  proposal.md (non-blocking): ⚠ Consider splitting changes with more than 10
  deltas` because this batch carries 19 deltas; design D5 records that advisory as
  accepted for the series and it is not a finding.
  - Observable result: the change cannot have altered the behaviour it documents,
    the authored set is exactly this change's five files plus the one `Purpose`
    block, and nothing is staged.
  - Verify:
    `git status --porcelain -uall -- openspec/specs openspec/plans openspec/changes/archive lib scripts tests adapters install.sh core/phase-agents`
    prints only ` M openspec/specs/phase-agent-generation/spec.md`;
    `git diff --numstat -- openspec/specs/phase-agent-generation/spec.md` prints
    `7	1`;
    `git status --porcelain -uall -- openspec/changes/condense-phase-agent-generation-specs | wc -l`
    prints `5`; and `git diff --cached --name-only` prints nothing.

## 9. Post-archive — archiver-owned, stays open

- [x] 9.1 _Left open: post-archive item, owned by the archiver; the six over-length
  live bodies cannot shrink until the delta merges._ After archive, prove the
  capability validates strictly and that the corpus lost exactly this batch's
  findings.
  - Observable result: `openspec validate phase-agent-generation --type spec
    --strict` exits `0` printing
    `Specification 'phase-agent-generation' is valid`, clearing all **6**
    requirement-length findings (`6` → `0`); and the corpus JSON reports **46**
    requirement-length findings across **4** capabilities
    (`plan-authoring-guidance` 9, `plan-handoff-gate` 18,
    `plan-run-observability` 9, `reviewer-corrective-handoff` 10) with **1**
    placeholder finding (`plan-run-observability`).
  - Verify:
    `openspec validate phase-agent-generation --type spec --strict` exits `0`;
    and
    `openspec validate --all --strict --json | python3 -c "import json,sys; from collections import Counter; d=json.load(sys.stdin); L=[i for it in d['items'] for i in it['issues'] if 'very long' in i['message']]; P=[i for it in d['items'] for i in it['issues'] if 'placeholder' in i['message']]; c=Counter(it['id'] for it in d['items'] for i in it['issues'] if 'very long' in i['message']); print(len(L), len(P), len(c), dict(c))"`
    prints `46 1 4 {...}` with the four capabilities above and totals
    `26 passed, 4 failed (30 items)`.
  - Evidence (archiver, post-archive): `Specification 'phase-agent-generation' is
    valid`, exit `0`; corpus `46 1 4` with the four capabilities named; the
    capability spec file is the only `openspec/specs/` path in the archive commit.
  - Evidence (archiver, observed at the archive commit `HEAD`):
    `openspec validate phase-agent-generation --type spec --strict` exit `0`;
    corpus `46 1 4` = `plan-authoring-guidance` 9, `plan-handoff-gate` 18,
    `plan-run-observability` 9, `reviewer-corrective-handoff` 10, with 1
    placeholder; the observed totals line is `Totals: 25 passed, 4 failed (29
    items)` — one item fewer than the `30` predicted above because this change's
    own directory left the item set on archive, so the pass count is unchanged
    from `25` and the one removed item was already failing;
    `python3 scripts/generate-phase-agents.py --check` printed
    `ok: 8 generated file(s) up to date`, exit `0`.
- [x] 9.2 _Left open: post-archive item, owned by the archiver; the pre-archive
  `Purpose` check in 4.1 is deliberately narrow and this is the full pass it
  defers._ Prove the direct main-spec edit is complete rather than half-done: the
  capability must validate strictly with the new Purpose in place, which also
  proves the `## Purpose` edit did not disturb `## Requirements`, and no
  placeholder sentence may remain.
  - Observable result: `Specification 'phase-agent-generation' is valid`, exit
    `0`, with no length and no placeholder finding; the placeholder sentence grep
    prints `0`; and the merged `## Purpose` block is the accepted 476-character
    text.
  - Verify: `openspec validate phase-agent-generation --type spec --strict`
    exits `0`;
    `grep -c 'TBD - created by archiving change add-phase-agent-generation'
    openspec/specs/phase-agent-generation/spec.md` prints `0`; and
    `openspec validate phase-agent-generation --type spec --json | python3 -c
    "import json,sys; d=json.load(sys.stdin); print(len(d['items'][0]['issues']))"`
    prints `0`.
  - Evidence (archiver, post-archive): `Specification 'phase-agent-generation' is
    valid`, exit `0`; the placeholder grep prints `0`; the merged `## Purpose`
    block is byte-identical to the accepted 476-character text at `4c58158`'s
    successor.
  - Evidence (archiver, observed at the archive commit `HEAD`):
    `openspec validate phase-agent-generation --type spec --strict` exit `0`
    printing `Specification 'phase-agent-generation' is valid`;
    `--json` reports `0` issues for the capability; the placeholder grep prints
    `0`; the merged `## Purpose` measures 476 characters and contains no `TBD`.
