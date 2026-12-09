## Context

See `proposal.md` — Why. This section records only the current state that
constrains the approach.

**What the installers deploy today.** `install.sh` delegates to four adapter
installers, each of which sources `lib/install-common.sh` and then calls
`scripts/install-orchestrator.sh`, which is the single writer of the
deterministic runtime: `opsx-plan`, `opsx-run`, `opsx-watch-plan` into
`~/.local/bin` (or `<project>/.opsx-controller/bin`), the `metrics`, `pricing`,
`models`, `orchestrator`, and `supervisor` packages plus the canonical sample
pair, the plan-authoring reference, the supervision unit template and
provisioning document, and the autopilot unit, drop-in, and runbook into
`~/.local/lib/opsx-controller` (or `<project>/.opsx-controller`). The project
mode of that script is also the only writer of `<project>/.opsx-controller/.gitignore`.

**Where the rest of the retired surface is written.** The OpenCode installer
additionally writes `opsx-supervise` and `opsx-worker-exec`, the four supervised
agents and the supervision skill, the usage-emitter plugin plus its
`package.json`, and installs every directory under the root `skills/`
(including `opsx-plan-manifest`, `opsx-plan-ops`, and `opsx-supervision`). The
dsh installer writes the worker shim and three role instruction files. The
Codex installer writes three execution `.toml` agents to `~/.codex/agents` and,
in `--plugin` mode, regenerates the committed bundle at
`adapters/codex-cli/plugin/`. The Claude installer writes three execution
`.md` agents into `~/.claude/agents`.

**Shared helper dead weight.** `lib/install-common.sh` carries `install_files`,
`install_agents_with_models`, and `sure_gitignore` with no callers, an
`install_support_readme` that every adapter shadows with its own function, the
supervised-role machinery (`OPSX_SUPERVISED_AGENT_ROLES`,
`opsx_supervised_role_for_agent`, `install_supervised_agents`,
`verify_supervised_agents_and_skill`), and `verify_supervision_service_packaging`.
`OPSX_MODEL_ROLES` lists eight roles, four of which exist only for the supervised
agents.

**The validator lookup contract already fits the installed layouts.**
`scripts/opsx-validate` resolves `plan_validator.py` from `<own dir>/`,
`<own dir>/../lib/opsx-controller/`, then `<own dir>/../lib/`. The global pair
(`~/.local/bin/opsx-validate` + `~/.local/lib/opsx-controller/plan_validator.py`)
matches the second layout and the project pair (`.opsx-controller/bin/` +
`.opsx-controller/lib/`) matches the third. Copying both files is therefore
sufficient; no shim change is required.

**The generator owns more than the installers do.** `scripts/generate-phase-agents.py`
renders twenty-four outputs from nine canonical bodies and twenty-one
templates, including the controller-round reviewer in all six distributions and
the Codex plugin agent copies. `tests/adapters/test_generated_phase_agents.py`
and the generator's `--check` mode treat a missing output as drift. Change 7
owns removing the controller-round reviewer body, its plugin copies and
templates, and its generator entry; this change must therefore narrow what is
*installed* without narrowing the generator's output set.

**Split revalidation is already PATH-first.** `core/phase-agents/orchestrator.md`
and `core/phase-agents/split-materializer.md` already name `opsx-validate` as the
primary invocation with `scripts/opsx-validate` as a checkout fallback, so the
plan's repoint needs no body edit; see Decisions, D8.

## Goals / Non-Goals

**Goals:**

- One authoritative, machine-readable inventory of retained and retired install
  artifacts, declared once in the shared helper and consumed by every installer.
- A verification mode whose exit status is the whole contract: retained present,
  retired absent.
- A preview mode that proves the write plan without writing.
- Attribution-gated cleanup for every retired path whose content the installer
  can compare, so a locally modified or foreign file is reported rather than
  deleted — with the inherited exact-path legacy removals recorded as an explicit
  exception instead of claimed as new attribution.

**Non-Goals:**

- Deleting retired source. The runtime, the three retired skills, the dsh shim,
  the controller-round reviewer body and its templates and generator entries, the
  usage-emitter source, and the plugin execution-agent copies all stay in the
  tree; the retirement change deletes them. This change only stops deploying
  them.
- Changing model-resolution semantics. Precedence, seeding, fail-closed
  behaviour, and the resolved roles are untouched; only the installer wiring that
  consumes them is rewritten.
- Reconciling repository-level documentation. `README.md`, `AGENTS.md`,
  `docs/`, and `skills/opsx-controller/SKILL.md` are change 8's surface, and the
  `plan-authoring-guidance` requirement that documentation describe `opsx-plan`
  and `opsx-run` is change 7's to retire.
