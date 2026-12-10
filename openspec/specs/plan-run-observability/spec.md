# plan-run-observability Specification

## Purpose
This capability constrains how a plan-level run is priced and observed: a
versioned TOML pricing catalog at `lib/pricing/catalog.toml` whose entries are
validated at load time and resolved into typed prices; and a read-only metrics
aggregation over `.opsx-plan/telemetry/<plan_name>.jsonl` and
`.opsx-plan/<plan_name>.state.json` that reports plan, change, stage, cost, and
model-combination figures with data-quality warnings, works with no supervisor
present, and reports the reserved figures it no longer derives as not reported.

## Requirements

### Requirement: Pricing catalog stores versioned model pricing entries

The pricing catalog SHALL be a TOML file at `lib/pricing/catalog.toml`
containing a `[catalog]` metadata section with `version` (string) and `updated`
(ISO-8601 date string) fields, and an array of `[[entries]]` where each entry
describes a model's pricing.

#### Scenario: Valid per-token entry in catalog

- **WHEN** the catalog contains an entry with `billing_mode = "per_token"`, `provider = "openai"`, `model_id = "gpt-4o"`, and `input_price_per_mtok = 2.50`
- **THEN** the loader parses the entry successfully and `resolve("openai", "gpt-4o")` returns a `ResolvedPrice` with `billing_mode = "per_token"`, `input_price_per_mtok = 2.50`, and `currency = "USD"`

#### Scenario: Valid subscription entry in catalog

- **WHEN** the catalog contains an entry with `billing_mode = "subscription"`, `provider = "github"`, `model_id = "copilot"`, `subscription_period = "monthly"`, and `subscription_price = 10.00`
- **THEN** the loader parses the entry successfully and `resolve("github", "copilot")` returns a `ResolvedPrice` with `billing_mode = "subscription"`, `subscription_period = "monthly"`, `subscription_price = 10.0`, and all per-mtok rate fields `None`

#### Scenario: Multiple entries for same model — latest effective_date wins

- **WHEN** the catalog has two entries for `provider = "openai"`, `model_id = "gpt-4o"` with `effective_date` values of `"2025-01-01"` and `"2025-07-01"` and different `input_price_per_mtok` values
- **THEN** `resolve("openai", "gpt-4o")` returns the entry with `effective_date = "2025-07-01"` and its rates

### Requirement: Pricing catalog loader validates entries at load time

The `PricingCatalog` constructor in `lib/pricing/loader.py` SHALL parse the TOML
catalog file and validate every `[[entries]]` entry at load time. Validation SHALL
fail with a `CatalogLoadError` when a required field (`provider`, `model_id`,
`display_name`, `billing_mode`, `currency`, `effective_date`) is missing or empty,
when `billing_mode` is not one of `"per_token"` or `"subscription"`, or when
`currency` is not a valid ISO 4217 three-letter code.

#### Scenario: Missing provider field raises CatalogLoadError

- **WHEN** the catalog contains an `[[entries]]` with `model_id = "gpt-4o"` but no `provider` field
- **THEN** `PricingCatalog` construction raises `CatalogLoadError` with a message referencing the entry index and the missing `provider` field

#### Scenario: Negative input_price_per_mtok raises CatalogLoadError

- **WHEN** the catalog contains a per-token entry with `input_price_per_mtok = -1.0`
- **THEN** `PricingCatalog` construction raises `CatalogLoadError` with a message indicating the negative rate

#### Scenario: Unknown billing_mode raises CatalogLoadError

- **WHEN** the catalog contains an entry with `billing_mode = "flat_rate"`
- **THEN** `PricingCatalog` construction raises `CatalogLoadError` with a message indicating the invalid billing mode

#### Scenario: Subscription entry missing subscription_price raises CatalogLoadError

- **WHEN** the catalog contains an entry with `billing_mode = "subscription"` but no `subscription_price`
- **THEN** `PricingCatalog` construction raises `CatalogLoadError` with a message indicating the missing subscription price

### Requirement: Pricing catalog resolver returns typed results for known and unknown models

The `PricingCatalog.resolve(provider: str, model_id: str)` method SHALL return a
`ResolvedPrice` dataclass when a matching entry exists for the given
`(provider, model_id)` pair — the entry with the latest `effective_date` SHALL be
returned when several match — and an `UnresolvedPrice` dataclass when no entry
matches, whose `reason` SHALL be "unknown provider" when the provider has no
entries or "unknown model" when the provider has entries but none match the given
`model_id`.

