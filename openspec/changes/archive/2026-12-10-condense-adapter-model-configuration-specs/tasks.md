# Tasks: condense-adapter-model-configuration-specs

This is batch 2 of 12 (design D3). The delta file is authored with the change, so the
work here is to prove it and to land it: tasks 1–6 are conductor-implementable and are
proved from repository content, and task 7.2 is a post-archive item owned by the
archiver. Every box starts unchecked: authoring writes the artifacts, a later stage
implements and proves them.

Nothing in tasks 1–6 may change a requirement's meaning. A rewrite that fails the
obligation audit is replaced by a further split, never by an argument (design D7).

## 1. Baseline record

- [x] 1.1 Record the corpus baseline and this capability's own baseline, so the
  post-archive check in 7.2 and the series exit gate both have a before value. With this
  change present the corpus reading is **90** requirement-length findings and **3**
  placeholder-`Purpose` findings, `16 passed` and `14 failed` out of 30 items — the
  sixteenth pass is this change's own, and before it existed the line read `15 passed, 14
  failed` out of 29 items. `adapter-model-configuration` contributes **6** of the 90 and
  no purpose warning; its eight live bodies measure
  `1177 415 1682 1040 375 1931 1517 1782` characters.
  - Observable result: the counts and the six over-length indices are on record before
    any spec text moves, so a later reader can tell a corpus that shrank from a corpus
    that was never red.
  - Verify:
    `openspec validate --all --strict --json | python3 -c "import json,sys; d=json.load(sys.stdin); L=[i for it in d['items'] for i in it['issues'] if 'very long' in i['message']]; P=[i for it in d['items'] for i in it['issues'] if 'placeholder' in i['message']]; print(len(L), len(P), d['summary']['totals']['passed'], d['summary']['totals']['failed'])"`
    prints `90 3 16 14`, and
    `openspec validate adapter-model-configuration --type spec --json | python3 -c "import json,sys; d=json.load(sys.stdin); print(len([i for i in d['items'][0]['issues'] if 'very long' in i['message']]))"`
    prints `6`.

## 2. MODIFIED requirement bodies — one delta each

Each task proves one rewritten body: at most 500 characters under the validator's own
extraction, strictly shorter than the live body it replaces, all of its existing
scenarios kept byte-identically, and every clause it keeps placed as the design's
coverage table says.

- [x] 2.1 `Model resolution follows a defined precedence order`: the five-rung ladder and
  the file-outranks-environment rule stay in prose; the absence/provenance clauses and
  the variant ladder move to two ADDED requirements (3.1). Body 480 characters against
  the live 1177.
  - Observable result: one 480-character body, all six existing scenarios kept, and every
    rung — including rung 3's repository-local-then-user-global sub-levels and the
    `unresolved` fifth rung — still enumerated in the body itself.
  - Verify: task 4.1's line for this requirement reads `480 1177 6`, task 4.2 reports no
    alteration for its six scenarios, and task 4.3's first token line reports nothing.
- [x] 2.2 `Resolved identifiers are validated against adapter identifier syntax`: the
  per-adapter syntax rules and the report-every-role rule stay in prose; a reported
  finding's consequences and the two variant-label requirements move to three ADDED
  requirements (3.2). Body 493 characters against the live 1682.
  - Observable result: one 493-character body, all eight existing scenarios kept —
    including the four that evidence behaviour now stated in ADDED requirements — and the
    `/` polarity preserved in both directions (present ⇒ invalid for `claude-code`,
    absent ⇒ invalid for `opencode`).
  - Verify: task 4.1's line for this requirement reads `493 1682 8`, task 4.2 reports no
    alteration for its eight scenarios, and task 4.3's second token line reports nothing.
- [x] 2.3 `Resolved models are activated for the whole orchestrator process`: activation
  on every plan-configuration path, the four required roles, and the optional-role rule
  stay in prose; process-lifetime persistence and the re-set exemption move to one ADDED
  requirement (3.3). Body 498 characters against the live 1040.
  - Observable result: one 498-character body, all five existing scenarios kept, and the
    required/optional distinction still stating that unset stays distinguishable from
    configured-empty.
  - Verify: task 4.1's line for this requirement reads `498 1040 5`, task 4.2 reports no
    alteration for its five scenarios, and task 4.3's third token line reports nothing.
- [x] 2.4 `Adapter installers resolve models through the resolver`: where the value comes
  from, and how the entry point is reached without a `PATH` dependency, stay in prose;
  resolve-before-write, seeding, and the two fail-closed exits move to four ADDED
  requirements (3.4). Body 479 characters against the live 1931.
  - Observable result: one 479-character body, all seven existing scenarios kept, and both
    negative clauses — not from `OPSX_*_MODEL` variables read directly, not by invoking
    the deterministic `opsx-plan` runtime — still stated.
  - Verify: task 4.1's line for this requirement reads `479 1931 7`, task 4.2 reports no
    alteration for its seven scenarios, and task 4.3's fourth token line reports nothing.
- [x] 2.5 `Model configuration resolves without the deterministic runner`: the entry
  point's identity, its single-selector surface, and its dependency discipline stay in
  prose; the output contract, the exit-status contract, and the no-plan/no-write contract
  move to three ADDED requirements (3.5). Body 484 characters against the live 1517.
  - Observable result: one 484-character body, all eleven existing scenarios kept —
    including the five that evidence behaviour now stated in ADDED requirements — and
    "exactly one adapter selector and no other option" still stated as one clause.
  - Verify: task 4.1's line for this requirement reads `484 1517 11`, task 4.2 reports no
    alteration for its eleven scenarios, and task 4.3's fifth token line reports nothing.
- [x] 2.6 `Model selection is stored per adapter and per role for the native roles`: the
  storage shape, the four native roles, both tables, and both file locations stay in
  prose; the unsupported-key surface, its readability, and generic optional-role handling
  move to three ADDED requirements (3.6). Body 497 characters against the live 1782.
  - Observable result: one 497-character body, all seven existing scenarios kept, and both
    locations — `~/.config/opsx-controller/models.toml` and
    `<repo>/.opsx-plan/models.toml` — still named with the machine-local-override
    qualifier.
  - Verify: task 4.1's line for this requirement reads `497 1782 7`, task 4.2 reports no
    alteration for its seven scenarios, and task 4.3's sixth token line reports nothing.

## 3. Split-off behaviours — ADDED requirements

Each task proves the ADDED blocks split out of one requirement: every added body states
one behaviour, stays under 500 characters, keeps `SHALL`/`MUST`, and carries exactly one
new scenario. No compound obligation ("X only when C") may be fragmented across them.

- [x] 3.1 `Model resolution follows a defined precedence order` — two added:
  `Absent values are unresolved and the resolved source is recorded` (369) and
  `Reasoning-variant resolution follows the same precedence ladder` (255).
  - Observable result: emptiness, unresolved-not-defaulted, and reported provenance are in
    one requirement; the `<role>_variant` ladder with `OPSX_<ROLE>_VARIANT` as its final
    source is in another; two new scenarios accompany them.
  - Verify: task 4.1's lines read `369 - 1` and `255 - 1`, and task 4.3's first token
    line reports nothing.
- [x] 3.2 `Resolved identifiers are validated against adapter identifier syntax` — three
  added: `A reported violation does not abort an installation` (343),
  `Reasoning-variant labels are pass-through values` (261), and
  `The known variant label set is advisory, not an admission filter` (492). The
  pass-through obligation keeps its export-and-bake-verbatim half and its
  unresolved/exit half together; the advisory-set requirement keeps "not an admission
  filter", the `xhigh` case, and the advisory finding together.
  - Observable result: a reported finding's consequences are one requirement, the
    pass-through rule is one, and the advisory set is one; three new scenarios.
  - Verify: task 4.1's lines read `343 - 1`, `261 - 1`, `492 - 1`, and task 4.3's second
    token line reports nothing.
- [x] 3.3 `Resolved models are activated for the whole orchestrator process` — one added:
  `Exported model values persist for the whole process` (406), carrying the
  not-per-subprocess clause and the deliberate-re-set exemption with its
  "re-set deterministically before each dispatch that reads it" condition intact.
  - Observable result: persistence and its exemption are one requirement with one new
    scenario; no clause of it was moved into the MODIFIED body instead.
  - Verify: task 4.1's line reads `406 - 1`, and task 4.3's third token line reports
    nothing.
- [x] 3.4 `Adapter installers resolve models through the resolver` — four added:
  `Installers resolve models before the first install write` (162),
  `An installer seeds the configuration file only on a first run` (371),
  `An unresolved required role fails the install closed` (405), and
  `A configuration file the installer cannot read or parse fails it closed` (475). The
  seeding requirement keeps its only-circumstance clause (indicative, as in the live
  text); the unreadable-file requirement carries the no-write guarantee worded "on either
  condition", so the guarantee is not narrowed to that exit alone (design, coverage row
  O9); the unresolved-role requirement keeps its byte-identical-file and
  no-empty-artifact clauses.
  - Observable result: four behaviours, four requirements, four new scenarios, and both
    non-zero exit meanings each in exactly one requirement.
  - Verify: task 4.1's lines read `162 - 1`, `371 - 1`, `405 - 1`, `475 - 1`, and task
    4.3's fourth token line reports nothing.
- [x] 3.5 `Model configuration resolves without the deterministic runner` — three added:
  `The entry point emits shell-evaluable export statements` (268),
  `The entry point's exit status reports configuration failure only` (356), and
  `The entry point reads no plan and writes only the seeded file` (287). The export
  requirement keeps its "for a resolved unsupported role only" clause; the exit-status
  requirement keeps all three configuration-failure conditions with the
  findings-do-not-change-the-status clause; the third keeps the five-member no-side-effect
  list and the one-file seeding rule.
  - Observable result: output, status, and side-effect contracts each in one requirement,
    with three new scenarios.
  - Verify: task 4.1's lines read `268 - 1`, `356 - 1`, `287 - 1`, and task 4.3's fifth
    token line reports nothing.
