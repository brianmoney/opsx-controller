# Acceptance records — reconcile-agent-first-documentation-and-verify-execution

Composed 2026-12-10 at `cc0378c` (openspec 2.3.0, 789-test Python suite green).
This is a close-out record, not a full reproduction: each procedure states whether
it was executed here, attested by the operator, or not executed. Keys are present
in every block so the record is checkable; a value of `not captured` means exactly
that and is never an inferred result.

| Procedure | Status | Source |
|---|---|---|
| P1 installed-artifact audit and fresh installs | executed 2026-12-10 | this session, disposable `HOME` and project |
| P2 standalone `START_CHANGE` change to archive | operator-attested | operator statement, 2026-12-10 |
| P3 multi-change plan with a human gate and a review closure | operator-attested | operator statement, 2026-12-09 |
| P4 split materialization with no deterministic tooling | **not executed** — deferred | operator decision, 2026-12-09 |
| P5 upstream OpenSpec unchanged | executed 2026-12-10, with finding F1 | this session |

### P1 — installed-artifact audit and fresh installs

Procedure: design D8 verbatim, run from the repository root with a disposable
`HOME` (`/tmp/tmp.ghYEPmNoyP`) and disposable project (`/tmp/tmp.P7F05RskPA`), and
with the per-adapter `models.toml` written first exactly as D8 specifies.

```
global-install-exit: 0
global-verify-exit: 0
project-install-exit: 0
project-verify-exit: 0
negative-a-exit: 1
negative-b-exit: 1
kept-line: Verify: unattributable, kept /tmp/tmp.LHSI2IfxAo/.local/bin/opsx-plan
```

Supporting observations, all recorded from the same run:

- `agents-count: 8` — `ls "$H/.config/opencode/agents" | wc -l`.
- Retained global inventory: no `MISSING` line for any of the eight exact paths
  (validator pair, `opsx-plan` command, `opsx-controller` skill and its two
  support files, DSH documentation pair).
- Retired global artifacts: no `PRESENT` line for any of the ten probed paths
  (six executables, `lib/orchestrator`, `lib/supervisor`, `systemd`, `samples`).
- Retained project inventory: no `MISSING` line (validator pair, command, DSH doc).
- Retired project artifacts: no `PRESENT` line (command, supervisor, systemd).
- `negative-a-diagnostic: Verify: retired artifact present /tmp/tmp.ghYEPmNoyP/.local/lib/opsx-controller/plan-authoring.md` — exit `1`.
- `negative-b-diagnostic: Verify: retained artifact missing /tmp/tmp.ghYEPmNoyP/.local/bin/opsx-validate` — exit `1`.
- Kept-line reproduction (separate disposable `HOME` seeded from
  `models.example.toml`): `Verify: unattributable, kept .../.local/bin/opsx-plan`
  was printed, the file remained on disk, and `--verify` exited `0`.

Defects: none. Every observation matches `docs/adapters.md` as written.

### P2 — standalone already-authored change to archive

Status: operator-attested. The operator ran three already-authored changes through
the `START_CHANGE: <slug>` mode and reported that it worked flawlessly. No keyed
capture (session ids, ledger paths, commit identities) was produced for those runs;
they were executed in repositories outside this checkout.

```
base: not captured
session-id: not captured
ledger: not captured
writer-dispatch: none
archive-commit: not captured
final-head: not captured
worktree: not captured
```

`writer-dispatch: none` is the behaviour the standalone mode requires: the
orchestrator dispatches a change-writer only for a named plan, so an
already-authored selection goes straight to review, implementation, and archive.

Operator statement, 2026-12-10 (verbatim):

> I've run 3 changes thorugh the new. START_CHANGE: [slug] and it's worked
> flawlessly. Let's close accept and archive this task.

Defects: none reported. Because the five `not captured` fields are attestation
rather than reproduction, this block does not prove the archive commit or the
clean-`HEAD` handoff record from repository content; it records that the operator
observed them.

### P3 — multi-change plan with a human gate and a review closure