#### Scenario: Resolve known per-token model

- **WHEN** `resolve("openai", "gpt-4o")` is called on a catalog containing a matching per-token entry
- **THEN** the method returns a `ResolvedPrice` with `provider = "openai"`, `model_id = "gpt-4o"`, `billing_mode = "per_token"`, populated per-mtok rates, and `subscription_period`/`subscription_price` set to `None`

#### Scenario: Resolve unknown model for known provider

- **WHEN** `resolve("openai", "gpt-99")` is called on a catalog that has OpenAI entries but none with `model_id = "gpt-99"`
- **THEN** the method returns an `UnresolvedPrice` with `reason` containing "unknown model"

#### Scenario: Resolve unknown provider

- **WHEN** `resolve("nonexistent", "model")` is called on a catalog with no entries for provider `"nonexistent"`
- **THEN** the method returns an `UnresolvedPrice` with `reason` containing "unknown provider"

### Requirement: Catalog loader exposes version metadata

The `PricingCatalog` class SHALL expose a `get_catalog_version()` method that returns the `version` string from the `[catalog]` metadata section. This version SHALL be used by downstream cost estimation to populate `cost.pricing_catalog_version` in telemetry records.

#### Scenario: get_catalog_version returns the version string

- **WHEN** the catalog metadata has `version = "1.0.0"`
- **THEN** `get_catalog_version()` returns `"1.0.0"`

### Requirement: Empty catalog handles all lookups as unresolved

When a valid TOML catalog file contains `[catalog]` metadata but no `[[entries]]`, the `PricingCatalog` SHALL load successfully. All `resolve()` calls SHALL return `UnresolvedPrice` with `reason = "empty catalog"`.

#### Scenario: Empty catalog loads without error

- **WHEN** the catalog TOML file contains valid metadata but no entries
- **THEN** `PricingCatalog` construction succeeds and `resolve("any", "model")` returns `UnresolvedPrice` with `reason = "empty catalog"`

### Requirement: Metrics aggregator reads telemetry and state without mutation

A metrics aggregation module SHALL read `.opsx-plan/telemetry/<plan_name>.jsonl` and `.opsx-plan/<plan_name>.state.json` as input and SHALL NOT write to either file. The aggregator SHALL return typed aggregation results (plan metrics, per-change metrics, stage aggregates, and model-combination leaderboard entries) without modifying telemetry records, state files, or the plan execution environment.

#### Scenario: Aggregator runs without side effects

- **WHEN** an operator runs the aggregator against a completed plan's telemetry and state files
- **THEN** the telemetry JSONL file and state JSON file are unchanged, and aggregation results are returned as typed objects

#### Scenario: Aggregator can re-run deterministically

- **WHEN** the aggregator is run twice against the same telemetry and state files
- **THEN** both runs produce identical aggregation results

### Requirement: Aggregator groups records by run_id

The aggregator SHALL group telemetry records by `run_id`. When no explicit `run_id` is requested, the aggregator SHALL default to the `run_id` with the latest `started_at` timestamp across all records. The aggregator SHALL support an explicit `run_id` parameter to aggregate a specific run.

#### Scenario: Default to latest run in multi-run file

- **WHEN** a telemetry JSONL file contains records from two runs with different `run_id` values
- **THEN** the aggregator selects the run with the most recent `started_at` and returns metrics for that run only, and the `run_id` field in the result matches the selected run

#### Scenario: Explicit run_id selects a specific run

- **WHEN** the aggregator is invoked with a specific `run_id` parameter matching an earlier run
- **THEN** the aggregator returns metrics for only that run, ignoring records from the later run

### Requirement: Plan-level metrics include completion and cost breakdown

Plan-level aggregation SHALL compute these counts from telemetry and state:
`total_changes`, the count of all changes in the plan manifest;
`completed_changes`, the changes plan state marks done; `failed_changes`, the
changes that failed, max-rounds exceeded included; `blocked_changes`, the changes
plan state explicitly marks blocked; `incomplete_changes`, the remaining changes
not yet finished.

#### Scenario: Plan metrics for a completed 2-change run

