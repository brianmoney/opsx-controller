# Proposal: register-supervised-model-roles

## Why

The durable-plan-supervision plan requires every supervised worker to run on a
capable but inexpensive, explicitly pinned model, backed by a frontier
supervisor — but the model resolver today knows only the four required roles
plus `implementer_escalation`, and there is no inexpensive-model allowlist at
all. The archived `define-supervision-ledger-contract` change established the
protected job-policy record with opaque `model_selection` and
`inexpensive_allowlist` payload fields but deliberately deferred defining
their content. This change registers the supervised roles, the allowlist, and
the versioned model-policy schema so the later agent-contracts, dispatch, and
lifecycle changes have a fixed model-policy contract to enforce — without
requiring anything new of operators who never register a supervised job.

## What Changes

- Add five optional supervised model roles — `supervisor`,
  `supervised_author`, `acceptance_reviewer`, `fixer`, and `verifier` —
  resolvable through the same configuration tables, precedence ladder, and
  `OPSX_<ROLE>_MODEL` environment variables as existing roles. They are never
  required for legacy runs: a configuration with no supervised roles resolves
  and dispatches exactly as before.
- Add the operator-maintained inexpensive-model allowlist as an
  `[allowlist]` table in the same `models.toml` files, with a repo-local list
  replacing (never merging with) the user-global list and no environment
  source.
- Define the supervised model-policy semantics: the `supervisor` role is a
  pinned frontier model classified in policy as exempt from the inexpensive
  allowlist but budget-counted; every supervised dispatch role — the existing
  `implementer`, `reviewer`, and `archiver`, plus `supervised_author`,
  `acceptance_reviewer`, `fixer`, `verifier`, and `implementer_escalation` —
  must resolve to an allowlisted inexpensive model. The legacy `controller`
  role is not a supervised dispatch role.
- Make the supervised author override explicit as a stage-to-role mapping: a
  supervised job's create stage maps to `supervised_author`, leaving the
  legacy compile role (`controller`) unchanged for non-supervised runs. Actual
  routing of supervised create dispatches to that mapping arrives with the
  dispatch/lifecycle changes.
- Define the versioned model-policy payloads under one
  `MODEL_POLICY_VERSION = 1`, the pure fail-closed predicates, the dispatch
  identity record shape (`action_id`, `role`, `requested_model`, nullable
  `observed_model`, observation state, reservation state), and
  policy-boundary validation. This change defines and validates these
  contracts; it does not perform live journal, budget, or reservation
  enforcement.
- Wire the ledger's policy write validation and read decoding through the
  model-policy module, including an explicit compatibility decision for
  pre-policy (unversioned) payloads, while keeping the `lib/supervisor`
  package stdlib-only.
- Extend the model resolver, the `opsx-plan models` inspection surface, and
  `opsx-plan doctor` to cover the new roles and the allowlist, and extend
  setup documentation and examples, naming `models.example.toml`.
- Add the `lib/supervisor/model_policy.py` module, verify the existing
  installer package copy continues to deploy the complete `lib/supervisor`
  package including it, and make `opsx-plan doctor` report a missing or stale
  supervisor module.

Out of scope (unchanged by this change): changing any default model for
non-supervised runs; adding new required roles; choosing a concrete vendor
model ID or changing pricing; defining the concrete agent prompts (the
agent-contracts change does that); live availability probing beyond the
existing adapter identifier-syntax validation; and runtime dispatch
enforcement of the policy (the journal, lifecycle, and budget changes do
that).

## Capabilities

### New Capabilities

(None.)

### Modified Capabilities

- `durable-plan-supervision`: defines the model-policy content of the
  protected job policy — the versioned model-selection and allowlist payload
  shapes, the policy-boundary validation and pre-policy compatibility
  decision, the frontier-supervisor allowlist exemption and budget-counting
  classification, the dispatch identity record shape, and the pure
  requested/observed mismatch and retained-unknown/interrupted decisions that
  later supervision changes apply.
- `adapter-model-configuration`: adds the five optional supervised roles to
  resolution, precedence, validation, activation, and the `models` inspection
  surface; adds the operator-maintained `[allowlist]` table and its normative
  resolution/validation semantics and inspection; with legacy resolution and
  dispatch behavior byte-identical when no supervised role is configured.
- `implementer-model-escalation`: adds the supervised integration point —
  under supervision the escalation model, like every supervised dispatch
  role, is subject to the allowlist policy check; legacy escalation behavior
  is unchanged.
- `shared-orchestrator-installation`: the installed `lib/supervisor` package
  SHALL include `model_policy.py`, and `opsx-plan doctor` SHALL diagnose the
  supervised model configuration and allowlist alongside the existing checks.

## Impact

- **Code:** `lib/models/types.py` and `lib/models/resolver.py` (new optional
  roles, allowlist loading/validation); a new stdlib-only
  `lib/supervisor/model_policy.py` (versioned policy schema, pure predicates,
  identity record shape); `lib/supervisor/ledger.py` (route policy write
  validation and read decoding through `model_policy.py`);
  `orchestrator/opsx-plan.py` and `lib/orchestrator/cmd_models.py` (generalize
  activation and `models env` export from the hard-coded escalation role to
  every optional role; `models show` inspection);
  `lib/orchestrator/cmd_doctor.py` / `lib/orchestrator/doctor.py` (supervised
  model diagnostics).
- **Docs:** `core/plan-supervision.md` (model-policy contract section);
  `models.example.toml`; model setup documentation
  (`docs/opsx-plan-operator-workflow.md`, `core/model-efficiency-workflow.md`
  as applicable).
- **Tests:** new `tests/supervisor/test_supervised_models.py`; resolver,
  activation/`models env`, doctor/models-surface, installation-staleness, and
  model-policy encode/decode tests; temporary installer sandbox assertion that
  `lib/supervisor` deploys completely; updated `models-show` golden output.
- **Dependencies:** builds on the accepted supervision contract from
  `define-supervision-ledger-contract` (archived 2026-09-12). This change is
  pure contract/predicate definition, so `add-supervision-budgets` remains
  parallel to it; `add-action-journal-dispatch` consumes both. No new runtime
  dependencies; stdlib only.
- **Compatibility:** no breaking changes. No new required roles; manifests
  and configurations without supervised roles resolve and run exactly as
  before. Real inexpensive-model qualification remains an operator `(manual)`
  follow-up, not an automatable task of this change.
