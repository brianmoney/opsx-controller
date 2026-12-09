## REMOVED Requirements

### Requirement: Report and dashboard can target a single-change run by change id

**Reason**: This requirement describes the `report` and `dashboard` commands' single-change selectors. This change deletes both, so there is no report command to read telemetry, filter it, or format its output.

**Migration**: None, and no alias is provided. Usage is read through the offline aggregation in `lib/metrics`, which computes the same figures over stored records with no command surface.

### Requirement: Single-change reporting tolerates a missing derived manifest

**Reason**: This requirement describes `report` tolerating a missing derived manifest because the deterministic runner wrote one at load time. Both the runner and the report command are deleted by this change, so no derived manifest exists and no report reads one.

**Migration**: None, and no alias is provided. Usage is read through the offline aggregation in `lib/metrics`, which computes the same figures over stored records with no command surface.

### Requirement: Telemetry records have a stable identity shape

**Reason**: This requirement describes the deterministic runner's telemetry record and the code that wrote it - `lib/orchestrator/telemetry.py`, `lib/orchestrator/base.py`, and the stage dispatch that called them. This change deletes the runner and those modules, so no stage writes a telemetry record and no record has the described shape.

**Migration**: None. A native run's record is the `opsx-orchestrator` six-field stage row plus its evidence paths. Telemetry already stored under `.opsx-plan/telemetry/` is retained read-only and is read by the offline aggregation this change keeps.

### Requirement: Telemetry records capture invocation context

**Reason**: This requirement describes the deterministic runner's telemetry record and the code that wrote it - `lib/orchestrator/telemetry.py`, `lib/orchestrator/base.py`, and the stage dispatch that called them. This change deletes the runner and those modules, so no stage writes a telemetry record and no record has the described shape.

**Migration**: None. A native run's record is the `opsx-orchestrator` six-field stage row plus its evidence paths. Telemetry already stored under `.opsx-plan/telemetry/` is retained read-only and is read by the offline aggregation this change keeps.

### Requirement: Telemetry records capture model identity

**Reason**: This requirement describes the deterministic runner's telemetry record and the code that wrote it - `lib/orchestrator/telemetry.py`, `lib/orchestrator/base.py`, and the stage dispatch that called them. This change deletes the runner and those modules, so no stage writes a telemetry record and no record has the described shape.

**Migration**: None. A native run's record is the `opsx-orchestrator` six-field stage row plus its evidence paths. Telemetry already stored under `.opsx-plan/telemetry/` is retained read-only and is read by the offline aggregation this change keeps.

### Requirement: Telemetry records capture parsed worker result summary

**Reason**: This requirement describes the deterministic runner's telemetry record and the code that wrote it - `lib/orchestrator/telemetry.py`, `lib/orchestrator/base.py`, and the stage dispatch that called them. This change deletes the runner and those modules, so no stage writes a telemetry record and no record has the described shape.

**Migration**: None. A native run's record is the `opsx-orchestrator` six-field stage row plus its evidence paths. Telemetry already stored under `.opsx-plan/telemetry/` is retained read-only and is read by the offline aggregation this change keeps.

### Requirement: Token usage fields distinguish missing from zero usage

**Reason**: This requirement describes the deterministic runner's telemetry record and the code that wrote it - `lib/orchestrator/telemetry.py`, `lib/orchestrator/base.py`, and the stage dispatch that called them. This change deletes the runner and those modules, so no stage writes a telemetry record and no record has the described shape.

**Migration**: None. A native run's record is the `opsx-orchestrator` six-field stage row plus its evidence paths. Telemetry already stored under `.opsx-plan/telemetry/` is retained read-only and is read by the offline aggregation this change keeps.

### Requirement: Cost estimation placeholders reserve billing mode slots

**Reason**: This requirement describes the deterministic runner's telemetry record and the code that wrote it - `lib/orchestrator/telemetry.py`, `lib/orchestrator/base.py`, and the stage dispatch that called them. This change deletes the runner and those modules, so no stage writes a telemetry record and no record has the described shape.