- [x] 3.6 `Model selection is stored per adapter and per role for the native roles` —
  three added: `Optional, supervised, and escalation role keys are not a supported
  surface` (398), `A configuration file carrying unsupported keys stays readable` (381),
  and `Optional and retired roles are handled generically` (399). All six unsupported keys
  are still named in one clause; the readability promise keeps its
  return-a-value / do-not-reject / do-not-raise trio; generic handling keeps the
  export-if-resolved, unset-if-not, no-surface-obligation, and no-dispatch-consumer
  clauses.
  - Observable result: the prohibition, the readability promise, and generic handling are
    three requirements with three new scenarios, and the six key names survive verbatim.
  - Verify: task 4.1's lines read `398 - 1`, `381 - 1`, `399 - 1`, and task 4.3's sixth
    token line reports nothing.

## 4. Delta hygiene — length, shape, scenario preservation, obligation tokens

- [x] 4.1 Run the length and shape gate over the delta file. It prints one line per
  requirement — `delta-length live-length scenario-count name` — and fails on any body
  over 500 characters, any MODIFIED body not strictly shorter than the live body it
  replaces, any requirement without `SHALL`/`MUST`, and any requirement without a
  scenario. The length check is required because `openspec validate <slug> --strict` does
  not report an over-long MODIFIED replacement that is shorter than the current body
  (design, Context).
  - Observable result: the 22 lines quoted in tasks 2.1–2.6 and 3.1–3.6, then
    `22 delta requirements` and `ok: every body <=500 chars, MODIFIED bodies shorter than
    live, each has SHALL/MUST and a scenario`, exit `0`. Longest body: 498.
  - Verify:

    ```
    python3 -c "
    import re,sys
    cap='adapter-model-configuration'
    p='openspec/changes/condense-adapter-model-configuration-specs/specs/'+cap+'/spec.md'
    def reqs(t):
        out={}
        for blk in re.split(r'^### Requirement: ',t,flags=re.M)[1:]:
            n,rest=blk.split('\n',1)
            out[n.strip()]=rest
        return out
    def body(rest):
        b=re.split(r'^####\s',rest,flags=re.M)[0]
        return '\n'.join(l.strip() for l in b.split('\n') if l.strip() and not re.match(r'^\*\*[^*]+\*\*:',l.strip()))
    D=reqs(open(p).read()); L=reqs(open('openspec/specs/'+cap+'/spec.md').read())
    bad=[]
    for n,rest in D.items():
        t=body(rest); sc=len(re.findall(r'^#### Scenario: ',rest,re.M)); live=len(body(L[n])) if n in L else None
        print('%4d %4s %2d %s'%(len(t),live if live else '-',sc,n))
        if len(t)>500: bad.append(n+': over 500')
        if live and len(t)>=live: bad.append(n+': not shorter than live body')
        if not re.search(r'\b(SHALL|MUST)\b',t): bad.append(n+': no SHALL/MUST')
        if sc==0: bad.append(n+': no scenario')
    print('%d delta requirements'%len(D))
    print('BAD: '+'; '.join(bad) if bad else 'ok: every body <=500 chars, MODIFIED bodies shorter than live, each has SHALL/MUST and a scenario')
    sys.exit(1 if bad else 0)
    "
    ```

