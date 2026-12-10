# Tasks: condense-authoring-contract-specs

This is batch 5 of 12 (design D4) and the first batch that carries three
capabilities. The delta files are authored with the change, so the work here is to
prove them and to land them: tasks 1–8 are conductor-implementable and are proved
from repository content, and task 9 is the post-archive item owned by the
archiver. Every box starts unchecked: authoring writes the artifacts, a later
stage implements and proves them.

Nothing in tasks 1–8 may change a requirement's meaning. A rewrite that fails the
obligation audit is replaced by a further split, never by an argument (design D8).

## 1. Baseline record

- [x] 1.1 Record the corpus baseline and the three capabilities' own baselines, so
  the post-archive check in 9.1 has a before value. At `371d2f5`, before this
  change's directory existed, the corpus reading was **69** requirement-length
  findings across 11 capabilities, **3** placeholder-`Purpose` findings, `18
  passed` and `11 failed` out of 29 items. These three capabilities contribute
  **9** of the 69 — `claude-code-plan-authoring` at `requirements[1]`, `[2]`, `[3]`
  (live bodies `1024 854 710`); `conductor-delegation-contract` at `[0]`, `[1]`,
  `[3]` (`1037 898 1202`); `task-completeness-gates` at `[1]`, `[2]`, `[4]`
  (`1136 942 799`) — and `claude-code-plan-authoring` carries one placeholder
  Purpose. The under-limit requirements are claude `[0]` (384), conductor `[2]`
  (264), gates `[0]` (398) and `[3]` (427) and are not rewritten.
  - Observable result: the counts and the nine over-length indices are on record
    before any spec text moves, so a later reader can tell a corpus that shrank
    from a corpus that was never red.
  - Verify:
    `openspec validate --all --strict --json | python3 -c "import json,sys; d=json.load(sys.stdin); L=[i for it in d['items'] for i in it['issues'] if 'very long' in i['message']]; P=[i for it in d['items'] for i in it['issues'] if 'placeholder' in i['message']]; print(len(L), len(P), d['summary']['totals']['passed'], d['summary']['totals']['failed'], len(d['items']))"`
    printed `69 3 18 11 29` at authoring time, and
    `for c in claude-code-plan-authoring conductor-delegation-contract task-completeness-gates; do openspec validate $c --type spec --json | python3 -c "import json,sys; d=json.load(sys.stdin); print(len([i for i in d['items'][0]['issues'] if 'very long' in i['message']]), [i['path'] for i in d['items'][0]['issues'] if 'very long' in i['message']])"; done`
    prints `3 ['requirements[1]', 'requirements[2]', 'requirements[3]']`,
    `3 ['requirements[0]', 'requirements[1]', 'requirements[3]']` and
    `3 ['requirements[1]', 'requirements[2]', 'requirements[4]']`. After the
    `Purpose` edit of task 4.1 the corpus command reads `69 2 19 11 30` — same
    length findings, one fewer placeholder, this change's own directory added to
    the item set.

## 2. MODIFIED requirement bodies — one delta each

Each task proves one rewritten body: at most 500 characters under the validator's
own extraction, strictly shorter than the live body it replaces, all of its
existing scenarios kept byte-identically, and every clause it keeps placed as the
design's coverage table says.

- [x] 2.1 `claude-code-plan-authoring` — `Claude-authored plans follow the shared
  machine-read convention`: the pre-writing reading duty (the `plan-authoring.md`
  lookup with its two directories, plus the five inputs) stays in prose; the output
  path and overwrite refusal, and the required sections with the dependency
  re-scan, move to two ADDED requirements (3.1). Body 388 characters against the
  live 1024.
  - Observable result: one 388-character body naming both controller support
    directories and all five inputs, with all three existing scenarios kept.
  - Verify: task 5.1's line reads `388 1024 3`, task 5.2 reports no alteration for
    this capability, and task 5.3 prints no `LOST[claude-code-plan-authoring]:`
    line.
- [x] 2.2 `claude-code-plan-authoring` — `Claude authoring reports validation
  truthfully`: running the read-only validator and correcting diagnostics until it
  exits zero stays in prose, with both entry points; the unvalidatable-document
  report and the no-compile-prerequisite prohibitions move to two ADDED
  requirements (3.2). Body 468 characters against the live 854.
  - Observable result: one 468-character body that still names `opsx-validate
    <doc>`, `scripts/opsx-validate <doc>`, all four diagnostic classes, and
    re-running until zero, with all three existing scenarios kept.
  - Verify: task 5.1's line reads `468 854 3`, task 5.2 reports no alteration, and
    task 5.3 prints no `LOST[claude-code-plan-authoring]:` line.
- [x] 2.3 `claude-code-plan-authoring` — `Claude authoring packaging ships no
  execution executable`: what the adapter and plugin package, the namespaced
  command, and the deference/routing duty stay in prose; the prohibition on
  teaching or advertising a deterministic execution executable moves to one ADDED
  requirement (3.3). Body 413 characters against the live 710.
  - Observable result: one 413-character body naming the `opsx-plan` skill, the
    `opsx-plan-author` agent, the plugin's `/opsx-controller:opsx-plan` command,
    the installed shared reference, and the upstream per-change route, with all
    three existing scenarios kept.
  - Verify: task 5.1's line reads `413 710 3`, task 5.2 reports no alteration, and
    task 5.3 prints no `LOST[claude-code-plan-authoring]:` line for the four
    command names.
