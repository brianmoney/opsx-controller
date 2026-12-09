# Design: add-dsh-adapter

## Context

See proposal.md — Why. The orchestrator's executor contract is deliberately
thin: an adapter is a name plus string command templates
(`lib/orchestrator/base.py::ADAPTER_DEFAULTS`). Dispatch `shlex.split`s the
template, `$VAR`-expands model/variant env vars, appends the worker input
block as the last positional argv, spawns the process with the log file as
stdout, and scrapes the log for the final bare JSON object (with envelope
handling only for Claude Code). dsh's headless profile already satisfies this
contract — validated by the knowledge-forge integration — except for one
mismatch: opsx specializes workers via `--agent opsx-implementer` (etc.), and
dsh has no agent-selection flag. dsh picks up `AGENTS.md` from cwd/`DSH_HOME`
and takes a single prompt.

Constraints from the knowledge-forge integration (commits `7cd26fc`…`2146b0a`
and follow-ups), which this design mirrors:

- Invocation: `dsh --profile headless [--patch patch.yml] <prompt>`; the final
  assistant response is one JSON object on stdout.
- Binary: `$DSH_BINARY` → `PATH` → pinned `npx @deepseek-ai/dsh@0.1.0-rc.7`.
- Model override: flat entry-override YAML patch (`agent-default-model`) under
  `$DSH_HOME/patches/`; provider map `deepseek` → `deepseek-official` plus a
  JSON overlay env var.
- Node must support TypeScript type-stripping
  (`process.features.typescript`); DFSG distro Node builds boot dsh but every
  tool call fails.
- The winning structure was a thin translation layer; executor-specific
  execution code was deleted in favor of the generic runner.

## Goals / Non-Goals

**Goals:**

- `adapter = "dsh"` plans run implement/review/archive end-to-end with no
  per-plan invoke overrides.
- All dsh-specific translation lives in one shim; orchestrator changes are
  limited to registry entries plus two deliberate integration points that
  dsh's contract requires: authoritative per-change state
  routing/validation (`.opsx-controller/<change>.json`) and role-model
  telemetry attribution (Decision 8).
- No changes to output parsing or model resolution code paths.
- Testable without a dsh binary or Node (fake executables + dry construction).

**Non-Goals:**

- `opsx-plan compile --adapter dsh` (rejected as unsupported, codex-style).
- `opsx-run` support; dsh usage/token sidecar; dsh Web UI / plugin surface.
- dsh-side permission profiles per role (single `workspace-write` default).

## Decisions

### 1. Role specialization via an installed shim, not orchestrator changes

`opsx-dsh-worker --role <stage> "<input>"` composes the installed role
instruction file + worker input into one prompt and execs dsh. The invoke
templates in `ADAPTER_DEFAULTS["dsh"]` are then trivial
(`opsx-dsh-worker --role implementer`, …) and `invoke_direct_stage`,
`parse_stage_json`, escalation env swaps, and retries all work unchanged.
Telemetry keeps its per-adapter fallback chains, extended for dsh as
described in Decision 8.

*Alternatives considered:* (a) teach the orchestrator to inject role
instructions into the prompt for dsh — breaks the client-neutral dispatch path
for one adapter; (b) per-role `DSH_HOME` dirs with role-specific `AGENTS.md` —
dsh merges startup files in ways that are upstream-preview-unstable, and it
duplicates content; (c) dsh profiles/plugins — undocumented surface for this
use, higher pin risk. The shim follows the knowledge-forge lesson: adapter
owns translation only.

### 2. Exec, not subprocess, in the shim

The shim ends in `os.execvpe`. `run_logged_command` manages timeouts by
signaling the spawned process group; exec keeps dsh in that group with no
intermediate shell, so SIGTERM/SIGKILL hit dsh directly and the log file
remains dsh's own stdout.

### 3. Model override via generated flat `--patch`, provider map + overlay

`OPSX_<ROLE>_MODEL` (`provider/model`) → mapped provider → flat YAML patch
with an `agent-default-model` entry → `--patch`. This is exactly the shape
knowledge-forge settled on after two upstream patch-format fixes; emitting
anything richer re-exposes that finickiness. No model configured → no
`--patch` → dsh default. Variant is ignored (dsh has no variant concept); the
env-expansion contract already drops unset variant tokens from other adapters'
invokes, and the dsh invokes simply never reference it. Escalation works for
free: the orchestrator swaps `OPSX_IMPLEMENTER_MODEL` in the environment
before dispatch, and the shim reads it at exec time.

