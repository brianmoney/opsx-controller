## MODIFIED Requirements

### Requirement: Completed plans retire to an archived subdirectory

Completed authored Markdown plan documents SHALL retire to
`openspec/plans/archived/`, retaining the Markdown source. Retirement SHALL move
or copy the document only and SHALL require no compile step, no manifest write,
and no loader round trip.

A compiled manifest that already accompanies a historical plan SHALL be retained
in place as history. It SHALL NOT be produced, regenerated, verified, or treated
as the authority for the plan's content.

#### Scenario: A completed plan retires with its source

- **WHEN** a completed plan at `openspec/plans/example.md` is retired
- **THEN** its Markdown source resides at `openspec/plans/archived/example.md`

#### Scenario: A historical manifest is retained as history

- **WHEN** `openspec/plans/archived/example.toml` already exists beside a
  retired plan
- **THEN** it is left in place, is never regenerated or verified, and no live
  requirement depends on its content

#### Scenario: Archived pair keeps both artifacts together

- **WHEN** a completed plan `openspec/plans/example.md` and its historical
  `openspec/plans/example.toml` are retired
- **THEN** both files reside at `openspec/plans/archived/example.md` and
  `openspec/plans/archived/example.toml`, and the manifest is retained as
  history rather than produced or verified

## REMOVED Requirements

### Requirement: Authored plan manifests have a canonical repository location

**Reason**: The requirement fixes `openspec/plans/` as the compile output
location for authored manifests and defaults the output path. No manifest is
produced from an authored plan any more, so the canonical manifest location has no
subject; the Markdown plan's own location is governed by the surviving retirement
rule.

**Migration**: Authors write the Markdown plan document only. No compile output
path is chosen, defaulted, or checked.

### Requirement: Derived single-change manifests are separated from authored manifests

**Reason**: The requirement places orchestrator-generated single-change manifests
under `.opsx-plan/plans/`. Nothing generates a single-change manifest when the
change is driven from an already-authored OpenSpec change, so the separation rule
has no subject.

**Migration**: A single-change run consumes the already-authored change
directly. No derived plan file is written, so no tracked-tree side effect exists
to avoid.

### Requirement: Derived manifests are verified by round-trip before they are written

**Reason**: The requirement verifies a synthesized manifest by writing it to a
temporary path and loading it through the plan loader before use. There is no
synthesized manifest and no load path in the authoring workflow, so the
round-trip check cannot apply.

**Migration**: The read-only validator reads the authored plan document in place
and writes nothing, so verification no longer has a temporary artifact to
reconcile.

### Requirement: Derived manifests are regenerated rather than preserved

**Reason**: Regenerating a derived manifest on every run only exists to keep a
synthesized file fresh. With no derived manifest there is nothing to regenerate
or overwrite.

**Migration**: None required.

### Requirement: A canonical sample plan pair ships with the orchestrator

**Reason**: The requirement ships a Markdown source with its compiled TOML
manifest, exercises the `[plan]`/`[[changes]]` manifest field surface, and
resolves the pair from the installed runtime. The compiled half, the manifest
field surface, and the runtime resolution are all being retired, so the pair can
no longer be a truthful reference.

**Migration**: Authoring guidance and the read-only validator are the reference
for plan shape. The shipped sample sources remain in place until the gated
retirement change deletes them, and no requirement depends on them.

### Requirement: The canonical sample is verified against the plan loader

**Reason**: The requirement loads the shipped sample manifest through the plan
loader and asserts the documented manifest field surface. There is no manifest
loader in the authoring path and no sample manifest to verify.

**Migration**: None required. The validator is exercised by its own tests against
authored plan documents rather than against a shipped manifest.

### Requirement: The plan loader validates and resolves `pause_before_human_only`

**Reason**: The requirement constrains the manifest loader's handling of a
`pause_before_human_only` key and its round-trip through derived manifests. Both
the key's authoring path (a compiled manifest) and the derived-manifest path are
gone, and a key that no author writes cannot be validated meaningfully.

**Migration**: Authors express operator gates with the `human_gates` frontmatter
field, which the model-level orchestrator reads directly and the read-only
validator checks against the plan's `### Change:` headings.

### Requirement: Supervised registration binds the job to the canonical plan manifest

**Reason**: The requirement captures a protected manifest snapshot at supervised
registration and evaluates gate and dispatch decisions against it. It mandates a
canonical plan manifest that authoring no longer produces, so it cannot be
satisfied.

**Migration**: None required for authoring. Supervised execution is being retired
by a later change in this plan; no live requirement now depends on a manifest
snapshot.

### Requirement: Acceptance consumes the canonical manifest and artifact ground truth

**Reason**: The requirement derives an acceptance revision from the protected
canonical manifest snapshot and its dependency edges. With no manifest produced or
snapshotted, the revision derivation has no manifest input.

**Migration**: Review and acceptance continue to consume the change's real
artifacts and the reviewer's evidence; no manifest component is required.

### Requirement: Recovery revalidates archive and completion material against canonical ground truth

**Reason**: The requirement makes recovery consume the canonical manifest snapshot
alongside archive and artifact ground truth. It depends on the manifest snapshot
retired above, so it cannot remain true.

**Migration**: Recovery continues to revalidate archive and artifact material;
the manifest component of the comparison is dropped because it no longer exists.

### Requirement: The plan loader resolves and serializes `reuse_fix_sessions`

**Reason**: The requirement constrains a manifest key resolved by the plan loader
and preserved through derived-manifest serialization. Neither the loader nor a
derived manifest is part of the authoring workflow.

**Migration**: None required. The read-only validator resolves no execution
options and writes no manifest.
