## REMOVED Requirements

### Requirement: Operators select a compile adapter explicitly

**Reason**: Compilation is no longer an authoring or split-verification step, so
selecting a compile adapter, resolving generated manifest defaults, and matching
`[plan].adapter` in a manifest are obligations with no live consumer. Plan
authoring is a Markdown document the model-level orchestrator reads directly.

**Migration**: Authors run the read-only validator (`opsx-validate <plan-path>`,
or `scripts/opsx-validate <plan-path>` from a repository checkout) instead of
selecting an adapter and compiling. Until the gated retirement of the
deterministic runtime, an operator may still run `opsx-plan compile` by hand, but
no instruction, spec requirement, or gate depends on it.

### Requirement: Supported compile clients use adapter-specific controller models

**Reason**: The requirement exists only to resolve a `controller` model, choose a
client invocation, deliver a compile prompt, and bound compile timeouts. None of
those are needed to check a plan document's structure, and none survive once
compilation is not an authoring dependency.

**Migration**: No model needs to be configured for plan authoring or split
verification. The controller role remains configured for the native agents and is
covered by `adapter-model-configuration`; the compile-specific timeout,
variant, and argv-delivery rules are dropped with the compile step.

### Requirement: Unsupported compile adapters fail before invocation

**Reason**: The requirement only governs how the compiler rejects `codex-cli` and
`dsh` before spawning a client. With no compile invocation in the authoring path
there is no adapter selection to reject.

**Migration**: None required. A Codex or dsh authoring surface points its
self-check at the read-only validator, which is adapter-neutral.

### Requirement: TOML extraction remains fail closed per client

**Reason**: The requirement exists to reject ambiguous model output — prose
around a TOML fence, multiple fences, malformed TOML — produced by a compile
prompt. No model is prompted and no TOML is produced, so there is nothing to
extract or reject.

**Migration**: None required. A malformed plan document is now reported by the
read-only validator as a diagnostic naming the offending section, slug, edge,
gate, or split field.

### Requirement: Compile guidance documents `pause_before_human_only`

**Reason**: The requirement constrains compiler schema guidance and the compile
prompt, both of which no longer exist. The field itself belongs to the compiled
manifest, whose lifecycle this plan retires with the compiler.

**Migration**: Authors declare operator gates with the `human_gates` frontmatter
field documented by `plan-authoring-guidance`, which the model-level orchestrator
reads directly.

## ADDED Requirements

### Requirement: The compile capability is superseded by read-only validation

This capability SHALL be treated as retired and SHALL impose no obligation on
plan authoring, plan review, or split verification. No requirement derived from
it SHALL mandate that a plan be compiled, that a TOML manifest be produced,
loaded, or verified, that a compile adapter be selected, or that a `controller`
model or compile client be available.

The structural facts this capability previously implied — exact and unique change
slugs, resolvable dependencies, phase membership, a valid document shape — SHALL
be checked by the stdlib read-only validator documented in
`plan-authoring-guidance`, which reads a plan document and writes nothing.

The deterministic compiler itself remains present until the gated retirement
change deletes it; it SHALL NOT be a prerequisite for authoring or for split
verification at any point before then.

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