- [x] 4.2 Prove scenario preservation. Every scenario of the six rewritten requirements
  must be present with a byte-identical body; the only live scenarios allowed to be absent
  are the five that belong to the two requirements this change does not touch.
  - Observable result: `delta scenarios 60 live missing 5 altered 0 added 16`, then
    `missing are exactly the two untouched requirements: True`, exit `0`.
  - Verify:

    ```
    python3 -c "
    import re,sys
    d=open('openspec/changes/condense-adapter-model-configuration-specs/specs/adapter-model-configuration/spec.md').read()
    l=open('openspec/specs/adapter-model-configuration/spec.md').read()
    def blocks(t):
        out={}
        for x in re.split(r'^#### Scenario: ',t,flags=re.M)[1:]:
            n,r=x.split('\n',1)
            out[n.strip()]=re.split(r'^(?:####|###|## )',r,flags=re.M)[0].strip()
        return out
    L,D=blocks(l),blocks(d)
    untouched=['No configuration file present','Resolution outside a repository','Malformed configuration file fails loudly','Unresolved role blocks the run','Unresolved optional role alone does not block the run']
    missing=[n for n in L if n not in D]
    diff=[n for n in L if n in D and L[n]!=D[n]]
    print('delta scenarios',len(D),'live missing',len(missing),'altered',len(diff),'added',len([n for n in D if n not in L]))
    print('missing are exactly the two untouched requirements:',sorted(missing)==sorted(untouched))
    sys.exit(0 if sorted(missing)==sorted(untouched) and not diff else 1)
    "
    ```

