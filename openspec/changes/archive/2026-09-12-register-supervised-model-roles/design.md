# Design: register-supervised-model-roles

## Context

See proposal.md for motivation. The load-bearing facts about the current
code:

- `lib/models/types.py` defines `ROLES` (the four required roles),
  `OPTIONAL_ROLES = ("implementer_escalation",)`, and `ALL_ROLES = ROLES +
  OPTIONAL_ROLES`, and derives `ROLE_ENV` / `ROLE_VARIANT_ENV` mechanically
  from them. Adding role names to `OPTIONAL_ROLES` automatically gives them
  config keys, env-var names, resolution, and identifier-syntax validation.
- The claim that *everything* already iterates `ALL_ROLES` is false.
  `lib/models/resolver.py` (`resolve`, `validate`), `opsx-plan models show`,
  and `opsx-plan models init` do iterate `ALL_ROLES`. But activation export in
  `orchestrator/opsx-plan.py` and `opsx-plan models env` in
  `lib/orchestrator/cmd_models.py` hard-code the single optional
  `implementer_escalation` role (`escalation_role = "implementer_escalation"`)
  and must be generalized to iterate every optional role. Legacy
  byte-identical compatibility therefore means the existing *resolution and
  dispatch* behavior is unchanged — not that inspection output has the same
  row count, which necessarily grows by the new roles.
- Optional roles already fail open on their own: activation exports them
  only when resolved, and an unresolved optional role never blocks a run.
  The existing spec already places the fail-closed duty on whatever
  configuration depends on an optional role — which is exactly the hook the
  supervised features use.
- The supervisor ledger (`lib/supervisor/ledger.py`) stores the protected
  job policy's `model_selection` and `inexpensive_allowlist` as opaque
  JSON-encoded TEXT columns under the existing insert-only, explicit-revision
  discipline. Their content schema is undefined today — that is the gap this
  change fills. Policy payloads already round-trip as JSON, so a versioned
  content schema needs no ledger schema migration.
- The `lib/supervisor` package is stdlib-only: `ledger.py` imports only
  `sqlite3`, `json`, `os`, `pathlib`, `typing`, and `lib.supervisor.clock`.
  A model-policy module in that package MUST preserve this boundary and MUST
  NOT import `lib.models` or any other runtime package.
- `lib/orchestrator/cmd_doctor.py` / `doctor.py` implement installation and
  runtime diagnostics; `tests/installer/test_installers.py` already runs
  installers into a temporary sandbox and asserts deployed package contents.
- `lib.models.resolver.resolve()` returns the existing role-to-`ResolvedModel`
  mapping and has callers that depend on that shape. Allowlist metadata is
  therefore exposed by a separate `resolve_allowlist()` result rather than by
  changing the role-resolution return value.

## Goals / Non-Goals

**Goals:**

- Register the five supervised roles with zero behavioral change to legacy
  resolution, by extending the existing optional-role machinery rather than
  adding a parallel resolution path, and generalize activation/`models env`
  to export every resolved optional role.
- Define the versioned model-policy payload shapes carried inside the
  existing protected job-policy record, with one forward-only version.
- Define the operator-maintained inexpensive allowlist as model
  configuration, resolved with the same file locations and precedence
  discipline as roles.
- Define the pure fail-closed predicates and the dispatch identity record
  shape the later supervision changes consume.
- Route the ledger's policy write validation and read decoding through the
  model-policy module without introducing a `lib.supervisor` → `lib.models`
  dependency.

**Non-Goals:**

- Live journal, dispatch, budget, or reservation enforcement. This change
  defines the payload shapes, pure predicates, identity record shape, and
  policy-boundary validation only; `add-action-journal-dispatch` and
  `add-supervision-budgets` consume them.
- Live model availability probing or pricing: "unavailable" means failing
  the existing adapter identifier-syntax validation; real qualification of
  pinned inexpensive models is the operator `(manual)` follow-up.
- New plan manifest keys of any kind.
- Changing the `controller` compile role or any non-supervised default.

## Decisions

