## REMOVED Requirements

### Requirement: Worker shim

**Reason**: This requirement describes the DSH worker shim: how it loads a role instruction file, expands the model, resolves the `dsh` binary, applies the timeout, and fails closed on a missing role file. This change deletes the shim source, so no worker dispatch exists.

**Migration**: None. DSH execution is unsupported. Plan- and change-level execution runs under the OpenCode `opsx-orchestrator`; the dsh adapter keeps plan-authoring guidance only.

### Requirement: Binary resolution

**Reason**: This requirement defines the shim's search order for a `dsh` binary — an explicit `DSH_BIN`, a pinned `npx` fallback — and its failure when none resolves. The shim that performed the resolution is deleted by this change.

**Migration**: None. Nothing resolves or invokes a `dsh` binary.

### Requirement: Model override via generated patch

**Reason**: This requirement defines the JSON patch the shim generated to carry a configured model into a dsh run, and the provider-overlay precedence it applied. The shim and its patch generation are deleted by this change.

**Migration**: None. No model is delivered to dsh, and `adapter-model-configuration` no longer has a dsh dispatch consumer.

### Requirement: Reasoning variants

**Reason**: This requirement maps canonical reasoning-variant labels to dsh's `low`/`off` values inside the generated patch. Both the patch and the shim are deleted by this change, so there is no variant to translate.

**Migration**: None. Variant labels remain meaningful only for the retained OpenCode agents, where `adapter-model-configuration` resolves them.

### Requirement: Generated patch accumulation is bounded

**Reason**: This requirement bounds how many generated shim patches accumulate and reclaims a stale one. Nothing generates a patch any more, so there is nothing to accumulate or reclaim.

**Migration**: None. A patch file a previous install left in a dsh work directory is operator-owned data and is neither removed nor read.

### Requirement: Controlled dsh runtime environment

**Reason**: This requirement fixes the environment the shim constructed for a dsh run, including its defaults and operator overrides. The shim is deleted by this change, so no dsh process is launched with a constructed environment.

**Migration**: None. No process is launched.

### Requirement: Implementer role instructions

**Reason**: This requirement specifies the contract for the shipped dsh implementer role instruction file. This change deletes `adapters/dsh/agents/opsx-implementer.md`, its template, and its generated copy, so the file whose content it constrains no longer exists.

**Migration**: None. DSH has no implementer role. Its authoring support README and `plan-authoring.md` reference are the only installed artifacts.

### Requirement: Reviewer role instructions

**Reason**: This requirement specifies the contract for the shipped dsh reviewer role instruction file. This change deletes `adapters/dsh/agents/opsx-reviewer.md`, its template, and its generated copy, so the file whose content it constrains no longer exists.

**Migration**: None. Review is dispatched by the OpenCode `opsx-orchestrator` to its native `opsx-review` agent, whose body `phase-agent-generation` owns.

### Requirement: Archiver role instructions

**Reason**: This requirement specifies the contract for the shipped dsh archiver role instruction file. This change deletes `adapters/dsh/agents/opsx-archiver.md`, its template, and its generated copy, so the file whose content it constrains no longer exists.

**Migration**: None. Archive is dispatched by the OpenCode `opsx-orchestrator` to `opsx-archiver`, whose body and staging rules `phase-agent-generation` and `archive-commit-hygiene` own.

### Requirement: Plan manifest adapter defaults

**Reason**: This requirement supplies dsh's default stage invokes so a plan takes the direct path with no manual invokes, and lets a plan override them. The deterministic runner that consumed stage invokes and the dsh adapter defaults file that supplied them are deleted by this change.

**Migration**: None. There is no stage invoke to default: the model-level orchestrator invokes its own agents.

### Requirement: Durable state file

**Reason**: This requirement defines the JSON execution state the dsh controller read and wrote across stages, and its fail-closed behavior on malformed state. The controller is deleted by this change, so no dsh run writes or reads that file.

**Migration**: None. Existing state files are retained as history and are not converted; native run state is `.opsx-run/`, which the orchestrator owns.

### Requirement: Core contract preservation

**Reason**: This requirement asserts that the dsh workflow matches the other adapters' stage set, review gate, and finding handling under the deterministic controller. Neither the controller nor a dsh execution path remains, so the parity assertion has no subject.

**Migration**: None. `conductor-delegation-contract` names the single execution authority and `phase-agent-generation` owns the one canonical body per native role.

## MODIFIED Requirements

### Requirement: The dsh installer deploys authoring guidance only

The adapter SHALL provide an install script at `install.sh` supporting:
- `--global`: installs the authoring support README and the `plan-authoring.md`
  reference to the global dsh controller support directory, and nothing else.
- `--project <path>`: installs the authoring support README and the
  `plan-authoring.md` reference to the project controller support directory, and
  nothing else.
- `--verify` and `--dry-run` modifiers, which apply to the selected mode: the
  first asserts the retained dsh inventory is present and the retired inventory
  absent and writes nothing, the second reports what would be installed and
  removed and writes nothing.

The dsh adapter is authoring-only. Its install SHALL NOT deploy a worker shim,
any `opsx-implementer`, `opsx-reviewer`, or
`opsx-archiver` role instruction file, or any other executable artifact —
including the `plan_validator.py` module and the `opsx-validate` entry point that
`shared-orchestrator-installation` places for the adapters that install the shared
payload — because DSH execution is unsupported and plan- and change-level
execution belongs to the OpenCode `opsx-orchestrator`.

The install SHALL remove a previously deployed role instruction file when it
carries the phase-agent generator's marker comment, and SHALL report and leave in
place one that does not. The shim is source-absent after this change: the
repository ships no worker shim source, and an installed shim carries no
generator marker, so the install SHALL report it by path and leave it on disk
rather than delete it by name. `--verify` SHALL report that path without failing,
and SHALL exit zero when the two retained authoring files are present.

The install script SHALL fail with a usage message when no valid mode is
provided.

#### Scenario: Global install deploys authoring guidance only

- **WHEN** an operator runs `bash adapters/dsh/install.sh --global`
- **THEN** the dsh support directory contains exactly the support README and the
  `plan-authoring.md` reference, and no `agents` role files, worker shim,
  `plan_validator.py` module, or `opsx-validate` entry point are installed
  anywhere

#### Scenario: Project install deploys authoring guidance only

- **WHEN** an operator runs `bash adapters/dsh/install.sh --project /path/to/project`
- **THEN** `<path>/.opsx-controller/dsh` contains the support README and the
  `plan-authoring.md` reference and nothing executable, and
  `<path>/.opsx-controller/lib/plan_validator.py` and
  `<path>/.opsx-controller/bin/opsx-validate` are absent

#### Scenario: A legacy shim or role file is removed or reported

- **WHEN** a previously deployed worker shim or `agents/` role
  instruction file exists from a previous install
- **THEN** the installer removes a role instruction file that carries the
  phase-agent generator's marker comment, and reports the shim by path as
  unattributed, leaving it on disk because the repository ships no source to
  re-render

#### Scenario: Verification reports the dsh inventory

- **WHEN** an operator runs `bash adapters/dsh/install.sh --global --verify`
- **THEN** it reports the two retained authoring files as present and exits zero,
  and a stale shim it reports does not make the run fail

#### Scenario: No mode specified

- **WHEN** an operator runs `bash adapters/dsh/install.sh` with no arguments
- **THEN** the script prints a usage message and exits with non-zero code
