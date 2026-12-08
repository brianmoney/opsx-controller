# Tasks: replace-plan-compile-dependency-with-readonly-validation

Every task is complete only when the named command runs and produces the stated
result. No production runtime module, installer, manifest, or plan document is
edited. These tasks describe planned work: nothing here is complete yet.

Ordering rule, stated as intent rather than Git ceremony: no instruction source
may name a tool that does not exist in the working tree at the moment it is
written. The validator source (`scripts/plan_validator.py`, `scripts/opsx-validate`)
and its tests land first in the round and the validator test suite must pass
before any instruction source is edited; only then are the instruction edits in
section 3 applied. A single-change archive produces one commit at archive time,
so "before" means ordered within the round, proven by the validator's tests
passing before the instruction edits — not a separate commit. The archiver's
single archive commit at the end contains both, in validator-first order. A
separate mid-change commit is neither required nor authorized: the implementer
commits nothing, and no instruction edit is made against a working tree where
`scripts/opsx-validate` is absent or its tests fail.

## 1. Validator source

- [x] 1.1 Add `scripts/plan_validator.py`: a stdlib-only structural reader for
  the documented plan shape (frontmatter scalars and block sequences, ATX
  `##`/`###` headings, per-change `**Field:**` paragraphs, the documented
  `split_authorizations` mapping), the check set in `design.md` D4 and D4a with
  its diagnostic codes declared as one module-level constant set, `main(argv)`
  returning exit `0` (valid), `1` (diagnostics), and `2` (usage/IO), and
  diagnostics printed one per line as
  `<plan-path>:<line>: <CODE>: <message>`, sorted by line then code. The module
  imports only the standard library and never imports `orchestrator`,
  `lib.orchestrator`, or `lib.supervisor`. Verify:
  `python3 scripts/plan_validator.py openspec/plans/agent-first-architecture-overhaul-plan.md`
  prints nothing and exits 0, and `python3 scripts/plan_validator.py` exits 2 with
  a usage message.

- [x] 1.2 Add `scripts/opsx-validate` as an executable (`chmod 0755`)
  `#!/usr/bin/env python3` shim that resolves `plan_validator.py` from its own
  directory first, then from `../lib/opsx-controller/plan_validator.py`, then from
  `../lib/plan_validator.py`, each relative to its resolved path; delegates
  `main`; and propagates the module's exit code. When no module resolves it
  reports the searched paths and exits 2. It does not reuse the `opsx-plan` name
  and imports nothing outside the standard library. Verify:
  `test -x scripts/opsx-validate` succeeds,
  `./scripts/opsx-validate openspec/plans/agent-first-architecture-overhaul-plan.md`
  exits 0, and `./scripts/opsx-validate` exits 2.

## 2. Validator tests

Each task below names the cases it adds; a case is a fixture document (or an
invocation) plus an assertion on the exit code and on the diagnostic text.

- [x] 2.1 Add the `tests/scripts/` package with `__init__.py` and
  `tests/scripts/test_plan_validator.py`. Add the valid-document cases: the
  overhaul plan at `openspec/plans/agent-first-architecture-overhaul-plan.md` and
  a small valid fixture plan both exit 0 with no diagnostic printed, and a valid
  fixture carrying `human_gates` and a well-formed `split_authorizations` entry
  exits 0. Verify:
  `python3 -m unittest tests.scripts.test_plan_validator -v` exits 0 and the run
  names the valid-document tests.

