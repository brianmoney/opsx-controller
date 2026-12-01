# opsx-controller

**Write the plan in markdown. Drive it to done — implement, review, re-review
until clean, archive — unattended.**

Driving a change through a coding agent usually means babysitting it: prompt
implement, then review, then re-prompt implement when review finds something,
then remember to archive once it's clean. Repeat per change, while holding the
dependency order in your head.

`opsx-controller` takes over at that line. You write a plan in markdown — in the
tool of your choice, or by hand. `opsx-plan` compiles it into a dependency
graph, authors each change, and loops implement → review until a review comes
back with zero findings, then archives it — verifying against ground truth at
every step and failing closed when anything is ambiguous. Plan runs use direct
dispatch: OpenCode, Claude Code, and dsh each ship the stage invokes that drive
the loop, while Codex CLI plan-run is unsupported. `opsx-plan compile` supports
OpenCode and Claude Code. A plan missing any of `implement_invoke`,
`review_invoke`, or `archive_invoke` fails closed at load time, naming the keys
it needs — there is no fallback execution path.

```bash
$EDITOR openspec/plans/my-plan.md                                          # you write this
opsx-plan compile openspec/plans/my-plan.md                                # markdown -> DAG (default output: openspec/plans/my-plan.toml)
opsx-plan run --dry-run                                                    # inspect the order and gates
opsx-plan run                                                              # drive it
```

## What you write, and what the loop does

You keep the vision. The loop takes the tedium.

| Stage | Who | What happens |
|---|---|---|
| the plan | **you** | A markdown document: what should exist, why, in what phases, and what "done" means. Authored anywhere — a chat with a model, an editor, a napkin. |
| `compile` | opsx-plan | Turns that markdown into a TOML dependency graph, and activates it. |
| `create` | worker | Authors each OpenSpec change — proposal, tasks, spec deltas — then **stops and waits for your `opsx-plan accept`** before anything is driven. |
| `implement` | worker | Applies one bounded change. |
| `review` | worker | Any critical, warning, *or* note finding sends the work back to `implement`. |
| `archive` | worker | Only after a fresh zero-finding review, and only once the change directory has actually moved into `openspec/changes/archive/`. |

**You never hand-author an OpenSpec change.** OpenSpec is the representation the
loop works inside, not a format you write. It needs to be initialized in the
repo once (see Quick start); after that you write markdown plans.

The run below drove 10 changes to completion in one session, unattended:

![opsx-plan report output showing 10 of 10 changes completed, 100% success rate, 386m8s total duration, and a model leaderboard](docs/images/report.png)

## Why it exists

- **Unattended, not unsupervised.** The loop runs without you, but every phase
  transition is verified against the repository, not against what the agent
  claimed it did.
- **The review gate is strict.** Any critical, warning, *or* note finding is
  blocking. In the run above, review sent work back on 65.5% of review stages
  — that is the gate doing its job, and it is why 10/10 changes archived clean.
- **Fails closed.** Ambiguous archive scope, unparseable phase output, or a
  change that stops making progress stops the run instead of guessing.
- **Resumable.** State is durable per change. Interrupt a run and re-run it;
  it picks up where it left off.
- **Client-portable.** The same controller contract runs on multiple coding
  clients, so switching clients does not mean rewriting the workflow.
- **Measurable.** Every stage emits telemetry, so you can compare model
  combinations on rounds, duration, first-pass rate, and cost.

## How it works

```mermaid
flowchart LR
    M[plan.md<br/>you write this] --> C[compile]
    C --> P[TOML<br/>dependency DAG]
    P --> R{Next ready<br/>change}
    R --> N[create]
    N --> G{accept}
    G --> I[implement]
    I --> V[review]
    V -->|findings| I
    V -->|zero findings| A[archive]
    A --> R
    R -->|all done| D[branch + PR]
```

The orchestrator is deliberately a deterministic script, not an agent. All LLM
judgment stays inside the implement, review, and archive workers. The
orchestrator only does ordering, dispatch, verification, retry policy, and
durable bookkeeping.

`create` is verified against the repository the same way every other stage is:
the change is not considered authored until its artifacts exist on disk. By
default (`review_created = true`) the run pauses there for you to read what the
system decided your plan meant, and continues on `opsx-plan accept`.

