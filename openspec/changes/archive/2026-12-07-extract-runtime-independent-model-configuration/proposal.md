## Why

This change implements **phase 1 change 3** of the approved
`openspec/plans/agent-first-architecture-overhaul-plan.md`. Model configuration
is the last non-test thing every installer depends on from the deterministic
runner: `lib/install-common.sh:load_model_env` shells out to
`python3 orchestrator/opsx-plan.py models env`, seeds with
`... models init`, and fails closed on the runner's exit code. So an operator
who wants to install an adapter's agents must first have the whole runner —
entrypoint, `lib/orchestrator`, plan resolution, manifest loading — present in
the checkout, even though nothing about "which model does the reviewer use"
needs a compiler, a manifest, or a plan.

The plan retires that runner. If the installer keeps calling it, every adapter
install breaks on the day the runtime is deleted, and until then the install
path is the reason the runtime cannot be removed. The plan's overall completion
criterion 10 states the target: the required native roles resolve with no
deterministic executable on `PATH`, first run seeds only the four base roles
from the ambient environment, an existing configuration is never rewritten, and
an existing four-role configuration resolves unchanged.

## What Changes

- Add a small non-runner resolver/validation entry point — `scripts/opsx-models`
  driven by `scripts/models_config.py` — that installers call instead of
  `opsx-plan models`. It resolves through the retained `lib.models` package
  (the configuration source stays where it is), imports nothing from the
  deterministic runtime, validates the four required native roles
  (`controller`, `implementer`, `reviewer`, `archiver`) and their effective
  variants, prints shell `export` lines for the installer to evaluate, and is
  installable as data. Installation itself is the inventory change's job, the
  same way `opsx-validate` is not installed by the change that added it.
  Identifier-syntax and variant findings are reported, never fatal, and a
  variant label is a pass-through value: a label outside the documented known
  set is reported as advisory instead of rejected, because the repo already
  ships `xhigh` as the OpenCode reviewer default.
- Make first-run seeding an entry-point behavior with precise semantics: no
  configuration file plus all four `OPSX_<ROLE>_MODEL` values present seeds
  exactly the four base roles (and any `OPSX_<ROLE>_VARIANT` values) into
  `~/.config/opsx-controller/models.toml` and succeeds; no file and an
  incomplete environment fails closed naming the missing
  `OPSX_<ROLE>_MODEL` variables; an existing complete file resolves unchanged
  and is never rewritten; an existing incomplete file fails closed naming the
  role and the file with its bytes untouched. It never ships or invents a
  built-in model table.
- Rewire `lib/install-common.sh:load_model_env` to call the entry point once,
  before any install write, and to abort the install on its fail-closed exit
  instead of retrying through `opsx-plan models init`/`models env`.
- Leave `lib/models` and its precedence ladder exactly as it is: repository
  `[adapters.<adapter>]`, user `[adapters.<adapter>]`, repository `[defaults]`,
  user `[defaults]`, ambient `OPSX_<ROLE>_MODEL` / `OPSX_<ROLE>_VARIANT`.
- Narrow the supported configuration surface to the four native roles.
  `models.example.toml` lists only those four roles and removes its escalation,
  supervised-role, and allowlist examples; the installer path seeds and
  validates only those four. A configuration file that still defines the
  escalation, supervised, or allowlist keys keeps resolving — unknown keys are
  read only where their own requirement defines them and are otherwise
  tolerated, never rejected.
- Amend two capabilities: `adapter-model-configuration` (required native roles;
  the non-runner entry point; supervised/escalation/allowlist roles out of
  supported install and validation) and `shared-orchestrator-installation`
  (model setup without `opsx-plan models`, fail closed before any install
  write).
- **BREAKING** for the installer path, not for existing users: the installers
  stop using the deterministic runner for model configuration. No precedence
  change, no `lib/models` deletion, no rewrite of any user's model file, and no
  runtime removal happen here.

## Capabilities

### New Capabilities

None. The entry point's behavior is recorded in `adapter-model-configuration`,
which already owns the resolution, validation, and installer-source contract,
and in `shared-orchestrator-installation`, which owns what an install does. A
new capability would duplicate both.

### Modified Capabilities

- `adapter-model-configuration`: the required roles are the four native roles;
  the escalation and supervised role keys and the allowlist are no longer part
  of the supported install/validation surface but remain readable and are never
  rejected; the variant ladder is stated alongside the model ladder; identifier
  and variant validation is performed by the non-runner entry point; the
  installer requirement names that entry point instead of a runner invocation.
  Precedence order, degradation on missing input, activation, and the
  fail-closed-on-unresolved-required-role rules are unchanged.
- `shared-orchestrator-installation`: a new requirement states that global and
  project installs resolve and validate models through the non-runner entry
  point, seed the four base roles on a first run with a complete environment,
  fail closed with a non-zero exit before any install write when an existing
  configuration is incomplete, and never write a model value it did not
  resolve.

## Impact

- **New source:** `scripts/models_config.py` (stdlib plus the retained
  `lib.models` package) and the executable `scripts/opsx-models` shim, mirroring
  the `scripts/plan_validator.py` / `scripts/opsx-validate` shape.
- **New tests:** `tests/scripts/test_models_config.py` covering the five
  seeding/resolution cases, the precedence ladder via the entry point, the
  exit-code taxonomy, identifier diagnostics (per adapter, multiple violating
  roles), advisory variant labels (`xhigh` accepted, an unknown label reported,
  a non-string variant absent), unreadable and unparseable files, a TOML-valid
  but structurally wrong file, the seed write set (exactly one file, nothing in
  the repository), and never-rewrites-existing-file; plus wiring regressions in
  `tests/installer/test_installers.py` for first-run seeding, a configuration-file
  change flowing to the rendered agent, environment-only variant resolution, and
  a failed install leaving the destination tree unchanged.
- **Edited source:** `lib/install-common.sh` (`load_model_env` only),
  `models.example.toml`. `lib/models/resolver.py`, `lib/models/types.py`, and
  `lib/orchestrator/cmd_models.py` are not changed: the resolver and the
  `opsx-plan models` CLI keep behaving as they do today, and removing that CLI
  surface is the retirement change's job.
- **Specs:** two capabilities amended; no capability retired.
- **Not changed:** precedence or resolution behavior, `lib/models`, the
  `opsx-plan models` CLI, user model files, client global configuration files
  (no `models` value is moved into an OpenCode/Claude/Codex config file), the
  supervised runtime and its roles (the gated retirement change removes them),
  installer inventory, `scripts/install-orchestrator.sh`, and any installer
  execution in this round.
- **Operator step:** the edited installer helper and sample file take effect on
  the next installer run; already-installed artifacts are unchanged until then,
  and a fresh session is needed only for agent bodies, which this change does
  not edit.

## Out of Scope

Changing the precedence ladder or the resolver's per-role resolution; deleting
`lib/models`, the `opsx-plan models` CLI, or any runtime module; rewriting,
migrating, or repairing a user's existing `models.toml`; moving configuration
into client global files; deleting the supervised runtime or its roles;
installing the new entry point (the inventory change owns installation,
presence checks, and the out-of-checkout smoke test); editing agent bodies or
the plan; archiving or committing.
