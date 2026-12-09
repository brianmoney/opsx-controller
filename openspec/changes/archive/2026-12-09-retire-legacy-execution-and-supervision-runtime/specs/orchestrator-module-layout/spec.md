## REMOVED Requirements

### Requirement: Orchestrator source is organized into importable runtime modules

**Reason**: This requirement constrains the source layout, import direction, entrypoint surface, test mirroring, or partial-install diagnosis of `orchestrator/opsx-plan.py`, `lib/orchestrator`, or `lib/supervisor`. All three are deleted by this change, so the layout it governs has no subject.

**Migration**: None. The retained Python surfaces keep their own layout: the read-only validator (`scripts/plan_validator.py`, `scripts/opsx-validate`) under `plan-authoring-guidance`, and `lib/install-common.sh`, `lib/pricing`, `lib/metrics`, and `lib/models` under `shared-orchestrator-installation` and `universal-installer`.

### Requirement: The entrypoint retains the command-line surface

**Reason**: This requirement constrains the source layout, import direction, entrypoint surface, test mirroring, or partial-install diagnosis of `orchestrator/opsx-plan.py`, `lib/orchestrator`, or `lib/supervisor`. All three are deleted by this change, so the layout it governs has no subject.

**Migration**: None. The retained Python surfaces keep their own layout: the read-only validator (`scripts/plan_validator.py`, `scripts/opsx-validate`) under `plan-authoring-guidance`, and `lib/install-common.sh`, `lib/pricing`, `lib/metrics`, and `lib/models` under `shared-orchestrator-installation` and `universal-installer`.

### Requirement: Cross-module references resolve through the module object

**Reason**: This requirement constrains the source layout, import direction, entrypoint surface, test mirroring, or partial-install diagnosis of `orchestrator/opsx-plan.py`, `lib/orchestrator`, or `lib/supervisor`. All three are deleted by this change, so the layout it governs has no subject.

**Migration**: None. The retained Python surfaces keep their own layout: the read-only validator (`scripts/plan_validator.py`, `scripts/opsx-validate`) under `plan-authoring-guidance`, and `lib/install-common.sh`, `lib/pricing`, `lib/metrics`, and `lib/models` under `shared-orchestrator-installation` and `universal-installer`.

### Requirement: Extracted modules are named for the concern they own

**Reason**: This requirement constrains the source layout, import direction, entrypoint surface, test mirroring, or partial-install diagnosis of `orchestrator/opsx-plan.py`, `lib/orchestrator`, or `lib/supervisor`. All three are deleted by this change, so the layout it governs has no subject.

**Migration**: None. The retained Python surfaces keep their own layout: the read-only validator (`scripts/plan_validator.py`, `scripts/opsx-validate`) under `plan-authoring-guidance`, and `lib/install-common.sh`, `lib/pricing`, `lib/metrics`, and `lib/models` under `shared-orchestrator-installation` and `universal-installer`.

### Requirement: Extraction preserves observable behavior

**Reason**: This requirement constrains the source layout, import direction, entrypoint surface, test mirroring, or partial-install diagnosis of `orchestrator/opsx-plan.py`, `lib/orchestrator`, or `lib/supervisor`. All three are deleted by this change, so the layout it governs has no subject.

**Migration**: None. The retained Python surfaces keep their own layout: the read-only validator (`scripts/plan_validator.py`, `scripts/opsx-validate`) under `plan-authoring-guidance`, and `lib/install-common.sh`, `lib/pricing`, `lib/metrics`, and `lib/models` under `shared-orchestrator-installation` and `universal-installer`.

### Requirement: Test modules mirror the source modules they cover

**Reason**: This requirement constrains the source layout, import direction, entrypoint surface, test mirroring, or partial-install diagnosis of `orchestrator/opsx-plan.py`, `lib/orchestrator`, or `lib/supervisor`. All three are deleted by this change, so the layout it governs has no subject.

**Migration**: None. The retained Python surfaces keep their own layout: the read-only validator (`scripts/plan_validator.py`, `scripts/opsx-validate`) under `plan-authoring-guidance`, and `lib/install-common.sh`, `lib/pricing`, `lib/metrics`, and `lib/models` under `shared-orchestrator-installation` and `universal-installer`.

### Requirement: A partial installation is diagnosed rather than crashing

**Reason**: This requirement constrains the source layout, import direction, entrypoint surface, test mirroring, or partial-install diagnosis of `orchestrator/opsx-plan.py`, `lib/orchestrator`, or `lib/supervisor`. All three are deleted by this change, so the layout it governs has no subject.

**Migration**: None. The retained Python surfaces keep their own layout: the read-only validator (`scripts/plan_validator.py`, `scripts/opsx-validate`) under `plan-authoring-guidance`, and `lib/install-common.sh`, `lib/pricing`, `lib/metrics`, and `lib/models` under `shared-orchestrator-installation` and `universal-installer`.

### Requirement: The supervisor runtime package follows the shared runtime-module discipline

**Reason**: This requirement constrains the source layout, import direction, entrypoint surface, test mirroring, or partial-install diagnosis of `orchestrator/opsx-plan.py`, `lib/orchestrator`, or `lib/supervisor`. All three are deleted by this change, so the layout it governs has no subject.