- Adding an adapter, a plugin, or a new command.
- Scanning a retired directory for unlisted, near-miss names (for example
  `opsx-ship-backup.md`). The installer's cleanup surface is its declared
  inventory plus the legacy exact paths it already removes; a file whose name
  merely resembles a retired one is outside the paths the installer visits, so it
  is neither removed nor reported. A discovery sweep would be a new
  pattern-matching surface the plan does not ask for, so it is a recorded
  non-goal rather than an unspecified requirement.
- Adding a content check for a legacy exact path whose source no longer
  exists. The unconditional removals inherited from `retire-opsx-ship-conductor`
  and `remove-legacy-command-surfaces` stay as they are; see "The recorded
  legacy-exact-path exception" below for why that is recorded rather than
  tightened here.

## Acceptance surface

This is the change's acceptance surface. Every case below appears in the spec
deltas and in `tasks.md`; a case that does not apply is recorded as not
applicable rather than dropped.

### Error taxonomy

| Condition | Behaviour |
|---|---|
| Unknown mode, missing mode argument, or unknown flag | usage message, exit non-zero, no write (existing behaviour, preserved) |
| `--project` path missing or not a directory | non-zero with the path named, no write (existing) |
| Unknown `--only` adapter name | non-zero listing the valid adapter names (existing) |
| Required model role unresolved (incomplete file, unreadable, unparseable, incomplete environment) | non-zero naming the role and the file, no write (existing, unchanged) |
| `--verify`: a retained artifact is missing | reported by path, exit non-zero |
| `--verify`: a retained copy-only artifact differs from its source | reported by path, exit non-zero |
| `--verify`: a retired artifact is present and attributable under tier 1 or 2 | reported by path, exit non-zero |
| `--verify`: a file at a retired path matches neither tier (locally modified, foreign, or a rendered copy whose model environment has since changed) | reported as unattributed, left on disk, does not itself fail the run |
| `--verify`: a declared legacy exact path still exists (ship, `opsx-drive`, superseded commands, nested `opsx-controller.md`) | reported by path, exit non-zero, because the install removes that path unconditionally |
| `--verify`: the installed validator entry point is missing, not executable, or exits `2` from an out-of-checkout smoke run | reported, exit non-zero |
| `--dry-run`: any condition above that would abort an install | reported, exit non-zero, no write |

### Scope and registry cases

The inventory is a registry with two classes, and each class has the standard
registry cases:

- **Retained — present**: every declared retained artifact exists after a
  global install and after a project install.
- **Retained — missing**: `--verify` non-zero, path named. Covered by the fresh
  `--verify` case below.
- **Retained — invalid**: content differs from source (copy-only artifacts) →
  `--verify` non-zero. Rendered agent files carry models, so they are checked for
  presence only.
- **Retired — absent**: a fresh install deploys none of the retired inventory.
- **Retired — present**: an attributable retired artifact is present → `--verify`
  non-zero, path named. "Attributable" means tier 1, tier 2, or a declared legacy
  exact path; a file matching neither tier is the unattributable case below.
- **Retired — aliased**: the old shared runtime path
  `~/.local/lib/opsx-controller/plan-authoring.md` is an alias of the retained
  reference at the client support directory; it is retired, not treated as
  retained.
- **Retired — duplicate**: a legacy copy next to the new one (for example a
  legacy `~/.local/bin/opsx-plan` beside a fresh install) is a retired-present
  case, reported and failing `--verify` until the installer's upgrade path
  removes it.
- **Retired — unattributable**: the repository source is absent or its re-render
  does not match, and the file carries no generated marker → reported, kept, not a
  failure.
- **Retired — attributed by re-render**: the repository source still exists and a
  fresh render of it under the current model environment is byte-identical to the
  installed file → removed and reported. This is the class that covers a rendered
  agent such as a supervised agent, which is installed after placeholder
  substitution and therefore never equals its raw source.
- **Retired — drifted render**: the source exists but the installed file differs
  from a fresh render, because a model, variant, or the file's own bytes changed
  since install → reported, kept, not a failure. This is the case a raw
  byte-comparison against source gets wrong in the other direction, and the case
  `--verify` already reports as "differs from source, re-run the installer".
- **Retired — attributed by generated marker**: the source is absent or drifted and
  the file carries the phase-agent generator's marker line → removed and reported.
- **Retired — declared legacy exact path**: the ship agent, command, and skill, the
  five superseded commands, the `opsx-drive` command and skill, and the nested
  `opsx-controller.md` are removed by the unconditional exact-path cleanup this
  change inherits, before attribution is consulted. Recorded as an inherited
  exception, not as a tier; see "The recorded legacy-exact-path exception".
- **Retired — near-miss name**: a path adjacent to a declared one but absent from
  the inventory → not visited, because the installer cleans only declared paths and
  does not scan directories for name patterns. Recorded as a non-goal, not a case
  the installer reports.
