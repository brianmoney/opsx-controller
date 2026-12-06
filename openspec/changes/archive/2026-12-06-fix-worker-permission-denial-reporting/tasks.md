## 1. Marker table: deny path, attestation, single source

- [x] 1.1 In `lib/orchestrator/base.py`, define shared
  `PERMISSION_REJECTION_MARKERS` and `PROVIDER_FAILURE_MARKERS` tables, each
  entry commented with the OpenCode path that emits it (`deny` or `ask`) and
  excluded from the parse-reason text where it is not OpenCode wording.
- [x] 1.2 Add the deny-path marker
  `The user has specified a rule which prevents you from using this specific tool call`
  to `PERMISSION_REJECTION_MARKERS`.
- [x] 1.3 Add `The usage limit has been reached` to
  `PROVIDER_FAILURE_MARKERS`.
- [x] 1.4 Remove the fabricated marker `external_directory permission denied`,
  or retain it only as an explicitly labelled non-OpenCode alias; do not leave it
  indistinguishable from an attested string.
- [x] 1.5 Replace the duplicated literals in `orchestrator/opsx-plan.py`
  (lines ~932-944) and `lib/orchestrator/cmd_autopilot.py` (lines ~56-68) with
  imports of the shared tables, and delete the stale
  `# orchestrator/opsx-plan.py: ... (lines 927-932)` citation block in
  autopilot.
- [x] 1.6 Add a test in `tests/orchestrator/test_opsx_plan.py` asserting
  `opsx_plan.base.PERMISSION_REJECTION_MARKERS is
  cmd_autopilot.PERMISSION_REJECTION_MARKERS` (and the same for the provider
  table), so the copies cannot drift again.

## 2. Parser and retriability behaviour

- [x] 2.1 Confirm `parse_stage_json` still selects a valid final JSON object
  before consulting markers; add a regression test using the real deny string
  followed by a valid JSON line, asserting no permission reason is returned.
- [x] 2.2 Rewrite `_is_retriable_invalid_output`
  (`orchestrator/opsx-plan.py:~1063`) to return non-retriable for any reason
  carrying a permission or provider classification, rather than relying on the
  generic reason's prefix ordering; source both classifications from the shared
  tables/constants.
- [x] 2.3 Add a test that a parse failure whose reason carries a
  permission-denial classification is non-retriable, and that the generic
  `expected a final JSON object line` reason remains retriable.
- [x] 2.4 Replace the tautological marker test
  (`test_external_directory_permission_denied_marker_detected`,
  `tests/orchestrator/test_opsx_plan.py:~2972`) with one that uses the real
  deny-path string transcribed from `.opsx-plan/logs/`, not the invented one.

## 3. Attest markers against real OpenCode output

- [x] 3.1 Add a test that resolves the installed `opencode` binary (via
  `shutil.which` and the known `~/.opencode/bin/opencode` fallback) and asserts
  every marker **attributed to OpenCode** in
  `PERMISSION_REJECTION_MARKERS` — the `deny` and `ask` permission wording —
  appears in its bytes. Provider-failure markers are provider HTTP error
  bodies, not OpenCode CLI output, so exclude them from the binary check and
  attest them instead against recorded stage logs under `.opsx-plan/logs/`,
  naming the observed strings `Error: The usage limit has been reached` (in
  `add-supervision-budgets.review.r2.{1,2,3}.log`) and `Insufficient Balance`.
  A marker with no attestation source must fail the test, not pass silently.
- [x] 3.2 Skip the binary half cleanly with an explicit reason when no binary is
  resolvable, and skip the log half with a distinct explicit reason when
  `.opsx-plan/logs/` is absent, so the suite stays portable and logs remain
  optional run state a fresh checkout need not carry, while each skip stays
  visible rather than silent.
- [x] 3.3 Assert the marker attribution data itself is complete: every entry
  carries a source from the explicit vocabulary `deny`, `ask`, `provider-log`
  (attested from recorded logs rather than the binary), or `alias` (the labelled
  non-OpenCode alias from 1.4), and no entry defaults to unattributed.

## 4. Port the delegation contract to the model-level conductor

- [x] 4.1 In `adapters/opencode/agents/opsx-orchestrator.md`, add a
  `## Delegated shell instructions` section near the existing
  "You hold no edit and no shell capability" statement (line ~52), covering:
  checking the command form against the target delegate's deny rules, naming the
  interpreter by absolute path and never a `source` preamble, never wrapping a
  denied form in `bash -c`/`sh -c`/`eval`/`env`, and preferring one read-only
  command per dispatch over a batched script.
- [x] 4.2 In the same file, put the denial-handling rule where dispatch failure
  is described — under `## Dispatch contract`, after the "Workers must not spawn
  their own sub-agents" paragraph — and put the gate-not-obtained language near
  `## Stopping conditions (canonical stop list)`, alongside the existing
  `unqualified` gate language. State: a delegate denial is a dispatch defect
  recorded as gate-not-obtained, never a check result; one permitted re-dispatch
  in a form that delegate allows; a second denial is terminal with the gate
  recorded unqualified; never widen permissions, edit a delegate's
  configuration, or substitute a wider-permission agent.
- [x] 4.3 Add the gate-clearing rule: only a fresh dispatch of the contracted
  read-only worker clears a read-only gate; a general substitute yields
  supporting context only and leaves the gate unqualified.
- [x] 4.4 Extend `tests/adapters/test_plan_orchestrator_contract.py` (which
  today asserts only `bash: deny` / `task: allow` at ~line 35) with assertions
  for the command-form rule, the single-re-dispatch rule, and the
  no-wider-substitution rule, using the same `_flat` collapsing helper.
- [x] 4.5 Confirm `python3 scripts/generate-phase-agents.py --check` still
  reports all generated files up to date, proving the orchestrator edit is not a
  generated-output violation.

## 5. Validate and deploy

- [x] 5.1 Run `openspec validate fix-worker-permission-denial-reporting --strict`
  and confirm it passes.
- [x] 5.2 Run `python3 -m unittest discover -t . -s tests` and confirm no
  regressions.
- [x] 5.3 Run `node tests/opencode/test-opsx-usage-emitter.js` and confirm it
  passes.
- [x] 5.4 Replay the real denial transcript from
  `.opsx-plan/logs/add-opencode-session-bridge.implement.r1.1.log` through
  `parse_stage_json` and confirm the reason now names the permission denial and
  is non-retriable.
- [x] 5.5 Run `bash install.sh --global --verify`, then confirm the installed
  `~/.local/bin/opsx-plan` and the installed orchestrator agent carry the
  corrected content.
