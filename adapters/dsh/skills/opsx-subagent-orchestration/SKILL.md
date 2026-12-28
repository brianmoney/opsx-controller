---
name: opsx-subagent-orchestration
description: Guide DSH OPSX Orchestrator sub-agent route selection and outcome reporting within the opsx-controller contract.
---

# DSH sub-agent orchestration

Use this skill in the DSH `OPSX Orchestrator` mode before dispatching a worker.
It governs how you choose among authorized DSH sub-agent routes. It never
changes the plan, worker roles, fixed worker presets, human gates, split
authority, the one-writer-per-worktree rule, fresh review, or the required
evidence.

Act primarily as an orchestrator and delegate substantive work whenever
practical. The fixed `delegate_*` tools accept optional `provider`, `model`,
and `reasoning_effort` fields. **You MUST always pass an explicit authorized
`provider` and `model` on every dispatch — never omit them.** Omitting
`provider`/`model` makes the child silently inherit your own session's route
(the expensive orchestrator model); the mode guard denies a route-less
delegation call. Role mapping is fixed: `delegate_change_writer`,
`delegate_implementer`, `delegate_split_materializer`, `delegate_review`,
`delegate_archiver`, `delegate_integration_auditor`, `delegate_repo_hygiene`,
and `delegate_explore` each start their own worker preset. Model choice never
changes the role, lets a worker delegate, or permits the orchestrator preset
as a child.

Parallelize only where the opsx contract allows it:

- never run two writers against the same worktree;
- never review a moving tree;
- do not split a cohesive change or task merely to fill a slot;
- workers must not spawn their own sub-agents.

## Route selection

1. Before dispatching, read the sub-agent model policy
   `sub-agent-models.md` (project `.opsx-controller/dsh/sub-agent-models.md`
   if present, else `~/.config/opsx-controller/dsh/sub-agent-models.md`). It
   holds stable selection rules by role class — writers, reviewer, read-only
   roles, escalation — not pinned model names, because the authorized catalog
   churns. If the file is missing, apply the rules from this skill.
2. Discover the live catalog: call `list_subagent_models` with no arguments,
   then `provider`, then `provider` + `model` for efforts. The catalog
   changes; never rely on a remembered route.
3. Pick the route the policy's rules select for this worker's class. The
   policy ranks routes on two separate axes — capability tier first (never
   dispatch below the role's required tier, however cheap), then cost
   preference within the tier (DSH exposes no prices; the policy file is
   the operator-maintained ranking). Effort: `high` for writers, `low` for
   read-only roles. Even when only one route is authorized, pass it
   explicitly — never omit because there was no choice.
4. Pass `provider`, `model`, and `reasoning_effort` explicitly in the
   `delegate_*` call. `reasoning_effort` requires `provider` and `model`;
   omitting the effort on an explicit route uses that model's own default
   effort, which is safe — but `provider`/`model` omission is never safe.
5. Escalate only for:
   1. Route failure: retry a transient error once, then switch routes.
      Reconcile any partial writes before re-dispatching a writer.
   2. Capability failure: after two corrective rounds on the same blocker,
      move the implementer to a stronger route.
   3. Review independence: prefer a different model family from the writer,
      if it is at least as capable.
   4. Low-risk read-only work: use the cheapest route that meets the tier.
- Never override to balance load or gather samples.
- Do not switch for spec defects, environment failures, or flaky gates.

If `list_subagent_models` reports that only your own route is authorized (or
no route at all), do not dispatch with omission and do not dispatch to your
own route silently: fail the dispatch, report the catalog state, and let the
operator fix the authorized routes (Settings > Subagent model selection).

## Read-only child probes

A read-only child (`opsx-explore`, `opsx-review`, `opsx-integration-auditor`)
has a narrow shell allowlist. Name one command per call and never ask for
`git branch`, `git branch --show-current`, pipes, redirection, `;`, `&&`,
command substitution, wrappers, interpreters, or test runners. For the branch
name use `git rev-parse --abbrev-ref HEAD` or `git status --porcelain=v2
--branch`; for worktree cleanliness use `git status --porcelain
--untracked-files=all`; for ignore state use `git check-ignore -v .opsx-run`;
list and search with separate `ls`, `find`, `grep`, or `rg` commands. Prefer
the child's `read`, `glob`, and `grep` tools. If a probe is refused anyway,
split it into separate calls or mark the affected item unavailable and never
count the refused check as passed.

## Outcome record

Per run, note in the stage reply: role, route, effort, stop reason,
corrective rounds, and failure cause (`model`, `spec`, `environment`,
`provider`). For reviewers, also note blockers later found that an earlier
review should have caught. Report timing and tokens as `not reported`
unless DSH supplies them.
