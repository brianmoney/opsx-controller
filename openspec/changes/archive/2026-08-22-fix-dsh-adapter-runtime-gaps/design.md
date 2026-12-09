## Context

See `proposal.md` for the motivation and scope. The dsh adapter translates
role-specific environment variables into a generated `--patch` file before
executing dsh in-place. The current shim emits a patch dialect validated only
against an older preview integration, reads no role variant, and leaves every
generated file behind. Telemetry attributes dsh stages from configured role
models because dsh invokes carry no model flag.

The installed dsh preview surface has changed since the original adapter work:
the current package requires top-level YAML patch lists and exposes
`reasoningEffort` through the default-model settings surface. The exact
supported patch/settings path MUST be confirmed against the installed pinned
release before implementation is finalized.

## Goals / Non-Goals

**Goals:**

- Validate and emit the dsh patch shape accepted by the selected preview release.
- Carry role reasoning variants into dsh where the release supports them, with deterministic alias handling and diagnostics.
- Bound generated patch-file accumulation without affecting operator-owned files.
- Distinguish configured model fallback from runtime-observed model identity in telemetry.
- Preserve fail-closed model resolution and dsh process-group behavior.

**Non-Goals:**

- Extracting usage from dsh's persisted session files. A follow-up change may add a `dsh_session` usage source after the session format and lifecycle are designed.
- Changing the client-neutral orchestrator dispatch contract or adding a dsh compile adapter.
- Replacing dsh's provider map or making provider validation network-dependent.

## Decisions

### 1. Verify the preview contract before changing the writer

Run a bounded local dsh verification using the installed release and a trivial
prompt. Test the current map-shaped overlay, the top-level array overlay, and a
variant-bearing configuration. Record the validated dsh version and accepted
shape in the change implementation notes. This prevents the adapter from
encoding assumptions from the archived knowledge-forge integration.

If `reasoningEffort` is accepted in the agent-default-model patch config, keep
model and variant in one generated patch. If it is accepted only in the
settings layer, merge the role-specific value into the dsh settings mechanism
without overwriting unrelated operator settings. The implementation MUST use
the verified path rather than guessing between the two surfaces.

### 2. Keep translation in the shim

The orchestrator continues exporting `OPSX_<ROLE>_MODEL` and
`OPSX_<ROLE>_VARIANT`, while `opsx-dsh-worker` remains the only dsh-specific
translation point. This preserves escalation behavior and keeps dsh CLI and
configuration knowledge out of the client-neutral registry.

Supported dsh effort values pass through unchanged: `off`, `low`, `high`, and
`max`. The shim maps conservative aliases `none` and `disabled` to `off`, and
`xhigh` to `max`. An unknown non-empty label produces a role/value diagnostic
and omits the variant so dsh's default applies; it does not silently claim the
requested effort was used.

### 3. Sweep only owned stale patches

Before writing a new patch, inspect the patches directory and unlink only files
matching the shim's `opsx-*-model-*.yml` naming convention whose modification
time is older than one hour. The sweep is best effort and ignores individual
filesystem failures. Fresh files and unrelated operator files remain intact.

### 4. Additive telemetry attribution

Keep the existing extraction precedence. When `_resolved_role_model` is the
source that fills an otherwise empty model identity, set the new optional
`model.attribution` field to `configured`; runtime extraction sources set it to
`observed`. Existing reports and readers can ignore the additive field, while
benchmark consumers can exclude or qualify configured-only identities.

### 5. Document known measurement limits

Document that dsh headless output does not currently provide usage to the
orchestrator and that dsh records may therefore have unavailable usage and
unresolved cost. Also document the dsh variant behavior, provider-map
revalidation requirement, and the exact dsh version used to validate the patch
shape. Session usage extraction is explicitly deferred rather than fabricating
token counts.

## Risks / Trade-offs

- **Preview schema drift** → Run the release-specific verification first and record the version; keep the pinned fallback and update its revalidation note with the tested result.
- **Unknown variant semantics** → Use only explicit aliases, warn on unknown labels, and omit rather than invent an effort level.
- **Shared dsh settings corruption** → If settings-layer writes are required, merge only the targeted namespace and preserve unrelated keys; add tests for operator settings preservation.
- **Patch sweep races with another shim process** → Use a one-hour age threshold, so only clearly abandoned files are eligible for deletion.
- **Configured attribution can still differ from actual runtime after a provider-side fallback** → Label it explicitly as configured and defer authoritative runtime usage/model extraction to the follow-up session integration.

## Verified contract (implementation notes)

Validated on 2026-08-22 against the installed dsh preview
`0.1.1-rc.2` (`dsh --version`; shipped at
`/home/brian/.npm-global/bin/dsh`). The shim's pinned npx fallback stays
`@deepseek-ai/dsh@0.1.0-rc.7`; the note below records the release the patch
shape was actually tested against so a future pin move re-validates it.

- **Map-shaped patch is rejected.** `agent-default-model:\n  <provider>: <model>`
  fails with `overlay <file> must be a top-level YAML array of loader patch
  entries`.
- **Top-level array patch is accepted end-to-end.** A `--patch` file of
  `- id: agent-default-model\n  config:\n    provider: deepseek-official\n    model: deepseek-chat`
  loads (visible in `--dump-config`) and drives a real headless run against
  the DeepSeek API. `provider` and `model` are the only config fields the
  `agent-default-model` plugin's Config schema accepts.
- **A provider-less patch fails.** `config: {model: deepseek-chat}` aborts at
  load with `$.provider missing required value`. A provider-less
  `OPSX_<ROLE>_MODEL` therefore fails closed with a diagnostic rather than
  emitting an invalid patch.
- **`reasoningEffort` lives only in the settings layer.** The plugin's
  `AgentDefaultModelConfig.Config` is `z.object({provider, model})` and its
  constructor drops every other config key, so `reasoningEffort` in a patch
  entry is ignored. The settings schema
  (`AGENT_DEFAULT_MODEL_SETTINGS_SCHEMA`) is
  `z.object({provider, model, reasoningEffort})`, read from the
  `agent-default-model` section of `$DSH_HOME/settings.yaml` (merged over the
  patch-config base, so a section containing only `reasoningEffort` is valid).
  The shim therefore merges the resolved variant into that section without
  touching unrelated keys.
- **Supported DeepSeek effort ids are `off`, `low`, `high`, `max`.** Confirmed
  in `dsh-llm-deepseek` (`REASONING_EFFORTS` and the pass-through
  `effort === "off" || "low" || "high" || "max"`). These are the only values
  that pass through unchanged; the conservative aliases below reduce to them.

## Migration Plan

1. Implement and unit-test the verified patch and variant behavior.
2. Deploy through the existing dsh adapter installer so the installed shim matches the repository version.
3. Run a single dsh stage and inspect its generated invocation/log and telemetry record for patch application, variant diagnostics, and attribution.
4. Roll back by reinstalling the prior adapter version; generated stale patches can be removed by the new sweep or manually without touching dsh settings.