- [x] 4.3 Run the obligation-token loop. Each line samples one rewritten requirement's
  clause groups and asserts that a distinctive phrase from each group survives somewhere
  in the delta file, so a silently dropped rung, key, location, or exit meaning fails
  mechanically instead of surviving to review. It is a sample, not a complete clause
  inventory: a clause group with no token, and any token phrased differently in the
  rewrite, is covered by the matching coverage-table row and by the reviewer's
  clause-by-clause read (design D2 steps 2–3), which is the authority.
  - Observable result: no `LOST[...]` lines, then `tokens ok`, exit `0`.
  - Verify:

    ```
    S=openspec/changes/condense-adapter-model-configuration-specs/specs
    t() { cap="$1"; shift; for x in "$@"; do tr '\n' ' ' < "$S/$cap/spec.md" | tr -s ' ' | grep -qiF -- "$x" || echo "LOST[$cap]: $x"; done; }
    t adapter-model-configuration 'highest precedence first' '`[adapters.<adapter>].<role>`' 'user-global configuration file' '`[defaults].<role>`' 'ambient `OPSX_<ROLE>_MODEL` environment variable' 'take precedence over the ambient environment' '`<role>_variant`' '`OPSX_<ROLE>_VARIANT`' 'whitespace-only after trimming' 'defaulted to an arbitrary model' 'record the source of each resolved value'
    t adapter-model-configuration 'identifier syntax the target adapter accepts' 'each of the four required roles' 'provider-prefixed' '`provider/model` form' 'pass-through value' 'verbatim' 'advisory finding naming the role and the label' 'admission filter' '`xhigh`' 'every violating role' 'remains reserved' 'SHALL NOT stop installing'
    t adapter-model-configuration 'plan-manifest loading and single-change execution' '`OPSX_<ROLE>_MODEL` environment variable' 'always be exported' 'configured-empty' 'whole process' 'subprocess invocations' 're-sets between stage dispatches'
    t adapter-model-configuration 'non-runner model-configuration entry point' '`OPSX_*_MODEL`' 'deterministic `opsx-plan` runtime' 'controller source tree' 'PATH' 'before the first install write' 'partially installed' 'four required roles and their resolved variants' 'only circumstance' 'byte-identical' 'empty model value' 'entire install destination tree' 'not only the agent artifacts' 'cannot be read or cannot be parsed as TOML'
    t adapter-model-configuration 'distinct in name' '`opsx-plan` runtime' 'no plan, no manifest' 'deterministic-runtime dependency' 'one adapter selector and no other option' 'retained model-configuration package' 'second ladder implementation' 'standard library' 'SHALL NOT import, invoke, or embed the runtime' 'shell-evaluable' 'unsupported role' 'configuration-failure status' 'keep state between runs' 'exactly one file' 'controller source tree'
    t adapter-model-configuration 'TOML configuration file' 'keyed by adapter and role' '`controller`, `implementer`, `reviewer`, and `archiver`' '`[adapters.<adapter>]` tables' '`[defaults]` table' '`implementer_escalation`' '`supervised_author`' '`acceptance_reviewer`' '`fixer`' '`verifier`' '`[allowlist]`' 'not be presented as supported in the sample configuration file' 'same tables and key names' 'generically and only generically' 'left explicitly unset' 'no dispatch SHALL consume one' '~/.config/opsx-controller/models.toml' '<repo>/.opsx-plan/models.toml'
    echo "tokens ok"
    ```

  Any `LOST[...]` line is a blocking finding against the task it belongs to.

