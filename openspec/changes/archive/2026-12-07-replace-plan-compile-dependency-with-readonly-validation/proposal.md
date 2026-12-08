## Why

Markdown plan authoring and authorized split verification currently depend on
`opsx-plan compile`. That dependency is not a structural check: the compiler
assembles a compile prompt, asks a model to emit TOML, extracts that answer, and
then loads the result through a manifest loader that requires dispatch stage
invokes. Authoring therefore needs a resolved `controller` model, a live client
process, a temporary output file, and a runnable manifest before an author can
learn that a slug is duplicated or a dependency points at nothing — and split
verification cannot bind a clean revision at all when no compiler is available.

The plan that governs this change (`agent-first-architecture-overhaul-plan.md`)
makes Markdown the direct input to the model-level `opsx-orchestrator` and stops
treating a compiled manifest as part of the workflow. What survives from the
compiler is the set of structural facts about the plan document itself: exact
and unique change slugs, real and acyclic dependencies, phase membership,
resolvable human-gate slugs, in-domain acceptance values, exact split
authorizations, and the documented section set. That set does not need a model,
a prompt, a subprocess, or a state directory.

This change replaces the compiler with one stdlib, read-only structural
validator and retires the requirements that mandate compilation, so no authoring
instruction or split-verification instruction points at a tool that is about to
be removed and none depends on a manifest to prove a plan's shape. The validator
source lands before any instruction names it, so no agent instruction ever points
at a missing tool.

## What Changes

- Add `scripts/plan_validator.py`, a stdlib-only read-only structural validator
  for implementation plan documents, and `scripts/opsx-validate`, a thin
  executable entry point that resolves the module and delegates to it. The entry
  point deliberately does not reuse the `opsx-plan` name and never imports the
  deterministic runtime. Installing them is the inventory change's job; this
  change creates, tests, and points instructions at the source.
- Add validator tests covering one valid plan and the rejection cases the plan
  requires — a duplicate change id, a dependency cycle, an unknown dependency, an
  unknown human-gate slug, a malformed split authorization, and a missing
  required section — plus the rest of the accepted contract: frontmatter and
  section shape, phase membership, acceptance domains, gate resolution, every
  named split variant, input and usage errors, invocation-form parity, a large
  plan read whole, and a coverage assertion that every declared diagnostic code
  has a rejection case. Add a no-write proof: a full worktree manifest plus an
  import allowlist show that two runs change nothing and start no process, and
  the change records that this reduces rather than proves the absence of writes.
- Allocate split-obligation exactness honestly: the validator proves the entry's
  document-checkable exactness, including that each mapped obligation identifier
  appears in the parent change's own scope or success-parameters text and in
  exactly one child's list, while completeness of the obligation map stays the
  orchestrator's and materializer's judgment because the plan document does not
  enumerate its own obligations.
- Replace the compile self-check with the validator self-check in every
  instruction source this change owns: the OpenCode `/opsx-plan` authoring
  command, `core/plan-authoring.md`, the Claude authoring skill and its
  `opsx-plan-author` agent, the Claude plugin copy of that skill, the Codex
  authoring skill and its regenerated plugin copies, the `opsx-orchestrator`
  split requirement, and the `opsx-split-materializer` "Commit and verify"
  section.
- Amend five capabilities for their compile and manifest requirements only, and
  retire two capabilities:
  - retire `adapter-aware-plan-compilation` and `bounded-compile-prompt-context`;
  - amend `plan-authoring-guidance` (compile rules and manifest-skill pointer
    replaced by the validator self-check; Markdown semantics kept);
  - amend `adaptive-plan-splitting` (validator verification at the committed
    revision replaces compiled-graph verification; split authority and
    eligibility unchanged, with obligation totality split into the provable part
    and the orchestrator/materializer judgment);
  - amend `plan-manifest-lifecycle` (live rules narrowed to the plan-document
    lifecycle that does not require compilation);
  - amend `claude-code-plan-authoring` (validator self-check, no compile claim);
  - amend `codex-cli-adapter` (compile/manifest requirements removed from the
    authoring surface).
- **BREAKING** for instructions, not for runtime: `opsx-plan compile` stops
  being a required authoring step and stops being the split-verification
  mechanism. No production runtime module changes, and the compiler is not
  deleted here.

## Capabilities

