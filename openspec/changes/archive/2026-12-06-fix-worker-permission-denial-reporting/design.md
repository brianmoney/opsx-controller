# Design: fix-worker-permission-denial-reporting

## Context

See `proposal.md` for the origin defect. The short version: change
`2026-07-05-harden-opencode-headless-workers` added permission-rejection markers
for OpenCode's `ask` path in the same commit that switched the agent permission
from `ask` to `deny`. The deny path emits different text, so the detector was
never able to fire, one marker was invented rather than observed, and the
requirement named no string — so nothing could fail.

The model-level conductor has a separate, independent gap: it holds none of the
denial-handling contract that the legacy `/opsx-ship` conductor gained in
`2026-12-02-fix-opsx-ship-review-shell-and-handoff`.

## Goals / Non-Goals

**Goals:**

- Make a permission denial a named, non-retriable outcome with the correct
  autopilot escalation.
- Make the marker tables provable against real OpenCode output, so they cannot
  silently rot again.
- Give the model-level conductor the delegation conduct it needs, in a normative
  home.

**Non-Goals:**

- Do not change any agent's `external_directory` block. No permission widening.
- Do not change the worker JSON protocol, stage state schema, or gate tiers.
- Do not modify `opsx-ship`, or the `/opsx-ship` capability spec.
- Do not re-litigate whether worker worktrees are external. That is a separate
  question with its own evidence requirement; see Out of Scope in the proposal.

## Decisions

### D1. Anchor the requirement to OpenCode's observed output, not to "markers"

The root cause is a requirement that named no string, so any implementation
satisfied it. The MODIFIED requirement therefore names the deny-path and
ask-path strings explicitly and requires the table to be attested against
OpenCode's own output.

Rejected alternatives:

- *Name only the deny string.* Fixes this instance and leaves the same trap for
  the next OpenCode wording change.
- *Match loosely on `permission`.* Would fire on the worker-input metadata
  block, the agent bodies, and ordinary prose. `_clean_log_lines` strips the
  controller's own metadata, but worker output can still quote a marker — the
  existing tests already rely on prefix ordering to avoid this.

The requirement keeps the existing "no parseable JSON first" ordering, which is
what keeps a valid result authoritative even when the transcript mentions a
denial.

### D2. Single-source the tables in `lib/orchestrator/base.py`

`PERMISSION_REJECTION_MARKERS` and `PROVIDER_FAILURE_MARKERS` are duplicated
between `orchestrator/opsx-plan.py` and `lib/orchestrator/cmd_autopilot.py`, and
the autopilot copy already cites stale line numbers (927-932 where the real
location is 932-937). `lib/orchestrator/base.py` is imported by both and has no
intra-package imports of its own, so it is a safe home with no cycle risk.

Rejected alternative: a new `markers.py` module. `base` already owns shared
dispatch constants and is the established convention; a new module adds a file
without adding a seam.

### D3. Attestation is a test, not a comment

A test asserts every marker attributed to OpenCode is present in the installed
OpenCode binary, and skips when no binary is resolvable so the suite stays
portable. This is what converts "we believe these strings are right" into
"they are right on this host, today".

This is deliberately a discovery-and-skip test rather than a hard requirement,
because CI may have no OpenCode install. The failure mode it guards against —
a marker that no longer matches any real output — is a drift problem, not a
correctness bug in the parser, and a skip is honest about that.

### D4. Retriability is decided by name, not by prefix ordering accident

`_is_retriable_invalid_output` currently returns
`parse_why.startswith("expected a final JSON object line")`, which makes a
permission denial non-retriable only because its reason string happens to start
differently. That is fragile and was never stated as an invariant; the archived
design's own non-goal says permission-denied exits should not be retried.

The function becomes explicit: retry only when the reason is the generic
form, and never when it carries a permission or provider classification. This
also gives the provider-failure reason a single source of truth instead of a
second hardcoded prefix.

### D5. New capability for conductor conduct, rather than extending a wrong one

No existing capability owns model-level conductor conduct:

| Candidate | Why not |
| --- | --- |
| `per-change-conclusion-command` | Explicitly the `/opsx-ship` contract; placing orchestrator rules here is a category error |
| `plan-handoff-gate` | Owns `HEAD` proof and handoff, not dispatch conduct |
| `plan-authoring-guidance` | Owns authoring; conduct is not authoring |
| `adaptive-plan-splitting` | Owns split authority only |

A new `conductor-delegation-contract` capability with three requirements is
smaller and more honest than stretching any of those. `/opsx-ship`'s existing
rules are left where they are and are not restated.

### D6. The orchestrator body is hand-authored, so edit it directly

`adapters/opencode/agents/opsx-orchestrator.md` carries no `Generated by`
header, is absent from `scripts/generate-phase-agents.py` `_SPECS` and
`_COMMAND_SPECS`, and has been edited directly throughout its history. Editing
it is therefore not a generated-output violation, and
`scripts/generate-phase-agents.py --check` stays clean.

The generated phase-agent bodies (`opsx-implementer`, `opsx-reviewer`,
`opsx-archiver`) are **not** touched; they are generated from
`core/phase-agents/` and would be hand-edit violations.

## Risks / Trade-offs

- **Adding the deny marker could introduce a false positive.** A worker
  transcript that merely quotes the deny string would be classified as a denial
  even if it recovered. Mitigated by the existing ordering: the marker is only
  consulted when no final JSON object was found. A worker that quoted the string
  and then emitted valid JSON is unaffected. This is exactly the false-positive
  risk the original design registered, and it stays bounded by the same rule.
- **Attestation tests skip on hosts without OpenCode.** Accepted deliberately
  (D3). The alternative — vendoring the expected strings — reproduces the
  original defect, since a vendored copy cannot notice that OpenCode changed.
- **The new capability could drift from `/opsx-ship`'s equivalent rules.**
  Accepted; they are different routes with different lifecycles, and forcing one
  text to serve both was what produced the incomplete coverage in the first
  place. A future change may factor a shared client-neutral contract; that is
  not this change.
- **Removing the fabricated marker could break a downstream consumer.** Checked:
  it appears only in the two marker lists and one tautological test. Nothing
  else depends on it.

## Migration Plan

1. Land the parser, shared-table, retriability, and provider-marker changes.
2. Land the orchestrator body and the new capability spec.
3. Run `python3 -m unittest discover -t . -s tests` and
   `node tests/opencode/test-opsx-usage-emitter.js`.
4. Run `openspec validate fix-worker-permission-denial-reporting --strict`.
5. Reinstall so the orchestrator body and the installed `opsx-plan` runtime
   both update: `bash install.sh --global --verify`.
6. Restart any long-running OpenCode session so the agent config reloads.

Step 5 is required, not optional: the installed `~/.local/bin/opsx-plan`
currently carries the broken marker block, so a repo-only change leaves the
runtime still misclassifying denials.

## Open Questions

None blocking. The `external_directory` question is deliberately deferred to a
separate change, and the change that resolves it must first establish whether any
real run crosses project boundaries — the worktree case appears already inside
the Location, which would make the proposed grant unnecessary.
