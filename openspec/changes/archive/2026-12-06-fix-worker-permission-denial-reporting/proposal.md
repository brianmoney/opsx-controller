# Proposal: fix-worker-permission-denial-reporting

## Why

An OpenCode permission denial is supposed to be a named, first-class stage
outcome. In practice it is invisible: the controller reports generic invalid
output, retries a failure that can never succeed by retrying, and — on the model
side — the primary conductor has no rule to avoid asking a child for a command
form that child's own configuration denies.

This was reported as a filesystem/allowlist problem. It is not. The handoff that
raised it (`HANDOFF-opsx-worker-external-directory.md`) proposed allowing
`/mnt/ssd/projects/**` on every worker, and that fix would have changed no
permission string the controller actually parses.

### The origin defect: a requirement that could not fail

Change `2026-07-05-harden-opencode-headless-workers` (commit `523d809`) shipped
the current requirement, the parser markers, and the tests **together**. It was
not skipped and it was not late. The same commit did three things that cancel
each other out:

1. Added `PERMISSION_REJECTION_MARKERS` — `permission requested`,
   `auto-rejecting`, `The user rejected permission`.
2. Tightened `opsx-reviewer.md` from `"*": ask` to `"*": deny`, per its own
   design doc Decision 2: *"broad `external_directory` should be `deny` rather
   than `ask`."*
3. Added tests asserting the parser matches those strings.

Steps 1 and 2 are incompatible. The three markers are wording OpenCode emits on
the **`ask`** path; the **`deny`** path emits
`The user has specified a rule which prevents you from using this specific tool
call`. The commit therefore installed the detector for the branch it was
simultaneously disabling, and moved the system onto the branch it does not
detect. The motivating failure was an `external_directory` ask being
auto-rejected; after the change, that same failure presents as a deny and no
longer matches.

Three defects in the change's construction let this survive five months:

- **The requirement is unfalsifiable.** It says the orchestrator SHALL
  distinguish "permission-rejection markers" and never names a single string. No
  implementation can violate it, no test can fail on "wrong string", and
  `openspec validate --strict` passes forever.
- **One marker is fabricated.** `external_directory permission denied` does not
  appear in the OpenCode binary at all. It appears first in the test
  (`tests/orchestrator/test_opsx_plan.py:2975`), then in the production list. The
  test asserts the parser matches a string the author invented and then added —
  self-referential and unfalsifiable.
- **The risk register reasoned the wrong direction.** Its only parser risk is a
  false positive (*"could misclassify unrelated transcript text"*). The actual
  failure was a false negative, which was never considered.

### Measured impact today

- 27 occurrences of the real deny string across 16 recorded stage logs.
- `add-opencode-session-bridge.implement.r1.1.log` **ends** on it and is reported
  as `expected a final JSON object line` — generic and retriable.
- `_is_retriable_invalid_output` (`orchestrator/opsx-plan.py:1063`) retries it
  in-place, contradicting the archived design's stated non-goal: *"Do not add
  retry behavior for permission-denied worker exits."*
- Autopilot then escalates to `transient_exhausted` with the hint *"check
  provider status/model id"* instead of *"adjust opencode permissions for the
  worker"* (`lib/orchestrator/cmd_autopilot.py:93-98`).
- `PROVIDER_FAILURE_MARKERS` misses `Error: The usage limit has been reached`,
  which appears in three `add-supervision-budgets.review.r2.*` logs — the same
  bug shape in the adjacent function.

### The second, independent half

The model-level conductor has none of the denial-handling contract that the
legacy `/opsx-ship` conductor gained in `2026-12-02-fix-opsx-ship-review-shell-
and-handoff`. `opsx-orchestrator` dispatches `opsx-review`, which denies
`source *` at `adapters/opencode/agents/opsx-review.md:65`, and it holds no rule
saying so — the exact trap that change fixed, on the surface it fixed, not on
the surface actually driven.

Fixing only the markers leaves the orchestrator still instructing children into
denials. Fixing only the contract leaves denials invisible to the runtime that
records them. Both are the same claim at two layers — *a permission denial is a
named outcome, not a generic failure* — and they share one acceptance test.

## What Changes

- **Name the real OpenCode denial wording in the requirement.** MODIFY the
  `plan-driven-opencode-execution` requirement so it names the deny-path and
  ask-path strings, requires the marker table to be anchored to observed
  OpenCode output, and requires the fabricated marker to be removed or
  reclassified. This is the change that stops the rot, not the string additions.
- **Add the deny-path marker** to both duplicated lists, and correct the
  autopilot copy's stale line-number citation.
- **Single-source the marker tables** into `lib/orchestrator/base.py` so the two
  copies cannot drift again, with a test asserting identity.
- **Gate the marker tables on OpenCode's actual output** with a test that
  asserts every OpenCode-sourced marker is present in the installed binary,
  skipping when no binary is available.
- **Do not retry a named permission denial.** Make
  `_is_retriable_invalid_output` explicit rather than relying on reason-prefix
  ordering, and cover it.
- **Add the provider form** `The usage limit has been reached` to
  `PROVIDER_FAILURE_MARKERS`, and reset the provider-failure parse reason in
  `_is_retriable_invalid_output` to a single source of truth.
- **Port the delegated-shell and denial-handling contract** into
  `adapters/opencode/agents/opsx-orchestrator.md`, with contract assertions in
  `tests/adapters/test_plan_orchestrator_contract.py`.
- **Add a capability spec** for model-level conductor delegation, so the
  orchestrator contract has a normative home instead of living only in prose.

## Impact

- **Affected specs:** `plan-driven-opencode-execution` (one requirement
  modified), and one new capability `conductor-delegation-contract`.
- **Affected source:** `orchestrator/opsx-plan.py`,
  `lib/orchestrator/base.py`, `lib/orchestrator/cmd_autopilot.py`,
  `adapters/opencode/agents/opsx-orchestrator.md`.
- **Affected tests:** `tests/orchestrator/test_opsx_plan.py` (marker and
  retry coverage), `tests/adapters/test_plan_orchestrator_contract.py`
  (delegation conduct).
- **Operator step:** `opsx-orchestrator.md` is installed by the OpenCode
  adapter, so the change requires `bash install.sh --global --verify`. The
  installed `~/.local/bin/opsx-plan` currently carries the broken marker block
  and is only corrected by reinstall.
- **No permission widening.** No agent's `external_directory` block changes. No
  gate, tier, or handoff check is relaxed.

## Out of Scope

Deliberately excluded, with its open question named:

- **`external_directory` allowlisting.** The reporting concern assumed worker
  worktrees are external to the project. A git worktree of the target repository
  sits inside the active Location's project worktree, and `opsx-plan` dispatches
  with `cwd=repo`, so the motivating case may require no grant at all. The
  proposed blanket allow would also contradict
  `plan-driven-opencode-execution:198` ("deny broad external-directory access by
  default") and would have passed CI untouched, because
  `test_opencode_worker_agents_deny_broad_external_directory` checks three agents
  and asserts only that a wildcard deny and one allow line are present. Resolving
  this needs evidence about whether any real run crosses project boundaries; it
  is not part of a change about denial reporting.
- **`opsx-reviewer.md`'s `bash: allow` with zero deny rules.** A real hardening
  gap, independent of this change.
- **`opsx-ship`.** Unchanged. It is the legacy conductor and already carries
  this contract; the new capability spec covers the model-level route only.
