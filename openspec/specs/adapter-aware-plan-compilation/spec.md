# adapter-aware-plan-compilation Specification

## Purpose

Define adapter selection and client-specific behavior for compiling Markdown
implementation plans into validated TOML manifests.

## Requirements

### Requirement: The compile capability is superseded by read-only validation

This capability SHALL be treated as retired: it SHALL impose no obligation on
plan authoring, plan review, or split verification, and no requirement derived
from it SHALL require a compiled plan, a produced, loaded, or verified TOML
manifest, a selected compile adapter, or an available `controller` model or
compile client.

The deterministic compiler remains present until the gated retirement change
deletes it; it SHALL NOT be a prerequisite for authoring or for split
verification before then.

#### Scenario: Authoring needs no compile adapter

- **WHEN** a model authors and self-checks an implementation plan in an
  environment with no compile adapter selected and no controller model configured
- **THEN** no requirement of this capability blocks authoring, and the self-check
  is the read-only validator over the authored document

#### Scenario: Split verification needs no compiled manifest

- **WHEN** an authorized split is verified at the committed plan revision
- **THEN** the verification is a read-only validator run over the plan document,
  and no manifest is produced, loaded, or required

#### Scenario: Manual compilation is not a gate

- **WHEN** an operator chooses not to run `opsx-plan compile` while the compiler
  still exists
- **THEN** no capability requirement treats the absence of a manifest as an
  incomplete plan, an unverified plan, or a blocked split

### Requirement: Superseded structural checks are read-only validation

The structural facts this capability previously implied — exact and unique change
slugs, resolvable dependencies, phase membership, and a valid document shape —
SHALL be checked by the stdlib read-only validator documented in
`plan-authoring-guidance`, which reads a plan document and writes nothing.

#### Scenario: The structural check is a document read

- **WHEN** a plan document's slugs, dependencies, phase membership, or shape are
  checked after this capability is retired
- **THEN** the check is a stdlib read-only validator run over the authored
  document, and the manual compilation path is not involved