- **Scope coverage**: global and project scope are separate registries with
  separate roots; neither is inferred from the other.

### Cache invariants

Not applicable. This change adds no cache, memoization, single-flight, or
stale-while-revalidate behaviour, and the validator it installs is documented as
read-only with no state between runs.

### Parity checks

- **Adapter parity**: after the OpenCode, Claude Code, or Codex CLI adapter's
  global install, or a universal install, the validator pair and the
  plan-authoring reference exist at the same locations with the same content, so
  the installed layout does not depend on which of those clients installed it.
- **dsh parity**: after a dsh global or project install the support README and the
  `plan-authoring.md` reference exist and neither validator file does, so an
  install made by the authoring-only adapter never satisfies the validator-pair
  assertion of the three shared-payload adapters.
- **Universal parity**: `install.sh --global` produces every adapter's install
  and nothing beyond it; `install.sh --only <adapter>` produces exactly that
  adapter's install.
- **Verify parity**: `--verify` after a successful install exits zero for each
  adapter and for the root installer; `--verify` before any install exits
  non-zero.
- **Inventory parity**: the inventory named in the installer code is the
  inventory the verification mode asserts, so a new retained artifact cannot be
  installed without being verified.
- **Documentation parity**: the installed project snippets and state READMEs name
  no retired executable.

### Guards

- Local operator CLI only: no authentication, authorization, tenant, or limit
  surface applies, recorded as not applicable.
- Write guard: `--dry-run` and `--verify` write nothing, including no seeded
  model configuration file and no `.gitignore` update.
- Attribution guard: a file at a retired path is deleted by the attribution path
  only when a declared tier attributes it to OPSX — a byte-identical re-render of
  its still-shipped source, or the phase-agent generator's marker line; otherwise
  it is reported. The declared legacy exact paths are the recorded exception: they
  are removed unconditionally, as the two archived changes already ship them.
- Scope guard: no deletion outside the declared OPSX-owned install roots, and no
  deletion of a project file the installer did not create.
- Placeholder guard: a rendered agent file that still contains `{env:` after
  substitution fails the install instead of being deployed.

## Retained inventory

Declared once in `lib/install-common.sh` and consumed by every installer.

| Client | Installed |
|---|---|
| Shared (OpenCode, Claude Code, Codex CLI, universal) | `plan_validator.py` at `~/.local/lib/opsx-controller/` (project `.opsx-controller/lib/`); `opsx-validate` (0755) at `~/.local/bin/` (project `.opsx-controller/bin/`); model configuration resolved through `scripts/opsx-models` |
| OpenCode | the eight native agents (`opsx-orchestrator`, `opsx-change-writer`, `opsx-review`, `opsx-integration-auditor`, `opsx-repo-hygiene`, `opsx-split-materializer`, `opsx-implementer`, `opsx-archiver`); skill `opsx-controller` with `references/`; command `opsx-plan`; `README.md` + `plan-authoring.md` under the client support directory |
| Claude Code | agent `opsx-plan-author`; skill `opsx-plan`; skill `opsx-controller`; `README.md` + `plan-authoring.md` |
| Codex CLI | skills `opsx-plan` and `opsx-controller`; `README.md` + `plan-authoring.md`; committed plugin manifest and authoring bundle |
| dsh | `README.md` + `plan-authoring.md` only — no validator module, no entry point, no executable |

## Retired inventory

Also declared once in `lib/install-common.sh`, per scope.

- Executables: `opsx-plan`, `opsx-run`, `opsx-watch-plan`, `opsx-supervise`,
  `opsx-worker-exec`, `opsx-dsh-worker`.
- Shared runtime tree: `lib/metrics`, `lib/pricing`, `lib/models`,
  `lib/orchestrator`, `lib/supervisor`, `samples/`, `systemd/`, `docs/`, and
  `plan-authoring.md` under the shared runtime root.
- OpenCode: agents `opsx-reviewer`, `opsx-supervisor`, `opsx-acceptance-reviewer`,
  `opsx-fixer`, `opsx-verifier`; command `opsx-status`; skills
  `opsx-plan-manifest`, `opsx-plan-ops`, `opsx-supervision`; plugin
  `opsx-usage-emitter.js`.
- Claude Code: agents `opsx-implementer`, `opsx-reviewer`, `opsx-archiver`;
  skills `opsx-plan-manifest`, `opsx-plan-ops`, `opsx-supervision`.
- Codex CLI: agents `opsx-implementer`, `opsx-reviewer`, `opsx-archiver`;
  skills `opsx-plan-manifest`, `opsx-plan-ops`, `opsx-supervision`; plugin
  bundle copies of the same three skills.