- **WHEN** a plan has 2 changes, both with telemetry showing completed implement, review (pass), and archive stages with estimated costs
- **THEN** `total_changes = 2`, `completed_changes = 2`, `failed_changes = 0`, `blocked_changes = 0`, `incomplete_changes = 0`, `completion_rate = 1.0`, `success_rate = 1.0`, `total_estimated_cost` equals the sum of stage costs, `estimated_cost_changes = 2`, `unresolved_cost_changes = 0`

#### Scenario: Plan metrics for a partially complete run

- **WHEN** a plan has 3 changes, 1 completed with estimated cost, 1 failed (max rounds), 1 still in progress
- **THEN** `total_changes = 3`, `completed_changes = 1`, `failed_changes = 1`, `incomplete_changes = 1`, `completion_rate ≈ 0.333`, `success_rate = 0.5`, `estimated_cost_changes = 1`

### Requirement: Change-level metrics derive status from state and telemetry together

Per-change aggregation SHALL derive change status from plan state,
authoritative for whether a change is done, combined with telemetry, authoritative
for stage outcomes. Status SHALL be `"completed"` when plan state marks the change
done; `"failed"` when plan state marks it done and telemetry shows non-passing
outcomes; `"blocked"` when plan state marks it blocked; `"incomplete"` when plan
state does not mark it done.

#### Scenario: Completed change with first-pass review

- **WHEN** a change has one implement stage (status completed), one review stage (verdict "pass"), and one archive stage (status completed), all with model identity and estimated cost
- **THEN** `status = "completed"`, `total_rounds = 1`, `first_pass_review = true`, `review_failures = 0`, `no_progress = false`, `max_rounds_exceeded = false`, `archive_failed = false`

#### Scenario: Failed change with max rounds

- **WHEN** a change cycled through implement-review 3 times (configured max rounds = 3) and the last review still returned "fail"
- **THEN** `status = "failed"`, `total_rounds = 3`, `first_pass_review = false`, `review_failures = 3`, `no_progress = false`, `max_rounds_exceeded = true`

#### Scenario: Blocked change with no recent telemetry

- **WHEN** plan state marks a change blocked and no telemetry records exist for the most recent round
- **THEN** `status = "blocked"`, `total_rounds` equals the last recorded round from state, telemetry-derived fields are `null` where unavailable

### Requirement: Cost aggregates separate estimated from unresolved and unknown costs

Every cost aggregate SHALL separate records with `cost.status = "estimated"`
from those with `"unresolved"` or `"unavailable"`. Zero estimated cost
(`estimated_cost = 0.0`) is distinct from absent cost: zero-cost records SHALL
contribute to cost sums and averages, while records with unresolved or unavailable
cost status SHALL NOT contribute to cost sums or averages.

#### Scenario: Mixed estimated and unresolved costs

- **WHEN** a plan has 3 completed changes: change A has estimated cost $1.00, change B has estimated cost $2.00, change C has all costs unresolved
- **THEN** `estimated_cost_changes = 2`, `unresolved_cost_changes = 1`, `total_estimated_cost = 3.0`, `average_cost_per_change = 1.5` (2/2, not 3/3)

#### Scenario: All costs unresolved

- **WHEN** a completed run has telemetry but no records have `cost.status = "estimated"`
- **THEN** `total_estimated_cost = None`, `average_cost_per_change = None`, `estimated_cost_changes = 0`

#### Scenario: Zero estimated cost is included

- **WHEN** a completed change has a stage with `cost.status = "estimated"` and `cost.estimated_cost = 0.0`
- **THEN** that stage contributes `0.0` to `total_estimated_cost` and the change counts toward `estimated_cost_changes`

### Requirement: Model-combination leaderboard groups by stage role

The aggregator SHALL produce model-combination leaderboard entries grouped by
implementer model, `model.provider` + `model.model_id` from records where
`stage = "implement"`; reviewer model, the same pair from `stage = "review"`
records; archiver model, the same pair from `stage = "archive"` records; and full
combination, the triple `(implementer_model, reviewer_model, archiver_model)`
derived from each change's latest implement, review and archive records.

#### Scenario: Full-combination leaderboard entry

