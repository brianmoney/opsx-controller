## Why

`opsx-plan accept <change>` is the documented operator path for the acceptance
gate of a registered supervised job (`docs/opsx-supervision-runbook.md`,
`docs/opsx-plan-operator-workflow.md`), and the capability spec requires an
operator `acceptance` receipt for an orchestrator-created change
(`openspec/specs/durable-plan-supervision/spec.md`, "The acceptance stage never
releases a human gate or replaces the review gate").

At HEAD the path cannot work. For a registered job, `cmd_accept` routes to
`_mediated_accept`, which sends the `accept` verb to the operator broker
(`lib/orchestrator/cmd_gates.py:228-230`). `OPERATOR_HANDLERS` never listed that
verb (`lib/supervisor/endpoints.py:917-928`), and `Endpoint.resolve` refuses
unknown verbs, so a live invocation fails instead of recording a receipt.
`broker.record_acceptance` existed and was covered only through a fake
transport, whose `accept` branch masked the missing endpoint handler
(`tests/supervisor/test_broker_approvals.py:261-265`). The result was an
operator-visible command that could not succeed and a spec requirement with no
production call site.

## What

- Expose the acceptance verb on the operator endpoint: add `_operator_accept`
  to `lib/supervisor/endpoints.py`, mirroring `_operator_approve` but recording
  through the existing transactional `broker.record_acceptance`.
- Register `"accept"` in `OPERATOR_HANDLERS`, keeping the operator and
  worker-actions tables disjoint so the verb stays unreachable from the worker
  domain.
- Cover the verb over the real endpoint surface: a test drives `accept` through
  the socketpair dispatch path and asserts the durable `acceptance` receipt and
  projection regeneration, alongside the existing approve/reset projection
  tests.
- Align the fake transport's response key with the real handler.

## Impact

- `lib/supervisor/endpoints.py` — new handler and dispatch-table entry.
- `tests/supervisor/test_broker_approvals.py` — operator-endpoint accept test.
- `tests/supervisor/test_supervision_lifecycle.py` — registered-verb assertion.
- No client, CLI, spec-behavior, or legacy-path changes: the mediated command
  path, broker transaction, and projection regeneration already exist and are
  unchanged; the runbook and operator-workflow docs become accurate as written.
- Deployment: `lib/supervisor` ships in the installed runtime, so the fix
  requires `bash install.sh --global --verify` and a restart of
  `opsx-supervise.service` on a host running the supervision service.