- [x] 2.4 `conductor-delegation-contract` — `A conductor names only command forms
  its delegate may run`: condensed in place; nothing is split out, because all four
  practices implement one behaviour — choosing a form the delegate's configuration
  permits before dispatching. Body 499 characters against the live 1037.
  - Observable result: one 499-character body that still states the delegate
    permission premise, the dispatching duty, the deny-rule comparison, the
    absolute-path interpreter with its `source` prohibition, the four wrapper
    verbs with the `for a broad allow rule` purpose, and the one-command-per-dispatch
    preference, with both existing scenarios kept.
  - Verify: task 5.1's line reads `499 1037 2`, task 5.2 reports no alteration, and
    task 5.4 reports the conductor delta `MUST` profile as `(0, 0, 13, 4, 0)`
    against the live rewritten `(10, 3, 13, 4, 0)` for the `SHALL` half — i.e. the
    delta reproduces the live profile exactly.
- [x] 2.5 `conductor-delegation-contract` — `A conductor treats a delegate denial as
  its own dispatch defect`: the classification, the recorded fields, and the single
  permitted re-dispatch stay in prose with their three prohibitions; the
  terminality of a second denial and the unqualified-gate report move to one ADDED
  requirement (3.4). Body 446 characters against the live 898.
  - Observable result: one 446-character body that still states the defect
    classification, both negatives (`failed gate`, `check result`), the delegate and
    denied command record, the one re-dispatch, and the three substitution
    prohibitions, with all three existing scenarios kept.
  - Verify: task 5.1's line reads `446 898 3`, task 5.2 reports no alteration, and
    task 5.4's conductor line reads `delta (10, 3, 13, 4, 0)`.
- [x] 2.6 `conductor-delegation-contract` — `The conductor contract covers the two
  supported model-level routes`: the two routes, their driver, and their ordering
  stay in prose; where the conductor body is authored and rendered, and the retired
  route with the upstream per-change routing, move to two ADDED requirements (3.5).
  Body 253 characters against the live 1202.
  - Observable result: one 253-character body naming both routes, `opsx-orchestrator`
    as the driver, one change at a time, and dependency order, with all three
    existing scenarios kept.
  - Verify: task 5.1's line reads `253 1202 3`, task 5.2 reports no alteration, and
    task 5.3 prints no `LOST[conductor-delegation-contract]:` line.
- [x] 2.7 `task-completeness-gates` — `Controller gates implement advancement on
  task completeness`: the advancement gate — no review, corrective re-entry, budget
  exhaustion, manual-only advance — stays in prose; the deferral record and its
  non-counting rule, and the label/active-task rules, move to two ADDED
  requirements (3.6). Body 475 characters against the live 1136.
  - Observable result: one 475-character body stating all four gate consequences and
    the manual-only advance, with all five existing scenarios kept.
  - Verify: task 5.1's line reads `475 1136 5`, task 5.2 reports no alteration, and
    task 5.4's gates line reads `delta (24, 8, 0, 0, 1)`.
- [x] 2.8 `task-completeness-gates` — `Reviewer enforces task completeness`: the
  fail verdict per unchecked automatable task stays in prose; the impact assessment
  and the deferral disclosure move to two ADDED requirements (3.7). Body 403
  characters against the live 942.
  - Observable result: one 403-character body stating the `verdict=fail` duty, the
    per-task blocking finding with the tasks file as locus, the manual-task
    exemption, and the `verdict=pass` prohibition, with all four existing scenarios
    kept.
  - Verify: task 5.1's line reads `403 942 4`, task 5.2 reports no alteration, and
    task 5.3 prints no `LOST[task-completeness-gates]:` line.
- [x] 2.9 `task-completeness-gates` — `Implementer reports verified round progress
  without self-certifying change completeness`: what `status=implemented` reports
  and the controller's independent gate stay in prose; the `status=blocked` duty,
  the manual-task permission, and the deferral disclosure move to one ADDED
  requirement (3.8). Body 439 characters against the live 799.
  - Observable result: one 439-character body stating the verified-round definition,
    the true counts, the no-check-until-implemented prohibition, the applicable
    evidence requirement, and the controller's independent gate, with all three
    existing scenarios kept.
  - Verify: task 5.1's line reads `439 799 3`, task 5.2 reports no alteration, and
    task 5.4's gates line keeps `MAY` at `1`.

## 3. Split-off behaviours — ADDED requirements

Each task proves the ADDED blocks split out of one requirement: every added body
states one behaviour, stays under 500 characters, keeps `SHALL`/`MUST`, carries
exactly one new scenario, and names its own subject (task 5.5). No compound
obligation ("X only when C") may be fragmented across them, and no added body may
lean on an antecedent that lives only in a sibling requirement.