- **WHEN** 3 completed changes all used `openai:gpt-4o` for implement, `anthropic:claude-sonnet` for review, `openai:gpt-4o-mini` for archive, with estimated costs
- **THEN** the full-combination leaderboard contains one entry with `implementer_model = "openai:gpt-4o"`, `reviewer_model = "anthropic:claude-sonnet"`, `archiver_model = "openai:gpt-4o-mini"`, `change_count = 3`, and all rate/average fields computed from those 3 changes

#### Scenario: Unknown model excluded from full combination

- **WHEN** a completed change has known implementer and reviewer models but unknown archiver model
- **THEN** the change is excluded from the full-combination leaderboard but included in the per-role implementer and reviewer leaderboards

#### Scenario: Per-role leaderboard with partial model identity

- **WHEN** a completed change has `openai:gpt-4o` for implement but unknown reviewer and archiver models
- **THEN** the change contributes to the implementer leaderboard entry for `openai:gpt-4o` but not to the reviewer or archiver leaderboards

### Requirement: Aggregator handles missing or incomplete input gracefully

When telemetry or state files are missing, empty, or incomplete, the aggregator SHALL return a result with available metrics populated and a `warnings` list describing what was missing. The aggregator SHALL NOT raise an unhandled exception for missing files or empty telemetry.

#### Scenario: Missing telemetry file

- **WHEN** `.opsx-plan/telemetry/<plan_name>.jsonl` does not exist
- **THEN** the aggregator returns an `AggregationResult` with empty change metrics, no model leaderboard entries, and a warning indicating the telemetry file was not found

#### Scenario: Missing state file

- **WHEN** `.opsx-plan/<plan_name>.state.json` does not exist but telemetry is present
- **THEN** the aggregator derives change identity from telemetry records, returns available metrics, and includes a warning about the missing state file

#### Scenario: Empty telemetry file

- **WHEN** the telemetry JSONL file exists but contains zero records
- **THEN** the aggregator returns `total_changes` from the plan state (if available), all change statuses as `"incomplete"`, and a warning about empty telemetry

### Requirement: Aggregator emits warnings for data quality issues

The aggregator SHALL include a `warnings` list in the `AggregationResult` for the following conditions:

- Telemetry file not found.
- Plan state file not found.
- Telemetry file contains records with unknown `schema_version`.
- A change has telemetry records but no corresponding entry in plan state.
- A change in plan state has no telemetry records.
- Conflicting status between telemetry and plan state for a change.
- Records with `cost.status = "unresolved"` (counted but flagged).

#### Scenario: Warnings emitted for discrepancies

- **WHEN** telemetry shows a completed archive stage for a change but plan state does not mark it done
- **THEN** the `warnings` list includes a warning about the status conflict for that `change_id`

### Requirement: Stage-level aggregates compute descriptive statistics

Stage-level aggregation SHALL compute:

- `average_rounds` and `median_rounds` across completed changes.
- `average_duration_implement`, `average_duration_review`, `average_duration_archive` from completed stage records.
- `review_failure_rate` as `total_review_failures / total_review_stages`.
- `average_tokens_per_change` and `average_cost_per_change` using only completed changes with at least one estimated cost record.

All averages SHALL be `None` when the denominator is zero.

#### Scenario: Stage aggregates for a multi-change run

- **WHEN** 2 completed changes have round counts of 1 and 3, review failures of 0 and 2, and implement durations of 30000ms and 45000ms
- **THEN** `average_rounds = 2.0`, `median_rounds = 2.0`, `average_duration_implement = 37500.0`, `review_failure_rate = 2 / (total review stages across both changes)`

### Requirement: Supervisor-family role usage is excluded from the legacy model leaderboard projection

Records whose `role` names a supervisor-family role — `supervisor`,
`supervised_author`, `acceptance_reviewer`, `fixer`, or `verifier` — SHALL be
excluded from the legacy per-change model leaderboard projection, and that
exclusion SHALL be applied to the leaderboard's input stream and SHALL NOT change
its grouping, attribution, or placeholder semantics.

#### Scenario: Supervisor-role usage does not pollute the leaderboard

- **WHEN** a run's telemetry includes records with supervisor-family roles
- **THEN** those records do not contribute model identities, tokens, cost, or
  change counts to any legacy model leaderboard entry

#### Scenario: Legacy leaderboard entries are unchanged

- **WHEN** the leaderboard is computed for changes whose telemetry contains
  no supervisor-family roles
- **THEN** their model-combination triples and aggregate values are identical
  to the pre-existing computation

