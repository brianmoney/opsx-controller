# Adapter Reference

The `opsx-orchestrator` role is the sole execution authority and is rendered in
both clients: as the OpenCode native agent and as the DSH `OPSX Orchestrator`
mode preset. It conducts plans and already-authored changes; upstream OpenSpec
owns per-change propose, apply, archive, and verify. See
[plan authoring](../core/plan-authoring.md).

## Adapter support

| Adapter | Support and installed surfaces | Execution |
|---|---|---|
| OpenCode | Supported execution adapter: eight native agents, `opsx-plan` authoring command, `opsx-controller` skill, shared validator pair. | Executes through `opsx-orchestrator`. |
| Claude Code | **Authoring only**: `opsx-plan-author`, `opsx-plan` and `opsx-controller` skills, and support docs. | Does not dispatch plan execution. |
| Codex CLI | **Authoring only**: plugin/skill bundle and support docs. | Does not dispatch plan execution. |
| DSH | Supported execution adapter: the selectable `OPSX Orchestrator` mode, seven worker presets, a read-only `opsx-explore` scout, support docs in the generated `opsx-modes/` bundle, and the `opsx-controller` and `opsx-plan` user skills. | Executes through the selected `OPSX Orchestrator` mode. |

## DSH OPSX modes

DSH executes plan-level and standalone change work through agent presets shown
as modes in the session picker. The installed bundle declares:

- `OPSX Orchestrator` (`opsx-orchestrator`) — the plan-level conductor, with
  read/search tools, `ask_user_question`, and fixed-preset delegation tools;
- `OPSX Change Writer`, `OPSX Implementer`, `OPSX Split Materializer`,
  `OPSX Review`, `OPSX Integration Auditor`, `OPSX Repo Hygiene`, and
  `OPSX Archiver` — the worker presets; and
- `OPSX Explore` (`opsx-explore`) — the read-only scout, rendered only for DSH.

The bundle is generated from the same canonical bodies as the OpenCode agents
under `core/phase-agents/`. The mode guard denies tools outside each preset's
allowlist, denies worker delegation, and denies mutating shell commands in
read-only modes. It also hides inherited host-profile tools outside each
mode's allowlist: at mount each preset installs a scoped DSH tool restriction
over every global registration the allowlist does not admit, so browser, memory,
notebook, task-board, and other host tools do not appear in a mode's request
headers or in its delegated child headers. The preset's own
rows register every capability it needs; preset-local rows shadow same-named
globals and stay visible, the reserved `run_code` PTC transport is never named
by the restriction, and the guard refreshes the mask on `tools/change` when
host tools are registered later. Read-only shell access permits only `git` read
verbs, `openspec` read verbs, and `grep`, `rg`, `ls`, `find`, `cat`, `head`,
`tail`, `wc`, `stat`, `file`, and `pwd`, with no pipes, redirection, command
substitution, unquoted globs or braces, wrappers, interpreters, or test runners;
a refused inspection leaves the affected gate `unqualified`, never passed. The
explore prompt and the orchestrator's preflight dispatch ask for one simple
command per call, with the branch read through
`git rev-parse --abbrev-ref HEAD` or `git status --porcelain=v2 --branch`
instead of `git branch`; a refusal names an allowed alternative and the exact
denied command for the operator. The
orchestrator has no write or shell tool; its session keeps the model selected
in DSH. The five writer presets select DSH's scoped PTC tool executor, so their
model calls `run_code` and reaches its existing allowed tools through the
generated SDK; the host mounts the shared `ptc-runtime`. The orchestrator and the
three read-only presets stay native and deny `run_code`, because a PTC program's
direct Node access would bypass their narrow allowlists. Each delegation tool fixes
its child preset (`delegate_change_writer`
-> `opsx-change-writer`, `delegate_implementer` -> `opsx-implementer`,
`delegate_split_materializer` -> `opsx-split-materializer`,
`delegate_review` -> `opsx-review`, `delegate_integration_auditor` ->
`opsx-integration-auditor`, `delegate_repo_hygiene` -> `opsx-repo-hygiene`,
`delegate_archiver` -> `opsx-archiver`, `delegate_explore` -> `opsx-explore`)
and carries **no baked model definition**: the tools omit `agentOptions`, and
omitting the optional `provider`, `model`, and `reasoning_effort` fields
would silently inherit the orchestrator Session's own route — which is why
the guard **denies any delegation call without an explicit `provider` and
`model`** in the orchestrator mode. `[adapters.dsh]` role models are not read
by the DSH installer; route choice is a per-dispatch decision, not a pinned
mapping, because the authorized catalog churns. `delegate_implementer`
registers `list_subagent_models`, so the orchestrator discovers the
Session's authorized routes live at every dispatch. The orchestrator
preset mounts `skill-filesystem` and `tool-skill`, and its guard allows the
`skill` and `list_subagent_models` tools; the orchestrator loads the
`opsx-subagent-orchestration` skill before worker dispatch, reads the
`sub-agent-models.md` selection policy (installed under the scope's support
directory; a project `.opsx-controller/dsh/sub-agent-models.md` overrides
it), and follows them for route selection and outcome reporting. The policy
file holds stable selection rules by role class, not model names, so it
survives catalog churn without edits; the installer seeds it once and never
overwrites operator edits. A provided provider/model choice is limited to
those authorized routes (Settings > Subagent model selection must enable at
least one route, or explicit non-parent picks are rejected at runtime).
Omitting `reasoning_effort` on an explicit provider/model is safe — it uses
that model's default effort — but omitting `provider`/`model` never is. DSH
installs no validator, and it leaves DSH profile writes to DSH's own plugin
command.

