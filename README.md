# opsx-controller

**One orchestrator agent, seven specialized agents, and upstream OpenSpec per change.**

`opsx-controller` is the controller layer above upstream OpenSpec. You write an
implementation plan in Markdown; the native OpenCode **`opsx-orchestrator`**
agent conducts it change by change — author, implement, review, fix while
narrowing, archive, and hand off — delegating every unit of work to a
specialized agent. Upstream OpenSpec keeps ownership of each change's propose,
apply, archive, and verify.

The deterministic `opsx-plan` / `opsx-run` runtime this repository was
originally built on is **retired**: there is no TOML compiler, compiled
manifest, watcher or autopilot, supervised service, controller-round
distribution, or DSH dispatch shim. The Markdown plan is the direct input, and
the read-only `opsx-validate` checker replaces the compile-time gate.

References: [plan authoring](core/plan-authoring.md) ·
[phase protocol](core/phase-protocol.md) ·
[adapter support and installer](docs/adapters.md)

## How a run works

The orchestrator holds no edit and no shell capability. It resolves the plan,
the acceptance tier, the human gates, and the dependency order, then for every
orchestrator-owned change dispatches:

```text
resolve → author → validate → implement → review → fix while narrowing
        → archive → handoff record → next change
```

It stops only at a declared human gate or another canonical stop boundary, and
delivery is local: no push, pull request, or merge. A change counts as complete
only when its accepted source and plan are present at `HEAD` and the archiver's
clean-`HEAD` record is verified.

## Architecture at a glance

The orchestrator is the only execution authority and delegates every unit of
work. Authoring happens before it; the per-change OpenSpec workflow sits beside
it, not inside it.

```mermaid
flowchart TB
    OP["Operator<br/>PLAN · START_CHANGE · CHANGE"]
    PLAN["opsx-plan<br/>authoring command + skill"]
    VALIDATE["opsx-validate<br/>read-only structural check"]
    ORCH["opsx-orchestrator<br/>sole execution authority<br/>no edit · no shell"]
    SKILL["opsx-controller skill<br/>reference only"]
    UPSTREAM["Upstream OpenSpec<br/>propose · apply · archive · verify"]

    subgraph WORKERS["Delegated workers"]
        WRITER["opsx-change-writer<br/>author"]
        IMPL["opsx-implementer<br/>implement"]
        REVIEW["opsx-review<br/>review"]
        HYGIENE["opsx-repo-hygiene<br/>hygiene"]
        ARCHIVER["opsx-archiver<br/>archive"]
        AUDITOR["opsx-integration-auditor<br/>release audit"]
        SPLIT["opsx-split-materializer<br/>split"]
    end

    OP --> PLAN --> VALIDATE --> ORCH
    OP -. standalone change authored first .-> UPSTREAM
    UPSTREAM -. START_CHANGE .-> ORCH
    SKILL -. documents the contract .-> ORCH

    ORCH --> WRITER
    ORCH --> IMPL
    ORCH --> REVIEW
    ORCH --> HYGIENE
    ORCH --> ARCHIVER
    ORCH --> AUDITOR
    ORCH --> SPLIT
```

`opsx-change-writer` is dispatched only for a named plan; a standalone change
must already be authored through upstream OpenSpec. Split materialization is
optional and requires exact authority, never general autonomy.

Open [`docs/org-chart.html`](docs/org-chart.html) in a browser for the
interactive version, including the reference layers and hard boundaries.

## Native modes

There are two native modes. Both are driven by `opsx-orchestrator`; neither
needs a compile step or a compiled manifest.

**Named plan** — conduct a Markdown plan change by change:

```text
PLAN: docs/plans/<kebab-case-topic>-plan.md
ACCEPTANCE: phase        # optional: poc | phase | release
HUMAN_GATES: none        # optional; replaces the plan's human_gates this run
MODE: new                # optional: new | resume
BASE: <git-revision>     # optional; defaults to the current HEAD
BUDGET: 6h               # optional wall-clock guard, never a dispatch cap
```

The authoring surfaces default to `docs/plans/`; a path named in the request
wins.

**Standalone change** — drive one already-authored change:

```text
START_CHANGE: <change-slug>
# or, with no PLAN:
CHANGE: <change-slug>
```

The standalone form consumes an already-authored OpenSpec change; the
orchestrator never authors it. If the artifacts are missing, run the upstream
propose/apply path for the slug first.