#### Scenario: Excluded usage remains visible elsewhere

- **WHEN** supervisor-family records are excluded from the leaderboard input
- **THEN** the same records still appear in per-role telemetry views and in
  the collected core metrics

### Requirement: Offline metrics aggregation carries no supervisor-ledger dependency

The offline pricing catalog and the offline metrics aggregation SHALL remain
usable with no deterministic runtime and no supervisor present. The aggregation
SHALL compute every figure it reports from telemetry and state records already
stored on disk, SHALL import no `lib.supervisor` module, and SHALL read no
supervision ledger.

#### Scenario: Reserved totals are reported as not reported

- **WHEN** the offline aggregation runs over stored telemetry records
- **THEN** the reserved-cost, reserved-elapsed, and reservation-count figures are reported as not reported, and no other figure changes

#### Scenario: A legacy supervisor store is inert

- **WHEN** the machine still holds a supervisor store and a ledger written by a previous install
- **THEN** aggregation completes, reads no ledger, and leaves that store byte-identical

#### Scenario: The aggregation imports no supervisor module

- **WHEN** the metrics aggregation module is imported in an environment with no `lib/supervisor` package
- **THEN** the import succeeds and reports no missing module

### Requirement: Pricing entries carry six required fields

Each `[[entries]]` entry SHALL include `provider` (string, required, the API
provider name, e.g. `"openai"`), `model_id` (string, required, the canonical model
identifier, e.g. `"gpt-4o"`), `display_name` (string, required, a human-readable
name for reports), `billing_mode` (string, required, which SHALL be
`"per_token"` or `"subscription"`), `currency` (string, required, an ISO 4217
code, e.g. `"USD"`), and `effective_date` (string, required, the ISO-8601 date it
became or becomes effective).

#### Scenario: A complete required field set is a valid entry

- **WHEN** an entry supplies `provider`, `model_id`, `display_name`,
  `billing_mode`, `currency` and `effective_date` as strings
- **THEN** the entry satisfies the required-field rule and the loader reads
  each of the six as a string

### Requirement: Pricing entries may also carry rate, subscription, and note fields

Each `[[entries]]` entry SHALL accept the seven optional fields
`input_price_per_mtok`, `output_price_per_mtok`,
`cached_input_price_per_mtok` and `reasoning_price_per_mtok` (float, USD per
million input, output, cached input and reasoning tokens for per-token models),
`subscription_period` (string, `"monthly"` or `"yearly"`), `subscription_price`
(float, the period price in the entry's currency), and `notes` (string, freeform
operator notes about the entry), and MAY omit any of them.

#### Scenario: An optional field is read when an entry carries it

- **WHEN** a subscription entry carries `notes` alongside its required fields
- **THEN** the loader reads both `notes` and `subscription_period`, and
  requires neither of the optional per-mtok rates

### Requirement: Billing mode decides which pricing fields must be populated

Per-token entries (where `billing_mode` is `"per_token"`) SHALL have at minimum
`input_price_per_mtok` populated; the other per-mtok rate fields are optional.
Subscription entries (where `billing_mode` is `"subscription"`) SHALL have
`subscription_period` and `subscription_price` populated.

#### Scenario: Each billing mode satisfies its own population rule

- **WHEN** a per-token entry populates `input_price_per_mtok` and leaves the
  other rates absent, and a subscription entry populates
  `subscription_period` and `subscription_price`
- **THEN** each entry satisfies the population rule for its billing mode

### Requirement: The latest effective date is the current pricing entry

Multiple entries for the same `(provider, model_id)` pair MAY exist. When they
do, the entry with the latest `effective_date` SHALL be considered the current
pricing entry.

#### Scenario: A later entry supersedes an earlier one

- **WHEN** two entries for one `(provider, model_id)` pair carry
  `effective_date` values of `"2025-01-01"` and `"2025-07-01"`
- **THEN** both entries may be stored and the `"2025-07-01"` entry is the
  current pricing entry

### Requirement: Rate fields are validated for presence and sign

Validation SHALL fail with a `CatalogLoadError` when `billing_mode` is
`"per_token"` and `input_price_per_mtok` is missing, negative, or zero, or when
any present per-mtok rate field (`input_price_per_mtok`,
`output_price_per_mtok`, `cached_input_price_per_mtok`,
`reasoning_price_per_mtok`) contains a negative value.