**Migration**: None. A native run's record is the `opsx-orchestrator` six-field stage row plus its evidence paths. Telemetry already stored under `.opsx-plan/telemetry/` is retained read-only and is read by the offline aggregation this change keeps.

### Requirement: Telemetry records are stored under `.opsx-plan/telemetry/`

**Reason**: This requirement fixes where the deterministic runner wrote telemetry records and that they outlive plan state. The runner is deleted by this change, so nothing writes there; the directory itself is retained as history.

**Migration**: None. Records already under `.opsx-plan/telemetry/` are left in place and are read read-only by the offline aggregation this change keeps.

### Requirement: Schema versioning preserves historical readability

**Reason**: This requirement keeps the deterministic telemetry schema readable across versions for the runner's own readers. Those readers are deleted with `lib/orchestrator/telemetry.py`.

**Migration**: None. Stored records keep their bytes; the retained offline aggregation tolerates a record with fields it does not use.

### Requirement: Direct stage invocations produce telemetry records

**Reason**: This requirement describes the deterministic runner's telemetry record and the code that wrote it - `lib/orchestrator/telemetry.py`, `lib/orchestrator/base.py`, and the stage dispatch that called them. This change deletes the runner and those modules, so no stage writes a telemetry record and no record has the described shape.

**Migration**: None. A native run's record is the `opsx-orchestrator` six-field stage row plus its evidence paths. Telemetry already stored under `.opsx-plan/telemetry/` is retained read-only and is read by the offline aggregation this change keeps.

### Requirement: Direct stage telemetry extracts worker usage metadata conservatively

**Reason**: This requirement describes the deterministic runner's telemetry record and the code that wrote it - `lib/orchestrator/telemetry.py`, `lib/orchestrator/base.py`, and the stage dispatch that called them. This change deletes the runner and those modules, so no stage writes a telemetry record and no record has the described shape.

**Migration**: None. A native run's record is the `opsx-orchestrator` six-field stage row plus its evidence paths. Telemetry already stored under `.opsx-plan/telemetry/` is retained read-only and is read by the offline aggregation this change keeps.

### Requirement: Direct stage telemetry extracts model identity from usage metadata

**Reason**: This requirement describes the deterministic runner's telemetry record and the code that wrote it - `lib/orchestrator/telemetry.py`, `lib/orchestrator/base.py`, and the stage dispatch that called them. This change deletes the runner and those modules, so no stage writes a telemetry record and no record has the described shape.

**Migration**: None. A native run's record is the `opsx-orchestrator` six-field stage row plus its evidence paths. Telemetry already stored under `.opsx-plan/telemetry/` is retained read-only and is read by the offline aggregation this change keeps.

### Requirement: Claude Code result envelopes are a recognized usage source

**Reason**: This requirement describes the deterministic runner's telemetry record and the code that wrote it - `lib/orchestrator/telemetry.py`, `lib/orchestrator/base.py`, and the stage dispatch that called them. This change deletes the runner and those modules, so no stage writes a telemetry record and no record has the described shape.

**Migration**: None. A native run's record is the `opsx-orchestrator` six-field stage row plus its evidence paths. Telemetry already stored under `.opsx-plan/telemetry/` is retained read-only and is read by the offline aggregation this change keeps.

### Requirement: Cache-creation input tokens are a recognized token field

**Reason**: This requirement describes the deterministic runner's telemetry record and the code that wrote it - `lib/orchestrator/telemetry.py`, `lib/orchestrator/base.py`, and the stage dispatch that called them. This change deletes the runner and those modules, so no stage writes a telemetry record and no record has the described shape.

**Migration**: None. A native run's record is the `opsx-orchestrator` six-field stage row plus its evidence paths. Telemetry already stored under `.opsx-plan/telemetry/` is retained read-only and is read by the offline aggregation this change keeps.

### Requirement: Usage extraction source precedence is deterministic