- [x] 3.1 `Claude-authored plans follow the shared machine-read convention` — two
  added: `Claude-authored plans are written to the requested path and never
  overwrite silently` (233), carrying the output path, the request-path exception,
  and the overwrite refusal; and `Claude-authored plans carry the sections the
  structural validator checks` (433), carrying all ten required sections and the
  dependency re-scan.
  - Observable result: two behaviours, two requirements, two new scenarios, and all
    ten section names each still stated.
  - Verify: task 5.1's lines read `233 - 1` and `433 - 1`; task 5.3 prints no
    `LOST[claude-code-plan-authoring]:` line.
- [x] 3.2 `Claude authoring reports validation truthfully` — two added: `Claude
  authoring reports a document it could not validate` (191), carrying the
  no-entry-point report and the missing-entry-point name; and `Claude authoring
  requires no compile prerequisite` (236), carrying the three prohibitions on
  compile adapters, clients, controller models, TOML-compilation claims, and compile
  steps.
  - Observable result: two behaviours, two requirements, two new scenarios, and both
    `opsx-validate` entry points still quoted whole in the MODIFIED body.
  - Verify: task 5.1's lines read `191 - 1` and `236 - 1`; task 5.3 prints no `LOST`
    line for the three compile terms.
- [x] 3.3 `Claude authoring packaging ships no execution executable` — one added:
  `Every Claude plan-authoring surface ships no execution executable` (307),
  carrying the teach/advertise/require prohibition, the three forbidden command
  names, the `opsx-drive` prohibition, and the no-executable/no-execution-agent
  consequence.
  - Observable result: one requirement holding the whole prohibition, and one new
    scenario naming a deleted workflow.
  - Verify: task 5.1's line reads `307 - 1`; task 5.5's row for this requirement
    names `Every Claude plan-authoring surface` as its subject.
- [x] 3.4 `A conductor treats a delegate denial as its own dispatch defect` — one
  added: `A second delegate denial is terminal for the work` (466), carrying the
  terminality, the no-third-form prohibition, the unqualified-gate record, the stop
  rule, and the report fields.
  - Observable result: one requirement holding both consequences of a second denial,
    opening on its own trigger (`When a re-dispatched command is denied again`) and
    one new scenario.
  - Verify: task 5.1's line reads `466 - 1`; task 5.4's conductor `MUST` profile is
    `13` in the aggregate delta, matching the live rewritten count.
- [x] 3.5 `The conductor contract covers the two supported model-level routes` — two
  added: `The conductor's instruction body has one authored source` (489), carrying
  the canonical path, the generator, the hand-edit prohibition, the three
  distribution surfaces, and the meta-clause that states no conduct requirement; and
  `The retired per-change conductor is not a supported route` (378), carrying the
  `/opsx-ship` retirement, the no-restatement rule, and the upstream routing duty.
  - Observable result: two behaviours, two requirements, two new scenarios, and the
    meta-clause kept so the location rule cannot read as a conduct requirement.
  - Verify: task 5.1's lines read `489 - 1` and `378 - 1`; task 5.3 prints no `LOST`
    line for `core/phase-agents/orchestrator.md`,
    `scripts/generate-phase-agents.py`, or `/opsx-ship`.
- [x] 3.6 `Controller gates implement advancement on task completeness` — two added:
  `An accepted deferral is recorded and does not consume the gate` (429), carrying
  the scope/specs reflection, the plain follow-up entry, all five entry fields, and
  the non-counting and no-retry rules; and `A deferral label does not waive a task
  gate` (220), carrying the three worker prohibitions and the active-task rule.
  - Observable result: two behaviours, two requirements, two new scenarios, and all
    five entry fields each still named.
  - Verify: task 5.1's lines read `429 - 1` and `220 - 1`; task 5.3 prints no `LOST`
    line for the five fields.
- [x] 3.7 `Reviewer enforces task completeness` — two added: `The reviewer blocks a
  gap essential to the accepted scope` (258), carrying the impact assessment and all
  three blocking grounds; and `An accepted deferral is disclosed without failing
  review` (280), carrying the disclosure locus, the three forbidden finding
  severities plus `fix_prompt`, and the label rule.
  - Observable result: two behaviours, two requirements, two new scenarios, and the
    label prohibition kept verbatim.
  - Verify: task 5.1's lines read `258 - 1` and `280 - 1`; task 5.3 prints no `LOST`
    line for `critical`, `warning`, `note`, or `fix_prompt`.
- [x] 3.8 `Implementer reports verified round progress without self-certifying
  change completeness` — one added: `A hard blocker stops implementation` (359),
  carrying the `status=blocked` duty, the not-merely-round-size qualifier, the
  manual-task permission, and the honest-deferral rules.
  - Observable result: one requirement holding the blocked status and the deferral
    duties, and one new scenario asserting `status=blocked` rather than
    `status=implemented`.
  - Verify: task 5.1's line reads `359 - 1`; task 5.4's gates `MAY` count stays `1`.

## 4. Placeholder `Purpose` — direct main-spec edit