## 5. Change gate

- [x] 5.1 Validate this change strictly.
  - Observable result: the change is valid under 2.3.0 strict mode, with no
    requirement-length warning attributable to it.
  - Verify: `openspec validate condense-adapter-model-configuration-specs --strict` exits
    `0` and prints `Change 'condense-adapter-model-configuration-specs' is valid`.
- [x] 5.2 Report the delta count and its split.
  - Observable result: `deltaCount 22`, `{'ADDED': 16, 'MODIFIED': 6}` — six rewritten
    requirements, sixteen split-off behaviours, and no `REMOVED` or `RENAMED` delta.
  - Verify:
    `openspec show condense-adapter-model-configuration-specs --json --deltas-only | python3 -c "import json,sys; d=json.load(sys.stdin); from collections import Counter; print('deltaCount', d['deltaCount']); print(Counter(x['operation'] for x in d['deltas']))"`
    prints `deltaCount 22` and `Counter({'ADDED': 16, 'MODIFIED': 6})`.

## 6. Repository gates

- [x] 6.1 Run the Python suite. A prose-only change must not move it.
  - Observable result: `Ran 789 tests`, `OK`, exit `0`.
  - Verify: `python3 -m unittest discover -t . -s tests` exits `0`.
- [x] 6.2 Check the generated phase agents for drift. No agent template is touched here,
  so `--check` must stay clean.
  - Observable result: `ok: 8 generated file(s) up to date`, exit `0`.
  - Verify: `python3 scripts/generate-phase-agents.py --check` exits `0`.

## 7. Delivery scope and post-archive

- [x] 7.1 Confirm the authored set and the untouched surfaces. Authoring adds only
  `openspec/changes/condense-adapter-model-configuration-specs/**`; implementation adds
  exactly one file through `openspec archive`,
  `openspec/specs/adapter-model-configuration/spec.md`. Nothing under `lib/`, `scripts/`,
  `tests/`, `adapters/`, `install.sh`, `openspec/plans/`, `openspec/changes/archive/`, or
  any other capability may change. The only other untracked entries are the pre-existing
  user-owned `.opsx-controller/` and `openspec/changes/adopt-openspec-2-compatibility/**`,
  which this change does not touch. The archive run will print
  `Proposal warnings in proposal.md (non-blocking): ⚠ Consider splitting changes with more
  than 10 deltas` because this batch carries 22 deltas; design D4 records that advisory as
  accepted for the series and it is not a finding.
  - Observable result: the change cannot have altered the behaviour it documents, and the
    authored set is exactly this change's five files (`.openspec.yaml`, `proposal.md`,
    `design.md`, `tasks.md`, and the one delta spec).
  - Verify:
    `git status --porcelain -uall -- openspec/specs openspec/plans openspec/changes/archive lib scripts tests adapters install.sh`
    prints nothing;
    `git status --porcelain -uall -- openspec/changes/condense-adapter-model-configuration-specs | wc -l`
    prints `5`; and `git diff --cached --name-only` prints nothing (nothing is staged).
- [x] 7.2 _Left open: post-archive item, owned by the archiver and the next stage; the six
  over-length live bodies cannot pass `--strict` until the delta merges._ After archive,
  prove the capability validates strictly: the merge must leave no length finding and no
  placeholder-`Purpose` finding, and the corpus must drop from 90 to 84 length findings
  while 13 other capabilities stay red.
  - Observable result: `Specification 'adapter-model-configuration' is valid`, exit `0`,
    and the corpus JSON reports `84` length findings — zero of them this capability's.
  - Verify: `openspec validate adapter-model-configuration --type spec --strict` exits
    `0`, and task 1.1's corpus command prints `84 3 16 14` (the series exit gate's
    `0 failed` is batch 1's `(manual)` task 9.1, not this change's).
  - Evidence (archiver, post-archive 2026-12-10): `openspec validate
    adapter-model-configuration --type spec --strict` exit `0`, `Specification
    'adapter-model-configuration' is valid`; this capability's length findings `6 → 0`,
    corpus length findings `90 → 84`.