**Reason**: This requirement describes the deterministic runner's telemetry record and the code that wrote it - `lib/orchestrator/telemetry.py`, `lib/orchestrator/base.py`, and the stage dispatch that called them. This change deletes the runner and those modules, so no stage writes a telemetry record and no record has the described shape.

**Migration**: None. A native run's record is the `opsx-orchestrator` six-field stage row plus its evidence paths. Telemetry already stored under `.opsx-plan/telemetry/` is retained read-only and is read by the offline aggregation this change keeps.

### Requirement: Usage extraction does not alter stage completion semantics

**Reason**: This requirement describes the deterministic runner's telemetry record and the code that wrote it - `lib/orchestrator/telemetry.py`, `lib/orchestrator/base.py`, and the stage dispatch that called them. This change deletes the runner and those modules, so no stage writes a telemetry record and no record has the described shape.

**Migration**: None. A native run's record is the `opsx-orchestrator` six-field stage row plus its evidence paths. Telemetry already stored under `.opsx-plan/telemetry/` is retained read-only and is read by the offline aggregation this change keeps.

### Requirement: Telemetry records are linked from plan state

**Reason**: This requirement links each telemetry record from the runner's JSON plan state. This change deletes `lib/orchestrator/state.py` and the runner that wrote both, so no state links to a record.

**Migration**: None. Surviving state files are history and are not rewritten.

### Requirement: run_id is stable across plan resumptions

**Reason**: This requirement keeps a `run_id` stable across deterministic-runner resumes. The runner and its state module are deleted by this change, so no `run_id` is minted or resumed.

**Migration**: None. An existing stored `run_id` remains as written and is the grouping key the offline aggregation reads.

### Requirement: Telemetry writing does not alter control loop behavior

**Reason**: This requirement describes the deterministic runner's telemetry record and the code that wrote it - `lib/orchestrator/telemetry.py`, `lib/orchestrator/base.py`, and the stage dispatch that called them. This change deletes the runner and those modules, so no stage writes a telemetry record and no record has the described shape.

**Migration**: None. A native run's record is the `opsx-orchestrator` six-field stage row plus its evidence paths. Telemetry already stored under `.opsx-plan/telemetry/` is retained read-only and is read by the offline aggregation this change keeps.

### Requirement: Direct stage telemetry records include deterministic cost estimation outcomes

**Reason**: This requirement describes cost estimation performed by `lib/orchestrator/cost.py` as a field of the telemetry record. This change deletes that module with its package, so no stage computes or records a cost estimate.

**Migration**: None. The pricing catalog and its loader live in `lib/pricing/` and are retained unchanged; a cost figure in a stored record is read by the offline aggregation as already written, and nothing re-estimates it at run time.

### Requirement: Per-token cost estimation uses category-specific rates

**Reason**: This requirement describes cost estimation performed by `lib/orchestrator/cost.py` as a stage dispatch completed. This change deletes that module with its package, so no stage computes or records a cost estimate.

**Migration**: None. The pricing catalog and its loader live in `lib/pricing/` and are retained unchanged; a cost figure in a stored record is read by the offline aggregation as already written, and nothing re-estimates it at run time.

### Requirement: Subscription cost estimation requires a configured usage denominator

**Reason**: This requirement describes cost estimation performed by `lib/orchestrator/cost.py` as a stage dispatch completed. This change deletes that module with its package, so no stage computes or records a cost estimate.

**Migration**: None. The pricing catalog and its loader live in `lib/pricing/` and are retained unchanged; a cost figure in a stored record is read by the offline aggregation as already written, and nothing re-estimates it at run time.

### Requirement: Cost snapshots preserve the exact pricing inputs used

**Reason**: This requirement describes cost estimation performed by `lib/orchestrator/cost.py` as a stage dispatch completed. This change deletes that module with its package, so no stage computes or records a cost estimate.

**Migration**: None. The pricing catalog and its loader live in `lib/pricing/` and are retained unchanged; a cost figure in a stored record is read by the offline aggregation as already written, and nothing re-estimates it at run time.