#### Scenario: Zero input rate raises CatalogLoadError

- **WHEN** the catalog contains a per-token entry with
  `input_price_per_mtok = 0.0`
- **THEN** `PricingCatalog` construction raises `CatalogLoadError` with a
  message identifying the rate rule that failed

### Requirement: Subscription and date fields are validated

Validation SHALL fail with a `CatalogLoadError` when `billing_mode` is
`"subscription"` and either `subscription_period` or `subscription_price` is
missing, when `subscription_period` is not one of `"monthly"` or `"yearly"` for a
subscription entry, or when `effective_date` is not a valid ISO-8601 date
string.

#### Scenario: Invalid effective date raises CatalogLoadError

- **WHEN** the catalog contains an entry whose `effective_date` is not a valid
  ISO-8601 date string
- **THEN** `PricingCatalog` construction raises `CatalogLoadError` with a
  message identifying the date rule that failed

### Requirement: A catalog load error names the failing entry and rule

The `CatalogLoadError` SHALL include the index of the failing entry and a
message identifying which validation rule was violated.

#### Scenario: A load error names the failing entry index

- **WHEN** the third entry of a catalog violates one validation rule
- **THEN** the raised `CatalogLoadError` names that entry's index and the rule
  it violated

### Requirement: A resolved price carries every field of its entry

The `ResolvedPrice` SHALL include all fields from the matching catalog entry
(`provider`, `model_id`, `display_name`, `billing_mode`, `currency`, per-mtok
rates or `None`, subscription fields or `None`, `effective_date`, `notes`).

#### Scenario: A resolved price echoes absent fields as none

- **WHEN** `resolve` matches a per-token entry that carries `notes` but no
  subscription fields
- **THEN** the returned `ResolvedPrice` carries the entry's `notes` and
  `effective_date`, and its subscription fields are `None`

### Requirement: An unresolved price carries the lookup and its reason

The `UnresolvedPrice` SHALL include `provider`, `model_id` (as provided to the
call), and `reason`.

#### Scenario: An unresolved price echoes the requested identifiers

- **WHEN** `resolve("openai", "gpt-99")` returns an `UnresolvedPrice`
- **THEN** that record carries `provider = "openai"`,
  `model_id = "gpt-99"`, and its `reason`

### Requirement: Plan-level rates are derived from the counts or are none

Plan-level aggregation SHALL compute `completion_rate` as
`completed_changes / total_changes`, or `None` when `total_changes = 0`, and
`success_rate` as `completed_changes / (completed_changes + failed_changes)`, or
`None` when that denominator is zero.

#### Scenario: A plan of no changes has no rates

- **WHEN** plan-level aggregation runs over a manifest holding zero changes
- **THEN** `completion_rate` is `None` and `success_rate` is `None`

### Requirement: Plan-level sums cover duration, tokens, and estimated cost

Plan-level aggregation SHALL compute `total_duration_ms` as the sum of
`duration_ms` over all completed stage records, `total_tokens` as the sum of
`usage.total_tokens` over records where it is non-null, and `total_estimated_cost`
as the sum of `cost.estimated_cost` over records where `cost.status` is
`"estimated"`.

#### Scenario: A null token count is left out of the token sum

- **WHEN** two completed stage records carry `duration_ms` and
  `cost.status = "estimated"`, and only one of them has a non-null
  `usage.total_tokens`
- **THEN** both durations and both costs are summed while the token sum covers
  the one non-null count

### Requirement: Plan-level cost breakdown counts the three cost statuses

Plan-level aggregation SHALL compute the cost breakdown counts
`estimated_cost_changes`, `unresolved_cost_changes` and `unknown_cost_changes`.

#### Scenario: Each cost status has its own count

- **WHEN** three changes report an estimated cost, an unresolved cost and an
  unavailable cost respectively
- **THEN** each of the three breakdown counts counts its own status alone

### Requirement: Per-change metrics carry thirteen named fields

Per-change metrics SHALL include `change_id`, `status`, `total_rounds`,
`duration_ms`, `tokens`, `estimated_cost`, `cost_status`, `first_pass_review`,
`review_failures`, `no_progress`, `max_rounds_exceeded`, `archive_failed` and
`fast_check_failed`.

#### Scenario: A change metric exposes all thirteen fields