### New Capabilities

None. The validator's behavior is recorded as a requirement of the existing
`plan-authoring-guidance` capability, which already owns the authoring and
self-verification contract, rather than introducing a second capability that
would duplicate it.

### Modified Capabilities

- `adapter-aware-plan-compilation`: retire. Every compile-adapter, compile-client,
  compile-prompt, TOML-extraction, and compile-guidance requirement is removed;
  the capability retains one supersession requirement stating that no compile
  step, compile adapter, or TOML manifest is required for authoring or split
  verification.
- `bounded-compile-prompt-context`: retire. Every compile-prompt budget, example
  selection, archived-plan exclusion, and argv-delivery requirement is removed;
  the capability retains one supersession requirement stating that no
  prompt-bounding obligation survives because the compile prompt is no longer an
  authoring dependency.
- `plan-authoring-guidance`: the reference documents the section set, the three
  supported dependency forms, and a required `## Capability Ownership` section
  instead of eleven compile rules; the self-check is the read-only validator
  instead of `opsx-plan compile` plus the plan-manifest skill pointer; split
  authorizations are read by the orchestrator and the validator rather than
  described against a compiler surface.
- `adaptive-plan-splitting`: split verification at the committed revision is a
  validator run over the plan document instead of a compiled-graph check, and
  `split_authorizations` is no longer described in terms of a compiler that does
  not read it. Split authority, eligibility, exactness, freeze, and binding rules
  are unchanged.
- `plan-manifest-lifecycle`: the manifest location, derived-manifest,
  round-trip, regeneration, sample-pair, loader-flag, supervised-registration,
  acceptance-ground-truth, recovery, and interrupted-execution requirements are
  removed; the plan-document retirement rule is kept and no longer requires or
  verifies a compiled manifest.
- `claude-code-plan-authoring`: the Claude authoring self-check runs the
  read-only validator and reports its result; the agent no longer compiles and no
  longer implies that Markdown authoring is TOML compilation.
- `codex-cli-adapter`: the installed Codex plan-authoring skill points its
  self-check at the read-only validator instead of a compile adapter, and does
  not report a missing compile adapter.

## Impact

- **New source:** `scripts/plan_validator.py`, `scripts/opsx-validate`.
- **New tests:** a validator test module (and any fixture it needs) under
  `tests/`, plus a parity check that the owned instruction sources name the
  validator and not `opsx-plan compile`.
- **Instruction sources edited:** `adapters/opencode/commands/opsx-plan.md`,
  `core/plan-authoring.md`, `adapters/claude-code/skills/opsx-plan/SKILL.md`,
  `adapters/claude-code/agents/opsx-plan-author.md`,
  `plugins/opsx-controller/skills/opsx-plan/SKILL.md`,
  `adapters/codex-cli/skills/opsx-plan/SKILL.md`,
  `adapters/opencode/agents/opsx-orchestrator.md` (split requirement),
  `adapters/opencode/agents/opsx-split-materializer.md` (Commit and verify), and
  the regenerated `adapters/codex-cli/plugin/` copies of the Codex skill and the
  shared reference.
- **Specs:** two capabilities retired, five amended. The retired capability
  directories are retained with a single supersession requirement because
  OpenSpec strict validation rejects a spec with no requirements and the archive
  flow does not delete a synced capability directory.
- **Not changed:** no production runtime module, no compiler or manifest
  deletion, no installer or inventory change, no split-authority or
  eligibility change, and no new state, cache, manifest, or execution surface.
- **Plan amendment (an input, not an output):** an operator authorized, before
  this change's implementation, a minimal amendment to
  `openspec/plans/agent-first-architecture-overhaul-plan.md` — 13 insertions and
  7 deletions — touching only the split-validator exactness clause and the
  `## Recommended Sequence` ordering rule. The exactness clause demanded a
  completeness proof a single-document validator cannot produce; the ordering
  rule demanded a mid-change commit the single-commit archive lifecycle cannot
  produce. The amendment is accepted, permanent, and an input this change
  implements against; this change does not edit the plan, and the amendment is
  not an output of it.
- **Operator step:** the edited agent bodies, command, and skills take effect
  only after the adapter is reinstalled or regenerated and a fresh session
  starts; until the inventory change installs the entry point, instructions
  resolve `scripts/opsx-validate` from the repository checkout.