### Requirement: Unresolved cost states are explicit and machine-readable

**Reason**: This requirement describes cost estimation performed by `lib/orchestrator/cost.py` as a stage dispatch completed. This change deletes that module with its package, so no stage computes or records a cost estimate.

**Migration**: None. The pricing catalog and its loader live in `lib/pricing/` and are retained unchanged; a cost figure in a stored record is read by the offline aggregation as already written, and nothing re-estimates it at run time.

### Requirement: Report command reads telemetry and state without mutation

**Reason**: This requirement describes `lib/orchestrator/report.py` and the `opsx-plan report` command it implemented. This change deletes both, so there is no report command to read telemetry, filter it, or format its output.

**Migration**: None, and no alias is provided. Usage is read through the offline aggregation in `lib/metrics`, which computes the same figures over stored records with no command surface.

### Requirement: Default output is human-readable tables

**Reason**: This requirement describes `lib/orchestrator/report.py` and the `opsx-plan report` command it implemented. This change deletes both, so there is no report command to read telemetry, filter it, or format its output.

**Migration**: None, and no alias is provided. Usage is read through the offline aggregation in `lib/metrics`, which computes the same figures over stored records with no command surface.

### Requirement: JSON output is stable and complete

**Reason**: This requirement describes `lib/orchestrator/report.py` and the `opsx-plan report` command it implemented. This change deletes both, so there is no report command to read telemetry, filter it, or format its output.

**Migration**: None, and no alias is provided. Usage is read through the offline aggregation in `lib/metrics`, which computes the same figures over stored records with no command surface.

### Requirement: Filters narrow displayed data without affecting plan summary

**Reason**: This requirement describes `lib/orchestrator/report.py` and the `opsx-plan report` command it implemented. This change deletes both, so there is no report command to read telemetry, filter it, or format its output.

**Migration**: None, and no alias is provided. Usage is read through the offline aggregation in `lib/metrics`, which computes the same figures over stored records with no command surface.

### Requirement: Cost and usage status are explicitly identified in all output modes

**Reason**: This requirement describes `lib/orchestrator/report.py` and the `opsx-plan report` command it implemented. This change deletes both, so there is no report command to read telemetry, filter it, or format its output.

**Migration**: None, and no alias is provided. Usage is read through the offline aggregation in `lib/metrics`, which computes the same figures over stored records with no command surface.

### Requirement: Duration and token values use human-readable formatting in table mode

**Reason**: This requirement describes `lib/orchestrator/report.py` and the `opsx-plan report` command it implemented. This change deletes both, so there is no report command to read telemetry, filter it, or format its output.

**Migration**: None, and no alias is provided. Usage is read through the offline aggregation in `lib/metrics`, which computes the same figures over stored records with no command surface.

### Requirement: Report command handles errors and edge cases gracefully

**Reason**: This requirement describes `lib/orchestrator/report.py` and the `opsx-plan report` command it implemented. This change deletes both, so there is no report command to read telemetry, filter it, or format its output.

**Migration**: None, and no alias is provided. Usage is read through the offline aggregation in `lib/metrics`, which computes the same figures over stored records with no command surface.

### Requirement: Dashboard command reads telemetry and state without mutation

**Reason**: This requirement describes `lib/orchestrator/dashboard.py` and the `opsx-plan dashboard` command it implemented. This change deletes both, so there is no dashboard renderer, output path, section set, or HTML validity contract.

**Migration**: None. No HTML report is produced. Stored telemetry remains readable by the offline aggregation in `lib/metrics`.

### Requirement: Dashboard output is a self-contained static HTML file

**Reason**: This requirement describes `lib/orchestrator/dashboard.py` and the `opsx-plan dashboard` command it implemented. This change deletes both, so there is no dashboard renderer, output path, section set, or HTML validity contract.

**Migration**: None. No HTML report is produced. Stored telemetry remains readable by the offline aggregation in `lib/metrics`.

### Requirement: Dashboard output path is configurable