Inputs fail closed before any worker starts: `PLAN` together with
`START_CHANGE`, both standalone selectors at once, more than one selected slug,
an unknown `HUMAN_GATES` entry, or an invalid acceptance value.

The orchestrator processes changes in plan dependency order and starts a change
only when its dependencies are archived or recorded as accepted deferrals. A
human-gated change is a hard boundary: no authoring, implementation, review, or
archive is dispatched for it, and the run reports the exact resume instruction.

## Specialized agents

All eight roles are generated from canonical bodies in `core/phase-agents/`;
the OpenCode adapter installs them.

| Agent | Responsibility |
|---|---|
| `opsx-orchestrator` | Plan-level conductor. Holds no edit or shell capability; owns scope, sequencing, dispatch, gate decisions, evidence adjudication, and the run ledger. |
| `opsx-change-writer` | Authors or amends exactly one change's proposal, design, tasks, and spec deltas from a plan section, then validates them. Never implements, archives, or commits. |
| `opsx-implementer` | Implements a change or one scoped corrective round in plan mode. |
| `opsx-review` | Fresh, independent, read-only reviewer. Reviews the frozen diff and evidence against the plan section and the stated acceptance tier. |
| `opsx-archiver` | Archives one change after a clean review, commits the archive move plus the explicit implementation paths, and returns the clean-`HEAD` handoff record. |
| `opsx-integration-auditor` | Fresh read-only release-only handoff auditor. Proves or disproves that the next change can start reproducibly from `HEAD`. |
| `opsx-repo-hygiene` | Scoped handoff repairs. Commits only the accepted pathspecs named by the auditor and never invents scope. |
| `opsx-split-materializer` | The only writer for an authorized split replacement. Freezes the donor, revises the tracked plan to the chosen nodes, and commits the bounded rebind. |

## Skills and commands

- **`opsx-controller`** — the plan-level workflow skill, sourced from
  `skills/opsx-controller/`.
- **`opsx-plan`** — the authoring entrypoint that writes a phased Markdown plan
  (OpenCode command, plus Claude Code and Codex CLI skills).
- **`opsx-validate`** — the read-only structural validator for plan documents.
  Run `scripts/opsx-validate <plan>` from a checkout, or `opsx-validate <plan>`
  once installed on `PATH`. Exit `0` means no diagnostics, `1` means at least
  one diagnostic, and `2` means the check could not run.
- **Upstream OpenSpec commands/skills** — per-change propose, apply, archive,
  and verify. This repository does not reimplement them.

`opsx-split-materializer` performs only explicitly authorized plan splits; it is
not part of the ordinary path. See [plan authoring](core/plan-authoring.md) for
the split-authorization contract and the plan document structure.

## OpenSpec CLI baseline

The supported baseline is **OpenSpec CLI 2.3.0 or newer**. OpenSpec 2.x installs
workflow skills only — it deletes the 1.x `/opsx:*` command files — and writes
them into one shared `.agents/skills/` folder. This repository keeps those
skills in project scope and does not track them.

Migrate a checkout in this order:

1. **Upgrade every host first.** Run
   `npm install -g @fission-ai/openspec@2.3.0` on each maintainer host before
   running `openspec update` in any checkout; a host still on 1.x does not know
   the `skillsScope` key or the `.agents/skills/` layout.
2. **Preview the update.** Run `openspec update --dry-run --json` and read the
   reported adds and deletes.
3. **Keep project scope.** Run `openspec update` in a terminal and answer
   "Keep in this project". That records `skillsScope: project` in
   `openspec/config.yaml` and links `.claude/skills/openspec-*` into
   `.agents/skills/`.

`openspec/config.yaml` is the authority for the scope answer: it must carry
`skillsScope: project` under `schema: spec-driven`. 2.x's own skills are
ignored through `/.agents/`, so a project-scope update leaves `git status`
clean.

## Adapters

| Adapter | Supported surfaces | Execution |
|---|---|---|
| **OpenCode** | Eight native agents, the `/opsx-plan` authoring command, the `opsx-controller` skill, support docs, and the shared validator pair. | Executes through `opsx-orchestrator`. |
| **Claude Code** | `opsx-plan-author`, the `opsx-plan` and `opsx-controller` skills, and support docs. | **Authoring only**; does not dispatch plan execution. |
| **Codex CLI** | Plugin/skill bundle and support docs. | **Authoring only**; does not dispatch plan execution. |
| **DSH** | Authoring documentation only. | Unsupported; no executable and no validator. |

Full inventory, installer behaviour, and upgrade cleanup are in
[the adapter reference](docs/adapters.md).