- **WHEN** per-change aggregation runs for one completed change
- **THEN** its change metric carries `change_id`, `status`, `total_rounds`,
  `duration_ms`, `tokens`, `estimated_cost`, `cost_status`,
  `first_pass_review`, `review_failures`, `no_progress`,
  `max_rounds_exceeded`, `archive_failed` and `fast_check_failed

### Requirement: An unknown model identity is separated from unresolved pricing

The aggregator SHALL separate records where model identity is unknown
(`model.provider` is `null` or `model.model_id` is `null`) from records where model
identity is known but pricing is unresolved.

#### Scenario: Unknown identity is not counted as unresolved pricing

- **WHEN** one record has `model.provider = null` and another has known model
  identity with `cost.status = "unresolved"`
- **THEN** the aggregate separates the unknown-identity record from the
  known-identity unresolved-pricing record

### Requirement: Cost averages divide only by records with estimated cost

Cost averages SHALL use only the count of records with estimated cost as the
denominator. When no records have estimated cost, the average SHALL be `None`.

#### Scenario: A single estimated record sets the average

- **WHEN** a plan has three completed changes and exactly one carries an
  estimated cost of $2.00
- **THEN** the average cost is 2.0, not one third of the sum

### Requirement: A leaderboard entry reports its identifiers and seven figures

Each leaderboard entry SHALL include the model identifier(s), `change_count`,
`success_rate`, `first_pass_rate`, `average_rounds`, `average_duration_ms`,
`average_tokens` and `average_cost`.

#### Scenario: An entry reports the model and all seven figures

- **WHEN** the aggregator emits an implementer leaderboard entry for
  `openai:gpt-4o`
- **THEN** that entry names `openai:gpt-4o` and reports `change_count`,
  `success_rate`, `first_pass_rate`, `average_rounds`,
  `average_duration_ms`, `average_tokens` and `average_cost

### Requirement: A full-combination entry needs a completed change and three identities

For the full-combination leaderboard, only completed changes with all three
model identities known SHALL be included. Changes with unknown model identity for
any role SHALL be excluded from the full-combination leaderboard but included in
per-role leaderboards where the specific role's identity is known.

#### Scenario: An incomplete change stays out of the combination roll-up

- **WHEN** a change with all three model identities known is not completed
- **THEN** it is absent from the full-combination leaderboard and its known
  role identities still appear in the per-role leaderboards

### Requirement: Supervisor-family usage stays visible outside the leaderboard

Supervisor-family usage SHALL remain visible in per-role telemetry and core
metrics; only the legacy model leaderboard projection excludes it.

#### Scenario: Excluded usage stays in per-role telemetry

- **WHEN** a run's telemetry carries `fixer` and `verifier` records that the
  leaderboard excludes
- **THEN** those records still appear in per-role telemetry and in core
  metrics, and no aggregate other than the legacy model leaderboard projection
  filters them

### Requirement: A change with no supervisor records keeps its leaderboard entry

The exclusion SHALL NOT alter leaderboard entries for changes with no
supervisor-family records: their model-combination triples and aggregate values
SHALL be computed as before.

#### Scenario: A clean change is unaffected by another change's supervisor records

- **WHEN** one change in a run has supervisor-family records and another change
  in the same run has none
- **THEN** the clean change's model-combination triple and aggregate values are
  computed as before

### Requirement: Absent ledger figures are reported as not reported

The job-level reserved-cost, reserved-elapsed, and reservation-count figures that
the aggregation previously derived from the supervisor ledger SHALL be reported as
not reported rather than as zero, so a reader cannot mistake an absent component
for a measured one. A machine that still holds a supervisor store SHALL aggregate
without error and without reading it.

#### Scenario: A reserved figure never reads as zero

- **WHEN** the aggregation reports its job-level reserved-cost,
  reserved-elapsed and reservation-count figures
- **THEN** each reads not reported, never `0`, on a machine with no supervisor
  store as well as on one that holds it

### Requirement: Aggregation writes no telemetry, state, or ledger file

Aggregation SHALL remain read-only: it SHALL NOT create, modify, or delete a
telemetry, state, or ledger file.

#### Scenario: The aggregation leaves its input files byte-identical

- **WHEN** aggregation completes over a plan's telemetry and state files
- **THEN** both files are byte-identical and no ledger file was created
