## REMOVED Requirements

### Requirement: Completed plans retire to an archived subdirectory

**Reason**: This requirement describes the TOML manifest and plan pair lifecycle: `opsx-plan archive-plan` retiring a completed pair, and the JSON execution state and completion evidence the supervisor and the deterministic runner wrote. The archive command, the state module, and the supervisor are all deleted by this change, so no manifest is produced, retired, or read.

**Migration**: None. A plan is a Markdown document the model-level orchestrator reads directly; nothing compiles, archives, or verifies a manifest. Historical manifest and state files already on disk are retained untouched and are not converted.

### Requirement: Supervision storage leaves JSON execution state authoritative and unchanged

**Reason**: This requirement describes the TOML manifest and plan pair lifecycle: `opsx-plan archive-plan` retiring a completed pair, and the JSON execution state and completion evidence the supervisor and the deterministic runner wrote. The archive command, the state module, and the supervisor are all deleted by this change, so no manifest is produced, retired, or read.

**Migration**: None. A plan is a Markdown document the model-level orchestrator reads directly; nothing compiles, archives, or verifies a manifest. Historical manifest and state files already on disk are retained untouched and are not converted.

### Requirement: Interrupted supervised execution never records a false completion

**Reason**: This requirement describes the TOML manifest and plan pair lifecycle: `opsx-plan archive-plan` retiring a completed pair, and the JSON execution state and completion evidence the supervisor and the deterministic runner wrote. The archive command, the state module, and the supervisor are all deleted by this change, so no manifest is produced, retired, or read.

**Migration**: None. A plan is a Markdown document the model-level orchestrator reads directly; nothing compiles, archives, or verifies a manifest. Historical manifest and state files already on disk are retained untouched and are not converted.

## ADDED Requirements

### Requirement: This capability is retired and imposes no obligation

No requirement of this capability SHALL apply. No requirement SHALL require a TOML manifest to be produced, archived, loaded, verified, or kept in step with a Markdown plan, and no requirement SHALL require a JSON execution state or a supervisor-written completion record.

A plan is a Markdown document authored to `core/plan-authoring.md`, validated read-only by `plan-authoring-guidance`, and read directly by `opsx-orchestrator`. Historical manifest and state files already on disk SHALL be retained untouched.

#### Scenario: No manifest is produced or retired

- **WHEN** a plan is authored, validated, or completed
- **THEN** no requirement asks for a manifest to be written, archived beside its source, or loaded, and the plan document is the record

#### Scenario: Historical artifacts are retained

- **WHEN** a machine still holds a completed plan's manifest or JSON state
- **THEN** no requirement deletes, converts, or migrates it