**Reason**: This requirement describes `lib/orchestrator/dashboard.py` and the `opsx-plan dashboard` command it implemented. This change deletes both, so there is no dashboard renderer, output path, section set, or HTML validity contract.

**Migration**: None. No HTML report is produced. Stored telemetry remains readable by the offline aggregation in `lib/metrics`.

### Requirement: Dashboard contains seven required sections

**Reason**: This requirement describes `lib/orchestrator/dashboard.py` and the `opsx-plan dashboard` command it implemented. This change deletes both, so there is no dashboard renderer, output path, section set, or HTML validity contract.

**Migration**: None. No HTML report is produced. Stored telemetry remains readable by the offline aggregation in `lib/metrics`.

### Requirement: Estimated cost is visually distinct from unresolved and unavailable cost

**Reason**: This requirement describes `lib/orchestrator/dashboard.py` and the `opsx-plan dashboard` command it implemented. This change deletes both, so there is no dashboard renderer, output path, section set, or HTML validity contract.

**Migration**: None. No HTML report is produced. Stored telemetry remains readable by the offline aggregation in `lib/metrics`.

### Requirement: Dashboard respects --run-id and --change filters

**Reason**: This requirement describes `lib/orchestrator/dashboard.py` and the `opsx-plan dashboard` command it implemented. This change deletes both, so there is no dashboard renderer, output path, section set, or HTML validity contract.

**Migration**: None. No HTML report is produced. Stored telemetry remains readable by the offline aggregation in `lib/metrics`.

### Requirement: Dashboard handles missing telemetry gracefully

**Reason**: This requirement describes `lib/orchestrator/dashboard.py` and the `opsx-plan dashboard` command it implemented. This change deletes both, so there is no dashboard renderer, output path, section set, or HTML validity contract.

**Migration**: None. No HTML report is produced. Stored telemetry remains readable by the offline aggregation in `lib/metrics`.

### Requirement: Dashboard output is deterministic

**Reason**: This requirement describes `lib/orchestrator/dashboard.py` and the `opsx-plan dashboard` command it implemented. This change deletes both, so there is no dashboard renderer, output path, section set, or HTML validity contract.

**Migration**: None. No HTML report is produced. Stored telemetry remains readable by the offline aggregation in `lib/metrics`.

### Requirement: Dashboard HTML is well-formed and valid

**Reason**: This requirement describes `lib/orchestrator/dashboard.py` and the `opsx-plan dashboard` command it implemented. This change deletes both, so there is no dashboard renderer, output path, section set, or HTML validity contract.

**Migration**: None. No HTML report is produced. Stored telemetry remains readable by the offline aggregation in `lib/metrics`.

### Requirement: Dashboard command handles aggregation errors gracefully

**Reason**: This requirement describes `lib/orchestrator/dashboard.py` and the `opsx-plan dashboard` command it implemented. This change deletes both, so there is no dashboard renderer, output path, section set, or HTML validity contract.

**Migration**: None. No HTML report is produced. Stored telemetry remains readable by the offline aggregation in `lib/metrics`.

### Requirement: Model efficiency workflow documentation is available and complete

**Reason**: This requirement describes documentation for the `opsx-plan report` / `dashboard` workflow, its discoverability from `README.md` and `orchestrator/README.md`, and its reference currency against the installed CLI. This change deletes the commands, `orchestrator/README.md`, and the workflow document, so the documentation obligation has no subject.

**Migration**: None. `README.md` and `AGENTS.md` instead state what is no longer supported and why no compile or supervisor step is needed; the offline utilities are described by their own module docstrings.

### Requirement: Documentation is discoverable from existing README files

**Reason**: This requirement describes documentation for the `opsx-plan report` / `dashboard` workflow, its discoverability from `README.md` and `orchestrator/README.md`, and its reference currency against the installed CLI. This change deletes the commands, `orchestrator/README.md`, and the workflow document, so the documentation obligation has no subject.

**Migration**: None. `README.md` and `AGENTS.md` instead state what is no longer supported and why no compile or supervisor step is needed; the offline utilities are described by their own module docstrings.