- dsh: `agents/` role files under the dsh support directory; the worker shim at
  `~/.local/bin/opsx-dsh-worker`.

**Which removal evidence each retired path has.** Every entry except the inherited
legacy exact paths still ships a source in this tree — `opsx-plan`, `opsx-run`,
`opsx-watch-plan`, `opsx-supervise`, `opsx-worker-exec`, `opsx-dsh-worker`, the
`lib/*` packages, the retired skills, the retired OpenCode/Claude/Codex agents, the
dsh role files, and the usage-emitter plugin — so tier 1 attributes them and the
retirement change deletes their sources later. The comparison is against a
**re-render**, not raw source bytes: `lib/install-common.sh`
already proves this is the right comparison in
`verify_supervised_agents_and_skill` (lines 213-253), which renders a source
through `install_agent` into a temp file and `cmp`s it against the installed copy.

That distinction is load-bearing for five of the retired agent files. The four
supervised agents (`opsx-supervisor`, `opsx-acceptance-reviewer`, `opsx-fixer`,
`opsx-verifier`) and the controller-round `opsx-reviewer` are installed *rendered*:
each carries `{env:OPSX_<ROLE>_MODEL}` and `{env:OPSX_<ROLE>_VARIANT}` tokens that
`install_agent` substitutes at install time, and none carries the generator marker
(they are hand-authored under `adapters/opencode/agents/`, not rendered by
`scripts/generate-phase-agents.py`). A literal "installed bytes equal source bytes"
tier fails on all five; the marker tier fails on all five; and a declared list of
exact paths would never reach them, because their sources still exist. Re-rendering
the source under the current model environment and comparing that fixes it, because
the compared form is the installed form.

Two consequences the requirement must state rather than paper over. First, the
attribution render cannot read the narrowed `OPSX_MODEL_ROLES` (D5 keeps only the
four retained roles): a supervised agent installed by an older version was
substituted from the four *supervised* roles, whose `OPSX_VARIANT_DEFAULT_*` values
this change drops. Attribution therefore carries its own eight-role substitution
table with those historical variant defaults, so a previously installed supervised
agent still compares byte-for-byte; the install path is unaffected and uses only
the four retained roles. Second, a rendered file only matches when the resolving
environment is unchanged: an operator who has since changed a model, or a source
that changed after the install, produces a drifted render, which is reported and
kept rather than deleted.

**The recorded legacy-exact-path exception.** The ship agent, command, and skill,
the five superseded commands (`opsx-author.md`, `opsx-archive-no-prompt.md`,
`opsx-verify-auto.md`, `opsx-review.md`, `opsx-drive.md`), the `opsx-drive` command
and skill, and the nested `opsx-controller.md` are removed by the unconditional
`rm -f` / `rm -rf` lines that `retire-opsx-ship-conductor` and
`remove-legacy-command-surfaces` already ship:

```sh
for legacy in opsx-author.md opsx-archive-no-prompt.md opsx-verify-auto.md opsx-review.md opsx-drive.md opsx-ship.md; do
  rm -f "$dest_dir/$legacy"
done
rm -f "$dest_dir/opsx-controller.md"
rm -f "$dest_dir/opsx-ship.md"
rm -rf "$dest_root/opsx-drive"
rm -rf "$dest_root/opsx-ship"
rm -rf "$plugin_dir/skills/opsx-drive"
rm -rf "$plugin_dir/skills/opsx-ship"
```

**This is a pre-existing, content-blind behavior inherited from archived changes,
not a behavior this change introduces.** The lines above were written and pinned
by `retire-opsx-ship-conductor` (archived at `1206d20`) and
`remove-legacy-command-surfaces`; they are already in `HEAD` when this change
starts, and this change neither edits them nor changes what their tests assert.
The plan's preservation success parameter is scoped to match, and that scoped
clause is the normative form:

> a locally-modified or foreign file at a retired path whose cleanup this change
> introduces is reported and left on disk — the inherited exact-path `rm -f` /
> `rm -rf` lines for the ship, `opsx-drive`, superseded-command, and nested
> `opsx-controller` assets remain exactly as `retire-opsx-ship-conductor` and
> `remove-legacy-command-surfaces` left them, are not content-gated here, and are
> recorded as a pre-existing content-blind risk carried forward, so a user file
> placed exactly at one of those paths is still deleted; reopening an archived
> change in order to content-gate those lines is out of scope.

The residual risk is therefore stated rather than denied: **a user file placed
exactly at one of those paths is deleted by an install**, and `--verify` reports
a present one as a retired artifact. The available mitigations are bounded, and
none of them closes the risk inside this change:

- The names are OPSX-specific — `opsx-ship`, `opsx-drive`, and the five
  superseded `opsx-*.md` command names — and they sit inside OPSX-owned client
  config directories (`~/.config/opencode/{agents,commands,skills}`,
  `~/.claude/agents`, `~/.codex/agents`, and the Codex plugin skills directory),
  so a colliding file is a deliberate placement rather than an incidental one.
- `--dry-run` lists each of these paths with its verdict before an install
  writes, and `--verify` lists a present one afterwards, so the deletion is
  observable both in advance and after the fact.
- Content-gating them is a future change's work and would require amending the
  archived changes' pinned tests
  (`tests/installer/test_installers.py::HandoffGateAgentInstallerTests`
  writes `"stale ship surface\n"` at exactly these paths and asserts deletion),
  which is reopening archived work and is out of scope here.

This change records them as an inherited exception, plainly:

- These lines are **not** content-gated by this change. Their sources are gone, so
  no re-render exists to compare against.
- This change neither tightens nor loosens them: no content check or condition
  wraps them, and no line naming `opsx-ship` is introduced or moved.
- Tightening them would mean deleting or rewriting
  `tests/installer/test_installers.py::HandoffGateAgentInstallerTests`,
  which writes `"stale ship surface\n"` at both ship agent and command paths and
  asserts both are removed, plus the sibling Claude and Codex stale-skill tests.
  That is an amendment to an archived change's pinned behavior — a separate
  decision, out of scope here. Any content check would make those tests fail,
  which is a second, independent reason none belongs in this change.
- `tests/adapters/test_retired_ship_surfaces.py` restricts every installer line
  naming `opsx-ship` to a comment, the `for legacy …; do` header, or an `rm -f` /
  `rm -rf` command, so any gated rewrite would break that suite as well.
- This is the one place where the plan's "never delete a file the installer cannot
  attribute to OPSX" floor is met by **inherited precedent rather than new content
  checking**. It is recorded that way instead of being claimed as attribution this
  change adds.

The retired inventory still lists those names so `--verify` reports one that is
present; the cleanup itself is the inherited lines, unchanged.

**Why the Codex retirement is expressed as a modified requirement.** The Codex
execution `.toml` agents and the three retired skills reach an installed tree
only through `Install script` — that live requirement's `--global`, `--project`,
and `--plugin` modes say the installer copies "supported skills, agents, and
support files" — so this
change states their retirement by narrowing that requirement's installed
inventory. `dsh-adapter` is the opposite case: its `Install script` requirement
is replaced outright by an authoring-only install requirement, so its retirement
is `REMOVED` plus `ADDED`.

**Why the per-agent Codex requirements are amended here, not deferred.** An
earlier revision of this design deferred all three to the retirement change on
the grounds that they "describe source files". That was wrong for the install-time
clauses each carries. `Implementer phase agent`, `Reviewer phase agent`, and
`Archiver phase agent` each also required that the model placeholder be
"substituted at install time with … the model resolved for the `codex-cli`
adapter", required that "the installed agent file SHALL contain a concrete model
identifier with no unsubstituted placeholder remaining", and carried an
**Installed agent carries the resolved model** scenario. This change installs no
Codex execution agent, so all three of those are falsified the moment it
archives: they would sit in `openspec/specs/codex-cli-adapter/spec.md` asserting
an installed file that the `Install script` requirement in that same file forbids
producing — a same-file contradiction, not a stale-source lag. Only the opening
"SHALL provide … at `agents/opsx-*.toml`" shape and the workflow bullets are
genuinely source-only, and those stay. Each requirement is therefore `REMOVED`
with its install-time clauses and installed-model scenario, and re-`ADDED` as a
source-agent requirement that keeps the source shape and every workflow bullet
verbatim, states that install-time substitution applies only to a distribution
that installs the file, and adds a source-oriented placeholder scenario. A
`MODIFIED` block cannot be used: `openspec validate` rejects a `MODIFIED` that
omits a scenario the live spec still has, and these blocks must drop one.

**The committed plugin bundle still carries generated agent copies.** D9 records
that shape; `phase-agent-generation` states it as "SHALL install no generated
`.toml` execution agent and SHALL write none" rather than the false "SHALL bundle
none", because the three `plugin/agents/*.toml` files stay on disk as generator
outputs until retirement and only a *write* is prohibited here.

## Decisions

**D1 — `--verify` is verify-only; installation and verification are separate
invocations.** A verification mode that installs first can never report a
missing retained artifact (it would create it) or a present retired artifact
(the install would have removed it), which makes the plan's exit contract
unreachable. Verify therefore performs no write and takes the same
`--global` / `--project <path>` scope selector. Consequence: `install.sh
--global --verify` no longer doubles as an install; the documented sequence is
install, then verify. Alternative rejected: keep install-then-verify and define
`--verify` as "repaired", which cannot produce the required non-zero results.