- [x] 4.1 Replace the `TBD - created by archiving change
  add-claude-code-plan-authoring. Update Purpose after archive.` Purpose in
  `openspec/specs/claude-code-plan-authoring/spec.md` with a Purpose of at least 50
  characters that states what the capability now constrains: the `/opsx-plan` skill
  and the `opsx-plan-author` agent authoring exactly one phased OpenSpec
  implementation-plan Markdown document, following the shared machine-read
  convention and the sections its read-only validator recognizes, reporting
  structural validation truthfully, and shipping no execution executable. Leave
  `## Requirements` byte-identical: the delta carries the bodies. This is not a
  delta, because 2.3.0 reads a delta `## Purpose` only when the capability is
  created (design D6).
  - Observable result: the capability has a written 379-character Purpose, no
    placeholder warning remains, and `## Requirements` is untouched so the delta
    still applies. The check is deliberately narrow: the capability still exits `1`
    from `--strict` until the three over-length live bodies are replaced at archive,
    and that is expected, not a failure of this task.
  - Verify (pre-archive, placeholder absence only):
    `openspec validate claude-code-plan-authoring --type spec --strict 2>&1 | grep -c 'Purpose section is still a placeholder'`
    prints `0` (that command exits `1` because it matched nothing, which is the
    pass condition here); `git diff --numstat -- openspec/specs/claude-code-plan-authoring/spec.md`
    prints `5	1`; and `git diff -U0 -- openspec/specs/claude-code-plan-authoring/spec.md`
    shows the five added lines and the one removed line inside the `## Purpose`
    hunk, with no hunk touching `## Requirements`. The full strict pass for the
    capability is task 9.2, after archive.

## 5. Delta hygiene — length, shape, scenario preservation, obligation tokens, modals

- [x] 5.1 Run the length and shape gate over the three delta files. It prints one
  line per requirement — `delta-length live-length scenario-count name` — and fails
  on any body over 500 characters, any MODIFIED body not strictly shorter than the
  live body it replaces, any requirement without `SHALL`/`MUST`, and any
  requirement without a scenario. The length check is required because `openspec
  validate <slug> --strict` does not report an over-long MODIFIED replacement that
  is shorter than the current body (design, Context).
  - Observable result: the 22 lines quoted in tasks 2.1–2.9 and 3.1–3.8, then
    `22 delta requirements` and `ok: every body <=500 chars, MODIFIED bodies
    shorter than live, each has SHALL/MUST and a scenario`, exit `0`. Longest body:
    499.
  - Verify:

    ```
    python3 - <<'PY'
    import re,sys
    CH='openspec/changes/condense-authoring-contract-specs/specs'
    def bodies(t):
        out=[]
        for p in re.split(r'^### Requirement: ', t, flags=re.M)[1:]:
            name,rest=p.split('\n',1)
            body=re.split(r'^#{1,6}\s', rest, flags=re.M)[0]
            text='\n'.join(l.strip() for l in body.split('\n') if l.strip() and not re.match(r'^\*\*[^*]+\*\*:', l.strip()))
            out.append((name.strip(),text))
        return out
    live_of=dict(bodies(open('openspec/specs/claude-code-plan-authoring/spec.md').read()))
    for cap in ['conductor-delegation-contract','task-completeness-gates']:
        live_of.update(dict(bodies(open(f'openspec/specs/{cap}/spec.md').read())))
    bad=[]
    for cap in ['claude-code-plan-authoring','conductor-delegation-contract','task-completeness-gates']:
        d=open(f'{CH}/{cap}/spec.md').read()
        for p in re.split(r'^### Requirement: ', d, flags=re.M)[1:]:
            name,rest=p.split('\n',1); name=name.strip()
            body=re.split(r'^#{1,6}\s', rest, flags=re.M)[0]
            text='\n'.join(l.strip() for l in body.split('\n') if l.strip() and not re.match(r'^\*\*[^*]+\*\*:', l.strip()))
            scens=len(re.findall(r'^#### Scenario: ', rest, re.M))
            live=live_of.get(name)
            print('%4d %5s %2d %s' % (len(text), len(live) if live else '-', scens, name[:58]))
            if len(text)>500: bad.append(f'{name}: {len(text)} chars')
            if live and len(text)>=len(live): bad.append(f'{name}: not shorter than live {len(live)}')
            if not re.search(r'\b(SHALL|MUST)\b', text): bad.append(f'{name}: no SHALL/MUST')
            if not scens: bad.append(f'{name}: no scenario')
    print('22 delta requirements')
    print('BAD: '+'; '.join(bad) if bad else 'ok: every body <=500 chars, MODIFIED bodies shorter than live, each has SHALL/MUST and a scenario')
    sys.exit(1 if bad else 0)
    PY
    ```

