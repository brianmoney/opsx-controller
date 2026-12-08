# Tasks: register-supervised-model-roles

## 1. Supervised role registration

- [x] 1.1 In `lib/models/types.py`, append `supervisor`, `supervised_author`,
  `acceptance_reviewer`, `fixer`, and `verifier` to `OPTIONAL_ROLES`, so
  `ALL_ROLES`, `ROLE_ENV`, and `ROLE_VARIANT_ENV` derive the new roles
  automatically
- [x] 1.2 Confirm resolver resolution/validation (`lib/models/resolver.py`),
  `opsx-plan models show`, and `opsx-plan models init` cover the new roles
  through their existing `ALL_ROLES` iteration with no role-specific code
  added
- [x] 1.3 Generalize activation export in `orchestrator/opsx-plan.py` from the
  hard-coded `implementer_escalation` role to iterate every optional role:
  export each resolved optional role and explicitly unset each unresolved
  optional role so stale values cannot leak across adapters
- [x] 1.4 Generalize the export loop in `opsx-plan models env`
  (`lib/orchestrator/cmd_models.py`) from the hard-coded escalation role to
  emit an `export` for every resolved optional role and omit every unresolved
  optional role without failing the command

## 2. Inexpensive-model allowlist

- [x] 2.1 Extend `lib/models/resolver.py` to load the `[allowlist]` table's
  `models` array from the same configuration files, resolved repo-local first
  then user-global, with the repo-local list replacing (never merging with)
  the user-global list, and no environment-variable source
- [x] 2.2 Validate allowlist entries as non-empty, non-whitespace exact
  identifier strings; an absent `[allowlist]` table yields an empty effective
  allowlist, and a present-but-malformed table raises a named
  `ModelConfigError` naming the offending file
- [x] 2.3 Expose the resolved effective allowlist (models plus source path)
  through a separate `resolve_allowlist(repo)` result with `models`, `source`,
  and `configured` fields, keeping the existing `resolve()` role mapping
  unchanged when no `[allowlist]` table exists

## 3. Versioned model-policy module

- [x] 3.1 Create stdlib-only `lib/supervisor/model_policy.py` that imports no
  runtime package (including `lib.models`) and operates on JSON-compatible
  plain mappings; define `MODEL_POLICY_VERSION = 1` as the single version
  constant for both payloads
- [x] 3.2 Define the `model_selection` shape (`version`, exact role-to-model
  `roles` pins, explicit stage-to-role mapping including
  `create -> supervised_author`) and the `inexpensive_allowlist` shape
  (`version`, exact `models`, resolved `source`)
- [x] 3.3 Define the dispatch identity record shape (`action_id`, `role`,
  `requested_model`, nullable `observed_model`, `observation_state`,
  `reservation_state`) as action/evidence data distinct from insert-only
  policy data; require `requested_model` to equal the exact policy pin for the
  role at dispatch intent
- [x] 3.4 Implement pure validate/encode/decode functions for both policy
  payloads, including the forward-only version check that raises a named
  `ModelPolicyVersionError` on a newer recorded version. Decoders SHALL return
  a tagged plain result with `state` set to `versioned` or
  `legacy_unversioned`; the latter preserves the original JSON value without
  interpreting it as a current payload
- [x] 3.5 Implement the pure predicates: `mismatch` (true only when
  `observed_model` is non-null and differs from `requested_model`) and the
  retained-unknown/interrupted decision that classifies an unknown or
  interrupted reservation as retained rather than released
- [x] 3.6 Implement the consumer-side pre-dispatch policy check as a pure
  function over plain mappings: given the decoded policy, a role, its resolved
  identifier (or `None`), and the resolver's identifier-syntax warnings as
  data, return proceed or block with a named reason; require the supervised
  dispatch roles `implementer`, `reviewer`, `archiver`, `supervised_author`,
  `acceptance_reviewer`, `fixer`, `verifier`, and `implementer_escalation` to
  be allowlisted, exempt `supervisor` from the allowlist check while
  classifying it as budget-counted, define "unavailable" as existing
  identifier-syntax validation failure, compare the resolved identifier with
  the exact policy pin, and never substitute a fallback or inherited model;
  keep the legacy `controller` role out of the supervised dispatch set
- [x] 3.7 Record in the policy schema that a supervised job's create stage
  maps to `supervised_author`, leaving the legacy `controller` compile role
  resolution and dispatch untouched; do not add routing here
