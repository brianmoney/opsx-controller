## REMOVED Requirements

### Requirement: Compile prompt respects an explicit size budget

**Reason**: The requirement bounds the character budget of a prompt assembled for
`opsx-plan compile`. No compile prompt is assembled for authoring, so the budget,
its always-included sections, its overage warning, and its example-omission note
have no subject.

**Migration**: None required. The validator reads the plan file directly, so
prompt size is not a concern for plan authoring or split verification.

### Requirement: Template examples follow a fixed priority order

**Reason**: The priority order selects optional sample and repository template
pairs to append to the compile prompt. With no compile prompt there is no
optional example material and no ordering to apply.

**Migration**: None required. Authoring guidance points at the shared reference
and the validator instead of prompt examples.

### Requirement: Archived plans are excluded from template context

**Reason**: The requirement forbids the compiler from including plans from
`openspec/plans/archived/` in the compile prompt. There is no compile prompt and
no template discovery step, so there is nothing to exclude.

**Migration**: None required. The validator reads only the plan path it is given,
so an archived plan document can never be pulled into another plan's validation.

### Requirement: Compile client argv never carries an oversized inline prompt

**Reason**: The requirement guards argv size before a compile client is spawned.
The validator spawns no client and passes no prompt, so the inline-argument
threshold has no subject.

**Migration**: None required.

## ADDED Requirements

### Requirement: Prompt-bounding obligations are retired with the compile prompt

This capability SHALL be treated as retired and SHALL impose no obligation on
plan authoring, plan review, or split verification. No requirement derived from it
SHALL mandate a prompt budget, an example-selection order, an archived-plan
exclusion, or an argv-size guard, because no compile prompt is assembled or
delivered.

Validation of an authored plan document SHALL be a direct read of that document
by the stdlib read-only validator documented in `plan-authoring-guidance`, so the
size of a plan archive in the repository SHALL NOT affect authoring self-check
cost or content.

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