Underneath, the per-change controller contract is client-neutral. `opsx-plan`
sequences the DAG; the controller handles exactly one change at a time:

- drives exactly one OpenSpec change per controller invocation
- persists durable per-change state
- loops implement → review → implement until review is clean
- treats any critical, warning, or note finding as blocking
- auto-archives only after a fresh zero-finding review
- fails closed when archive scope or phase output is ambiguous

## Reports and dashboards

Every stage of every run is recorded. `opsx-plan report` prints deterministic
tables (add `--json` for machine-readable output); `opsx-plan dashboard`
generates a self-contained static HTML file with no external assets.

```bash
opsx-plan report                      # tables, as pictured above
opsx-plan report --json               # same data, machine-readable
opsx-plan dashboard                   # -> .opsx-plan/dashboards/<plan>.html
```

![opsx-plan HTML dashboard showing a plan summary card and a model leaderboard comparing implementer, reviewer, and archiver model combinations](docs/images/dashboard.png)

`report` filters with `--change`, `--run-id`, `--stage`, and `--model`;
`dashboard` filters with `--change` and `--run-id`.
The model leaderboard is the point: it scores implementer/reviewer/archiver
combinations against each other on the same plan, which is how you decide what
to run next time. See the [Model Efficiency
Workflow](core/model-efficiency-workflow.md) for that benchmarking loop.

> The `—` and `unresolved` entries above are honest output, not placeholders:
> that run's workers reported no token usage (`unresolved_reason: "usage
> unavailable"`), so cost could not be estimated. Token capture is what the
> later telemetry work added; runs with usage data populate these columns. A run
> total with unpriced stages is never `$0`: report the priced subtotal and the
> unpriced-stage count instead.

## Quick start