- [x] 2.2 Add the document-shape rejections, each a fixture and an assertion that
  the validator exits 1 and names the offending subject: missing frontmatter
  (`FRONTMATTER_MISSING`), malformed frontmatter (`FRONTMATTER_MALFORMED`), a
  missing required section — using `## Capability Ownership` and
  `## Overall Completion Criteria` (`SECTION_MISSING`), a duplicated section
  (`SECTION_DUPLICATE`), a malformed `### Change:` heading
  (`CHANGE_HEADING_MALFORMED`), a duplicate change slug
  (`CHANGE_SLUG_DUPLICATE`), a change outside every phase
  (`CHANGE_OUTSIDE_PHASE`), a phase with no change block
  (`PHASE_WITHOUT_CHANGES`), a missing change-body field and a duplicated
  change-body field (`CHANGE_FIELD_MISSING`, `CHANGE_FIELD_DUPLICATE`). Verify:
  `python3 -m unittest tests.scripts.test_plan_validator -v` exits 0 and the run
  names each of these ten tests.

- [x] 2.3 Add the acceptance and gate cases: a plan `acceptance` value outside
  `poc`/`phase`/`release` and a node `**Acceptance:**` value outside the same
  domain (both `ACCEPTANCE_INVALID`, the node case naming the change slug), an
  unknown `human_gates` slug (`HUMAN_GATE_UNKNOWN`), a duplicate `human_gates`
  entry (`HUMAN_GATE_DUPLICATE`), and a valid gate resolution that exits 0.
  Verify: `python3 -m unittest tests.scripts.test_plan_validator -v` exits 0 and
  the run names these five tests.