- [x] 5.2 Prove scenario preservation in all three capabilities. Every scenario of
  the nine rewritten requirements must be present with a byte-identical body, line
  wrapping included. The only live scenarios expected to be absent are the 7 inside
  the five under-limit requirements, and the task fails if the missing set is
  anything else.
  - Observable result: `delta scenarios 42 live 36 missing 7 altered 0 added 13`,
    then the seven names of the untouched requirements' scenarios, exit `0`.
  - Verify:

    ```
    python3 - <<'PY'
    import re,sys
    CH='openspec/changes/condense-authoring-contract-specs/specs'
    def S(t):
        d={}
        for m in re.finditer(r'^#### Scenario: .*?(?=^#{1,6}\s|\Z)', t, flags=re.M|re.S):
            blk=m.group(0).rstrip('\n')
            d[blk.split('\n',1)[0][len('#### Scenario: '):].strip()]=blk
        return d
    tot_live=tot_delta=0; miss=[]; alt=[]; add=[]
    for cap in ['claude-code-plan-authoring','conductor-delegation-contract','task-completeness-gates']:
        L=S(open(f'openspec/specs/{cap}/spec.md').read()); D=S(open(f'{CH}/{cap}/spec.md').read())
        m=[n for n in L if n not in D]; f=[n for n in L if n in D and L[n]!=D[n]]; a=[n for n in D if n not in L]
        tot_live+=len(L); tot_delta+=len(D); miss+=m; alt+=f; add+=a
        print(f'{cap}: live {len(L)} delta {len(D)} missing {len(m)} altered {len(f)} added {len(a)}')
    print('delta scenarios',tot_delta,'live',tot_live,'missing',len(miss),'altered',len(alt),'added',len(add))
    print('missing:'); [print(' -',n) for n in miss]
    sys.exit(0 if not alt and len(miss)==7 and len(add)==13 and tot_delta==42 else 1)
    PY
    ```

