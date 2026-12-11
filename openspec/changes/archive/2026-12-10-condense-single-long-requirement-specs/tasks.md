# Tasks: condense-single-long-requirement-specs

This is batch 1 of 12 (design D3). The delta files are authored with the change,
so the work here is to prove them and to land them: tasks 1–8 are
conductor-implementable and are proved from repository content, and task 9 is
`(manual)` and belongs to the series, not to this change.

Nothing in tasks 1–8 may change a requirement's meaning. A rewrite that fails the
obligation audit is replaced by a further split, never by an argument (design D7).

## 1. Baseline record

- [x] 1.1 Record the corpus baseline this change starts from, so the series exit
  gate in 9.1 has a before value. With this change present the reading is 98
  requirement-length findings over 22 capabilities, 5 placeholder-Purpose
  findings, `8 passed` and `22 failed` out of 30 items — the eighth pass is this
  change's own, and before it existed the line read `7 passed, 22 failed` out of
  29 items.
  - Observable result: the counts are on record before any spec text moves, and a
    later reader can tell a corpus that shrank from a corpus that was never red.
  - Verify: `openspec validate --all --strict --json | python3 -c "import json,sys; d=json.load(sys.stdin); L=[i for it in d['items'] for i in it['issues'] if 'very long' in i['message']]; P=[i for it in d['items'] for i in it['issues'] if 'placeholder' in i['message']]; print(len(L), len(P), d['summary']['totals']['passed'], d['summary']['totals']['failed'])"`
    prints `98 5 8 22`.

## 2. Condensed requirements — one delta each

Each task proves one capability's single MODIFIED delta: body at most 500
characters under the validator's own extraction, every existing scenario name
kept, and every enumerated obligation still present.

- [x] 2.1 `bounded-compile-prompt-context`: the prompt-bounding objectives stay
  retired, and the read-only validation obligation and archive-size limit stay in
  prose (design D1, coverage table).
  - Observable result: one 493-character body, three preserved scenarios, four
    forbidden mandates and the size limit still named.
  - Verify: the capability token loop in 5.2 passes for
    `bounded-compile-prompt-context`.
- [x] 2.2 `plan-manifest-lifecycle`: no manifest, JSON state, or
  supervisor-written completion record is required; historical artifacts are
  retained untouched.
  - Observable result: one 484-character body, two preserved scenarios, all five
    prohibited artifacts still named.
  - Verify: the capability token loop in 5.2 passes for
    `plan-manifest-lifecycle`.
- [x] 2.3 `plan-operator-cli`: no `opsx-plan` command surface, no operator
  documentation describing one, and no alias, shim, or wrapper reintroduction. The
  twelve-item surface list stays in prose; only the sentence without a
  `SHALL`/`MUST` is dropped, and its routing survives verbatim in the preserved
  scenario.
  - Observable result: one 410-character body, two preserved scenarios, all twelve
    surfaces still enumerated.
  - Verify: the capability token loop in 5.2 passes for `plan-operator-cli`.

## 3. Split requirements — MODIFIED plus ADDED

Each task proves one split: the MODIFIED requirement keeps the original name and
all existing scenarios, and each new behaviour is an ADDED requirement that states
one behaviour with its own scenario.

- [x] 3.1 `adapter-aware-plan-compilation`: the retirement and
  no-prerequisite obligation stays in the MODIFIED block; the structural check
  (slugs, dependencies, phase membership, document shape, read-only validator,
  writes nothing) becomes "Superseded structural checks are read-only validation".
  - Observable result: MODIFIED at 497 characters with its three scenarios, one
    ADDED at 300 characters, no obligation left unplaced.
  - Verify: the capability token loop in 5.2 passes for
    `adapter-aware-plan-compilation`.
- [x] 3.2 `durable-plan-supervision`: the retirement and the seven forbidden
  supervision surfaces stay in the MODIFIED block; the native authority, its six
  owned records, the four owning capabilities, and the inert-store obligation
  become "Native execution authority absorbs the retired supervision contract".
  - Observable result: MODIFIED at 419 characters with its two scenarios, one
    ADDED at 420 characters, `left in place` and `read as authority` both in the
    corpus.
  - Verify: the capability token loop in 5.2 passes for
    `durable-plan-supervision`.