### 1. Supervised roles join `OPTIONAL_ROLES`; activation and `models env` are generalized

`supervisor`, `supervised_author`, `acceptance_reviewer`, `fixer`, and
`verifier` are appended to `OPTIONAL_ROLES` in `lib/models/types.py`. The
resolver (`resolve`, `validate`), `opsx-plan models show`, and `opsx-plan
models init` already iterate `ALL_ROLES` and cover the new roles for free.

Activation export in `orchestrator/opsx-plan.py` and the export loop in
`opsx-plan models env` do *not* iterate optional roles today: both name
`implementer_escalation` explicitly. They are generalized to iterate the
optional roles, exporting each resolved optional role and explicitly unsetting
each unresolved one, so a freshly supervised role cannot leak a
previously-set value across adapters. This is a behavior-preserving change for
`implementer_escalation` and generic for all future optionals.

Legacy compatibility means the existing resolution results and dispatch
behavior are byte-identical when no supervised role is configured. It does
not mean `models show` prints the same number of rows: the inspection surface
necessarily grows to display the new (unresolved) roles, which the existing
spec already requires.

The alternative, a separate supervised-role resolver, was rejected: it would
duplicate the precedence ladder and drift against it, and the existing spec
already defines optional-role semantics precisely.

### 2. The allowlist is an `[allowlist]` table in `models.toml`

The inexpensive-model allowlist lives in the same configuration files as
roles: an `[allowlist]` table with a `models` array of exact identifiers,
resolved repo-local first, then user-global — the same file precedence as
roles, with no environment-variable source. If the repo-local file has no
`[allowlist]` table, resolution falls through to the user-global table. If a
repo-local `[allowlist]` table is present, its list overrides the user-global
one wholesale (lists replace, never merge), including when the local list is
explicitly empty. Only when neither file has the table is the effective
allowlist empty. A malformed table raises a named error naming the offending
file. Rationale: the allowlist is operator-maintained policy, not
per-invocation environment; keeping it in the same file lets one
`models.toml` express the whole supervised model posture, and reuses
`config_paths()` / `_load_config()` unchanged.

The alternative of a separate allowlist file was rejected: a second file adds
a location to document and diagnose without adding expressiveness.

The resolver keeps the existing `resolve()` return value unchanged. A new
`resolve_allowlist(repo)` helper returns a plain result with `models`,
`source`, and `configured` fields. `models` is the effective exact-identifier
list, `source` names the selected file and `[allowlist]` table or is
`"unconfigured"`, and `configured` distinguishes an explicitly empty list
from an absent table. The helper reads no environment variable.

### 3. A new stdlib-only `lib/supervisor/model_policy.py` owns the payload shapes and pure predicates

The content schema of the job policy's `model_selection` and
`inexpensive_allowlist` payloads lives in a new
`lib/supervisor/model_policy.py`. It is stdlib-only and imports **no**
runtime package, including `lib.models`. It operates on JSON-compatible plain
mappings (dicts, lists, strings, ints, `None`) and returns plain mappings and
small decision records. Adapter-aware consumers (the resolver and its callers)
pass the existing resolver's validation results in as data; the module never
calls the resolver itself.

- `MODEL_POLICY_VERSION = 1` is the single nested-payload version constant for
  **both** payloads. It is independent of the outer ledger
  `policy_version`/`CURRENT_POLICY_VERSION` column; both currently equal 1 by
  coincidence and must not be treated as the same version. Reads are
  forward-only: a recorded nested version newer than the code supports raises
  a named `ModelPolicyVersionError`, mirroring the ledger's version discipline.
