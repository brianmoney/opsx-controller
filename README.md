# opsx-controller

**Plan a feature in phases. Let one orchestrator deliver the entire plan.**

`opsx-controller` extends [OpenSpec](https://github.com/Fission-AI/OpenSpec)
from individual changes to multi-phase implementation plans. Describe a large
feature, migration, or refactor as a Markdown plan containing multiple OpenSpec
changes, then hand that plan to the native OpenCode `opsx-orchestrator` agent.

The orchestrator works through the dependency order, delegates each change to
specialized agents, independently reviews the results, corrects blocking defects,
archives accepted changes, and continues to the next change without requiring
an operator prompt at every step.

The maintainer has repeatedly run a single orchestrator session for **more than
48 hours**. A documented [admin-panel delivery](docs/handoffs/2026-11-25-admin-panel-plan-delivered.md)
also records completion of a four-phase plan, including ten archived runnable
changes in phases 2–4, with local Git handoff evidence. These are usage examples, not a guaranteed runtime or unattended
completion benchmark.

## Quick start

**1. Install the OpenCode adapter.** From a clone of this repository:

```bash
bash install.sh --global --only opencode
```

OpenSpec CLI 2.3.0 or newer and configured models for the four agent roles are
required; see [model configuration](#model-configuration) and the
[adapter reference](docs/adapters.md) for setup.

**2. Author a phased plan.** In OpenCode, working in the target repository:

```text
/opsx-plan Implement a new API, migrate existing consumers, and add an admin UI.
```

The command writes a Markdown plan, normally under `docs/plans/`, and checks
its structure with `opsx-validate`. Inspect the plan before running it:
the phases, change boundaries, dependencies, success parameters, acceptance
tier, and human gates define the orchestrator's authority.

**3. Run the plan.** Select the `opsx-orchestrator` agent in OpenCode and send
the actual plan path:

```text
PLAN: docs/plans/api-migration-plan.md
ACCEPTANCE: phase
```

The filename above is illustrative. An omitted `HUMAN_GATES` preserves the
plan's declared human gates. No wall-clock limit is imposed by default;
set `BUDGET` explicitly if you want one.

## From a feature request to a completed plan

A plan contains phases; each phase contains one or more named OpenSpec changes.
Each change specifies its dependencies, capabilities, scope, non-goals, and
verifiable success parameters. The plan can also declare cross-change completion
criteria and human decision boundaries.

The following example shows three phases and five changes. Arrows represent
prerequisites, not parallel execution. The same orchestrator session conducts
the entire authorized sequence, completing and recording each change before
starting the next.

```mermaid
flowchart TB
    REQUEST["Feature request / design / review findings"]
    AUTHOR["/opsx-plan<br/>Author the phased Markdown plan"]
    VALIDATE["opsx-validate<br/>Read-only structural validation"]
    REQUEST --> AUTHOR --> VALIDATE
    VALIDATE --> ORCH["opsx-orchestrator<br/>One session · dependency-aware execution"]

    subgraph P1["Phase 1 · Foundation"]
        direction LR
        A["add-data-model"] --> B["add-service-api"]
    end
    subgraph P2["Phase 2 · Integration"]
        direction LR
        C["migrate-consumers"]
        D["add-admin-ui"]
    end
    subgraph P3["Phase 3 · Qualification"]
        E["verify-integration"]
    end

    ORCH --> A
    B --> C
    B --> D
    C --> E
    D --> E
    E --> DONE["Plan complete<br/>Archived changes · accepted source at HEAD"]

    classDef planning fill:#E0E7FF,stroke:#6366F1,color:#1E1B4B
    classDef control fill:#1E3A5F,stroke:#4779AD,color:#FFFFFF
    classDef change fill:#E6F4F1,stroke:#39877A,color:#123C37
    classDef done fill:#DCFCE7,stroke:#39834E,color:#14532D
    class AUTHOR,VALIDATE planning
    class ORCH control
    class A,B,C,D,E change
    class DONE done
```

Unlike a list of loosely related coding prompts, the plan establishes the order
and acceptance criteria before implementation begins. It is the direct input
to execution; no compilation, generated manifest, or separate scheduler is
required.

See [the plan authoring reference](core/plan-authoring.md) for the exact
Markdown format and [an archived implementation plan](openspec/plans/archived/agent-first-architecture-overhaul-plan.md)
for a real example.

## How agents and skills work together

The orchestrator is the sole execution authority. It has no edit or shell
capability of its own. It resolves scope, selects the next eligible change,
dispatches workers, judges evidence, and records the outcome. Workers operate
on one bounded change at a time; no two writers work on the same worktree
simultaneously.

The workflow below repeats for every change in the plan. It depicts the
normal path, the independent review/fix loop, and the release-only handoff.

```mermaid
flowchart TB
    PLAN["Validated Markdown plan"]
    REF["opsx-controller skill<br/>Workflow reference"]
    ORCH["opsx-orchestrator<br/>Scope · sequencing · gates · evidence"]
    PLAN --> ORCH
    REF -. guides .-> ORCH
    ORCH --> NEXT{"Next eligible change?"}
    NEXT -->|None remaining| DONE["Evaluate plan completion"]
    NEXT -->|Human gate| STOP["Stop and report resume instruction"]
    NEXT -->|Authorized| RESOLVE["Read-only scout<br/>Resolve artifacts and baseline"]

    RESOLVE -->|Missing or stale| WRITE["opsx-change-writer<br/>Author or amend missing/stale artifacts"]
    WRITE --> VALID["OpenSpec strict change validation"]
    RESOLVE -->|Already authored and current| SIZING
    VALID --> SIZING{"Authorized split selected?"}
    SIZING -->|Yes| SPLIT["opsx-split-materializer<br/>Commit authorized replacement"]
    SPLIT --> NEXT
    SIZING -->|No| IMPL["opsx-implementer<br/>Implement tasks and gather evidence"]
    IMPL --> REVIEW["opsx-review<br/>Fresh independent read-only review"]
    REVIEW --> DECIDE{"Orchestrator evaluates review"}
    DECIDE -->|Scoped blockers / narrowing| IMPL
    DECIDE -->|Non-converging or stop boundary| STOP
    DECIDE -->|Accepted| ARCH["opsx-archiver<br/>Archive and commit accepted paths"]
    ARCH --> HEAD["Verify clean HEAD<br/>Accepted source and plan"]
    HEAD --> TIER{"Release acceptance?"}
    TIER -->|No| RECORD["Record handoff in run ledger"]
    TIER -->|Yes| AUDIT["opsx-integration-auditor<br/>Independent release handoff audit"]
    AUDIT -->|Ready| RECORD
    AUDIT -->|Scoped repair| HYGIENE["opsx-repo-hygiene<br/>Repair accepted handoff paths"]
    HYGIENE --> AUDIT
    AUDIT -->|Blocking / stop boundary| STOP
    RECORD --> NEXT

    UP["Upstream OpenSpec<br/>propose · apply · verify · archive"]
    UP -. per-change workflow .-> WRITE
    UP -.-> IMPL
    UP -.-> REVIEW
    UP -.-> ARCH

    classDef control fill:#1E3A5F,stroke:#4779AD,color:#FFFFFF
    classDef worker fill:#E6F4F1,stroke:#39877A,color:#123C37
    classDef reference fill:#E0E7FF,stroke:#6366F1,color:#1E1B4B
    classDef decision fill:#FFF1D6,stroke:#BD8B32,color:#593B0C
    classDef stop fill:#FCE7E7,stroke:#B45353,color:#751E1E
    classDef done fill:#DCFCE7,stroke:#39834E,color:#14532D
    class ORCH control
    class RESOLVE,WRITE,IMPL,REVIEW,ARCH,AUDIT,HYGIENE,SPLIT worker
    class UP,REF reference
    class NEXT,DECIDE,TIER,SIZING decision
    class STOP stop
    class DONE,RECORD done
```

### Why the orchestrator can keep working

- **Independent review.** Every review uses a fresh read-only session and a
  frozen candidate diff. The implementer does not review its own work.
- **Evidence-driven correction.** The orchestrator continues corrective rounds
  only while blocking findings shrink by stable identity and closure evidence
  proves the resolved findings. There is no arbitrary numeric round cap.
- **Explicit acceptance.** `poc` checks the core path and mandatory safety;
  `phase` enforces phase success parameters and required gates; `release` adds
  qualification evidence and an independent integration audit before handoff.
- **Durable change boundaries.** An archive-only commit is insufficient:
  the accepted implementation and named plan must be present at `HEAD`,
  and the archiver's clean-`HEAD` handoff must be verified.
- **Scoped autonomy.** The orchestrator continues without routine approval,
  but stops at declared human gates or other canonical stop conditions.
  Delivery is local only: no push, pull request, or merge.
- **Recorded progress.** The run ledger records checkpoints and events;
  `MODE: resume` continues the latest ledger without repeating completed stages.

Release qualification occurs before archive; the release-only audit occurs
afterward. At `poc` and `phase`, the archiver's verified handoff is sufficient;
there is no additional integration-auditor dispatch.

The optional `opsx-split-materializer` branch is outside the ordinary loop. When
exact authority permits a genuinely orthogonal change to be split, it freezes
the donor, updates the tracked plan and dependency bindings, and commits the
authorized replacement before the orchestrator conducts the resulting nodes.
A reviewer verdict or general autonomy alone cannot authorize a split.

For a standalone change, use upstream OpenSpec to author the artifacts first;
the orchestrator then runs the same implementation-to-handoff workflow without
the change-writer.

See [phase protocol](core/phase-protocol.md),
[orchestrator contract](core/phase-agents/orchestrator.md), and the
[interactive agent organization chart](docs/org-chart.html) (open in a browser)
for more detail.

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
`START_CHANGE`, both standalone selectors at once, more than one standalone slug,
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
  (OpenCode command, plus Claude Code, Codex CLI, and DSH skills).
- **`opsx-validate`** — the read-only structural validator for plan documents.
  Run `scripts/opsx-validate <plan>` from a checkout, `~/.local/bin/opsx-validate
  <plan>` after a global install, `.opsx-controller/bin/opsx-validate <plan>`
  after a project install, or `opsx-validate <plan>` when it is on `PATH`. Exit
  `0` means no diagnostics, `1` means at least one diagnostic, and `2` means the
  check could not run.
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
clean. DSH scans `.agents/skills` natively, so its `openspec-*` skills need no
adapter copy.

## Adapters

| Adapter | Supported surfaces | Execution |
|---|---|---|
| **OpenCode** | Eight native agents, the `/opsx-plan` authoring command, the `opsx-controller` skill, support docs, and the shared validator pair. | Executes through `opsx-orchestrator`. |
| **Claude Code** | `opsx-plan-author`, the `opsx-plan` and `opsx-controller` skills, and support docs. | **Authoring only**; does not dispatch plan execution. |
| **Codex CLI** | Plugin/skill bundle and support docs. | **Authoring only**; does not dispatch plan execution. |
| **DSH** | The selectable `OPSX Orchestrator` mode, seven worker presets, a read-only `opsx-explore` scout, support docs in the generated `opsx-modes/` bundle, and the `opsx-controller`, `opsx-plan`, and `opsx-subagent-orchestration` user skills. | Executes through the selected `OPSX Orchestrator` mode. |

Full inventory, installer behaviour, and upgrade cleanup are in
[the adapter reference](docs/adapters.md).

### DSH OPSX modes

DSH selects execution through agent presets shown as modes in the session
picker. The generated `opsx-modes/` bundle declares `OPSX Orchestrator`
(`opsx-orchestrator`), the worker presets (`opsx-change-writer`,
`opsx-implementer`, `opsx-split-materializer`, `opsx-review`,
`opsx-integration-auditor`, `opsx-repo-hygiene`, `opsx-archiver`), and the
DSH-only read-only `opsx-explore` scout. The orchestrator has read/search tools,
`ask_user_question`, the `skill` and `list_subagent_models` tools, and
fixed-preset delegation tools only; workers cannot delegate, and read-only
modes refuse mutating shell commands. Each preset also hides inherited
host-profile tools outside its mode allowlist from its request headers: a
preset-scoped tool restriction masks those global registrations, while
allowlisted capabilities and preset-local rows stay visible and the reserved
`run_code` name is never masked. Read-only modes permit only `git`
and `openspec` read verbs plus safe text search/read commands (`grep`, `rg`,
`ls`, `find`, `cat`, `head`, `tail`, `wc`, `stat`, `file`, `pwd`), with no
pipes, redirection, unquoted globs or braces, wrappers, interpreters, or test
runners; explore and the orchestrator's preflight dispatch are told to use one
simple command per call, reading the branch with
`git rev-parse --abbrev-ref HEAD` or `git status --porcelain=v2 --branch`
rather than `git branch`, and a refusal names an allowed retry form. A refused
check is reported `unqualified`, never passed. The five
writer presets run under DSH's PTC executor (`run_code` plus a generated SDK
for their allowed tools); the orchestrator and read-only presets stay native
and deny `run_code`. Its fixed
delegation tools carry no
baked model definitions; omitted route fields would silently inherit the
orchestrator session's route, so every dispatch passes an explicit
authorized `provider`/`model` chosen by live discovery under the
`sub-agent-models.md` policy, and the mode guard denies route-less
delegation calls. DSH installs no validator. The `/opsx-plan`,
`/opsx-controller`, and `opsx-subagent-orchestration` skills are installed into
DSH's own skill root (`$DSH_HOME/skills` globally or `.dsh/skills` in a
project); upstream OpenSpec 2.x skills stay in `.agents/skills`, which DSH
discovers. The orchestrator loads `opsx-subagent-orchestration` for route
selection and outcome reporting; it never overrides worker presets,
human gates, split authority, fresh review, or the one-writer rule.