**D2 — One preview flag, `--dry-run`.** The plan asks for a preview mode; a
second alias buys nothing. `--dry-run` prints every path it would write and every
retired path it would remove with its attribution verdict, and writes nothing —
not even a seeded model configuration file. Implemented by resolving the write
plan first and gating every effectful step, so preview and install share one
inventory and one attribution function rather than two code paths that can
disagree. Alternative rejected: `--preview` plus `--dry-run` as synonyms.

**D3 — The inventory is data in the shared helper, not literals in each
installer.** Each installer keeps its own retained set (clients install different
artifacts) but both classes come from one declaration, and the verification mode
reads the same declaration it installs from. This is what makes the parity check
"installed implies verified" structural instead of a promise.

**D4 — Attribution is a two-tier ladder: a re-rendered source comparison, then
the generator marker.** A retired path is removed when, in order: (1) the
repository source for it still exists and a fresh render of that source under the
current model environment is byte-identical to the installed file; (2) the source
is absent or its render differs, and the file carries the phase-agent generator's
marker comment — `# Generated by scripts/generate-phase-agents.py from <source>; do
not edit by hand.` in a Markdown body or a Codex `.toml` header, or its
`<!-- … -->` HTML-comment form in the dsh role files. Otherwise the file is
reported by path as unattributed and kept.

Tier 1 compares *rendered* source, for the reason
`verify_supervised_agents_and_skill` already renders before comparing: five retired
agent files — `opsx-supervisor`, `opsx-acceptance-reviewer`, `opsx-fixer`,
`opsx-verifier`, and the controller-round `opsx-reviewer` — are installed after
`install_agent` substitutes `{env:OPSX_<ROLE>_MODEL}` and
`{env:OPSX_<ROLE>_VARIANT}`, and carry no generator marker because they are
hand-authored. Raw source bytes therefore never equal an installed copy of them.
An earlier revision of this design reached for a third tier here — a declared list
of exact paths, each paired with a content check — and that tier is now removed for
two independent reasons:

- It cannot coexist with the archived tests. A content check would *keep* the file that
  `tests/installer/test_installers.py::HandoffGateAgentInstallerTests` writes as
  `"stale ship surface\n"` and asserts removed, breaking behavior an archived change
  pins. No task could satisfy both.
- It does not reach the files that most need attribution. The five rendered agents
  above have a live source, so a declared list restricted to source-absent paths
  would never list them, tier 1 in its raw form misses them, and tier 2 misses them —
  they would escape every tier. Fixing tier 1 fixes them; adding tier 3 does not.

Tier 2 stays because a generated file legitimately differs from a fresh render once
a model resolves differently, and because it is the only evidence left when the
retirement change removes the source it was rendered from.

The attribution render carries its own substitution table covering all eight
historical roles with their historical `OPSX_VARIANT_DEFAULT_*` values, because D5
narrows the install-side `OPSX_MODEL_ROLES` to the four retained roles and drops
the four supervised defaults: a supervised agent installed by an older version was
substituted from `OPSX_SUPERVISOR_MODEL` and defaulted to `high`, and reverting to
the narrowed table would leave `{env:OPSX_SUPERVISOR_MODEL}` literal and misreport
a genuine legacy copy as unattributed. The install path is unchanged by this table
and still resolves only the four retained roles.

A directory is removed only when it is wholly OPSX-owned: every regular file in it
is attributed under tier 1 or 2 and it contains no other file. A directory holding
any unattributed file is reported by path and left in place.

`opsx_remove_attributed <surface> <root> <suffix>` is the single entry point: it
resolves the path against the surface root, applies both tiers, `rm -f`s or `rm
-rf`s on attribution, and prints the path with its verdict otherwise. It is
evaluated by the shared helper from a surface and a suffix, so no installer line
carries a retired name that the ship-surface suite would reject.

The legacy exact paths are deliberately *outside* this ladder and keep their
current unconditional `rm -f` / `rm -rf` shape — see "The recorded
legacy-exact-path exception". Alternative rejected: delete everything under a
retired path, or drop tier 1 to a raw source comparison; the first violates "never
delete a file the installer cannot attribute to OPSX", and the second leaves five
retired rendered agents with no attribution path at all.

**D15 — The dsh adapter installs neither validator file, so the shared
requirement names the adapters it binds.** The plan's dsh paragraph is
unambiguous — the installer deploys the support README and the
`plan-authoring.md` reference "and nothing executable — no worker shim, no role
agent files" — while the shared payload requirement installs an executable
`opsx-validate`. Those cannot both quantify over "every adapter". Resolution: the
shared requirement binds the three adapters that install the shared payload
(OpenCode, Claude Code, Codex CLI) plus the universal installer, and states the
dsh exclusion with its reason; `dsh-adapter` keeps "authoring guidance only."
The module is excluded with the entry point rather than left implicit: a dsh
install runs nothing, so installing `plan_validator.py` there would be an unused
file no dsh verification path exercises. Both deltas therefore assert the
negative — a dsh install creates neither file — so the pair is checkable instead
of merely non-contradictory. Alternative rejected: relax dsh to install the
validator pair, which contradicts the plan's explicit "nothing executable" and
its success parameter that "the dsh install contains only the support README and
the `plan-authoring.md` reference."