The adapter installs the bundle under the scope's support directory and the
DSH user skills under the DSH skill root:

```text
~/.config/opsx-controller/dsh/          # --global
.opsx-controller/dsh/                   # --project <path>
  README.md
  plan-authoring.md
  opsx-modes/
    package.json
    cordis.patch.yml
    index.js
    modes/opsx-*.md
    README.md

$DSH_HOME/skills/                       # --global (default ~/.dsh/skills)
  opsx-controller/
  opsx-plan/
  opsx-subagent-orchestration/
<project>/.dsh/skills/                  # --project <path>
  opsx-controller/
  opsx-plan/
  opsx-subagent-orchestration/
```

The installer activates the bundle with DSH's own plugin command:

```sh
dsh plugin --profile <profile> add link:<bundle-dir>
```

The selected profile is `--profile <name>` (top-level `--dsh-profile <name>`),
then `DSH_PROFILE`, then, for a global install only, the single initialized
profile under `$DSH_HOME/profiles`. Multiple initialized profiles with no
selection fail before any write; a project install without a selected profile
deploys files and skills but does not choose a profile. `--no-activate` skips
activation entirely; **Plugins > Add plugin** in DSH Web is the manual
fallback. The installer does not hand-edit `$DSH_HOME/profiles/*`; DSH's plugin
command owns the manifest dependency and bundle selection. One OPSX bundle is
active per profile because every installed copy shares the package name
`@local/opsx-modes`.

#### Troubleshooting: presets installed but missing from the picker

If the bundle is linked and enabled yet no OPSX mode appears in the session
picker, the presets have almost certainly failed DSH's mount audit. The
picker silently filters any preset with a `broken` diagnostic (Settings >
Agent Presets still lists it with a “Load failed” badge and the reason), the
preset plugin fibers still report `active`, and the failure does not reach
the host journal — so `install.sh --verify` passing proves nothing about
mount health.

The mode-guard row is the historically fragile spot. Its `name` must be the
**string** `@local/opsx-modes` (the bundle package main, `exports "."` ->
`./index.js`). Two other forms fail:

- `name: ./index.js` — DSH anchors relative names only for top-level patch
  rows, not rows inside a preset's `config.plugins`, so it resolves against
  the profile directory at mount and the import fails.