- `model_selection` schema:
  ```json
  {
    "version": 1,
    "roles": {
      "supervisor": "<exact model identifier>",
      "supervised_author": "<exact model identifier>",
      "implementer": "<exact model identifier>",
      "reviewer": "<exact model identifier>",
      "archiver": "<exact model identifier>",
      "acceptance_reviewer": "<exact model identifier>",
      "fixer": "<exact model identifier>",
      "verifier": "<exact model identifier>",
      "implementer_escalation": "<exact model identifier>"
    },
    "stages": {
      "create": "supervised_author",
      "implement": "implementer",
      "review": "reviewer",
      "archive": "archiver",
      "acceptance": "acceptance_reviewer",
      "fix": "fixer",
      "verify": "verifier",
      "escalate": "implementer_escalation"
    }
  }
  ```
  `roles` pins an exact identifier per role the job selects (no wildcard,
  pattern, or default); every role named by `stages` has a corresponding pin.
  A consumer compares its resolved identifier with the exact pin for the
  selected role before allowing a supervised dispatch. `stages` is the
  explicit stage-to-role mapping. The supervised create stage maps to
  `supervised_author`; the legacy compile path keeps reading `controller`.
- `inexpensive_allowlist` schema:
  ```json
  {
    "version": 1,
    "models": ["<exact model identifier>", "..."],
    "source": "repo-local config (/path/.opsx-plan/models.toml, [allowlist])"
  }
  ```
  The payload contains the frozen `models` selection plus the resolved
  `source`, so a later allowlist edit cannot silently change a running job's
  policy.
- Dispatch identity record schema (defined here, recorded per action by the
  later dispatch change; it is action/evidence data, not mutable policy
  data):
  ```json
  {
    "action_id": 42,
    "role": "supervised_author",
    "requested_model": "<exact model identifier>",
    "observed_model": null,
    "observation_state": "requested",
    "reservation_state": "reserved"
  }
  ```
`observed_model` is nullable; `observation_state` is one of `requested`,
`observed`, `unknown`, or `interrupted`; `reservation_state` is one of
`reserved`, `retained`, or `reconciled`.

The `decode_*` functions return a tagged plain result with `state` set to
`"versioned"` or `"legacy_unversioned"` and the decoded value under
`payload`. For a legacy result, `payload` is the original JSON value and is
never interpreted as a current policy. The ledger preserves the original field
values and exposes the per-field decoder states in a `model_policy_state`
mapping with `model_selection` and `inexpensive_allowlist` keys; each value is
`versioned` or `legacy_unversioned`. Consumers treat a legacy field as carrying
no pins until an explicit operator revision replaces it.
- Pure predicates:
  - `mismatch(record)` → true only when `observed_model` is non-null and
    differs from `requested_model`.
  - `retain_on_unknown(record)` → true when `observation_state` is `unknown`
    or `interrupted`, classifying the reservation as `retained` rather than
    released.
- Pure validate/encode/decode functions; no I/O. Named errors:
  `ModelPolicyError` (shape/encoding) and `ModelPolicyVersionError`
  (forward-only version rejection).

The ledger itself gains no database schema change: it already stores these
fields as JSON and guards them with the insert-only trigger. Its policy read
and write boundaries call the model-policy encoders and decoders, while
`lib/supervisor` remains stdlib-only and imports no `lib.models`.

### 4. The ledger validates policy payloads through the model-policy module

Rather than leaving the ledger opaque while requiring nested forward checks
elsewhere, `lib/supervisor/ledger.py` routes the two policy fields through
`model_policy.py` while keeping its own stdlib-only, internal-package
discipline:

- **Write:** New `_validate_policy` / `_insert_policy` calls require
  `model_selection` and `inexpensive_allowlist` to be JSON-compatible objects
  with a supported nested `version` and a valid shape (via
  `model_policy.encode_*`), raising `ModelPolicyError` on a malformed payload
  and `ModelPolicyVersionError` on a newer-than-supported one. New writes may
  not create unversioned legacy payloads.
- **Read:** `_decode_policy` decodes the stored JSON through
  `model_policy.decode_*`, so a newer recorded version raises
  `ModelPolicyVersionError`.
- **Compatibility/migration decision:** no schema migration. On read, the
  decoder first checks for a `version` key. Any stored JSON value without that
  key, including the old list-shaped allowlist, is classified
  `legacy_unversioned` and returned as-is rather than rejected or
  reinterpreted. Object, shape, and version checks apply once a `version` key
  is present. A consumer MUST treat a `legacy_unversioned` payload as carrying
  no pins and fail closed, never defaulting. An explicit operator revision is
  required to replace it with a versioned payload.