### Requirement: Workflow documentation references stay current

**Reason**: This requirement describes documentation for the `opsx-plan report` / `dashboard` workflow, its discoverability from `README.md` and `orchestrator/README.md`, and its reference currency against the installed CLI. This change deletes the commands, `orchestrator/README.md`, and the workflow document, so the documentation obligation has no subject.

**Migration**: None. `README.md` and `AGENTS.md` instead state what is no longer supported and why no compile or supervisor step is needed; the offline utilities are described by their own module docstrings.

### Requirement: Documentation does not prescribe a specific model choice

**Reason**: This requirement describes documentation for the `opsx-plan report` / `dashboard` workflow, its discoverability from `README.md` and `orchestrator/README.md`, and its reference currency against the installed CLI. This change deletes the commands, `orchestrator/README.md`, and the workflow document, so the documentation obligation has no subject.

**Migration**: None. `README.md` and `AGENTS.md` instead state what is no longer supported and why no compile or supervisor step is needed; the offline utilities are described by their own module docstrings.

### Requirement: OpenCode plugin usage sidecars are scoped to one stage invocation

**Reason**: This requirement describes the OpenCode usage-emitter plugin (`adapters/opencode/plugins/opsx-usage-emitter.js`) and `package.json`, the sidecar records it wrote, and the consumer that read them. This change deletes the plugin, its installer entry, and its test, so no sidecar is produced or consumed.

**Migration**: None. Stage usage is not collected live any more. Stored telemetry is still aggregated offline by `lib/metrics`, and a reader sees an absent component as not reported.

### Requirement: OpenCode plugin usage sidecar records have a normalized JSONL shape

**Reason**: This requirement describes the OpenCode usage-emitter plugin (`adapters/opencode/plugins/opsx-usage-emitter.js`) and `package.json`, the sidecar records it wrote, and the consumer that read them. This change deletes the plugin, its installer entry, and its test, so no sidecar is produced or consumed.

**Migration**: None. Stage usage is not collected live any more. Stored telemetry is still aggregated offline by `lib/metrics`, and a reader sees an absent component as not reported.

### Requirement: OpenCode plugin usage consumers select final records before incremental records

**Reason**: This requirement describes the OpenCode usage-emitter plugin (`adapters/opencode/plugins/opsx-usage-emitter.js`) and `package.json`, the sidecar records it wrote, and the consumer that read them. This change deletes the plugin, its installer entry, and its test, so no sidecar is produced or consumed.

**Migration**: None. Stage usage is not collected live any more. Stored telemetry is still aggregated offline by `lib/metrics`, and a reader sees an absent component as not reported.

### Requirement: OpenCode plugin usage sidecar handling is conservative and non-fatal

**Reason**: This requirement describes the OpenCode usage-emitter plugin (`adapters/opencode/plugins/opsx-usage-emitter.js`) and `package.json`, the sidecar records it wrote, and the consumer that read them. This change deletes the plugin, its installer entry, and its test, so no sidecar is produced or consumed.

**Migration**: None. Stage usage is not collected live any more. Stored telemetry is still aggregated offline by `lib/metrics`, and a reader sees an absent component as not reported.

### Requirement: OpenCode plugin usage has deterministic source precedence

**Reason**: This requirement describes the OpenCode usage-emitter plugin (`adapters/opencode/plugins/opsx-usage-emitter.js`) and `package.json`, the sidecar records it wrote, and the consumer that read them. This change deletes the plugin, its installer entry, and its test, so no sidecar is produced or consumed.

**Migration**: None. Stage usage is not collected live any more. Stored telemetry is still aggregated offline by `lib/metrics`, and a reader sees an absent component as not reported.

### Requirement: OpenCode adapter installs a usage emitter plugin

**Reason**: This requirement describes the OpenCode usage-emitter plugin (`adapters/opencode/plugins/opsx-usage-emitter.js`) and `package.json`, the sidecar records it wrote, and the consumer that read them. This change deletes the plugin, its installer entry, and its test, so no sidecar is produced or consumed.