- [x] 3.8 Wire `lib/supervisor/ledger.py` policy writes and reads through the
  module: `_validate_policy`/`_insert_policy` validate via
  `model_policy.encode_*`, and `_decode_policy` decodes via
  `model_policy.decode_*`, preserving the ledger's stdlib-only
  internal-package discipline and the pre-policy `legacy_unversioned`
  compatibility decision. Preserve the tagged legacy state and require an
  explicit policy revision before a consumer can use versioned pins. Keep new
  writes strict and versioned; classify any stored JSON value without a
  `version` key as legacy on read, including the old list-shaped allowlist.

## 4. Inspection and diagnostics

- [x] 4.1 Extend `opsx-plan models show` to display the effective allowlist
  and its source when configured, and each supervised dispatch role's
  membership status, showing unresolved supervised roles as unresolved rather
  than omitted
- [x] 4.2 Extend `opsx-plan doctor` (`lib/orchestrator/cmd_doctor.py` /
  `doctor.py`) with a supervised-model section reporting each supervised
  role's resolution state and the allowlist's presence and coverage, as
  informational output that never fails on unconfigured supervised roles
- [x] 4.3 Extend the installation staleness probe to compare the deployed
  `lib/supervisor` package, including `model_policy.py`, with the repository
  package, and report a missing or differing module as stale while preserving
  the existing legacy doctor behavior

## 5. Documentation

- [x] 5.1 Add a model-policy section to `core/plan-supervision.md`: the
  versioned model-selection and allowlist payload shapes, the policy-boundary
  validation and `legacy_unversioned` compatibility decision, the
  frontier-supervisor allowlist exemption and budget-counting classification,
  the dispatch identity record and pure mismatch/retention decisions, the
  no-fallback rule, and the explicit `supervised_author` stage mapping
- [x] 5.2 Document the supervised roles and the `[allowlist]` table in the
  operator model setup documentation and in `models.example.toml`
  (`docs/opsx-plan-operator-workflow.md`, and
  `core/model-efficiency-workflow.md` where it discusses role
  configuration), with examples and a note that the roles are inert until
  the supervision enforcement changes land

## 6. Tests

- [x] 6.1 Create `tests/supervisor/test_supervised_models.py` asserting: a
  configuration with no supervised roles resolves and dispatches exactly as
  before; a missing, unallowlisted, or identifier-syntax-invalid supervised
  role is reported as blocking by the pure policy check with a named reason;
  the descriptive frontier `supervisor` is allowlist-exempt and classified
  budget-counted; no fallback or inheritance occurs; the `mismatch` predicate
  fires only on a differing non-null observed identity; a resolved identifier
  different from its policy pin blocks; and an unknown or
  interrupted observation is classified retained; and the explicit stage
  mapping includes create-to-`supervised_author` and the ordinary
  implement/review/archive roles
- [x] 6.2 Add activation and `models env` tests: a resolved supervised role is
  exported as `OPSX_<ROLE>_MODEL` and an unresolved optional role is
  explicitly unset, with the legacy `implementer_escalation` behavior
  unchanged
- [x] 6.3 Add resolver tests for the `[allowlist]` table: file precedence
  with repo-local wholesale replacement, missing repo-local table falling
  through to user-global, absent-table empty behavior, no environment source,
  malformed-table named error, and source reporting
- [x] 6.4 Add model-policy tests: round-trip encode/decode for both payloads,
  forward-only version rejection, tagged `legacy_unversioned` read
  classification,
  dispatch identity record shape, and ledger write/read validation through the
  module including revision-required enforcement. Update the existing ledger
  test policy fixture to use versioned payloads and add a raw-SQL legacy row
  test covering both old payload shapes and the distinction between the outer
  ledger `policy_version` and nested `MODEL_POLICY_VERSION`
- [x] 6.5 Extend `tests/installer/test_installers.py` so a temporary
  installer sandbox deploys the complete `lib/supervisor` package including
  `model_policy.py`, importing without the repository checkout
- [x] 6.6 Extend doctor/models-surface tests so the supervised roles, the
  effective allowlist and its source, and per-role membership are reported,
  unconfigured supervised roles never fail, and a missing or differing
  installed supervisor module is reported stale
- [x] 6.7 Update `tests/orchestrator/golden/models-show.txt` and its golden
  command assertions for the additional unresolved supervised-role rows while
  preserving the existing required-role output

## 7. Validation

- [x] 7.1 Run `python3 -m unittest discover -t . -s tests` from the
  repository root — all tests pass
- [x] 7.2 Run `node tests/opencode/test-opsx-usage-emitter.js` — passes
- [x] 7.3 Run `openspec validate register-supervised-model-roles --strict` —
  passes