Requires Python 3.11+ (the orchestrator uses `tomllib`), git, the
[OpenSpec](https://github.com/Fission-AI/OpenSpec) CLI >= 1.7, and a supported
coding client. There is nothing to pip install — the orchestrator is
stdlib-only.

> **OpenCode and Claude Code can compile plans; all four adapters install the
> orchestrator to `~/.local/bin/`.**  `opsx-plan compile` supports `--adapter
> opencode` (the default) and `--adapter claude-code`.  Every adapter's global
> installer deploys `opsx-plan` and `opsx-run` to `~/.local/bin/` via a shared
> installer helper.  `opsx-run` (single-change `run-one`) is pinned to
> OpenCode; Claude Code and dsh run one authored change through a plan manifest
> with `opsx-plan run`.  Codex CLI plan-run is unsupported — the adapter defines
> no default stage invokes, so a codex-cli plan that relies on adapter defaults
> fails closed at load time, naming the keys it needs.
> See [docs/adapters.md](docs/adapters.md#choosing-an-adapter).

**1. Clone and configure models.**

```bash
git clone https://github.com/brianmoney/opsx-controller.git
cd opsx-controller
python3 orchestrator/opsx-plan.py models init   # seeds ~/.config/opsx-controller/models.toml
$EDITOR ~/.config/opsx-controller/models.toml
```

Roles are `controller`, `implementer`, `reviewer`, and `archiver`, resolved per
adapter. Installers and plan runs fail closed with guidance if no model
resolves.

**2. Install the adapter for your coding client.**

```bash
bash install.sh --global      # installs opencode, claude-code, codex-cli, and dsh
```

The repo-root `install.sh` installs every adapter plus the shared orchestrator
in one invocation. It accepts the same flags as the individual adapter
installers:

- `--global` — install globally (adapter config under `~/.config`, orchestrator
  to `~/.local/bin` and `~/.local/lib`).
- `--project /path/to/repo` — install into a single project instead. The
  shared orchestrator is installed self-contained under
  `<project>/.opsx-controller` (executables in `bin/`, runtime in `lib/`), so
  `opsx-plan` runs from the project without needing the checkout.
- `--only <adapters>` — comma-separated subset, e.g.
  `bash install.sh --global --only opencode`. Defaults to all four.
- `--verify` — run each adapter's verification path and report missing
  artifacts.

Individual adapter installers remain directly runnable, e.g.
`bash adapters/opencode/install.sh --global`. Use `--project /path/to/repo`
instead of `--global` to install into a single project. Install the adapter
for whichever coding client you plan to use (or more than one — they coexist).
Every adapter's global installer deploys `opsx-plan` and `opsx-run` to
`~/.local/bin/`.

**3. Initialize OpenSpec in your project, once.**

```bash
cd /path/to/your/repo
openspec init          # only if the repo has no openspec/ directory yet
```

This is the one time OpenSpec is something you set up. From here you write
markdown plans; the loop authors the changes.

**4. Write a plan, compile it, and run.**

```bash
$EDITOR openspec/plans/my-plan.md
opsx-plan compile openspec/plans/my-plan.md
opsx-plan doctor                      # preflight checks
opsx-plan run --dry-run               # review the DAG and gates first
opsx-plan run
```

`compile` activates the plan it just wrote, so there is no separate `opsx-plan
use` step — that command is for switching between existing manifests. For
worked examples of what a plan document looks like, see the real ones in
[`openspec/plans/archived/`](openspec/plans/archived), each paired with the
TOML it compiled to.

Always review the DAG with `--dry-run` before an unattended run. For a single
already-authored change, skip the plan manifest entirely with
`opsx-run <change-id>`.

### Driving a single change

| Surface | Use it for |
|---|---|
| `/opsx-ship <change-id>` | Interactive, model-orchestrated path for one already-authored change: author any missing required artifacts, implement, verify, review, then archive — in one invocation, with every unit of work delegated to a sub-agent. Accepts an optional inline `STEPS:` block as the authoritative order; otherwise it uses the change's `tasks.md` order, and an optional `RETRIES: <n>` override for its in-memory retry budget (default `3`, max `10`). It discovers one OpenSpec store id and threads `--store` through the whole lifecycle. The conductor has no edit or shell capability and cannot inline-mutate; known MCP mutation tools are disabled as defense-in-depth, exposed MCP write tools never block a run, read-only MCP tools stay available, and even read-only shell inspection is delegated. Operational on the OpenCode and Claude Code adapters; the Codex CLI adapter ships the skill but it fails closed as unsupported, because Codex cannot dispatch a separately writable sub-agent beneath a read-only conductor. This is a separate legacy conductor contract, not the approved standalone path for one already-authored change (see below). |
| `opsx-run <change-id>` | Deterministic single-change controller entrypoint (OpenCode-pinned): drives one change through the durable implement → review → archive loop with its own `max_rounds` budget, fail-closed gates, and persisted state. |
| `opsx-plan` | Deterministic plan-level entrypoint: sequences a compiled plan's whole dependency graph. |

`/opsx-ship` owns no durable state, phase machine, or plan manifest and does not
change `opsx-plan` or `opsx-run`; those remain the controller entrypoints.

For a model-orchestrated **plan-level** path, select the `opsx-orchestrator`
agent on OpenCode. It reads a markdown plan directly and drives each change in
dependency order, delegating authoring to `opsx-change-writer`, implementation
to `opsx-implementer`, fresh review to `opsx-review`, and archiving to
`opsx-archiver`. The orchestrator holds no edit or shell capability. This is
the interactive counterpart to the deterministic `opsx-plan` / `opsx-run`
entrypoints, not a replacement for them.

That run is autonomous by default: every planned change outside the resolved
human-gate set is driven end-to-end — authoring, implementation, scoped fixes,
evidence disposition, local commits, and intake — without asking for an internal
repository, evidence, commit, or intake decision. The stop list is the plan's
optional `human_gates` frontmatter list of exact change slugs, overridden by an
explicit `HUMAN_GATES` input and empty when neither is supplied; an unknown slug
is a fail-closed authoring defect. `human_gates` is a model-level plan field read
by `opsx-orchestrator`, distinct from the compiled-manifest `pause_before` gate
that `opsx-plan` / `opsx-run` consume: a plan may use both, neither substitutes
for the other, and `human_gates` adds no manifest key.

One cohesive feature is one node by default. Before implementation the
orchestrator records an **advisory** sizing observation from
[`core/plan-authoring.md`](core/plan-authoring.md) — roughly three named
surfaces, three pages/endpoints, five acceptance scenarios, twelve tasks, and
around a thousand production lines. Those counts are observations, not gates;
the only split triggers are genuinely orthogonal capabilities or independent
deploy/rollback units. Optional split machinery remains exact when used and is
never required for an ordinary change. A plan may declare a per-node
`**Acceptance:**` override; acceptance defaults to `poc`, and `poc` and `phase`
run the same stages and handoff.

Every finding is classified first: only `introduced_by_diff` earns a scoped fix,
`adjacent_scope` becomes a proposed new slice or follow-up, and `pre_existing`
is a carry-forward item. A fresh independent reviewer reviews a frozen diff every
round; the first review is full-scope and each re-review covers the corrective
diff plus its regression surface. Convergence is **fix while narrowing**: after a
fix, a fresh review continues only when the current blocking set is a proper
subset of the previous set with named closure evidence. An empty set archives; a
new, renamed, split, or downgraded blocker — or no shrink — stops the cycle and
reports the residual, evidence, and operator options. An operator may explicitly
authorize more fix rounds for one change. There is no `cap_override`, no numeric
review or dispatch cap, and no corrective-budget inheritance; the only runaway
guard is a genuine elapsed wall-clock deadline — the optional `BUDGET` invocation
value or an explicit plan wall-clock budget, measured as execution-elapsed time
excluding human wait — not an unchanged-diff rule, and a non-shrinking or new,
renamed, split, or downgraded blocker still stops the cycle.

A split is allowed only from an exact `split_authorizations` frontmatter entry
naming the parent, exact child slugs, child dependencies, an obligation map
assigning every parent obligation to one child, and an aggregate exit, or from
the plan's own split rules through the materializer.
`opsx-split-materializer` is the single authorized writer: it freezes a
restorable donor with source/evidence hashes and lineage, revises the tracked
plan to contain only the chosen nodes, rehomes only the authorized candidate
paths, binds a local commit, and verifies the compiled graph before any child
starts. It never archives or spec-syncs the parent and never reuses its
checkmarks as child acceptance. General autonomy, a reviewer verdict, a passing
audit, and a supervisor role do not grant split authority; with neither an exact
authorization nor a cited plan permission, or without an authorized materializer,
the orchestrator records a proposed re-scope/authority decision and narrows or
carries the remainder forward.

Controller specs set the floor for a run: a plan may add a gate, narrow a scope,
or raise an evidence bar, but never lower a mandatory gate or weaken a hard
handoff check, and a loosening provision is void and recorded as plan drift.

A standalone model-level change runs on the approved path through a configured
`opsx-orchestrator` invocation with `START_CHANGE: <change-id>` — or
`CHANGE: <change-id>` with no `PLAN` — which drives one already-authored change
by slug with no compiled manifest and no mandatory split, honors the resolved
human-gate set — validating it against that one selected slug, so a matching gate
stops before dispatch and any other slug fails closed — and defaults to the `poc`
tier with an optional explicit tier that never lowers a mandatory gate. It does
not need `opsx-plan compile`.
`opsx-run` remains the deterministic single-change controller entrypoint.
`/opsx-ship` is a separate legacy conductor contract and is not the approved
standalone path.

### Handoff: archiver record at poc/phase, audit at release

Archiving a change does not make the repository ready for the next one.

At `poc` and `phase`, the archiver returns a clean-`HEAD` record: the verified
final `HEAD`, the immutable accepted revision or tree/diff identity, the
explicit non-empty `implementation_paths`, and per-path content proof (accepted
mode, type, and blob identity, or intentional deletion, compared with the same
path at final `HEAD`) for each accepted source path and for the plan when one is
named. The record also carries the tracked worktree status measured at that same
final `HEAD`. The orchestrator verifies the exact revision; there is no separate
verification-only dispatch.
Already-committed accepted source in an ancestor is allowed without amend or
re-commit, provided final `HEAD` contains the reviewed versions and lineage. A
named plan absent from final `HEAD` blocks; a standalone run with no plan named
has no plan-at-`HEAD` requirement and never falls back to a different plan.

At `release`, a fresh, read-only `opsx-integration-auditor` independently proves
or disproves that the next change can start reproducibly from `HEAD`. It runs
nine checks:

1. `tracked-tree-clean`
2. `source-manifest-at-head`
3. `plan-at-head`
4. `archive-commit-implementation-paths`
5. `run-state-ignored`
6. `evidence-at-head`
7. `next-change-readiness`
8. `local-only-delivery`
9. `fresh-checkout-checks`

It returns exactly `status`, `checks`, `blockers`, and `next_action`; `status` is
derived from the checks and bound to the verified `HEAD` in each check's
evidence, with no shadow verdict. A blocked audit is split by `repair.owner`:
repository repairs go to `opsx-repo-hygiene`, which repairs in phases — a safe
baseline commit of the accepted implementation pathspecs the record named, the
plan, and the `.opsx-run/` ignore entry proceeds even while an evidence question
is still open, then a bounded evidence phase adds or supersedes evidence while
preserving historical originals byte-for-byte — while a plan-reachable
`resolve-slug-collision` blocker is resolved at plan level by the orchestrator
with no repository mutation. An out-of-plan change occupying the planned slug is
an `operator-decision` stop, because no worker may archive, rename, move, or
rewrite an external change. A fresh audit confirms a repair.

An unauthored next change is not an intake blocker — its proposal is authored
after handoff releases it — and `local-only-delivery` replaces the old
`branch-upstream` check, so a committed local branch with no remote upstream is
handoff-ready. Delivery never pushes, opens a remote branch or pull request, or
merges; an existing upstream is informational only.

The verified handoff result is recorded in the run ledger and the final report.
The orchestrator will not report "no open blockers" while the handoff is not
ready. A finding discovered after archive is recorded as a carry-forward item —
with its archived origin, locus, evidence, impact, and disposition — instead of
reopening the archived change or inserting an unplanned change mid-plan.
Remaining carry-forwards are reported when the plan's changes finish.

**An archive-only commit is a stop, not a handoff.** If the archive commit
carries zero implementation paths while accepted source remains uncommitted, the
change is archived but not delivered. An operator waiver to archive without
committing source is recorded verbatim and does not authorize the next change;
the run continues only after the operator grants authority to commit the
implementation and a fresh handoff verification passes. Post-archive work must
not silently rewrite accepted or prior source.

## Documentation

| Guide | What it covers |
|---|---|
| [Operator Workflow](docs/opsx-plan-operator-workflow.md) | The full operator loop: activation, `doctor`, budgets, manual gates, logs, notifications, branch/PR delivery |
| [Plan-Authoring Reference](core/plan-authoring.md) | How to write compilable markdown implementation plans for `opsx-plan compile` |
| [Adapter Reference](docs/adapters.md) | Per-client install and packaging for OpenCode, Claude Code, Codex CLI, and dsh |
| [Orchestrator Reference](orchestrator/README.md) | Manifest schema, execution model, retry policy, adapter support |
| [Model Efficiency Workflow](core/model-efficiency-workflow.md) | Benchmarking model choices with telemetry, reports, and dashboards |
| [Controller Contract](core/controller-contract.md) | Lifecycle, phase order, stop conditions |
| [State Schema](core/state-schema.md) | Durable state expectations and resume behavior |
| [Phase Protocol](core/phase-protocol.md) | Input/output contracts for implement, review, archive |

## Layout

- `core/`: client-neutral controller contract, state schema, and phase protocol
- `orchestrator/`: `opsx-plan` deterministic plan-level orchestrator
- `docs/`: operator workflow, adapter reference, and benchmarking guides
- `adapters/`: per-client commands, agents, installers, and templates for
  `opencode`, `claude-code`, `codex-cli`, and `dsh`
- `plugins/opsx-controller/`: Claude Code plugin package for `--plugin-dir` and
  marketplace packaging
- `skills/`: Vercel `npx skill` packages — `opsx-controller` (discovery and
  guided use), `opsx-plan-manifest` (authoring/auditing plan TOMLs), and
  `opsx-plan-ops` (operating, triaging, and recovering `opsx-plan` runs)

## Running the tests

Two suites, both dependency-free:

```bash
python3 -m unittest discover -t . -s tests
node tests/opencode/test-opsx-usage-emitter.js
```

Both run in CI on every push and pull request. See
[CONTRIBUTING.md](CONTRIBUTING.md) for how changes to this repo are expected to
flow, and [SECURITY.md](SECURITY.md) for what permissions the workers run with.

## License

MIT — see [LICENSE](LICENSE).