**Migration**: None. Stage usage is not collected live any more. Stored telemetry is still aggregated offline by `lib/metrics`, and a reader sees an absent component as not reported.

### Requirement: Usage emitter writes only scoped sidecar records

**Reason**: This requirement describes the OpenCode usage-emitter plugin (`adapters/opencode/plugins/opsx-usage-emitter.js`) and `package.json`, the sidecar records it wrote, and the consumer that read them. This change deletes the plugin, its installer entry, and its test, so no sidecar is produced or consumed.

**Migration**: None. Stage usage is not collected live any more. Stored telemetry is still aggregated offline by `lib/metrics`, and a reader sees an absent component as not reported.

### Requirement: Usage emitter classifies incremental and final usage events

**Reason**: This requirement describes the OpenCode usage-emitter plugin (`adapters/opencode/plugins/opsx-usage-emitter.js`) and `package.json`, the sidecar records it wrote, and the consumer that read them. This change deletes the plugin, its installer entry, and its test, so no sidecar is produced or consumed.

**Migration**: None. Stage usage is not collected live any more. Stored telemetry is still aggregated offline by `lib/metrics`, and a reader sees an absent component as not reported.

### Requirement: Usage emitter normalizes model and usage fields conservatively

**Reason**: This requirement describes the OpenCode usage-emitter plugin (`adapters/opencode/plugins/opsx-usage-emitter.js`) and `package.json`, the sidecar records it wrote, and the consumer that read them. This change deletes the plugin, its installer entry, and its test, so no sidecar is produced or consumed.

**Migration**: None. Stage usage is not collected live any more. Stored telemetry is still aggregated offline by `lib/metrics`, and a reader sees an absent component as not reported.

### Requirement: Usage emitter failures do not alter OpenCode behavior

**Reason**: This requirement describes the OpenCode usage-emitter plugin (`adapters/opencode/plugins/opsx-usage-emitter.js`) and `package.json`, the sidecar records it wrote, and the consumer that read them. This change deletes the plugin, its installer entry, and its test, so no sidecar is produced or consumed.

**Migration**: None. Stage usage is not collected live any more. Stored telemetry is still aggregated offline by `lib/metrics`, and a reader sees an absent component as not reported.

### Requirement: Direct-stage logs expose the dispatched worker input

**Reason**: This requirement describes the worker-input header the deterministic runner prepended to its stage logs. `lib/orchestrator/logs.py` and `lib/orchestrator/base.py` are deleted by this change, so no stage log exists to carry it.

**Migration**: None. Stage evidence is the orchestrator's own reply and evidence path.

### Requirement: Telemetry records carry an additive role dimension while preserving the legacy schema

**Reason**: This requirement describes the deterministic runner's telemetry record and the code that wrote it - `lib/orchestrator/telemetry.py`, `lib/orchestrator/base.py`, and the stage dispatch that called them. This change deletes the runner and those modules, so no stage writes a telemetry record and no record has the described shape.

**Migration**: None. A native run's record is the `opsx-orchestrator` six-field stage row plus its evidence paths. Telemetry already stored under `.opsx-plan/telemetry/` is retained read-only and is read by the offline aggregation this change keeps.

### Requirement: Core metrics are collected before report aggregation

**Reason**: This requirement fixes the ordering between core-metric collection and the `opsx-plan report` aggregation step. The report command is deleted by this change, so the ordering has no subject.

**Migration**: None. The retained offline aggregation accepts records a caller has already collected, and the collection helper it uses stays in `lib/metrics`.

### Requirement: `report` includes a read-only supervision projection

**Reason**: This requirement describes the read-only supervision projection assembled from the supervision ledger and the watchdog. This change deletes `lib/supervisor` with the ledger, the watchdog, and every projection source, so the projection has no input and no consumer.

**Migration**: None. Supervision is unsupported. An existing supervisor store is left on disk untouched and is not projected by any surviving surface.