Status: operator-attested. Recorded in `design.md` ("Acceptance status
(operator-deferred)", 2026-12-09): the operator observed this procedure in the
wild — dependency order, a stop at the plan's human gate, resume after the
operator's own approval, a review round closed with named closure evidence, the
accepted-content commit, and a clean-`HEAD` handoff — and reported that it worked
as expected. The keyed details were not captured at the time.

```
base: not captured
change-order: not captured (attested: dependency order, gated change last and not started before resume)
gate-stop: not captured
resume-command: not captured
blocker: not captured
closure-evidence: not captured
accepted-commit: not captured
final-head: not captured
worktree: not captured
```

Defects: none reported. As with P2, this is an observation record, not a
reproduction: it does not independently prove the gate stop, the blocked-then-
resumed ordering, or the closure evidence from repository content.

### P4 — split materialization with no deterministic tooling on `PATH`

Status: **not executed.** Deferred by the operator on 2026-12-09 ("I'm not going to
run P2 P4/P5 now … I will test those soon enough. If there's an issue I fix it via
change here"), and not executed on 2026-12-10 either.

```
path-check: not executed
validate-before: not executed
validate-after: not executed
entry-point: not executed
children: not executed
materialization-commit: not executed
```

Disposition: carry-forward follow-up, not a deferral of this change's
documentation half. Nothing in this documentation-only change touches split
materialization, so the procedure is unproved rather than broken. It runs through
`opsx-split-materializer` under the installed `opsx-validate`; when it is run,
record the block above.

### P5 — upstream OpenSpec unchanged

Status: executed 2026-12-10, with finding F1.

```
openspec-version: 2.3.0
validate-all-exit: 1
suite-exit: 0
specs-diff: none
archive-identity: cc0378c (openspec archive in this repository, 2026-12-10)
```

- `suite-exit: 0` — `python3 -m unittest discover -t . -s tests`: `Ran 789 tests`,
  `OK`.
- `specs-diff: none` — `git diff --stat f9424a9 -- openspec/specs` printed nothing,
  so no specification changed across the whole plan segment.
- `archive-identity: cc0378c` — an upstream `openspec archive` run in this
  repository completed normally on 2026-12-10 (archive commit `cc0378c`), which is
  the local evidence that the upstream propose/apply/archive path is unchanged. The
  P2 standalone archives themselves were not captured (see P2).
- The change's own validation passes under the same CLI:
  `openspec validate reconcile-agent-first-documentation-and-verify-execution --strict`
  exits `0`.

### Finding F1 — `openspec validate --all --strict` fails on 22 pre-existing specs

`openspec validate --all --strict` exits `1` with `Totals: 8 passed, 22 failed`.
All 22 failures are the same new 2.3.0 strict-mode warning:

```
WARNING requirements[N]: Requirement text is very long (>500 characters). Move
examples and edge cases into scenarios, or split it into separate requirements
that each state one behavior.
```

- Not caused by this change: `openspec/specs/` is untouched (`specs-diff: none`),
  and the failure is repository-wide across pre-existing capabilities
  (`adapter-aware-plan-compilation`, `adapter-model-configuration`,
  `adaptive-plan-splitting`, `archive-commit-hygiene`, and 18 others).
- Cause: the CLI was upgraded from 1.9.0 to 2.3.0 in the operator environment at
  2026-12-10T03:11:44Z, after this change's conductor gates were recorded at
  `f9424a9` (`Totals: 30 passed, 0 failed` under 1.9.0). 2.3.0 treats that warning
  as a failure under `--strict`; the requirement text did not change.
- Disposition: **follow-up in a new change**, per design D13 — a behaviour-neutral
  change cannot fix corpus-wide requirement length, and this change must not alter
  specification text to make acceptance pass. The work is to split or shorten
  long requirements (or migrate their examples into scenarios) across the 22
  flagged specs so `--strict` is green under the installed CLI.
- Until that follow-up lands, `openspec validate --all --strict` is red in this
  environment. Nothing about it is caused by, or repairable within, this
  documentation change.

## Defect and follow-up summary

| Id | Class | Disposition |
|---|---|---|
| F1 | environment-level validator regression vs. corpus | follow-up change: satisfy 2.3.0's requirement-length rule across 22 specs |
| P4 | unexecuted acceptance procedure | carry-forward: run and record when split materialization is next exercised |
| P2/P3 keyed details | attestation without keyed capture | recorded as attested; no defect reported |
