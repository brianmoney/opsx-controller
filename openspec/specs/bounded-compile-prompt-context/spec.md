# bounded-compile-prompt-context Specification

## Purpose
Keep the `opsx-plan compile` prompt bounded and its delivery safe in
repositories of any age, so compilation stays reliable no matter how large
the plan archive grows.

## Requirements

### Requirement: Prompt-bounding obligations are retired with the compile prompt

This capability SHALL be treated as retired and SHALL impose no obligation on
plan authoring, plan review, or split verification. No requirement derived from it
SHALL mandate a prompt budget, an example-selection order, an archived-plan
exclusion, or an argv-size guard.

Validation of an authored plan document SHALL be a direct read of it by the
stdlib read-only validator in `plan-authoring-guidance`; the repository's
plan-archive size SHALL NOT affect authoring self-check cost or content.

#### Scenario: A large archive does not affect validation

- **WHEN** a repository holds a large `openspec/plans/archived/` history and an
  author validates one plan document
- **THEN** the validator reads only that document and no archived plan content is
  read, included, or bounded

#### Scenario: An oversized plan document is reported, not truncated

- **WHEN** the plan document under validation is large
- **THEN** the validator reads the whole document and reports diagnostics for it,
  and no budget, warning, or omitted-example note substitutes for checking it

#### Scenario: No prompt is delivered to any process

- **WHEN** the validator runs on a plan document
- **THEN** no prompt is assembled, no client is spawned, and no argv-size rule
  applies
