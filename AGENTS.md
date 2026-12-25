# AGENTS.md

## Project and execution model

`opsx-controller` supplies OpenSpec plan-level model conduction through the `opsx-orchestrator` role, rendered as the native OpenCode agent and as the DSH `OPSX Orchestrator` mode preset. This is the sole execution authority. The deterministic `opsx-plan`/`opsx-run` runtime, TOML compiler/manifests, single-change runner, autopilot/watcher, supervised-service runtime, controller-round distribution, and DSH dispatch shim have been retired. No compile, manifest, supervisor, or DSH dispatch step is needed. Per-change propose/apply/archive/verify remains upstream OpenSpec work.

Plans are authored in markdown using `core/plan-authoring.md`; standalone already-authored changes use the orchestrator's `START_CHANGE: <slug>` (or `CHANGE` without `PLAN`) invocation. Human gates and exact split authority remain in force. A split requires exact authorization or permission from plan rules and an authorized materializer. The native roles are orchestrator, change-writer, review, integration-auditor, repo-hygiene, split-materializer, implementer, and archiver; OpenCode renders them as native agents and DSH renders them as mode presets, plus the DSH-only read-only `explore` scout.

Model configuration uses `~/.config/opsx-controller/models.toml` and
`<repo>/.opsx-plan/models.toml` (repository-local only inside Git). Precedence
is adapter-specific repository, adapter-specific user, defaults repository,
defaults user, then ambient `OPSX_<ROLE>_MODEL` / `OPSX_<ROLE>_VARIANT`; a file
value outranks the environment and a first-run seeded file is thereafter
authoritative. The installer resolves configuration from the checkout. See
`README.md` for the full ladder and `docs/adapters.md` for installer details.
Worker-level token/cost attribution may be unavailable and is reported
`not reported`, never estimated.

`opsx-split-materializer` is the authorized split writer; `opsx-run` is retired.
Exact split authority is recorded in `split_authorizations` or grounded in explicit plan split rules.
Split authority is not implicit in general autonomy, a reviewer verdict, or a passing audit.

## Delegation

Delegate exploration and bounded edits to subagents where available. `opsx-orchestrator` drives plan-level work; the native workers own authoring, implementation, review, archive, auditing, and scoped hygiene as described in their canonical bodies under `core/phase-agents/`.

## Validation

Run `python3 -m unittest discover -t . -s tests` from the repository root. OpenSpec validation is `openspec validate <change> --strict` or `openspec validate --all --strict`. Check generated native agents with `python3 scripts/generate-phase-agents.py --check`. There is no separate JavaScript emitter suite.

## Phase-agent authoring

The canonical instruction bodies live in `core/phase-agents/` (the eight native roles plus the DSH-only `explore.md` scout). OpenCode renders eight thin templates to eight native agent outputs; DSH renders those eight roles plus `explore` to its generated `opsx-modes/` preset bundle. Edit canonical bodies/templates and run `python3 scripts/generate-phase-agents.py`; never hand-edit generated agent or bundle copies. Use `--check` to detect drift.

## Review, evidence, and safety

Classify findings before fixes: only `introduced_by_diff` earns a scoped fix; adjacent findings become follow-ups and pre-existing findings carry forward. Fix while narrowing: a fresh review continues only when blocking findings shrink by stable identity with closure evidence; new, renamed, split, downgraded, or non-shrinking blockers stop. No numeric dispatch cap replaces this rule; an explicitly supplied wall-clock budget is a runaway guard.

The reviewer owns coverage and adjudicates persisted-field inventory. Evidence consists of paths, commands, exit codes, counts, and git identities; hashes are for out-of-git/cross-host proof. Never echo credentials. Claims are proved from repository content and `HEAD`, not self-report. Human gates are preserved. Delivery is local only: no push, PR, merge, or amend without explicit authority. Post-archive findings are carry-forward items and never reopen archived work.

At `poc`/`phase`, the archiver records clean `HEAD`, accepted revision identity, explicit non-empty implementation paths, and per-path content proof. At `release`, the fresh integration auditor proves reproducibility from `HEAD`. An archive-only commit with accepted source outside `HEAD` is not completion.

Autonomy is scoped. An explicit `HUMAN_GATES` replaces the plan's exact-slug list; unknown slugs fail closed. Splits require an exact authorization or plan-permitted rules with an authorized materializer; general autonomy or a reviewer verdict is not authority. Plans may tighten but never weaken controller safety and evidence requirements.

## Archived history

`openspec/changes/archive/` is tracked durable history and must not be re-ignored. New dated archives are staged and committed with their archive commit. `.opsx-run/` and `.opsx-plan/` remain ephemeral ignored state. The historical 31 archives removed in `f44cb3a` are recoverable from its parent but are not restored by this project change.

## Maintainer deployment

After merging changes to installer or adapter payloads, maintainers deploy/repair the retained inventory with `bash install.sh --global`, then run `bash install.sh --global --verify` to inspect the result; `--verify` only inspects and writes nothing, while `--dry-run` previews without writing. **Do not run `--verify` alone expecting it to repair anything.** A `MISSING` report means the retained artifact is not installed (or was removed); run the install command—it does not mean the installer is broken. The DSH adapter activates its mode bundle through DSH's own plugin command; select the profile with `--dsh-profile <name>` or `DSH_PROFILE` when several initialized profiles exist, and note that `--no-activate` performs a file-only install. The installer deploys supported adapter configuration and native agent/skill payloads only; it no longer installs a deterministic runtime, watcher, DSH worker shim, or systemd service. The installer can delete only artifacts it can attribute; retired runtime sources are gone, so manually remove any surviving `~/.local/bin/opsx-*` retired binaries, retired skill directories, and older `~/.local/lib/opsx-controller/{lib,docs,systemd,samples}` trees. `--verify` reports these as `unattributable, kept` and still exits 0; see `docs/adapters.md` for specifics. Do not delete retained `~/.local/lib/opsx-controller/plan_validator.py`, `~/.local/bin/opsx-validate`, the eight native agent files, the `opsx-plan` command, the `opsx-controller` skill, or support docs. Contributors in their own checkouts should not run maintainer deployment.

## Sandbox discipline

Workers run headless under a sandbox. Do not search parent or external directories; read repo-root `AGENTS.md` and exact repo-relative paths only.