- [x] 3.3 `orchestrator-module-layout`: the retirement and the five forbidden
  constraints stay in the MODIFIED block, and the prohibition keeps its original
  scope qualifier — "no requirement **derived from this capability** SHALL
  constrain" — so it stays capability-scoped rather than becoming repository-wide.
  The seven retained Python surfaces and their stdlib-only obligation become
  "Retained repository Python surfaces stay stdlib-only", carrying the original
  clause verbatim, ambiguity included; the one modal conversion ("remain" to "SHALL
  remain") is recorded as row O7 in the coverage table.
  - Observable result: MODIFIED at 297 characters with its two scenarios, one
    ADDED at 309 characters naming all seven paths.
  - Verify: the capability token loop in 5.2 passes for
    `orchestrator-module-layout` (it includes `derived from this capability`).
- [x] 3.4 `per-change-conclusion-command`: the retirement, the six excluded
  surfaces, and the no-alias obligation stay in the MODIFIED block; the upstream
  per-change route, the two supported model-level routes, and the historical-wording
  rule become "Per-change work and model-level routes replace the conductor".
  - Observable result: MODIFIED at 471 characters with its three scenarios, one
    ADDED at 433 characters.
  - Verify: the capability token loop in 5.2 passes for
    `per-change-conclusion-command`.
- [x] 3.5 `dsh-adapter`: four behaviours, four requirements. MODIFIED keeps the two
  install modes and their "nothing else" rule with all five scenarios; ADDED
  requirements carry "installs no executable artifact" (476 characters),
  "verifies and previews without writing" (340), and "removes attributed role files
  only" (448). That last one keeps both premises the live text gives for leaving a
  shim on disk — the repository ships no shim source **and** an installed shim
  carries no generator marker — so its rule reads as the conditional it is, not as
  an unconditional "leave it on disk".
  - Observable result: the dsh installer's inventory, authoring-only prohibition,
    verify/dry-run semantics, marker-based removal, unattributed reporting, zero
    exit, and usage failure are each in exactly one requirement.
  - Verify: the capability token loop in 5.2 passes for `dsh-adapter` (it includes
    `carries no generator marker` and `install the shared payload`).

## 4. Placeholder Purposes — direct main-spec edits

These two edits are not deltas: 2.3.0 reads a delta `## Purpose` only when the
capability is created, so the repair is a direct edit to the main spec (design
D6). They are in this batch because it already rewrites those two files.

Both tasks are verified **narrowly, before archive**: the checkable property at
this point is that the placeholder sentence is gone, not that the capability
validates strictly, because the over-length body is still live until the delta is
archived and `--strict` therefore still exits `1` with a length warning. Making
those the pass condition would invite the wrong remedy — editing the body directly
instead of archiving the delta, which D5 rejects. The full strict pass for both
capabilities is task 8.3, after archive.

- [x] 4.1 Replace the `TBD - created by archiving change …` Purpose in
  `openspec/specs/plan-manifest-lifecycle/spec.md` with a Purpose of at least 50
  characters that states what the capability now constrains. Leave the requirement
  body alone: the delta carries it.
  - Observable result: the capability has a written Purpose, no placeholder
    warning remains, and the body is untouched so the delta still applies.
  - Verify (pre-archive, placeholder absence only):
    `openspec validate plan-manifest-lifecycle --type spec --strict 2>&1 | grep -c 'Purpose section is still a placeholder'`
    prints `0`, and `git diff --numstat -- openspec/specs/plan-manifest-lifecycle/spec.md`
    shows one or two added lines inside `## Purpose` and no removal or rewrite
    under `## Requirements`.
- [x] 4.2 Replace the placeholder Purpose in
  `openspec/specs/plan-operator-cli/spec.md` the same way, with the same body
  restraint.
  - Observable result: the capability has a written Purpose, no placeholder
    warning remains, and the body is untouched.
  - Verify (pre-archive, placeholder absence only):
    `openspec validate plan-operator-cli --type spec --strict 2>&1 | grep -c 'Purpose section is still a placeholder'`
    prints `0`, and `git diff --numstat -- openspec/specs/plan-operator-cli/spec.md`
    shows additions confined to `## Purpose`.

## 5. Delta hygiene — length, shape, scenario preservation, obligation tokens

- [x] 5.1 Run the combined hygiene gate over all eight delta files. It fails on any
  requirement body over 500 characters, any requirement without `SHALL`/`MUST`, any
  requirement without a scenario, and any capability whose delta drops a scenario
  the main spec still has. The length check is required because
  `openspec validate <slug> --strict` does **not** report an over-long MODIFIED
  replacement that is shorter than the current body (design Context).
  - Observable result: `ok: every delta requirement <=500 chars, has SHALL/MUST and
    a scenario, and keeps every existing scenario`, exit `0`.
  - Verify:

    ```
    python3 - <<'PY'
    import re,sys,glob,os
    root='openspec/changes/condense-single-long-requirement-specs/specs'
    bad=[]
    for p in sorted(glob.glob(root+'/*/spec.md')):
        cap=p.split('/')[-2]
        for blk in re.split(r'^### Requirement: ', open(p).read(), flags=re.M)[1:]:
            name,rest=blk.split('\n',1)
            body=re.split(r'^####\s', rest, flags=re.M)[0]
            text='\n'.join(l.strip() for l in body.split('\n') if l.strip() and not re.match(r'^\*\*[^*]+\*\*:', l.strip()))
            scens=re.findall(r'^#### Scenario: (.+)$', rest, re.M)
            if len(text)>500: bad.append(f'{cap}: {name.strip()}: {len(text)} chars')
            if not re.search(r'\b(SHALL|MUST)\b', text): bad.append(f'{cap}: {name.strip()}: no SHALL/MUST')
            if not scens: bad.append(f'{cap}: {name.strip()}: no scenario')
        main=f'openspec/specs/{cap}/spec.md'
        if os.path.exists(main):
            ms=re.findall(r'^#### Scenario: (.+)$', open(main).read(), re.M)
            ds=re.findall(r'^#### Scenario: (.+)$', open(p).read(), re.M)
            missing=[s for s in ms if s not in ds]
            if missing: bad.append(f'{cap}: scenarios dropped: {missing}')
    print('\n'.join(bad) if bad else 'ok: every delta requirement <=500 chars, has SHALL/MUST and a scenario, and keeps every existing scenario')
    sys.exit(1 if bad else 0)
    PY
    ```

    At authoring time this prints
    `ok: every delta requirement <=500 chars, has SHALL/MUST and a scenario, and
    keeps every existing scenario`, over 15 requirements, the longest at 497.
- [x] 5.2 Run one obligation-token loop per capability. Each loop samples the
  original clauses: it asserts that a distinctive phrase from each clause **group**
  survives somewhere in the delta file, so a silently dropped enumeration item
  fails mechanically instead of surviving to review. It is a sample, not a
  complete clause inventory — a clause group with no token, and any token phrased
  differently in the rewrite, is covered by the matching coverage-table row and by
  the reviewer's clause-by-clause read (design D2 steps 2–3), which is the
  authority. A missing token is either restored or recorded in the coverage table
  with a locus that carries it.
  - Observable result: every loop prints nothing and the final `echo` prints
    `tokens ok`, exit `0`.
  - Verify:

    ```
    S=openspec/changes/condense-single-long-requirement-specs/specs
    t() { cap="$1"; shift; for x in "$@"; do tr '\n' ' ' < "$S/$cap/spec.md" | grep -qiF -- "$x" || echo "LOST[$cap]: $x"; done; }
    t adapter-aware-plan-compilation 'treated as retired' 'plan authoring, plan review, or split verification' 'TOML' 'compile adapter' 'compile client' 'exact and unique change slugs' 'resolvable dependencies' 'phase membership' 'valid document shape' 'plan-authoring-guidance' 'writes nothing' 'not be a prerequisite'
    t bounded-compile-prompt-context 'prompt budget' 'example-selection order' 'archived-plan exclusion' 'argv-size guard' 'direct read' 'self-check cost or content' 'treated as retired'
    t dsh-adapter '--global' '--project <path>' 'support README' 'plan-authoring.md' 'nothing else' 'authoring-only' 'worker shim' 'opsx-implementer' 'opsx-reviewer' 'opsx-archiver' 'plan_validator.py' 'opsx-validate' 'shared-orchestrator-installation' 'install the shared payload' 'marker comment' 'carries no generator marker' 'no shim source' 'exit zero' 'usage message' 'retained inventory'
    t durable-plan-supervision 'No requirement of this capability SHALL apply' 'supervision ledger' 'supervised job' 'watchdog' 'supervised service' 'supervised agent' 'broker-mediated approval' 'supervision projection' 'run ledger' 'human gates' 'acceptance tiers' 'review convergence' 'split materialization' 'handoff record' 'read as authority' 'model configuration'
    t orchestrator-module-layout 'No requirement of this capability SHALL apply' 'derived from this capability' 'deterministic entrypoint' 'runtime package' 'supervisor package' 'module layout' 'import direction' 'entrypoint surface' 'test mirroring' 'partial-install diagnosis' 'stdlib-only' 'import outside the repository' 'covered by their own capabilities' 'lib/install-common.sh'
    t per-change-conclusion-command 'ordered step list' 'retry budget' 'one invocation' 'installer inventory entry' 'generated output' 'live operator instruction' 'deprecation shim' 'forwarding wrapper' 'upstream OpenSpec commands and skills' 'named Markdown implementation plan' 'standalone already-authored change' 'retain their existing wording'
    t plan-manifest-lifecycle 'No requirement of this capability SHALL apply' 'kept in step' 'JSON execution state' 'supervisor-written completion record' 'core/plan-authoring.md' 'retained untouched'
    t plan-operator-cli 'No requirement of this capability SHALL apply' 'command surface' 'exit-code contract' 'plan resolution order' 'batch gate' 'model-inspection' 'autopilot' 'no operator documentation' 'as an alias, a shim, or a compatibility'
    echo "tokens ok"
    ```

    Any `LOST[...]` line is a blocking finding against the task it belongs to.

## 6. Change gate

- [x] 6.1 Validate this change strictly.
  - Observable result: the change is valid under 2.3.0 strict mode, with no
    requirement-length warning attributable to these eight capabilities.
  - Verify: `openspec validate condense-single-long-requirement-specs --strict`
    exits `0` and prints `Change 'condense-single-long-requirement-specs' is
    valid`.

## 7. Repository gates

- [x] 7.1 Run the Python suite. Prose-only changes must not move it.
  - Observable result: `Ran 789 tests`, `OK`, exit `0`.
  - Verify: `python3 -m unittest discover -t . -s tests` exits `0`.
- [x] 7.2 Check the generated phase agents for drift. No agent template is touched
  here, so `--check` must stay clean.
  - Observable result: `ok: 8 generated file(s) up to date`, exit `0`.
  - Verify: `python3 scripts/generate-phase-agents.py --check` exits `0`.

## 8. Delivery scope and series coordination

- [x] 8.1 Confirm the diff is specification prose and this change's directory only.
  Authoring adds only `openspec/changes/condense-single-long-requirement-specs/**`;
  implementation adds the eight `openspec/specs/<capability>/spec.md` files through
  `openspec archive` plus the two direct Purpose edits of section 4. Nothing under
  `lib/`, `scripts/`, `tests/`, `adapters/`, `install.sh`, `openspec/plans/`, or
  `openspec/changes/archive/` may change. The archive run will print
  `Proposal warnings in proposal.md (non-blocking): ⚠ Consider splitting changes
  with more than 10 deltas` because this batch carries 15 deltas; design D4 records
  that advisory as accepted for the series and it is not a finding.
  - Observable result: the change cannot have altered the behaviour it documents,
    the authored set is exactly this change's twelve files, and the one advisory
    the CLI prints is already accounted for.
  - Verify: before implementation,
    `git status --porcelain -uall -- openspec/specs openspec/plans openspec/changes/archive lib scripts tests adapters install.sh`
    prints nothing;
    `git status --porcelain -uall -- openspec/changes/condense-single-long-requirement-specs | wc -l`
    prints `12`; and after archive, `git show --stat --name-only HEAD` lists
    exactly this change's directory plus the eight
    `openspec/specs/<capability>/spec.md` paths named above and nothing else.
- [x] 8.2 Record and honour the operator's supersession ruling on
  `openspec/changes/adopt-openspec-2-compatibility` (design, *Series
  coordination*; dated 2026-12-10). This series supersedes that change's
  spec-rewrite tasks 5.1–5.22 **in full**, across all 22 capabilities — not only
  the eight here. The sibling keeps its CLI-compatibility work, must drop those
  tasks, and must shrink its Modified Capabilities list to whatever deltas it
  still carries. **This change cannot edit that directory**: it belongs to another
  owner, the supersession is not reflected there yet, and the ruling takes effect
  only when that owner acts on it.
  - Observable result: the ruling, its reason, and its ordering constraint are
    recorded on this side; this change still touches nothing in the sibling, and
    nobody reads the supersession as already applied over there.
  - Verify: `git status --porcelain openspec/changes/adopt-openspec-2-compatibility`
    is unchanged from before this change's implementation; `ls openspec/changes/adopt-openspec-2-compatibility/specs`
    prints only `openspec-cli-compatibility`; and
    `grep -c '5.1–5.22' openspec/changes/condense-single-long-requirement-specs/design.md`
    is positive, so the ruling is on record here even though it is not on record
    there.
  - Ordering constraint: this batch archives **before** that change. If the sibling
    lands first, it writes differently-worded bodies into these eight specs and
    this batch's MODIFIED blocks — written against `d699b35` — would replace them
    with no record that two rewrites occurred.
- [x] 8.3 After archive, prove both Purpose-edited capabilities validate strictly. _Left open: post-archive item, owned by the archiver and the next stage; the over-length live body cannot pass `--strict` until the delta merges._
  This is the full check task 4.1/4.2 deliberately cannot make before archive: the
  over-length body is still live until the delta merges, so `--strict` is red
  beforehand for a reason that is not a defect.
  - Observable result: `plan-manifest-lifecycle` and `plan-operator-cli` each pass
    `--strict` with no length and no Purpose finding, which is what makes the two
    direct Purpose edits of section 4 complete rather than half-done.
  - Verify: `openspec validate plan-manifest-lifecycle --type spec --strict` and
    `openspec validate plan-operator-cli --type spec --strict` each exit `0`.
  - Evidence (2026-12-10, after this archive's delta merge): both commands exit `0`
    — `Specification 'plan-manifest-lifecycle' is valid`, `Specification
    'plan-operator-cli' is valid`.

## 9. Series exit gate — `(manual)`, stays unchecked on this change

- [ ] 9.1 **(manual)** _Left open: series exit gate, belongs to the 12-change series after batch 12 archives, not to this change._ After batch 12 archives, run the corpus gate from a clean
  `HEAD` and record the totals. This is finding F1's closure condition, and it
  cannot pass here: 14 capabilities still carry 90 over-length requirements until
  the other eleven batches land. The expected line is `<n> passed, 0 failed`, where
  `n` is 28 specs plus however many changes are active at that moment — F1 recorded
  `Totals: 30 passed, 0 failed` under 1.9.0 when two changes were active, so the
  passing count is context-dependent while `0 failed` is not.
  - Observable result: F1 is closed by a green corpus, on evidence, and this change
    never claimed it early.
  - Verify: `openspec validate --all --strict` exits `0` and its last line matches
    `Totals: [0-9]+ passed, 0 failed`; until then the task stays unchecked and any
    report of this change states that `openspec validate --all --strict` is still
    red.