**D5 — `OPSX_MODEL_ROLES` narrows to the four required roles, and `install_agent`
fails closed on a leftover placeholder.** All eight native agents and the
retained authoring surfaces use only `CONTROLLER`, `IMPLEMENTER`, `REVIEWER`, and
`ARCHIVER` tokens, so the four supervised roles and their
`OPSX_VARIANT_DEFAULT_*` defaults are dead. To keep that safe rather than
merely shorter, `install_agent` checks its rendered temp file for `{env:` and
aborts before installing it: a future source file that reintroduces a supervised
token fails loudly instead of deploying a placeholder. This also preserves the
existing `assertNotIn("{env:", ...)` coverage.

**D6 — `sure_gitignore` is retained and gains its first caller.** The plan's
project scope keeps `<project>/.opsx-controller/lib` and `bin` out of git while
leaving `.opsx-controller/dsh/` tracked. That logic lives in
`scripts/install-orchestrator.sh` today and moves to the shared validator
install. Deleting `sure_gitignore` while re-implementing the same append-if-absent
loop in the caller would be strictly worse, so it is used instead. `install_files`,
`install_agents_with_models`, and the shadowed `install_support_readme` are
deleted, as are the supervised-role helpers and the supervision-packaging
verifier.

**D7 — Model resolution stays in every installer, including authoring-only
ones.** Codex and dsh keep their `load_model_env` call even though no artifact
they install carries a model token. Removing it would change fail-closed
behaviour that the model-configuration change just established, and narrowing
that requirement is not this change's business. Recorded so a reader does not
mistake it for an oversight. Alternative rejected: drop model resolution from
dsh/codex, which would silently change when an install aborts.

**D8 — No body edit for the split repoint; a verification instead.** Both
canonical bodies already name `opsx-validate` first and the checkout form only as
a fallback, so the plan's intent (split revalidation works with no checkout) is
already expressed. This change therefore proves it rather than restating it: the
retained generated agents are asserted to name the installed entry point, and the
out-of-checkout smoke check exercises the installed pair. If the implementer
finds the fallback removed during implementation, regeneration is the only
required step.

**D9 — The Codex plugin bundle stops deploying execution agents without deleting
generator output.** `install_plugin` currently wipes `plugin/skills/*` and
rewrites it, so narrowing the retained skill set removes the three retired skill
copies as a byproduct. It does not wipe `plugin/agents/`, and it must not: those
three files are generator outputs, the drift check fails on a missing output, and
the retirement change owns removing them together with the generator entry.
Decision: `--plugin` writes no agent copy and the bundle's declared surface
(`skills: ./skills/`) carries only authoring skills; the generator-produced agent
files stay until retirement. See Open Questions.

**D10 — dsh's Node type-stripping warning is removed with the shim.** The warning
exists because the shim needs a Node build with TypeScript type-stripping and the
pinned npx fallback. With no shim and no dispatch, the warning would describe a
capability the adapter no longer has, so it is dropped rather than kept as noise.
The dsh support README is rewritten to authoring-only for the same reason.

**D11 — Write-nothing is verified as a tree state, not as a promise.**
`--dry-run` and `--verify` on a pristine home must leave a byte-identical file
manifest (path, size, mtime, digest). That single assertion covers the seeded
model file, the `.gitignore` write, and every mkdir at once.

**D12 — The retained skill set is named, not globbed.** Every adapter installer
today copies every directory under `$ROOT_DIR/skills/`, which is how
`opsx-plan-manifest`, `opsx-plan-ops`, and `opsx-supervision` reach four client
config roots. The installers switch to naming `opsx-controller` (and, for the
authoring adapters, their own `opsx-plan` skill) so a future skill directory
cannot reach an installed tree without being added to the inventory. The
controller skill's own documentation needs no edit: `skills/opsx-controller/`
names neither supervision nor the other retired skills today, verified by
searching that directory.

**D13 — Attribution cleanup runs in the write phase only.** `--dry-run` prints
the same verdicts the write phase would act on, computed by the same function, but
never deletes. That keeps the preview honest (it reports what an install would
remove, not a hand-written summary) and keeps the write-nothing invariant in one
place.