**Migration**: None. The retained Python surfaces keep their own layout: the read-only validator (`scripts/plan_validator.py`, `scripts/opsx-validate`) under `plan-authoring-guidance`, and `lib/install-common.sh`, `lib/pricing`, `lib/metrics`, and `lib/models` under `shared-orchestrator-installation` and `universal-installer`.

### Requirement: The authority boundary machinery lives in concern-named supervisor modules

**Reason**: This requirement constrains the source layout, import direction, entrypoint surface, test mirroring, or partial-install diagnosis of `orchestrator/opsx-plan.py`, `lib/orchestrator`, or `lib/supervisor`. All three are deleted by this change, so the layout it governs has no subject.

**Migration**: None. The retained Python surfaces keep their own layout: the read-only validator (`scripts/plan_validator.py`, `scripts/opsx-validate`) under `plan-authoring-guidance`, and `lib/install-common.sh`, `lib/pricing`, `lib/metrics`, and `lib/models` under `shared-orchestrator-installation` and `universal-installer`.

### Requirement: The `supervise` command handler follows the command-module discipline

**Reason**: This requirement constrains the source layout, import direction, entrypoint surface, test mirroring, or partial-install diagnosis of `orchestrator/opsx-plan.py`, `lib/orchestrator`, or `lib/supervisor`. All three are deleted by this change, so the layout it governs has no subject.

**Migration**: None. The retained Python surfaces keep their own layout: the read-only validator (`scripts/plan_validator.py`, `scripts/opsx-validate`) under `plan-authoring-guidance`, and `lib/install-common.sh`, `lib/pricing`, `lib/metrics`, and `lib/models` under `shared-orchestrator-installation` and `universal-installer`.

### Requirement: The execution lock module is importable and operable without the supervisor ledger

**Reason**: This requirement constrains the source layout, import direction, entrypoint surface, test mirroring, or partial-install diagnosis of `orchestrator/opsx-plan.py`, `lib/orchestrator`, or `lib/supervisor`. All three are deleted by this change, so the layout it governs has no subject.

**Migration**: None. The retained Python surfaces keep their own layout: the read-only validator (`scripts/plan_validator.py`, `scripts/opsx-validate`) under `plan-authoring-guidance`, and `lib/install-common.sh`, `lib/pricing`, `lib/metrics`, and `lib/models` under `shared-orchestrator-installation` and `universal-installer`.

### Requirement: The journal dispatch integration lives in a concern-named orchestrator module

**Reason**: This requirement constrains the source layout, import direction, entrypoint surface, test mirroring, or partial-install diagnosis of `orchestrator/opsx-plan.py`, `lib/orchestrator`, or `lib/supervisor`. All three are deleted by this change, so the layout it governs has no subject.

**Migration**: None. The retained Python surfaces keep their own layout: the read-only validator (`scripts/plan_validator.py`, `scripts/opsx-validate`) under `plan-authoring-guidance`, and `lib/install-common.sh`, `lib/pricing`, `lib/metrics`, and `lib/models` under `shared-orchestrator-installation` and `universal-installer`.

### Requirement: The service-packaging sources and service doctor probe follow the runtime-module discipline

**Reason**: This requirement constrains the source layout, import direction, entrypoint surface, test mirroring, or partial-install diagnosis of `orchestrator/opsx-plan.py`, `lib/orchestrator`, or `lib/supervisor`. All three are deleted by this change, so the layout it governs has no subject.

**Migration**: None. The retained Python surfaces keep their own layout: the read-only validator (`scripts/plan_validator.py`, `scripts/opsx-validate`) under `plan-authoring-guidance`, and `lib/install-common.sh`, `lib/pricing`, `lib/metrics`, and `lib/models` under `shared-orchestrator-installation` and `universal-installer`.

### Requirement: The service installation logic lives in a concern-named installer source

**Reason**: This requirement constrains the source layout, import direction, entrypoint surface, test mirroring, or partial-install diagnosis of `orchestrator/opsx-plan.py`, `lib/orchestrator`, or `lib/supervisor`. All three are deleted by this change, so the layout it governs has no subject.

**Migration**: None. The retained Python surfaces keep their own layout: the read-only validator (`scripts/plan_validator.py`, `scripts/opsx-validate`) under `plan-authoring-guidance`, and `lib/install-common.sh`, `lib/pricing`, `lib/metrics`, and `lib/models` under `shared-orchestrator-installation` and `universal-installer`.

## ADDED Requirements

### Requirement: This capability is retired and imposes no obligation

No requirement of this capability SHALL apply. The deterministic entrypoint, the runtime package, and the supervisor package are deleted, so no requirement derived from this capability SHALL constrain their module layout, import direction, entrypoint surface, test mirroring, or partial-install diagnosis.

The retained repository Python surfaces - `scripts/plan_validator.py`, `scripts/opsx-validate`, `scripts/models_config.py`, `lib/install-common.sh`, `lib/pricing`, `lib/metrics`, and `lib/models` - remain stdlib-only modules that import outside the repository and are covered by their own capabilities.

#### Scenario: No runtime module layout is required

- **WHEN** a contributor reads the repository layout
- **THEN** no requirement asks for an importable orchestrator or supervisor module, and the retained modules import with no deleted package

#### Scenario: A partial install is not a layout obligation

- **WHEN** an installed machine is missing a retained artifact
- **THEN** the installers' own verification requirement reports it, and no capability requires a runtime module-layout diagnosis