- [x] 2.4 Add the dependency cases: an unknown dependency slug
  (`DEPENDENCY_UNKNOWN`, naming the slug and its dependent), a dependency cycle
  (`DEPENDENCY_CYCLE`, naming the cycle's slugs), a self-dependency
  (`DEPENDENCY_CYCLE`), and a `Phase N` reference to an undeclared phase
  (`DEPENDENCY_PHASE_UNKNOWN`). Verify:
  `python3 -m unittest tests.scripts.test_plan_validator -v` exits 0 and the run
  names these four tests.

- [x] 2.5 Add the split-authorization cases. One valid entry is accepted (exit 0,
  covered by 2.1); then each malformed variant is its own fixture and asserts
  exit 1 with a diagnostic naming the split field: an entry with no declared
  parent (`SPLIT_PARENT_UNKNOWN`), two entries naming one parent
  (`SPLIT_PARENT_DUPLICATE`), an empty child list and a single child
  (`SPLIT_CHILD_INVALID`), a child equal to its parent (`SPLIT_CHILD_INVALID`), a
  duplicate child inside one entry (`SPLIT_CHILD_INVALID`), a child declared by
  two entries (`SPLIT_CHILD_INVALID`), a malformed child slug in four separate
  cases — an underscore separator or other non-kebab-case punctuation, an
  uppercase letter, embedded whitespace, and a leading digit
  (`SPLIT_CHILD_INVALID` in each), a foreign key in `child_dependencies` or
  `obligation_map` (`SPLIT_FIELD_INVALID`), a child depending on the parent
  (`SPLIT_DEPENDENCY_ON_PARENT`), a dependency resolving to nothing
  (`SPLIT_DEPENDENCY_UNKNOWN`), a parent predecessor kept by no child
  (`SPLIT_PREDECESSOR_DROPPED`), a child-graph cycle (`SPLIT_CYCLE`), an
  obligation identifier that does not appear in the parent's `**Scope:**` or
  `**Success parameters:**` text (`SPLIT_OBLIGATION_UNKNOWN`), one identifier
  mapped to two children (`SPLIT_OBLIGATION_DUPLICATE`), a child with an empty
  obligation list (`SPLIT_OBLIGATION_EMPTY`), and three distinct `aggregate_exit`
  cases — an empty value, a whitespace-only value, and a value that is only a
  comment (`SPLIT_AGGREGATE_EXIT_EMPTY` in each) — and a missing required split
  field (`SPLIT_FIELD_MISSING`). The whitespace-only and comment-only cases exist
  so "non-empty after trimming" is proven against trimming and comment stripping,
  not only against the zero-length string. Verify:
  `python3 -m unittest tests.scripts.test_plan_validator -v` exits 0 and the run
  names every split variant test, including each of the four malformed child slug
  cases and all three `aggregate_exit` cases.

- [x] 2.6 Add the input-error cases, each asserting exit 2 and distinguishing it
  from a validation failure: no argument, a second argument, a nonexistent path,
  a directory path, an unreadable file (mode `0000`, skipped when the test runs
  as root), and a file whose bytes are not valid UTF-8. Verify:
  `python3 -m unittest tests.scripts.test_plan_validator -v` exits 0 and the run
  names these six tests.

- [x] 2.7 Add the invocation-form and exit-contract cases: for the valid plan and
  for every rejection fixture, `python3 scripts/opsx-validate <plan>` and the
  executable `./scripts/opsx-validate <plan>` produce the same stdout and the same
  exit code; every failure exits non-zero and every diagnostic line matches
  `^<path>:<line>: [A-Z_]+: ` and names its offending slug, edge, gate, section,
  or split field; and a generated large plan (at least 500 change blocks) is read
  whole — its final change's duplicate slug is reported, proving no truncation.
  Verify: `python3 -m unittest tests.scripts.test_plan_validator -v` exits 0 and
  the run names the parity, format, and large-plan tests.

- [x] 2.8 Add the code-coverage assertion, in two parts. (a) Set equality: the
  union of diagnostic codes emitted across the whole fixture corpus equals the
  module's declared code constant set, so no code exists without a rejection case
  and no case asserts an undeclared code. (b) Per-code enumeration: because
  several fixtures legitimately emit more than one code — one malformed split
  entry can raise a child-slug, a key, and an `aggregate_exit` diagnostic at once
  — code-set equality alone cannot prove that each split diagnostic has a case
  that targets it deliberately. So the test SHALL parameterise one named fixture
  per declared split diagnostic code, enumerated explicitly in the test rather
  than derived from the emitted set: `SPLIT_PARENT_UNKNOWN`,
  `SPLIT_PARENT_DUPLICATE`, `SPLIT_CHILD_INVALID`, `SPLIT_FIELD_INVALID`,
  `SPLIT_DEPENDENCY_ON_PARENT`, `SPLIT_DEPENDENCY_UNKNOWN`,
  `SPLIT_PREDECESSOR_DROPPED`, `SPLIT_CYCLE`, `SPLIT_OBLIGATION_UNKNOWN`,
  `SPLIT_OBLIGATION_DUPLICATE`, `SPLIT_OBLIGATION_EMPTY`,
  `SPLIT_AGGREGATE_EXIT_EMPTY`, `SPLIT_FIELD_MISSING` — each mapped to the fixture
  in 2.5 that must produce it, so a deleted or renamed fixture fails by name. A
  split code missing from that explicit mapping SHALL fail the test even when the
  emitted code set still matches. Verify:
  `python3 -m unittest tests.scripts.test_plan_validator -v` exits 0 and the run
  names the code-coverage test; then delete one split fixture locally and confirm
  the test fails, and remove one entry from the explicit split-code mapping and
  confirm the test fails even though the emitted set is unchanged.

- [x] 2.9 Add the drift guard: read `core/plan-authoring.md`, extract every
  documented section heading name and change-body field name, and assert each one
  appears in the validator's required-section and required-field constants, so a
  documented section added to the reference fails the suite until the validator
  checks it. Verify:
  `python3 -m unittest tests.scripts.test_plan_validator -v` exits 0 and the run
  names the reference-parity test.

- [x] 2.10 Add the read-only and no-process proof, in three parts. (a) Snapshot
  the full worktree state — a recursive manifest of every path under the
  repository root recording relative path, size, and `st_mtime_ns`, excluding
  nothing, plus the output of `git status --porcelain --ignored` — run the
  validator twice in a row over the overhaul plan and over one rejection fixture
  (with `PYTHONDONTWRITEBYTECODE=1` so the harness's own import of the module
  writes no bytecode), snapshot again, and require the two manifests and the two
  `git status` outputs to be byte-identical. (b) Assert the two runs' stdout is
  byte-identical. (c) Parse the module's syntax tree and assert: imports are an
  **allowlist** — any module outside the declared set fails, so `subprocess`,
  `pty`, `multiprocessing`, `commands`, `asyncio`, and any network module fail
  without being named on a denylist; no `open(` call carries a write mode and no
  `os.open` carries a write flag; no filesystem-mutating call appears
  (`os.remove`, `os.unlink`, `os.rename`, `os.replace`, `os.mkdir`,
  `os.makedirs`, `os.rmdir`, `os.chmod`, `os.link`, `os.symlink`, `os.truncate`,
  `os.utime`, `shutil.*`, `pathlib` write/touch/mkdir/unlink/rename, and
  `tempfile`); no process-execution attribute appears (`os.system`, `os.popen`,
  `os.exec*`, `os.spawn*`, `os.fork`, `os.posix_spawn`, `os.posix_spawnp`); and
  no `orchestrator`, `lib.orchestrator`, or `lib.supervisor` import exists.
  Record in the test's docstring that this is a static-plus-manifest reduction,
  not a proof: a write performed through an allowed module and an unanalysed call
  path would not be caught. Verify:
  `python3 -m unittest tests.scripts.test_plan_validator -v` exits 0 and the run
  names the worktree, output-stability, and import-allowlist tests.

## 3. Instruction sources

The ordering gate: no task in this section starts until the validator suite of
section 2 passes over the working tree as it stands. That gate is proved by the
recorded test run, not by a separate commit, and it is re-proved when an
instruction edit is re-verified.

- [x] 3.1 Update `adapters/opencode/commands/opsx-plan.md`: replace `Compile
  self-check:` with `Validator self-check:` naming `scripts/opsx-validate <doc>`
  from the checkout and `opsx-validate <doc>` on `PATH`, with no
  `~/.local/bin/opsx-plan` invocation; change the frontmatter description to the
  document the validator accepts; make self-verification step 6 and the
  final-response bullets report the validator result; replace the
  `opsx-plan run <plan> --dry-run` reminder with a statement that no compile or
  dry-run step is required. Verify:
  `grep -n "opsx-plan compile\|dry-run\|Compile self-check" adapters/opencode/commands/opsx-plan.md`
  returns no match and the same grep for `opsx-validate` returns a match.

- [x] 3.2 Update `core/plan-authoring.md`: state that the Markdown document is the
  direct input to the model-level `opsx-orchestrator`; drop "compilable" and the
  compiler reader from the document-structure intro; replace the eleven
  machine-read compile rules with the validator-checked structural rules; state
  that `## Capability Ownership` is required in every implementation plan with an
  optional disposition table; reduce the dependency forms to exact slugs,
  `Phase N`, and `None.`; state that a split obligation identifier must be text
  the parent change already carries in its `**Scope:**` or `**Success
  parameters:**` paragraph, that a parent predecessor must survive on at least one
  child, and that completeness of the obligation map remains the orchestrator's
  and materializer's judgment rather than a validator result; replace
  self-verification steps 3 and 4 with the validator self-check and the honest
  unavailable report; delete the `## TOML Manifest Authoring` section and its
  `opsx-plan-manifest` pointer. Verify:
  `grep -n "opsx-plan compile\|eleven machine-read\|opsx-plan-manifest\|compilable" core/plan-authoring.md`
  returns no match, and the file names `scripts/opsx-validate`.

- [x] 3.3 Update the Claude authoring surface:
  `adapters/claude-code/skills/opsx-plan/SKILL.md` and
  `adapters/claude-code/agents/opsx-plan-author.md` replace the compile self-check
  with the validator self-check (entry-point resolution, diagnostic fixing,
  honest unavailable report) and stop describing a compile result as the only
  truthful success report; `plugins/opsx-controller/skills/opsx-plan/SKILL.md`
  carries the same replacement so the plugin copy is not a stale variant. Verify:
  `grep -n "opsx-plan compile" adapters/claude-code/skills/opsx-plan/SKILL.md adapters/claude-code/agents/opsx-plan-author.md plugins/opsx-controller/skills/opsx-plan/SKILL.md`
  returns no match and each file names `opsx-validate`.

- [x] 3.4 Update `adapters/codex-cli/skills/opsx-plan/SKILL.md`: replace the
  `Compile self-check:` section with the validator self-check, change the "no
  compile adapter is available" report to "no validator entry point resolves",
  and make the final-response bullets report the validator result. Regenerate the
  checked-in plugin bundle with `bash adapters/codex-cli/install.sh --plugin` so
  `adapters/codex-cli/plugin/skills/opsx-plan/SKILL.md` and
  `adapters/codex-cli/plugin/opsx-controller/plan-authoring.md` match their
  sources (do not hand-edit the generated copies). Verify:
  `diff adapters/codex-cli/skills/opsx-plan/SKILL.md adapters/codex-cli/plugin/skills/opsx-plan/SKILL.md`
  and `diff core/plan-authoring.md adapters/codex-cli/plugin/opsx-controller/plan-authoring.md`
  both report no difference, and the Codex skill names `opsx-validate`.

- [x] 3.5 Update `adapters/opencode/agents/opsx-orchestrator.md`: the split
  requirement's verification item becomes
  "run `opsx-validate <PLAN_PATH>` (or `scripts/opsx-validate` from the checkout)
  at the committed revision, verifying the validated node set is exactly the
  chosen nodes, the parent is absent, and every edge matches the approved map",
  the "Do not dispatch any child until …" sentence names the validated node/edge
  set and hash rather than a compiled graph, and the obligation-map item states
  that the validator proves the declared partition while the orchestrator still
  proves completeness against the parent's text. Verify:
  `grep -n "opsx-plan compile\|compiled graph" adapters/opencode/agents/opsx-orchestrator.md`
  returns no match in the split section and `grep -n "opsx-validate"` returns the
  replacement.

- [x] 3.6 Update `adapters/opencode/agents/opsx-split-materializer.md`: the Commit
  and verify bullet that runs `opsx-plan compile … --force` becomes
  `opsx-validate <PLAN_PATH>` with the same node/parent/edge assertions and
  `blocked` when the entry point does not resolve; rename the output contract's
  `graph.compile_exit` to `graph.validate_exit`; state that a validator pass does
  not replace the materializer's own obligation-completeness and predecessor-need
  judgment. Verify:
  `grep -n "opsx-plan compile\|compile_exit" adapters/opencode/agents/opsx-split-materializer.md`
  returns no match and `grep -n "opsx-validate\|validate_exit"` returns both
  replacements.

- [x] 3.7 Add the no-remaining-compile-requirement parity test in
  `tests/scripts/test_plan_validator.py`: over the exact owned instruction set
  (`adapters/opencode/commands/opsx-plan.md`, `core/plan-authoring.md`,
  `adapters/claude-code/skills/opsx-plan/SKILL.md`,
  `adapters/claude-code/agents/opsx-plan-author.md`,
  `plugins/opsx-controller/skills/opsx-plan/SKILL.md`,
  `adapters/codex-cli/skills/opsx-plan/SKILL.md`,
  `adapters/opencode/agents/opsx-orchestrator.md`,
  `adapters/opencode/agents/opsx-split-materializer.md`), assert that no file
  states a compile self-check, a `opsx-plan compile` invocation, or a manifest as
  a requirement for authoring or split proof, and that each file names
  `opsx-validate`. Verify:
  `python3 -m unittest tests.scripts.test_plan_validator -v` exits 0 and the run
  names the instruction-parity test.

## 4. Spec deltas

- [x] 4.1 Confirm the seven delta specs this change owns and their operations:
  `specs/adapter-aware-plan-compilation/spec.md` and
  `specs/bounded-compile-prompt-context/spec.md` retire their capabilities with
  `## REMOVED Requirements` for every existing requirement plus one supersession
  requirement; `specs/plan-authoring-guidance/spec.md`,
  `specs/adaptive-plan-splitting/spec.md`,
  `specs/plan-manifest-lifecycle/spec.md`,
  `specs/claude-code-plan-authoring/spec.md`, and
  `specs/codex-cli-adapter/spec.md` carry the compile and manifest requirement
  changes described in `proposal.md`, including the provable-versus-judgment split
  in the two split-bearing deltas, each carrying one scenario for the
  validator-provable half and one for the judgment-only half. Verify:
  `openspec show replace-plan-compile-dependency-with-readonly-validation --json --deltas-only`
  lists deltas for exactly these seven capabilities, and
  `openspec validate replace-plan-compile-dependency-with-readonly-validation --strict`
  exits 0.

## 5. Verification

- [x] 5.1 Prove the validator runs with no deterministic CLI available: run
  `env PATH=/usr/bin:/bin ./scripts/opsx-validate openspec/plans/agent-first-architecture-overhaul-plan.md`
  and confirm exit 0. Prove `opsx-plan` is absent with a shell-invoked check whose
  result is asserted: `bash -c 'PATH=/usr/bin:/bin command -v opsx-plan'` must
  exit non-zero and print nothing. Add the companion case that proves the same
  form finds the tool when it is present: create a temporary directory containing
  a copy of `scripts/opsx-validate` named `opsx-validate`, then
  `bash -c 'PATH=<tmpdir>:/usr/bin:/bin command -v opsx-validate'` must exit 0 and
  print `<tmpdir>/opsx-validate`. Verify: the first run exits 0, the `opsx-plan`
  check exits non-zero with empty output, and the `opsx-validate` check exits 0
  with the temporary path printed.

- [x] 5.2 Run `python3 -m unittest discover -t . -s tests` from the repository
  root and confirm exit status 0, including the new `tests/scripts/` package.
  Verify: the command exits 0 and the tail reports `OK`.

- [x] 5.3 Run `node tests/opencode/test-opsx-usage-emitter.js` from the repository
  root and confirm exit status 0. Verify: the command exits 0 with its success
  output.

- [x] 5.4 Run `openspec validate replace-plan-compile-dependency-with-readonly-validation --strict`
  and `openspec validate --all --strict`; confirm both exit 0, with seven deltas
  and no `skip_specs` marker. Verify: both commands exit 0 and print a pass for
  this change and the corpus.

- [x] 5.5 Confirm the change stayed in scope: run
  `git status --short` and confirm the only changed paths are this change's
  artifacts, `scripts/plan_validator.py`, `scripts/opsx-validate`, files under
  `tests/scripts/`, the eight named instruction sources plus the regenerated
  `adapters/codex-cli/plugin/` copies, the `plugins/opsx-controller/README.md`
  validator note, and `tests/adapters/test_adaptive_plan_splitting.py` (a
  change-1 frozen baseline whose seven reported modifications `design.md` D4b
  records). Then run
  `git diff --name-only HEAD -- openspec/specs orchestrator lib lib/supervisor install.sh`
  and confirm the output is empty, and run
  `git diff --name-only HEAD -- openspec` and confirm the only path under
  `openspec/` is `openspec/plans/agent-first-architecture-overhaul-plan.md`, the
  operator-authorized plan amendment that predates this change's implementation.
  Name that amendment's diffstat explicitly with
  `git diff --numstat HEAD -- openspec/plans` and confirm it is `13 7` (13
  insertions, 7 deletions); any other `openspec/` path, or any non-`13 7`
  diffstat, fails this task. Verify: the five-path command prints nothing and
  exits 0, the `openspec/plans` numstat prints exactly
  `13	7	openspec/plans/agent-first-architecture-overhaul-plan.md`, and no other
  path appears under `openspec/`. The amendment is an accepted input, not output
  of this change; its presence here is the reason the empty-set condition names
  five paths instead of six.