## Model configuration

Resolution precedence, highest first:

```text
[adapters.<adapter>] repository
[adapters.<adapter>] user
[defaults] repository
[defaults] user
OPSX_<ROLE>_MODEL / OPSX_<ROLE>_VARIANT
```

The files are `~/.config/opsx-controller/models.toml` (user-global) and
`<repo>/.opsx-plan/models.toml` (repository-local, honoured only inside a Git
repository). The four required roles are `controller`, `implementer`,
`reviewer`, and `archiver`.

The eight agents bind to those four roles:

| Role | Agents |
|---|---|
| `controller` | `opsx-orchestrator`, `opsx-integration-auditor`, `opsx-repo-hygiene` |
| `implementer` | `opsx-implementer`, `opsx-change-writer`, `opsx-split-materializer` |
| `reviewer` | `opsx-review` |
| `archiver` | `opsx-archiver` |

For the same role, a configuration-file value outranks its ambient environment
variable. On a first run with no file, the installer seeds only the four base
roles from the environment and succeeds only when all four are supplied; a
seeded file is thereafter authoritative and is never rewritten. Exit `1` means
fix the configuration; exit `2` means the tool could not be run as asked. The
installer invokes `scripts/opsx-models --adapter <name>` from the checkout; the
ladder is defined in `lib/models/resolver.py`. See
[`models.example.toml`](models.example.toml) for the full commented example.

## History and run state

`openspec/changes/archive/` is tracked durable history and must not be
re-ignored. `.opsx-run/` is ephemeral run state and must never be committed.
`.opsx-plan/` is git-ignored repository-local state: it holds an optional
`models.toml` plus any residual legacy state, and must never be committed.

`openspec/plans/archived/` retains this repository's completed plan documents.
The historical TOML manifests beside some of them come from the retired
compiler; they are kept untouched and are not read by current tooling.

A run's ledger lives under `.opsx-run/<UTC-timestamp>-<plan-or-change-slug>/`
with `checkpoint.md` (current fields, replaced in full) and `events.jsonl`
(append-only). Archive is a freeze: a defect found afterwards is a
carry-forward item on the ledger, never a reopened archived change.

## Observability and cost

Worker-level token/cost attribution may be unavailable because the
ledger-reservation component was removed with the supervisor. Those figures are
reported `not reported`, never estimated.

The former pricing and metrics libraries (`lib/pricing/`, `lib/metrics/`) are no
longer installed: the installer retires them along with their former global and
project install locations. They remain in the checkout as offline utilities
covered by their own tests.

## Repository layout

| Path | Contents |
|---|---|
| `core/` | Canonical phase-agent bodies, `plan-authoring.md`, `phase-protocol.md`, and a module overview. |
| `adapters/` | Per-client installers, native agent templates, commands, and support docs. |
| `skills/` | The tracked `opsx-controller` skill package. |
| `plugins/` | The Claude Code plugin bundle for plan authoring. |
| `docs/` | Adapter reference, interactive org chart, Claude Code parity note, historical handoffs, and images. |
| `scripts/` | Native-agent generator, plan validator, model configuration, and `opsx-models`. |
| `lib/` | Shared installer helpers, the model resolver, and the retained offline pricing/metrics utilities. |
| `openspec/` | This repository's specs, archived plans, and tracked change archive. |
| `tests/` | Python stdlib test suite. |

## Install, upgrade, and cleanup

```bash
bash install.sh --global          # install every adapter and the shared validator pair
bash install.sh --global --verify # inspect the installed inventory and report gaps
```

`--project <path>` installs into a project instead, `--only <adapters>` selects a
subset, and `--dry-run` previews without writing. OpenCode, Claude Code, and
Codex CLI project installs write `bin/`, `lib/`, and a `.gitignore` under
`<path>/.opsx-controller/`; DSH adds its docs there. Commit that `.gitignore`
(and any DSH docs you want tracked); `bin/` and `lib/` are ignored. See
[installer inventory, verification, and manual upgrade cleanup](docs/adapters.md#install).

## Tests

```bash
python3 -m unittest discover -t . -s tests   # Python suite
python3 scripts/generate-phase-agents.py --check   # native-agent drift
openspec validate --all --strict                   # OpenSpec corpus
```

CI runs the Python suite on every push and pull request
(`.github/workflows/test.yml`); the generator check and `openspec validate` are
local pre-handoff gates.

## License

MIT — see [LICENSE](LICENSE).
