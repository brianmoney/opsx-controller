# Design: add-dsh-opsx-modes

## Context

DSH selects an agent's capability set through **agent presets** (`@deepseek-ai/dsh-agent-preset` rows inserted by a bundle patch). The Web picker shows them as modes. DSH has no per-agent markdown files or agent flag; the preset declaration owns personas, tools, and delegation rows. DSH's `dsh-tool-subagent` row fixes `agentPreset` per tool instance, so an orchestrator can delegate to distinct worker presets, and supports `agentOptions` to give the child a provider/model/reasoning effort. Tools are scoped registrations; `ctx.tools.guard()` from a preset-mounted plugin registers a monotonic guard in that preset's scope chain, and a `tool-subagent` child starts a new preset scope rather than inheriting its parent's.

The canonical role instructions already live at `core/phase-agents/`. OpenCode renders them to its eight agents; the DSH adapter renders docs only today.

## Goals / Non-Goals

**Goals:**
- One generated DSH bundle with nine presets: `opsx-orchestrator` (display name `OPSX Orchestrator`), seven worker roles, and `opsx-explore`.
- Every preset persona is rendered from a canonical body by the existing generator, with byte-checked drift coverage.
- Each mode enforces its tool and shell boundary at runtime, not only by omitting rows.
- Worker children receive role-specific models from the existing `models.toml` resolution; the orchestrator session keeps the operator's selected model.
- Installation is confined to the DSH support directory; profile activation stays with DSH's plugin manager.

**Non-Goals:**
- No shared validator or worker shim in DSH.
- No edit to `$DSH_HOME/profiles/*`; no automatic profile activation.
- No change to OpenCode or other adapters beyond updating statements that DSH is authoring-only.
- No new model-configuration surface; DSH keeps `[adapters.dsh]` and the existing ladder.

## Decisions

### D1. Presets are generated from canonical bodies; OpenCode keeps its own templates

Add a DSH distribution to `scripts/generate-phase-agents.py` that renders:

- `adapters/dsh/mode-templates/opsx-<role>.md.tmpl` -> `modes/opsx-<role>.md` personas for the eight existing bodies plus a new `core/phase-agents/explore.md`;
- `adapters/dsh/mode-templates/cordis.patch.yml.tmpl` -> `cordis.patch.yml`, one `@deepseek-ai/dsh-agent-preset` row per mode with a single `{env:...}` model token per role and role-specific tool/delegation rows;
- `adapters/dsh/mode-templates/index.js.tmpl` -> `index.js`, the mode guard plugin;
- `adapters/dsh/mode-templates/package.json.tmpl` -> `package.json` and a static `support/opsx-modes/README.md`.

The DSH templates own all client-specific surface (preset ids, tool rows, guard config, display names); canonical bodies stay neutral. The generator rejects a rendered persona containing any `{{` sequence, because DSH persona prefixes are strictly interpolated at prompt assembly and an accidental group would fail every request. The generator marker is an HTML comment for the markdown personas and a `#` or `//` comment for YAML/JS; the existing marker attribution regex recognizes the HTML form.