### Requirement: The dashboard includes a supervision section for supervised plans

**Reason**: This requirement describes the read-only supervision projection assembled from the supervision ledger and the watchdog. This change deletes `lib/supervisor` with the ledger, the watchdog, and every projection source, so the projection has no input and no consumer.

**Migration**: None. Supervision is unsupported. An existing supervisor store is left on disk untouched and is not projected by any surviving surface.

### Requirement: The supervision field models and limitations are documented

**Reason**: This requirement describes the read-only supervision projection assembled from the supervision ledger and the watchdog. This change deletes `lib/supervisor` with the ledger, the watchdog, and every projection source, so the projection has no input and no consumer.

**Migration**: None. Supervision is unsupported. An existing supervisor store is left on disk untouched and is not projected by any surviving surface.

### Requirement: Watchdog classification and reconstitution events are exposed as read-only observation state

**Reason**: This requirement describes the watchdog classification and reconstitution state read from the supervision ledger. This change deletes the watchdog and the ledger with `lib/supervisor`, so there is no observation state to expose.

**Migration**: None. Supervision is unsupported and no read-only watchdog surface remains.

### Requirement: Watchdog observation does not alter legacy telemetry or the model leaderboard

**Reason**: This requirement describes the watchdog classification and reconstitution state read from the supervision ledger. This change deletes the watchdog and the ledger with `lib/supervisor`, so there is no observation state to expose.

**Migration**: None. Supervision is unsupported and no read-only watchdog surface remains.

### Requirement: The supervision projection reflects durable state after interruption and restart

**Reason**: This requirement describes the read-only supervision projection assembled from the supervision ledger and the watchdog. This change deletes `lib/supervisor` with the ledger, the watchdog, and every projection source, so the projection has no input and no consumer.

**Migration**: None. Supervision is unsupported. An existing supervisor store is left on disk untouched and is not projected by any surviving surface.

### Requirement: Report command supports read-only cost reprice

**Reason**: This requirement describes `opsx-plan report --reprice` recomputing unresolved cost figures from the catalog. The report command and `lib/orchestrator/cost.py` are deleted by this change, so there is no reprice option.

**Migration**: None. The catalog stays loadable through `lib/pricing`; a stored record is read as written and is never re-estimated.

### Requirement: Dashboard command supports read-only cost reprice

**Reason**: This requirement describes `opsx-plan dashboard --reprice` naming the catalog version it used. The dashboard command and `lib/orchestrator/cost.py` are deleted by this change, so there is no reprice option.

**Migration**: None. The catalog stays loadable through `lib/pricing`; no HTML output is produced.

## ADDED Requirements

### Requirement: Offline metrics aggregation carries no supervisor-ledger dependency

The offline pricing catalog and the offline metrics aggregation SHALL remain usable with no deterministic runtime and no supervisor present. The aggregation SHALL compute every figure it reports from telemetry and state records already stored on disk, SHALL import no `lib.supervisor` module, and SHALL read no supervision ledger.

The job-level reserved-cost, reserved-elapsed, and reservation-count figures that the aggregation previously derived from the supervisor ledger SHALL be reported as not reported rather than as zero, so a reader cannot mistake an absent component for a measured one. A machine that still holds a supervisor store SHALL aggregate without error and without reading it.

Aggregation SHALL remain read-only: it SHALL NOT create, modify, or delete a telemetry, state, or ledger file.

#### Scenario: Reserved totals are reported as not reported

- **WHEN** the offline aggregation runs over stored telemetry records
- **THEN** the reserved-cost, reserved-elapsed, and reservation-count figures are reported as not reported, and no other figure changes

#### Scenario: A legacy supervisor store is inert

- **WHEN** the machine still holds a supervisor store and a ledger written by a previous install
- **THEN** aggregation completes, reads no ledger, and leaves that store byte-identical

#### Scenario: The aggregation imports no supervisor module

- **WHEN** the metrics aggregation module is imported in an environment with no `lib/supervisor` package
- **THEN** the import succeeds and reports no missing module