The installer activates the generated bundle through DSH's own plugin command
in the selected profile:

```sh
dsh plugin --profile <profile> add link:$HOME/.config/opsx-controller/dsh/opsx-modes
```

Select the profile with `--dsh-profile <name>` or `DSH_PROFILE`; a global
install uses the single initialized profile when only one exists and fails
when the choice is ambiguous. A project install activates only when a profile
is selected. `--no-activate` performs a file-only install, and **Plugins > Add
plugin** in DSH Web is the manual fallback. Then select `OPSX Orchestrator` in
the mode picker and supply `PLAN: <path>` for a plan or `START_CHANGE: <slug>`
(or `CHANGE: <slug>` without `PLAN`) for a standalone already-authored change;
for example `PLAN: docs/plans/example-plan.md` or
`START_CHANGE: example-change`. DSH recomposes preset rows live, but a mounted
preset plugin's module code (including the mode guard) stays loaded until the
DSH host restarts; restart the host after reinstalling the bundle. The
installer warns on a running host that predates the installed bundle and
`--verify` reports `restart required` for it. Tested with DSH `0.2.2-rc.5`;
see the [adapter reference](docs/adapters.md#dsh-opsx-modes) for the full mode,
guard, model-mapping, activation, and skill contract.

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

The OpenCode agents bind to those four roles:

| Role | OpenCode agents |
|---|---|
| `controller` | `opsx-orchestrator`, `opsx-integration-auditor`, `opsx-repo-hygiene` |
| `implementer` | `opsx-implementer`, `opsx-change-writer`, `opsx-split-materializer` |
| `reviewer` | `opsx-review` |
| `archiver` | `opsx-archiver` |

DSH presets do **not** bind role models from this file: `[adapters.dsh]` is
not read by the DSH installer — the orchestrator session keeps the model
selected in DSH, and each worker dispatch names an explicit authorized
provider/model chosen per dispatch under the `sub-agent-models.md` policy
(rules by role class, applied to the live `list_subagent_models` catalog).

For the same role, a configuration-file value outranks its ambient environment
variable. On a first run with no file, the installer seeds only the four base
roles from the environment and succeeds only when all four are supplied; a
seeded file is thereafter authoritative and is never rewritten. Exit `1` means
fix the configuration; exit `2` means the tool could not be run as asked. The
installer invokes `scripts/opsx-models --adapter <name>` from the checkout; the
ladder is defined in `lib/models/resolver.py`. See
[`models.example.toml`](models.example.toml) for the full commented example.

## Migration from the retired runtime

The deterministic `opsx-plan` / `opsx-run` runtime is retired. There is no TOML
compiler, compiled manifest, watcher or autopilot, supervised service,
controller-round distribution, or DSH dispatch shim. The Markdown plan is the
direct input; the read-only `opsx-validate` checker replaces the compile-time
gate. See [adapter support and installer cleanup](docs/adapters.md).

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
`<path>/.opsx-controller/`; DSH adds its support docs and `opsx-modes/` bundle
there, plus `opsx-controller` and `opsx-plan` skills under `<path>/.dsh/skills`.
Select a DSH profile for activation with `--dsh-profile <name>` or
`DSH_PROFILE`; `--no-activate` skips activation. Commit that `.gitignore` (and
any DSH support files you want tracked); `bin/` and `lib/` are ignored. See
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