Alternatives considered: hand-authored DSH preset files (rejected: duplicates canonical bodies and drifts); generating the patch rows inside a DSH plugin at load time with `ctx.plugins` (rejected: loses the declarative preset roster and the picker's read-only configuration view).

### D2. Dispatch model: one fixed-preset spawn tool per worker

The orchestrator preset mounts eight `dsh-tool-subagent` rows (provider `spawn`, distinct `toolName`: `delegate_change_writer`, `delegate_implementer`, `delegate_review`, `delegate_archiver`, `delegate_integration_auditor`, `delegate_repo_hygiene`, `delegate_split_materializer`, `delegate_explore`). Each row sets `agentPreset` to its fixed worker and `agentOptions` to that role's resolved provider/model/effort. No allowlist is exposed; the model cannot choose another preset. The orchestrator template preamble maps the canonical role names to these tool names; the canonical body keeps naming roles.

Workers mount no delegation rows. A worker's guard allowed-tool list excludes every delegation name, so an inherited host `subagent` row cannot be used either.

Alternatives considered: one `subagent` tool with `allowedAgentPresets` (rejected: lets the orchestrator ask for a role mismatched to the resolved model and lets a child select the orchestrator preset); per-role model swap via a host hook (rejected: needs host code beyond the bundle and is more fragile than `agentOptions`).

### D3. Tool boundaries: declarations for the visible set, a guard for the enforced set

Each preset declares only the tool rows it should see in a DSH Web profile:

- `opsx-orchestrator`: `tool-fs` read/readImage only, `tool-fs-search`, `tool-ask-user`, the delegation rows, persona, `agent-instructions`, `time-context`, compaction group, and the guard.
- Writer presets (`change-writer`, `implementer`, `archiver`, `repo-hygiene`, `split-materializer`): `tool-fs` read/write/edit, `tool-fs-search`, `tool-bash`, persona, instructions, time context, compaction, guard.
- Read-only presets (`review`, `integration-auditor`, `explore`): `tool-fs` read/readImage only, `tool-fs-search`, `tool-bash`, persona, instructions, time context, compaction, guard.

Because a non-Web profile (base/TUI/headless) may already have global tools, the guard plugin enforces a per-mode allowlist of tool names and denies every other call in that preset's scope. The guard runs as a monotonic `ctx.tools.guard()` so pre-existing policy cannot widen it. For read-only modes, the guard also inspects `bash`/`pwsh` arguments: it allows only a short list of read-only inspection verbs (`git` read subcommands such as `status`, `diff`, `log`, `show`, `ls-files`, `ls-tree`, `rev-parse`, `cat-file`, `merge-base`, `check-ignore`; `openspec` read verbs and `validate`; `grep`, `rg`, `ls`, `find`, `cat`, `head`, `tail`, `wc`, `stat`, `file`, `pwd`), refuses shell metacharacters, redirection, command substitution, and interpreters/wrappers, and denies everything else. The orchestrator's allowlist contains no shell tool at all.

The guard is defense-in-depth and intentionally stricter than the OpenCode glob denies: it denies unlisted read-only commands too, and a denial names the mode and the refused tool/command so the operator can run it.

### D4. Model resolution and installer rendering

The DSH installer keeps `load_model_env dsh` before its first write. After it, the installer derives per-role provider/model by splitting `OPSX_<ROLE>_MODEL` at the first `/` and substitutes `{env:OPSX_<ROLE>_PROVIDER}` / `{env:OPSX_<ROLE>_MODEL_ID}` / `{env:OPSX_<ROLE>_VARIANT}` into the generated patch. A required role with no `/` or an empty half fails closed before any write; unset variants use the existing installer default (`high`) so the rendered file has no unresolved token. Role map: `implementer` -> change-writer, implementer, split-materializer; `reviewer` -> review; `archiver` -> archiver; `controller` -> integration-auditor, repo-hygiene, explore and the orchestrator preamble's own session has no baked model.

The orchestrator preset does not bake a model: its session uses the model the operator selects in DSH. Model changes take effect by rerunning the installer (the same rule as OpenCode).

### D5. Bundle layout and activation

Installed layout under the scope's DSH support directory (`~/.config/opsx-controller/dsh` globally, `.opsx-controller/dsh` in a project):

```
README.md
plan-authoring.md
opsx-modes/
  package.json          dsh.bundle.patch -> ./cordis.patch.yml
  cordis.patch.yml
  index.js
  modes/opsx-*.md
  README.md
```

The installer never touches DSH profile files. It prints the activation command for the operator: `dsh plugin --profile <profile> add <bundle-dir>` (or **Plugins > Add plugin** in Web). Once selected in a profile, the Web mode picker lists `OPSX Orchestrator` and each worker. `--verify` checks that every retained file exists, compares installed persona files against the current generator render of the canonical bodies, and performs a structural check on the patch for the required preset ids; it does not resolve models or seed configuration. `--dry-run` reports the bundle path and prints no write.

### D6. Retired inventory

The old `agents/` directory under the DSH support path stays in the retired inventory and is removed only when attributed. The new `opsx-modes/` path is retained inventory with its own attribution list in `lib/install-common.sh`; the docs and universal-installer inventory descriptions change accordingly.

## Risks / Trade-offs

- **DSH version coupling** -> the bundle relies on current 0.2.2-rc.5 rows (`@deepseek-ai/dsh-agent-preset`, `tool-subagent`, `tools.guard`, `ctx.tools.restrict`/`guard` scope behavior). Document the tested DSH version in `docs/adapters.md`; a mismatch surfaces as a broken preset diagnostic in the Plugins page, not a silent wrong mode.
- **Guard is lexical, not a sandbox** -> a shell command could mutate via an allowed verb flag or a repository script. The read-only allowlist is narrow, denies redirects/chaining, and the mode's instructions remain authoritative; full enforcement relies on DSH sandbox/approval policy configured by the operator.
- **Persona size and strict interpolation** -> canonical bodies are loaded as persona prefixes and contain braces in JSON examples. The generator fails closed on `{{`; braces like single `{` are harmless. Large bodies cost prompt tokens but stay within the mode the user chose.
- **Model split ambiguity** -> provider ids containing `/` are not a DSH convention; split at the first `/` matches the documented `provider/model` form. An identifier with a slash in the model id splits on the first slash only.
- **Baked models drift from models.toml** -> documented: rerun the installer after editing models.toml; `--verify` does not compare baked model values.

## Migration Plan

Additive for OpenCode and other adapters. Existing DSH support docs remain; the retired `agents/` cleanup is unchanged. Roll back by removing the installed `opsx-modes/` directory and deselecting the bundle in DSH. Document in `docs/adapters.md` that DSH now supports plan-level execution via selectable modes and no longer installs only documentation.