### 4. State file in `.opsx-controller/` (client-neutral dotdir)

Same as codex-cli: dsh has no protected project config dir, so
`.opsx-controller/<change>.json` avoids implying dsh-owned semantics.

### 5. Binary resolution with pinned npx fallback

`$DSH_BINARY` → `which dsh` → `npx --yes @deepseek-ai/dsh@0.1.0-rc.7`, the pin
in one module-level constant with a re-validation note. dsh is developer
preview with explicit breaking-change warnings; the pin is the insulation.
Doctor's executable check accepts `dsh` **or** `npx` on `PATH`.

### 6. Compile marked unsupported

`COMPILE_CLIENTS["dsh"] = {"executable": "dsh", "supported": False}` so
`--adapter dsh` is recognized and rejected cleanly (mirrors codex-cli), and
the `--adapter` choices list stays registry-driven.

### 7. Role files resolve project-first, global-second

The shim looks for `agents/opsx-<role>.md` in the project controller support
dir (`.opsx-controller/dsh/`, relative to the spawn cwd, which is always the
repo) before the global dir (`~/.config/opsx-controller/dsh/`), matching the
plan-authoring.md lookup pattern and making `--project` installs meaningful
without PATH tricks.

### 8. Authoritative state routing and role-model telemetry attribution

Two orchestrator integration points go beyond registry entries, because dsh
has no per-stage flags that could carry the equivalent information in-band.

**State routing/validation.** `per_change_state_path` in
`orchestrator/opsx-plan.py` routes dsh's per-change v3 state to the manifest
`state_file` template (`.opsx-controller/<change>.json`) instead of the
internal `.opsx-plan/workers/<plan>/<change>.json` snapshot, so the file the
worker reads back via `STATE_FILE` is the authoritative one. Because the dsh
worker resumes from `STATE_FILE`, `validate_dsh_state_files` fails closed on
resume when that file is malformed JSON or belongs to a different change,
with a diagnostic naming the file. Plan-level bookkeeping
(`.opsx-plan/<plan>.state.json`) is untouched for every adapter.

**Telemetry attribution.** dsh invokes carry no `--model`/`--agent`, so
`extract_usage_and_model`'s invocation-model fallback alone would leave dsh
stages unattributed. `_resolved_role_model` in `lib/orchestrator/telemetry.py`
falls back to the role model already resolved from `[adapters.dsh]` /
`OPSX_*_MODEL` for dsh stages only; every other adapter is unaffected.

## Risks / Trade-offs

- [Upstream breaking changes in developer-preview dsh] → Pinned npx fallback
  plus a constant-level note to re-validate CLI/profile/patch contracts before
  bumping; shim is the single translation point so a CLI change touches one
  file.
- [Patch YAML format is finicky upstream (two KF follow-up fixes)] → Emit only
  the proven flat `agent-default-model` entry-override shape.
- [DFSG Node silently breaks all dsh tool calls] → Installer warns when
  `process.features.typescript` is falsy; docs name the check.
- [Shim on PATH is a new runtime dependency for dispatch] → Global install
  puts it in `~/.local/bin` (same place as `opsx-plan`); doctor checks it.
- [No usage/token telemetry from dsh] → Accepted: model attribution falls back
  to invocation config; cost reporting shows usage as unknown for dsh stages.
- [Single `workspace-write` posture for the reviewer role] → Accepted for
  parity with the knowledge-forge integration; the reviewer instructions keep
  the no-edits discipline, and operators can pre-set `DSH_PERMISSION_MODE`.

## Migration Plan

Purely additive; no existing adapter behavior changes. After merge, the
maintainer runs `bash adapters/dsh/install.sh --global --verify` (per AGENTS.md
maintainer notes) and adds `[adapters.dsh]` entries to
`~/.config/opsx-controller/models.toml`. Rollback: remove the registry entries
and `adapters/dsh/`; no state or manifest format changes exist to unwind.

## Open Questions

None that affect specs, approach, or tasks. (Whether dsh grows a stable
usage-export hook worth a telemetry sidecar is a follow-up decision that does
not change this change.)