- `name: !!js …` — the preset registry validates that every row name is a
  string before mounting (`row N names no plugin`), and `!!js` names arrive
  as unevaluated expression objects.

Get the exact `broken` reason by booting a throwaway host instance with a
diagnostic plugin (separate port; the live service is untouched):

```sh
mkdir -p /tmp/preset-probe
cat > /tmp/preset-probe/probe-plugin.mjs <<'EOF'
export const name = 'preset-probe'
export const inject = ['agentPresets']
export async function apply(ctx) {
  ctx.effect(() => {
    setTimeout(async () => {
      for (const p of await ctx.agentPresets.list())
        console.log('PRESET', p.id, '| broken:', p.broken ?? '(none)')
      process.exit(0)
    }, 8000)
  }, 'preset-probe')
}
EOF
printf -- '- insert:\n    - id: preset-probe\n      name: file:///tmp/preset-probe/probe-plugin.mjs\n' \
  > /tmp/preset-probe/probe.patch.yml
dsh --profile <profile> --patch /tmp/preset-probe/probe.patch.yml \
  --no-open --host 127.0.0.1 --port 4199
```

After fixing the bundle, redeploy (`bash install.sh --global --only dsh`),
then restart the DSH host that serves the GUI (e.g.
`sudo systemctl restart omd.service`). DSH recomposes preset rows live and a
bundle toggle updates the profile manifest, but a preset-mounted plugin's
module code — including `opsx-modes/index.js` and its mode guard — stays loaded
until that host restarts. Until then a recomposed row can advertise a tool an
older in-memory guard still refuses. The installer prints a `Restart required:`
warning when a running host predates the installed bundle, and
`install.sh --global --verify` reports `Verify: restart required:` and exits
nonzero for that state; a host started after the bundle change needs no
restart from this check.

Once the bundle is active, start a new DSH session if the profile does not
reload live, then select `OPSX Orchestrator` in the Web mode picker. Supply
`PLAN: <path>` for a named plan:

```text
PLAN: docs/plans/example-plan.md
ACCEPTANCE: phase
```

or `START_CHANGE: <slug>` for a standalone already-authored change
(`CHANGE: <slug>` without `PLAN` is the alternate standalone form):

```text
START_CHANGE: example-change
```

Worker presets are used through the orchestrator's fixed delegation tools, not
the picker. The `/opsx-plan` and `/opsx-controller` DSH skills are invoked as user skills;
`/opsx-plan <request>` authors one phased plan and checks it with the read-only
validator when one resolves. `opsx-subagent-orchestration` is model-invocable in
the orchestrator and user-invocable as a reference; it requires an explicit
authorized `provider`/`model` on every dispatch (the guard denies omission),
covers when a stronger or different-family route is warranted, and defines
the per-run outcome record, while keeping the one-writer, fresh-review,
human-gate, and split-authority rules. The companion `sub-agent-models.md`
policy (support directory; project override under `.opsx-controller/dsh/`)
holds the per-role-class selection rules. Upstream OpenSpec 2.x workflow
skills live in `.agents/skills` and are discovered by DSH without an adapter
copy. The change was tested against DSH `0.2.2-rc.5`; the DSH adapter bakes
no role models, so there is no `models.toml` knob for DSH worker routes —
route choice is governed by `sub-agent-models.md` plus live discovery.

## OpenSpec CLI baseline

The supported baseline is **OpenSpec CLI 2.3.0 or newer**. OpenSpec 2.x installs
workflow skills only — it deletes the 1.x `/opsx:*` command files — into one
shared `.agents/skills/` folder, which this repository keeps project-scoped and
ignores. Migrate a checkout in this order:

1. **Upgrade every host first:** `npm install -g @fission-ai/openspec@2.3.0` on
   each maintainer host, before running `openspec update` anywhere.
2. **Preview:** `openspec update --dry-run --json`, then read the reported adds
   and deletes.
