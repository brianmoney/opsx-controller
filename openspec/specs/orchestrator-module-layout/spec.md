# orchestrator-module-layout Specification

## Purpose

Define how the orchestrator's Python implementation is organized into
importable runtime modules under `lib/orchestrator/`, and how that layout
stays behavior-preserving, testable, and diagnosable as the entrypoint and
its installed runtime package evolve.

## Requirements

### Requirement: This capability is retired and imposes no obligation

No requirement of this capability SHALL apply. The deterministic entrypoint, the runtime package, and the supervisor package are deleted, so no requirement derived from this capability SHALL constrain their module layout, import direction, entrypoint surface, test mirroring, or partial-install diagnosis.

The retained repository Python surfaces - `scripts/plan_validator.py`, `scripts/opsx-validate`, `scripts/models_config.py`, `lib/install-common.sh`, `lib/pricing`, `lib/metrics`, and `lib/models` - remain stdlib-only modules that import outside the repository and are covered by their own capabilities.

#### Scenario: No runtime module layout is required

- **WHEN** a contributor reads the repository layout
- **THEN** no requirement asks for an importable orchestrator or supervisor module, and the retained modules import with no deleted package

#### Scenario: A partial install is not a layout obligation

- **WHEN** an installed machine is missing a retained artifact
- **THEN** the installers' own verification requirement reports it, and no capability requires a runtime module-layout diagnosis