**D14 — The stale `codex-cli-adapter` Purpose is deferred to the retirement
change, not rewritten from this delta.** The capability's live Purpose
(`openspec/specs/codex-cli-adapter/spec.md`, "providing the skill entrypoint,
phase agents, and installer that drive a single change through the implement,
review, and archive loop") is false once this change archives. It cannot be
corrected from here: the archiver's spec sync uses a delta `## Purpose` only to
seed a spec that does not yet exist and explicitly ignores one, with a warning,
when the target already has a Purpose, so a `## Purpose` section in the
`codex-cli-adapter` delta would archive as a no-op; and a change may not edit
`openspec/specs/` directly. Deferring is bounded: no requirement depends on the
Purpose text, and `retire-legacy-execution-and-supervision-runtime` both amends
this capability and deletes `adapters/codex-cli/agents/*.toml` and the plugin
copies, at which point an authoring-only Purpose is the true one. Recorded as a
deferred item naming that owner rather than left as silent drift.

## Risks / Trade-offs

- **A verify-only `--verify` breaks muscle memory.** Operators and scripts that
  used `install.sh --global --verify` as "install and check" now get a failure on
  a machine with nothing installed. → Mitigation: the usage text states the
  sequence install-then-verify explicitly, and the change's own tests call both
  steps; the failure message names the missing retained artifacts rather than
  misreporting a broken install.
- **Attribution that refuses to delete can strand a legacy artifact.** A locally
  modified legacy copy, a rendered agent whose model environment changed since the
  install, or a genuinely old copy whose text predates the current source survives
  and keeps failing nothing (it is reported, not fatal). → Mitigation: the report
  names the path and the reason, and the operator can delete it; the alternative
  (deleting it) loses an operator edit or deletes a file the installer cannot
  attribute.
- **The inherited legacy exact-path cleanup is content-blind.** A user's own file
  at exactly `~/.config/opencode/agents/opsx-ship.md`, or at a superseded command
  name, is deleted by the inherited `rm -f` / `rm -rf` lines, and `--verify` reports
  a present one as a retired artifact. → Mitigation: recorded as an explicit
  inherited exception naming its owners, its pinned tests, and the fact that
  tightening it needs an amendment to an archived change; not claimed as
  attribution this change provides.
- **Narrowing `OPSX_MODEL_ROLES` could silently leave a placeholder.** →
  Mitigation: D5's fail-closed placeholder guard.
- **The change is large.** The plan's advisory estimate is roughly 700 production
  lines, but the installer test rewrite is larger than the production diff: four
  test classes are removed wholesale and five are rewritten. Observed size is
  recorded below; the change is still one cohesive node because every piece is
  the same install inventory, and splitting the inventory from its verification
  or its tests would produce two changes that must land together.
- **The Codex plugin bundle keeps generator-produced execution agent files on
  disk until retirement.** → Mitigation: the installer contributes no copy, and
  the gap is recorded as an open question naming the owning change.

## Migration Plan

- **Fresh install** at either scope: no retired path exists, `--verify` exits
  zero, and a negative fixture (a single attributable retired copy placed by the
  test) makes it exit non-zero.
- **Upgrade from the current legacy install**: run the adapter or root installer;
  the write phase replaces retained artifacts and removes the inherited legacy
  exact paths unconditionally, then removes a retired copy attributed by a
  byte-identical re-render of its source or by the generator marker, then `--verify`
  proves the post-upgrade state. A retired copy whose render differs from the
  current environment, or which carries no marker and no still-shipped source, is
  reported and kept, and the operator is told which path it is.
- **Rollback**: revert this change's local commit and re-run the installer from
  the restored tree, then `--verify` and start a fresh session. Reinstalling an
  older tree over a newer one is the documented recovery action, not a silent
  repair. No source is deleted here, so the pre-change tree remains installable.

## Open Questions

1. **Codex plugin bundle gap (D9).** `adapters/codex-cli/plugin/agents/*.toml`
   remain on disk as generator outputs until
   `retire-legacy-execution-and-supervision-runtime` removes them with the
   generator entry, because removing them now would fail the twenty-four-output
   drift check that `phase-agent-generation` still requires. If the orchestrator
   prefers a fully authoring-only bundle before retirement, the generator entry
   for the Codex plugin copies must move into this change, which is a plan-level
   scope change rather than an authoring decision.
2. **`plan-authoring-guidance` documentation clause.** That requirement still
   says repository documentation SHALL describe `opsx-plan` / `opsx-run`, while
   this change stops installing them. This change trims only the installed
   artifacts' *installation claims* (which are false after this change) and
   leaves repository-level reconciliation to changes 7 and 8.
3. **`opsx-plan doctor` remediation text.** The installed runtime is gone, so
   doctor's "rerun an installer" advice no longer repairs it. Doctor's source and
   its CLI surface belong to the retirement change; nothing here changes it.