3. **Keep project scope:** run `openspec update` in a terminal and answer
   "Keep in this project". `openspec/config.yaml` is the authority either way
   and carries `skillsScope: project` under `schema: spec-driven`; the resulting
   `.claude/skills/openspec-*` links point into `.agents/skills/`.

The OpenCode `opsx-implementer` reads its apply guidance from
`.agents/skills/openspec-apply-change/SKILL.md` first — project scope, then home
scope — and falls back to the 1.x `opsx-apply.md` command paths for checkouts on
hosts not yet migrated. Its `external_directory` map allows
`~/.agents/skills/**` for the home-scope read.

## Native agent generation

The eight native OpenCode roles and the nine DSH mode presets are generated
from the canonical bodies in `core/phase-agents/` (the eight native bodies plus
the DSH-only `explore.md`) through their per-client templates. Edit the
canonical bodies/templates and use `python3 scripts/generate-phase-agents.py`;
`--check` detects drift across the OpenCode agents and the DSH bundle.

## Install

The retained global inventory is `~/.local/bin/opsx-validate` and
`~/.local/lib/opsx-controller/plan_validator.py`; project scope retains
`.opsx-controller/{bin/opsx-validate,lib/plan_validator.py}`. Clients whose
agent shells do not include `~/.local/bin` on `PATH`, such as an OpenCode
background server, resolve the installed global entry point directly at
`~/.local/bin/opsx-validate`; the validator's own shim resolves its module
from that location. OpenCode also
retains its eight agents, `opsx-controller` skill, `opsx-plan` command, and
support files. DSH retains its support README, `plan-authoring.md`, the
generated `opsx-modes/` bundle, and the `opsx-controller` and `opsx-plan`
skills under its DSH skill root, with no validator pair. `--verify` also checks
the selected profile's `@local/opsx-modes` dependency, bundle selection, and
local link against the installed bundle when activation is in effect.

Retired artifacts are removed only when attributable, using two tiers in order:
byte-for-byte comparison against re-rendered source, then the generated marker
from `scripts/generate-phase-agents.py`. For a retired directory, every regular
file must be attributed; otherwise the tree is kept. Diagnostics include
`Removed attributed:`, `Unattributed; keeping:`, `Verify: unattributable, kept`,
`Verify: retired artifact present`, and `Verify: retained artifact missing`.
`--verify` reports and keeps a source-absent legacy artifact and exits zero; an
attributable retired artifact present or a missing retained artifact exits
non-zero.

Inherited exception (no content check): OpenCode unconditionally deletes
`commands/{opsx-author,opsx-archive-no-prompt,opsx-verify-auto,opsx-review,opsx-drive,opsx-ship}.md`
and `agents/{opsx-controller,opsx-ship}.md`; Claude Code and Codex CLI
unconditionally delete `skills/opsx-{drive,ship}` (also in the Codex plugin
bundle). A colliding user file at these exact paths is deleted.

### Upgrading from an older install

A pre-retirement `opsx-plan` with no repository source is reported
`unattributable, kept`; `--verify` exits zero and **no gate flags this dead
command**, so it can remain on `PATH`. Remove it manually; use the relevant
scope's paths:

```sh
rm -f ~/.local/bin/opsx-plan ~/.local/bin/opsx-run ~/.local/bin/opsx-watch-plan \
  ~/.local/bin/opsx-supervise ~/.local/bin/opsx-worker-exec ~/.local/bin/opsx-dsh-worker
rm -rf ~/.local/lib/opsx-controller/lib/orchestrator ~/.local/lib/opsx-controller/lib/supervisor
rm -rf .opsx-controller/bin/opsx-plan .opsx-controller/lib/orchestrator .opsx-controller/lib/supervisor
```

After manual removal, `--verify` still exits zero. The legacy
`lib/models/__pycache__` residue is likewise kept because it is unattributable;
remove it manually if present.

## Model configuration and observability

See [README model configuration](../README.md#model-configuration) for the
configuration precedence and seeding rule. Worker-level token/cost attribution
may be unavailable and is reported `not reported`, never estimated.
