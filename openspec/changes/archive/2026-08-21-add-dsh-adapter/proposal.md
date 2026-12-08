# Proposal: add-dsh-adapter

## Why

opsx-controller currently runs its implement/review/archive workers on
OpenCode, Claude Code, or Codex CLI. DeepSeek Harness (`dsh`,
https://github.com/deepseek-ai/deepseek-harness) is a fourth viable agent
runtime whose headless profile already satisfies the orchestrator's worker
contract (one-shot invocation, final bare JSON object on stdout), and a
production integration in another repository (knowledge-forge) has validated
the invocation shape, binary resolution, and model-override mechanics. Adding
dsh gives operators a DeepSeek-native executor option and proves the adapter
extension path generalizes beyond the original three clients.

## What Changes

- New adapter package `adapters/dsh/` containing:
  - Plain-markdown role instruction files for the implementer, reviewer, and
    archiver phases (dsh has no `--agent` flag, so roles are carried by an
    installed shim instead of client-side agent registration).
  - `bin/opsx-dsh-worker`: a Python 3 stdlib shim that is the single
    translation point between the orchestrator's invoke-template contract and
    the dsh CLI. It resolves the dsh binary (`$DSH_BINARY` → `PATH` → pinned
    `npx @deepseek-ai/dsh@0.1.0-rc.7` fallback), maps `OPSX_<ROLE>_MODEL` to a
    generated flat `--patch` YAML model override, sets dsh control env
    (`DSH_HOME`, `DSH_PERMISSION_MODE=workspace-write`, `DSH_TOOLS_MODE=code`,
    `DSH_TELEMETRY_DISABLED=1`), composes role instructions + worker input into
    a single positional prompt, and `exec`s dsh.
  - `install.sh` (sourcing `lib/install-common.sh`), support README, and a
    project `AGENTS.snippet.md` template.
- Orchestrator registry entries: `ADAPTER_CLIENTS` / `ADAPTER_DEFAULTS` in
  `lib/orchestrator/base.py`, an unsupported `COMPILE_CLIENTS["dsh"]` entry
  (compile support deferred, codex-style), and doctor installer/executable
  awareness. No output-parser changes: dsh headless prints the final payload
  as a bare JSON object, which the existing last-JSON-object scan already
  accepts.
- Two deliberate orchestrator integration points beyond the registry, both
  driven by dsh's contract: per-change state routing/validation in
  `orchestrator/opsx-plan.py` (dsh's durable state lives at
  `.opsx-controller/<change>.json` and is validated fail-closed on resume),
  and role-model telemetry attribution in `lib/orchestrator/telemetry.py`
  (dsh invokes carry no `--model`/`--agent`, so stage cost/model metadata
  falls back to the resolved role model for dsh stages only).
- `models.example.toml` gains an `[adapters.dsh]` table.
- Docs: `docs/adapters.md`, adapter rosters in `README.md` / `core/README.md`
  / `orchestrator/README.md` / `AGENTS.md`, `core/plan-authoring.md` command
  namespace note, plan-manifest schema reference, regenerated golden help
  output.
- Tests: shim unit tests (new `tests/adapters/` package), adapter-defaults
  orchestrator tests, installer tests, doctor tests.

Explicitly out of scope: `opsx-plan compile --adapter dsh`, `opsx-run`
support, a dsh usage/telemetry sidecar, and the dsh Web UI / plugin surface.

## Capabilities

### New Capabilities

- `dsh-adapter`: The dsh adapter package and its runtime contract — shim
  behavior (binary resolution, model-to-patch mapping, control env, prompt
  composition, exec semantics), role instruction files, plan-manifest adapter
  defaults for direct implement/review/archive dispatch, and the dsh
  installer.

### Modified Capabilities

- `adapter-aware-plan-compilation`: The compiler SHALL recognize `dsh` as an
  adapter selection and reject it before invocation as unsupported in the
  current release (mirroring the existing `codex-cli` requirement).
- `shared-orchestrator-installation`: The dsh global installer SHALL deploy
  the same client-neutral executables, runtime packages, samples, and
  plan-authoring reference as the existing adapter installers.

## Impact

- **Code**: `lib/orchestrator/base.py`, `lib/orchestrator/compiler.py`,
  `lib/orchestrator/doctor.py` (registry entries); plus dsh-specific
  integration in `orchestrator/opsx-plan.py` (state routing/validation) and
  `lib/orchestrator/telemetry.py` (role-model attribution); new
  `adapters/dsh/**`; new `tests/adapters/` package; additive cases in
  `tests/orchestrator/test_opsx_plan.py`, `tests/orchestrator/test_doctor.py`,
  `tests/orchestrator/test_telemetry.py`, `tests/installer/test_installers.py`.
- **Config**: `models.example.toml`; no core contract (`core/*.md`) semantic
  changes — the contract is already client-neutral.
- **Docs**: adapter roster and references listed above; golden help files
  regenerated (`--adapter` choices widen).
- **Dependencies**: runtime requires Node.js with TypeScript type-stripping
  (`process.features.typescript`) and either a `dsh` binary or `npx`; the
  pinned npx fallback insulates against upstream developer-preview breaking
  changes.
- **Deployment**: maintainers re-run `bash adapters/dsh/install.sh --global
  --verify` after merge per AGENTS.md maintainer notes.