### 5. Fail-closed checks are consumer-side pure predicates, not resolver or live-dispatch behavior

`lib/supervisor/model_policy.py` provides the validation a supervised feature
calls before dispatch: given a decoded job policy, a role, its resolved
identifier (or `None`), and the resolver's identifier-syntax warnings as data,
it returns a pure decision - proceed or block with a named reason. The
supervised dispatch roles are the existing dispatch roles `implementer`,
`reviewer`, and `archiver`, plus `supervised_author`, `acceptance_reviewer`,
`fixer`, `verifier`, and `implementer_escalation`; each must be allowlisted.
The `controller` role is legacy-compile only and is not a supervised dispatch
role. The `supervisor` role is also a recorded policy role, exempt from the
allowlist check and classified as budget-counted. "Frontier" is a descriptive
operator choice, not an automatically verifiable model property. "Unavailable"
means only that the resolved identifier fails the adapter's existing
identifier-syntax validation.

Baseline resolution in `lib/models` never consults the allowlist, so legacy
runs cannot accidentally acquire a new failure mode. This change defines the
predicate and its decisions; applying them to a live journal dispatch and
performing budget/reservation enforcement belongs to
`add-action-journal-dispatch` and `add-supervision-budgets`.

### 6. The supervised author override is a stage mapping, not a dispatch change

This change only registers `supervised_author` and records in the policy
schema that a supervised job's create stage maps to it. The actual routing of
supervised create dispatches to that mapping belongs to the lifecycle/dispatch
changes. The legacy compile path keeps reading `controller`; nothing in the
compiler or legacy activation changes.

### 7. Doctor and `models show` report, never require

`opsx-plan models show` displays the supervised roles and, when an allowlist
is configured, the effective allowlist plus its source and each supervised
dispatch role's membership status. `opsx-plan doctor` gains a
supervised-model section reporting role resolution and allowlist
presence/coverage. Both are informational: an unconfigured supervised role is
reported as unconfigured, never as an installation defect, because the roles
are optional by definition. Separately, the existing installation staleness
probe is extended to compare the deployed `lib/supervisor` package, including
`model_policy.py`, so a missing or differing module is an installation defect
and directs the operator to reinstall.

## Risks / Trade-offs

- [An operator configures a supervised role expecting enforcement, but
  nothing enforces it yet] → By design: enforcement arrives with the
  journal/lifecycle/budget changes. The specs state resolution, payload, and
  pure-decision semantics only, and the docs describe the roles as inert
  until supervision changes land.
- [The allowlist replacing rather than merging across files surprises an
  operator who set entries in both] → Wholesale replacement is documented in
  the setup docs and shown by `models show`; replacement keeps the effective
  list unambiguous and auditable.
- [New optional roles regress legacy resolution] → Roles are additive data
  in `OPTIONAL_ROLES`; legacy behavior is pinned by resolver and activation
  tests asserting identical resolution/dispatch results. Inspection output
  intentionally gains rows.
- [A job policy pins an allowlist that later becomes wrong] → The frozen
  allowlist selection is deliberate (policy is revision-bound); changing it
  is an explicit operator revision, consistent with the protected-policy
  contract.
- [Identifier-syntax "availability" is weaker than real availability] →
  Explicit non-goal; live qualification is the operator `(manual)` follow-up
  the plan reserves, and no spec here claims it.
- [Routing policy validation through the model-policy module couples the
  ledger to it] → The coupling is same-package and stdlib-only; the module
  imports nothing from `lib.models`, so the supervisor package boundary and
  import order are preserved.

## Migration Plan

No schema migration. Configurations without supervised roles or an allowlist
resolve and dispatch exactly as before; the ledger schema is unchanged. Stored
pre-policy (unversioned) policy payloads remain readable as
`legacy_unversioned`, are never silently reinterpreted, and require an
explicit operator revision to become versioned. Deployment follows the
repository's normal maintainer reinstall step so the installed
`lib/supervisor` package gains the new module.