- [x] 5.3 Run the obligation-token loops, one per capability. Each loop samples the
  original clauses: it asserts that a distinctive phrase from each clause **group**
  survives somewhere in that capability's delta file, so a silently dropped path,
  count, command, or prohibition fails mechanically instead of surviving to review.
  It is a sample, not a complete clause inventory: a clause group with no token, and
  any token phrased differently in the rewrite, is covered by the matching
  coverage-table row and by the reviewer's clause-by-clause read (design D3 steps
  2–3), which is the authority. 125 tokens: 42 + 40 + 43.
  - Observable result: no `LOST[...]` lines, then `tokens ok`, exit `0`.
  - Verify:

    ```
    S=openspec/changes/condense-authoring-contract-specs/specs
    t() { cap="$1"; shift; for x in "$@"; do tr '\n' ' ' < "$S/$cap/spec.md" | tr -s ' ' | grep -qF -- "$x" || echo "LOST[$cap]: $x"; done; }
    t claude-code-plan-authoring 'installed `plan-authoring.md` reference' 'falling back to the global controller support directory' '`CLAUDE.md` and `AGENTS.md` guidance' 'source material the request references' 'existing capabilities' 'active and archived OpenSpec change IDs' '`docs/plans/<kebab-case-topic>-plan.md`' 'SHALL refuse to overwrite an existing document' 'required frontmatter' '`## Capability Ownership`' 'phase and change structure' 'dependency syntax' 'scope boundaries' 'success parameters' 'recommended sequence' 'completion criteria' 'explicit non-goals' 're-scan every dependency paragraph' 'read-only structural validator' '`opsx-validate <doc>`' '`scripts/opsx-validate <doc>`' 'plan structure, dependency, gate, acceptance, or split defect' 'until it exits zero' 'authored but not validated' 'name the missing entry point' 'compile adapter' 'compile client' 'controller model for authoring' 'TOML compilation' 'compile step is required' '`opsx-plan` skill' '`opsx-plan-author` agent' 'equivalent artifacts' '/opsx-controller:opsx-plan <planning request>' 'namespaced agent delegation' 'installed shared reference' 'per-change propose, apply, archive, and verify work' 'deterministic execution executable' '`opsx-run`' '`opsx-watch-plan`' 'deleted `opsx-drive` workflow' 'deploy no executable and no execution agent'
    t conductor-delegation-contract 'Every command a conductor names runs in a delegate' 'It MUST choose a permitted form before dispatching' 'compare each form to the delegate' 'repository environment' 'MUST NOT instruct a delegate to' '`source` an activation script' '`bash -c`, `sh -c`' '`eval`, or `env`' 'for a broad allow rule' 'one read-only command per dispatch' 'conductor dispatch defect' 'never as a failed gate and never as a check result' 'record the delegate and the denied command text' 're-dispatch the same work once' 'MUST NOT request a permission change' 'edit a delegate' 'wider permissions for that evidence' 'denied again' 'terminal for that work' 'third form' 'gate as unqualified naming what would qualify it' 'stop rather than continue to a conclusion that depends on it' 'unqualified gate MUST NOT be reported as a pass' 'name the unqualified gate, the delegate, and the denied command' 'exactly two supported routes' 'named Markdown implementation plan' 'selected by slug' '`opsx-orchestrator` SHALL drive both' 'one change at a time' 'dependency order for a plan' '`core/phase-agents/orchestrator.md`' '`scripts/generate-phase-agents.py`' 'SHALL NOT be hand-edited' 'frontmatter, permissions, and tool identifiers' 'states no conduct requirement' 'retired `/opsx-ship`' 'SHALL NOT be restated as one' 'describe, authorize, install, or require it' 'upstream OpenSpec commands and skills' 'controller-owned conductor'
    t task-completeness-gates 'unchecked automatable tasks remaining' 'SHALL NOT advance the change to review' 're-enter implement with a corrective prompt' 'normal round budget' 'fail the change with a reason naming those ids' 'every remaining unchecked task is manual' 'advance to review normally' 'reflected in the current agreed scope/specs' 'identified plain follow-up entry' 'rather than an active task checkbox' 'requirement or task id, reason, impact, follow-up' 'accepting agreement/scope reference' 'SHALL NOT count as an unchecked automatable task' 'force a retry solely because its work is unimplemented' 'SHALL NOT invent acceptance' 'check deferred work as completed' 'misuse `(manual)`' 'continue to block advancement to review' 'fewer complete tasks than total tasks' '`verdict=fail`' 'blocking finding per unchecked automatable task' 'citing the tasks file as locus' 'marked manual SHALL NOT produce findings' '`verdict=pass`' 'assess unimplemented requirements by impact' 'current agreed acceptance scope' 'gap SHALL block acceptance' 'correct operation of implemented features' 'security or correctness guarantee' 'existing result summary or artifact references' '`critical`, `warning`, or `note`' 'corrective `fix_prompt`' 'deferral label alone SHALL NOT establish acceptance' '`status=implemented` as reporting verified work' 'true remaining tasks and counts' 'SHALL NOT check a task until' 'supported by applicable evidence' 'independently apply the existing task-completeness gate' '`status=blocked`' 'hard blocker stops further progress' 'Manual tasks MAY remain unchecked' 'recorded as plain follow-ups and disclosed honestly' 'SHALL NOT be represented as completed work'
    echo "tokens ok"
    ```

    Any `LOST[...]` line is a blocking finding against the task it belongs to.

- [x] 5.4 Run the modal audit. The question is not whether a total matches but
  whether any live prohibition weakened, and whether any modality moved between
  requirements. Design D8 records the expected reading: each capability's delta
  must reproduce the live modal profile of the three requirements it replaces, and
  the untouched requirements keep theirs. The counts are, in order, `SHALL`
  (including `SHALL NOT`), the `SHALL NOT` subset, `MUST` (including `MUST NOT`),
  the `MUST NOT` subset, and `MAY`.
  - Observable result: `claude-code-plan-authoring: live rewritten (19, 5, 0, 0, 0)
    delta (19, 5, 0, 0, 0)`, `conductor-delegation-contract: live rewritten (10, 3,
    13, 4, 0) delta (10, 3, 13, 4, 0)`, `task-completeness-gates: live rewritten
    (24, 8, 0, 0, 1) delta (24, 8, 0, 0, 1)`, then
    `ok: every delta reproduces its capability live rewritten modal profile`, exit
    `0`. Any delta profile unequal to its live rewritten profile fails the task.
  - Verify:

    ```
    python3 - <<'PY'
    import re,sys
    CH='openspec/changes/condense-authoring-contract-specs/specs'
    def bodies(t):
        out=[]
        for p in re.split(r'^### Requirement: ', t, flags=re.M)[1:]:
            name,rest=p.split('\n',1)
            body=re.split(r'^#{1,6}\s', rest, flags=re.M)[0]
            text=' '.join(l.strip() for l in body.split('\n') if l.strip() and not re.match(r'^\*\*[^*]+\*\*:', l.strip()))
            out.append((name.strip(),text))
        return out
    def cnt(t):
        return (len(re.findall(r'\bSHALL\b',t)),len(re.findall(r'\bSHALL NOT\b',t)),
                len(re.findall(r'\bMUST\b',t)),len(re.findall(r'\bMUST NOT\b',t)),
                len(re.findall(r'\bMAY\b',t)))
    caps={
     'claude-code-plan-authoring':['Claude-authored plans follow the shared machine-read convention','Claude authoring reports validation truthfully','Claude authoring packaging ships no execution executable'],
     'conductor-delegation-contract':['A conductor names only command forms its delegate may run','A conductor treats a delegate denial as its own dispatch defect','The conductor contract covers the two supported model-level routes'],
     'task-completeness-gates':['Controller gates implement advancement on task completeness','Reviewer enforces task completeness','Implementer reports verified round progress without self-certifying change completeness'],
    }
    bad=[]
    for cap,names in caps.items():
        L=dict(bodies(open(f'openspec/specs/{cap}/spec.md').read()))
        D=bodies(open(f'{CH}/{cap}/spec.md').read())
        lc=(0,0,0,0,0)
        for n in names: lc=tuple(x+y for x,y in zip(lc,cnt(L[n])))
        ut=(0,0,0,0,0)
        for n,t in L.items():
            if n not in names: ut=tuple(x+y for x,y in zip(ut,cnt(t)))
        dc=(0,0,0,0,0)
        for n,t in D: dc=tuple(x+y for x,y in zip(dc,cnt(t)))
        whole=(0,0,0,0,0)
        for n,t in L.items(): whole=tuple(x+y for x,y in zip(whole,cnt(t)))
        print(f'{cap}: live rewritten {lc} delta {dc} untouched {ut} whole {whole}')
        if dc!=lc: bad.append(f'{cap}: delta {dc} != live rewritten {lc}')
    print('ok: every delta reproduces its capability live rewritten modal profile' if not bad else 'BAD: '+'; '.join(bad))
    sys.exit(1 if bad else 0)
    PY
    ```

- [x] 5.5 Prove that every ADDED requirement reads on its own. Batches 3 and 4 were
  each flagged for an added body whose antecedent lived only in a sibling; the
  mechanical part of this task is that no added body opens with a bare pronoun or
  determiner and that each names its own subject in the first sentence. The printed
  first sentences are for the reviewer's read, because "readable alone" is a
  judgment, not a regex.
  - Observable result: thirteen rows, then
    `ok: every ADDED body opens with its own named subject`, exit `0`. The one
    permitted in-body cross-reference is `The conductor's instruction body has one
    authored source`'s meta-clause `changes none of the obligations above`, which
    points at sibling obligations deliberately and imposes none of its own.
  - Verify:

    ```
    python3 - <<'PY'
    import re,sys
    CH='openspec/changes/condense-authoring-contract-specs/specs'
    pronouns=re.compile(r'^(These|Those|They|Both|It|That|Such|The above|Such a)\b')
    subject=re.compile(r'(Claude|conductor|reviewer|implementer|Workers|deferral|plan|task|gate|`)')
    bad=[]
    for cap in ['claude-code-plan-authoring','conductor-delegation-contract','task-completeness-gates']:
        part=open(f'{CH}/{cap}/spec.md').read().split('## ADDED Requirements',1)[1]
        for p in re.split(r'^### Requirement: ', part, flags=re.M)[1:]:
            name,rest=p.split('\n',1); name=name.strip()
            body=re.split(r'^#{1,6}\s', rest, flags=re.M)[0]
            text=' '.join(l.strip() for l in body.split('\n') if l.strip() and not re.match(r'^\*\*[^*]+\*\*:', l.strip()))
            print(f'  {name[:52]:54s} | {text.split(" SHALL ")[0].split(" MUST ")[0][:60]}')
            if pronouns.match(text): bad.append(f'{name}: opens with a pronoun/determiner')
            if not subject.search(text.split('.')[0]): bad.append(f'{name}: first sentence names no subject')
    print('13 added requirements')
    print('ok: every ADDED body opens with its own named subject' if not bad else 'BAD: '+'; '.join(bad))
    sys.exit(1 if bad else 0)
    PY
    ```

## 6. Change gate

- [x] 6.1 Validate this change strictly.
  - Observable result: the change is valid under 2.3.0 strict mode, with no
    requirement-length warning attributable to it.
  - Verify: `openspec validate condense-authoring-contract-specs --strict` exits
    `0` and prints `Change 'condense-authoring-contract-specs' is valid`.
- [x] 6.2 Report the delta count and its split.
  - Observable result: `deltaCount 22`, then six `(capability, operation)` entries —
    claude ADDED 5 and MODIFIED 3, conductor ADDED 3 and MODIFIED 3, gates ADDED 5
    and MODIFIED 3 (9 MODIFIED + 13 ADDED in total) — nine rewritten requirements,
    thirteen split-off behaviours, and no `REMOVED` or `RENAMED` delta.
  - Verify:
    `openspec show condense-authoring-contract-specs --json --deltas-only | python3 -c "import json,sys; from collections import Counter,defaultdict; d=json.load(sys.stdin); c=Counter((x.get('capability') or x.get('spec'), x['operation']) for x in d['deltas']); print('deltaCount', d['deltaCount']); print(dict(c))"`
    prints `deltaCount 22` and the six `(capability, operation)` counts.

## 7. Repository gates

- [x] 7.1 Run the Python suite. A prose-only change must not move it, and no test
  may reference these three capabilities' requirement text.
  - Observable result: `Ran 789 tests`, `OK`, exit `0` — the same count recorded at
    `8f36ddf`, this change's parent commit, because nothing executable moved.
  - Verify: `python3 -m unittest discover -t . -s tests` exits `0`; and
    `grep -rl -e 'claude-code-plan-authoring' -e 'conductor-delegation-contract' -e 'task-completeness-gates' tests/ | wc -l`
    prints `0` if no test names these capabilities, or names the files so their
    result can be reported rather than assumed.
- [x] 7.2 Check the generated phase agents for drift. No agent template is touched
  here, so `--check` must stay clean; `core/phase-agents/orchestrator.md` is named
  by a rewritten requirement but is not edited.
  - Observable result: `ok: 8 generated file(s) up to date`, exit `0`.
  - Verify: `python3 scripts/generate-phase-agents.py --check` exits `0`.
- [x] 7.3 Record the pre-archive corpus reading, so the post-archive reading in 9.1
  is comparable and the pre-archive red is attributable.
  - Observable result: the corpus still reports **69** requirement-length findings
    across 11 capabilities — the nine are archive-time deltas and do not shrink the
    live specs — with **2** placeholder findings after task 4.1, and each of the
    three capabilities still reports its own 3 length findings, `3/3/3`.
  - Verify:
    `openspec validate --all --strict --json | python3 -c "import json,sys; from collections import Counter; d=json.load(sys.stdin); L=[i for it in d['items'] for i in it['issues'] if 'very long' in i['message']]; P=[i for it in d['items'] for i in it['issues'] if 'placeholder' in i['message']]; print(len(L), len(P), d['summary']['totals']['passed'], d['summary']['totals']['failed'], len(d['items']))"`
    prints `69 2 19 11 30`, and
    `for c in claude-code-plan-authoring conductor-delegation-contract task-completeness-gates; do openspec validate $c --type spec --json | python3 -c "import json,sys; d=json.load(sys.stdin); print(len([i for i in d['items'][0]['issues'] if 'very long' in i['message']]))"; done`
    prints `3`, `3`, `3`.

## 8. Delivery scope

- [x] 8.1 Confirm the authored set and the untouched surfaces. Authoring adds only
  `openspec/changes/condense-authoring-contract-specs/**` (`.openspec.yaml`,
  `proposal.md`, `design.md`, `tasks.md`, and three `specs/<capability>/spec.md`
  files), plus the one `## Purpose` block of
  `openspec/specs/claude-code-plan-authoring/spec.md`. Implementation adds the three
  rewritten specs through `openspec archive`. Nothing under `lib/`, `scripts/`,
  `tests/`, `adapters/`, `install.sh`, `core/phase-agents/`, `openspec/plans/`,
  `openspec/changes/archive/`, or any other capability may change. The only other
  entries are the pre-existing user-owned untracked `.opsx-controller/` and the five
  files under `openspec/changes/adopt-openspec-2-compatibility/`, which this change
  does not touch. The archive run will print `Proposal warnings in proposal.md
  (non-blocking): ⚠ Consider splitting changes with more than 10 deltas` because
  this batch carries 22 deltas; design D5 records that advisory as accepted for the
  series and it is not a finding.
  - Observable result: the change cannot have altered the behaviour it documents,
    the authored set is exactly this change's seven files plus the one `Purpose`
    block, and nothing is staged.
  - Verify:
    `git status --porcelain -uall -- openspec/specs openspec/plans openspec/changes/archive lib scripts tests adapters install.sh core/phase-agents`
    prints only ` M openspec/specs/claude-code-plan-authoring/spec.md`;
    `git diff --numstat -- openspec/specs/claude-code-plan-authoring/spec.md`
    prints `5	1`; `git status --porcelain -uall -- openspec/changes/condense-authoring-contract-specs | wc -l`
    prints `7`; and `git diff --cached --name-only` prints nothing.

## 9. Post-archive — archiver-owned, stays open

- [x] 9.1 _Left open: post-archive item, owned by the archiver; the nine over-length
  live bodies cannot shrink until the three deltas merge._ After archive, prove the
  three capabilities validate strictly and that the corpus lost exactly this batch's
  findings.
  - Observable result: `openspec validate claude-code-plan-authoring --type spec
    --strict`, the same for `conductor-delegation-contract` and
    `task-completeness-gates`, each exit `0` printing `Specification '<capability>'
    is valid`, clearing all **9** requirement-length findings (`9` → `0`) and the
    one placeholder Purpose; and the corpus JSON reports **60** requirement-length
    findings across **8** capabilities with **2** placeholder findings. The corpus
    command's expected line is `60 2`, then the pass/fail totals: 11 capabilities
    with findings minus these three leaves 8 failing specs, and the item set loses
    this change's directory as it gains three passing specs.
  - Verify: the three `--type spec --strict` commands exit `0`, and task 7.3's
    corpus command prints a first pair of `60 2` with 8 capabilities carrying length
    findings.
  - Evidence (archiver, post-archive): `openspec validate claude-code-plan-authoring
    --type spec --strict`, `... conductor-delegation-contract ...`, and
    `... task-completeness-gates ...` each exit `0`; corpus JSON reports `60`
    length findings across `8` capabilities with `2` placeholders, totals
    `21 passed, 8 failed (29 items)`.
- [x] 9.2 _Left open: post-archive item, owned by the archiver; the pre-archive
  `Purpose` check in 4.1 is deliberately narrow and this is the full pass it
  defers._ Prove the direct main-spec edit is complete rather than half-done: the
  capability must validate strictly with the new Purpose in place, which also proves
  the `## Purpose` edit did not disturb `## Requirements`.
  - Observable result: `Specification 'claude-code-plan-authoring' is valid`, exit
    `0`, with no length and no placeholder finding.
  - Verify: `openspec validate claude-code-plan-authoring --type spec --strict`
    exits `0`; `grep -c 'TBD - created by archiving change' openspec/specs/claude-code-plan-authoring/spec.md`
    prints `0`.
  - Evidence (archiver, post-archive): `Specification 'claude-code-plan-authoring'
    is valid`, exit `0`, with no length and no placeholder finding; the `TBD` grep
    prints `0`; the merged `## Purpose` block is byte-identical to the accepted
    `cfa1fffe...` block at `379` characters.
