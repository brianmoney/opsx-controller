# plan-manifest-lifecycle Specification

## Purpose
This capability now constrains nothing but retirement: no requirement SHALL require a TOML manifest, a JSON execution state, or a supervisor-written completion record, and a plan is a Markdown document authored to `core/plan-authoring.md` and read directly by `opsx-orchestrator`.

## Requirements

### Requirement: This capability is retired and imposes no obligation

No requirement of this capability SHALL apply. No requirement SHALL require a TOML
manifest to be produced, archived, loaded, verified, or kept in step with a
Markdown plan, nor a JSON execution state or a supervisor-written completion
record.

A plan is a Markdown document authored to `core/plan-authoring.md`, validated
read-only by `plan-authoring-guidance`, and read directly by `opsx-orchestrator`.
Historical manifest and state files already on disk SHALL be retained untouched.

#### Scenario: No manifest is produced or retired

- **WHEN** a plan is authored, validated, or completed
- **THEN** no requirement asks for a manifest to be written, archived beside its
  source, or loaded, and the plan document is the record

#### Scenario: Historical artifacts are retained

- **WHEN** a machine still holds a completed plan's manifest or JSON state
- **THEN** no requirement deletes, converts, or migrates it
