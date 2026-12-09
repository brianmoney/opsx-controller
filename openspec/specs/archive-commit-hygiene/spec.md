## Purpose

Define the commit hygiene requirements for archive operations when moving OpenSpec changes from `openspec/changes/<change>/` to `openspec/changes/archive/YYYY-MM-DD-<change>/`. The dated archive directory is tracked: the archive move, the change-directory deletion, and the synced specs are committed together in one archive commit so an archived change stays readable from a fresh clone. The `archive(<change>):` commit is required evidence that the archive was durably recorded.

## Requirements

### Requirement: The change directory is inside the explicit archive commit scope

Each archiver SHALL include paths under `openspec/changes/<change>/` and the dated
archive directory `openspec/changes/archive/YYYY-MM-DD-<change>/` in the explicit
archive commit scope it names before mutating files, alongside the existing
members of that scope:

- changed files under `openspec/specs/` created or updated by delta sync
- implementation files from controller-owned archive-scope evidence that live
  outside the change directory

Widening the scope SHALL NOT relax the narrowness guarantee for any other path.
Files that are neither under the change directory, the dated archive directory,
synced `openspec/specs/` paths, nor the trusted implementation set remain out of
scope, and untracked files outside the archive set SHALL remain unstaged.

#### Scenario: Change-directory paths are in scope

- **WHEN** the archiver names its explicit staged set before syncing or moving anything
- **THEN** that set includes `openspec/changes/<change>/` and `openspec/changes/archive/YYYY-MM-DD-<change>/`, and the archiver does not report `ambiguous archive commit scope` merely because the change directory will be deleted and the destination created

#### Scenario: Unrelated dirty files stay out of the commit

- **WHEN** the worktree contains tracked edits or untracked files outside the explicit archive set at archive time
- **THEN** the archiver leaves those files unstaged and the archive commit contains only the explicit archive set

### Requirement: The pre-commit staged-set inspection requires the deletion

The pre-commit inspection of `git diff --cached` SHALL verify the staged set in
both directions: no staged path may fall outside the explicit archive set, and,
when the change directory was tracked before the move, the change-directory
deletions MUST be present.

If the change directory was tracked, was moved, and its deletions are not
staged, the archiver SHALL fail closed and return blocked JSON rather than
creating the commit or reporting `status=archived`. When the change directory
was untracked before the move, absent deletions are expected and SHALL NOT
block the archive.

#### Scenario: Missing deletion blocks the archive

- **WHEN** the archiver inspects the staged set before committing, the change directory was tracked, and the deletions under `openspec/changes/<change>/` are absent
- **THEN** the archiver returns a blocked result naming the unstaged change-directory deletion, and does not create the archive commit

#### Scenario: Extra staged path still blocks the archive

- **WHEN** the staged set contains a path outside the explicit archive set
- **THEN** the archiver fails closed exactly as before this change

### Requirement: Archiver definitions stay consistent across adapters

Every installed `opsx-archiver` worker definition SHALL carry the same
change-directory staging rule, so no supported surface can archive successfully
while another leaves a dirty tree. After this change the OpenCode native agent is
the only installed execution archiver, so the definitions covered are:

- `adapters/opencode/agents/opsx-archiver.md`
- its template `adapters/opencode/agent-templates/opsx-archiver.md.tmpl`
- the canonical body `core/phase-agents/archiver.md` it is rendered from

The Claude Code, Codex CLI, plugin, and dsh archiver definitions are retired with
the controller-round distribution: this change deletes
`adapters/claude-code/agents/opsx-archiver.md`,
`adapters/codex-cli/agents/opsx-archiver.toml`,
`adapters/codex-cli/plugin/agents/opsx-archiver.toml`,
`plugins/opsx-controller/agents/opsx-archiver.md`, and
`adapters/dsh/agents/opsx-archiver.md` with their templates and generator entries.
No requirement SHALL oblige a retired copy to stay consistent, and the retained
OpenCode definition SHALL remain the single definition the others were checked
against.

#### Scenario: Every adapter archives with a clean tree

- **WHEN** a plan run archives a change through the `opencode` adapter
- **THEN** the resulting archive commit contains the change-directory deletion and
  the run can reach `status = done`

#### Scenario: No retired archiver definition remains to drift

- **WHEN** the repository is searched for an installed Claude Code, Codex CLI,
  plugin, or dsh archiver definition
- **THEN** none exists, and no requirement asks for parity with a definition that
  is not installed

### Requirement: Plan-level archive runs require an implementation scope

When the plan-level orchestrator dispatches `opsx-archiver` for a change whose
accepted implementation differs from the archive parent revision, it SHALL pass
the explicit implementation file set in the archive scope.

The implementation scope SHALL be the accepted source manifest for the change,
not the whole worktree and not only the change artifact directory. It SHALL
exclude user-owned files, run state, credentials, and unrelated changes.

#### Scenario: Source differs from the archive parent
- **WHEN** the accepted implementation has tracked or untracked source files
  outside `openspec/changes/<change>/`
- **THEN** the orchestrator supplies those exact paths to the archiver before
  the archive move

#### Scenario: No source differs from the archive parent
- **WHEN** the change has no implementation files outside its own change
  directory and the synced specs
- **THEN** the archive scope may contain only the change directory and synced
  specs

### Requirement: The archiver fails closed on an archive-only scope with pending source

When tracked or untracked source outside the change directory differs from the
archive parent revision, `opsx-archiver` SHALL reject an archive scope that
contains only the archive move and synced specs.

It SHALL return blocked JSON with a reason that names the missing implementation
scope and the pending source paths. It SHALL NOT create an archive-only commit
and report `status=archived`.

#### Scenario: Archive-only scope is rejected
- **WHEN** 41 accepted implementation files differ from the archive parent but
  the archiver receives no implementation scope
- **THEN** the archiver returns blocked with `ambiguous archive commit scope`
  (or an equally specific reason) and commits nothing

#### Scenario: Explicit implementation scope is accepted
- **WHEN** the archiver receives the exact accepted implementation paths and
  they pass the staged-set inspection
- **THEN** it creates the archive commit containing the archive move, synced
  specs, and those implementation paths

### Requirement: An archive-only commit is not completion

The plan-level orchestrator SHALL treat an archive commit whose
`implementation_paths` is zero, while accepted source remains outside `HEAD`, as
not handoff-ready. A genuine artifacts-only change that the orchestrator
expressly scoped with no source is not this case.

The orchestrator SHALL record the archive as durable but SHALL NOT report the
change as delivered, SHALL NOT start the next change, and SHALL NOT report “no
open blockers” unless the operator explicitly waives continuation and that
waiver is recorded.

#### Scenario: Archive-only commit blocks continuation
- **WHEN** the archive commit contains zero implementation paths and the
  accepted implementation remains uncommitted
- **THEN** the orchestrator reports the change as archived but not
  handoff-ready and stops before the next change

#### Scenario: Complete archive commit permits continuation
- **WHEN** the archive commit contains the accepted implementation paths and the
  handoff audit passes
- **THEN** the orchestrator may mark the change complete and select the next
  change

### Requirement: The dated archive directory is staged and committed with the archive commit

Every `opsx-archiver` worker, on every adapter, SHALL stage the dated archive
directory `openspec/changes/archive/YYYY-MM-DD-<change>/` as part of the archive
commit, and SHALL NOT leave it as an untracked or ignored worktree path.

The worker SHALL determine the destination's status by running
`git check-ignore --no-index -q openspec/changes/archive/` before staging. A
non-zero exit means the destination is tracked, the moved directory belongs in
the archive commit, and an archive that leaves it unstaged is a defect.

A directory that has been tracked since before this requirement, because it was
force-added under the previous policy, SHALL be treated exactly like any other
dated archive directory: it needs no exclude rule, no special staging, and no
migration.

#### Scenario: A newly archived dated directory is committed

- **WHEN** the archiver has moved `openspec/changes/<change>` to `openspec/changes/archive/YYYY-MM-DD-<change>` and is preparing the archive commit
- **THEN** `git diff --cached --name-status` lists the paths under `openspec/changes/archive/YYYY-MM-DD-<change>/` as additions, and the archive commit contains them

#### Scenario: The destination probe selects the tracked branch

- **WHEN** the archiver runs `git check-ignore --no-index -q openspec/changes/archive/` in a repository that tracks its archives
- **THEN** the command exits non-zero, the archiver treats the destination as tracked, and it stages the moved directory instead of excluding it

### Requirement: An archive commit is required evidence of completion

The plan-level orchestrator SHALL treat an `archive(<change>):` commit that is
reachable from `HEAD` as required evidence that a change was durably archived.
When an archived change has no such commit, or its recorded commit is not
reachable from `HEAD`, the orchestrator SHALL fail the change rather than mark it
done.

The orchestrator SHALL determine the answer from the repository's ignore state by
asking git whether `openspec/changes/archive/` is covered by an ignore rule,
independent of what happens to be tracked today. This repository's destination is
not ignored, so the archive commit is never downgraded to a corroborating signal.

#### Scenario: Tracked archive destination requires the archive commit

- **WHEN** `openspec/changes/archive/` is not gitignored and a change is archived with no recorded `archive(<change>):` commit, or with one that is unreachable from `HEAD`
- **THEN** the orchestrator fails the change rather than marking it done, because the archive was not durably recorded

#### Scenario: Reachable archive commit satisfies the evidence gate

- **WHEN** a change is archived and its `archive(<change>):` commit is reachable from `HEAD`
- **THEN** the orchestrator accepts that commit as the archive evidence and logs no note about a missing archive commit

### Requirement: The retained archive tree is tracked and readable from a fresh clone

The repository SHALL track the retained archive tree: every file present under
`openspec/changes/archive/` at the time of the back-fill SHALL be committed, and
every dated archive directory created after this requirement takes effect SHALL
be committed with its archive commit. A file that is tracked at `HEAD` is
readable from a fresh clone without the working tree that archived it.

The guarantee is scoped to the tree that is retained, not to a uniform artifact
set. The retained inventory at `b3d8e82` is 46 dated directories; all 46 carry
`proposal.md` and `tasks.md`, 42 carry `design.md`, and 44 carry
`.openspec.yaml`. The back-fill tracks what exists and SHALL NOT fabricate a
missing artifact, so no reader may infer that every dated directory holds every
artifact type.

The 31 dated directories deleted from `HEAD` by `f44cb3a` are outside this
requirement. They remain retrievable from `f44cb3a^`; this requirement neither
restores them nor claims they are unrecoverable.

`openspec/changes/archive/` SHALL NOT be gitignored. Run state SHALL remain
ignored: `.opsx-run/` and `.opsx-plan/` are ephemeral per-run and machine-local
surfaces, not history.

Back-filled archived history SHALL be additive. Adding an archived change
directory SHALL NOT rewrite, amend, or drop existing history, and an archive that
predates this policy SHALL remain readable exactly as committed.

#### Scenario: A fresh clone reads a retained archived delta

- **WHEN** a fresh clone of `HEAD` is inspected with `git ls-tree --name-only HEAD:openspec/changes/archive/` and a retained archived delta is read with `git show HEAD:openspec/changes/archive/<dated-dir>/specs/<capability>/spec.md`
- **THEN** the dated directory is listed as a child entry of that tree and its delta requirement text is present, with no dependence on an untracked working directory

#### Scenario: The tracked tree equals the retained tree

- **WHEN** the tracked archive set is compared with the files present on disk, as `git ls-files openspec/changes/archive` against `find openspec/changes/archive -type f`
- **THEN** the two counts are equal, and no retained archive file is left untracked

#### Scenario: Run state stays out of history

- **WHEN** `git status --porcelain --untracked-files=all` is read after a plan run
- **THEN** `.opsx-run/` and `.opsx-plan/` paths are ignored rather than reported as untracked

### Requirement: The archive commit includes the change-directory deletion and the dated archive destination

Every `opsx-archiver` worker, on every adapter, SHALL stage the removal of
`openspec/changes/<change>/` as part of the archive commit, when the change
directory is tracked at archive time. The archiver SHALL NOT leave the
change-directory deletion as an unstaged worktree modification.

The archiver SHALL determine whether the change directory is tracked by running
`git ls-files -- openspec/changes/<change>` before staging. When that check lists
no files, the change directory was never committed: there is no deletion to
stage, and the archiver SHALL NOT run `git add -A` on that pathspec, since it
would fail with `fatal: pathspec ... did not match any files`.

The dated archive directory SHALL be staged whether or not the change directory
was tracked, because the destination is tracked. An archive therefore always has
something to stage, and no archived change may end with an empty commit.

#### Scenario: Change-directory deletion is committed with the archive destination

- **WHEN** the archiver has moved a tracked `openspec/changes/<change>` to `openspec/changes/archive/YYYY-MM-DD-<change>` and is preparing the archive commit
- **THEN** `git diff --cached --name-status` shows the deletions under `openspec/changes/<change>/` and the additions under `openspec/changes/archive/YYYY-MM-DD-<change>/`, plus any synced specs or trusted implementation files, and nothing else

#### Scenario: Untracked change directory still produces the archive commit

- **WHEN** the change directory was never committed, is moved to the dated archive directory, and no specs or implementation files are in scope this round
- **THEN** the archiver does not attempt to stage a deletion, still stages the moved dated directory, creates the archive commit, reports its id, does not return blocked, and leaves a clean tracked tree

#### Scenario: Tracked worktree is clean after the archive commit

- **WHEN** the archiver returns `status=archived` for a change
- **THEN** `git status --short` reports no tracked modifications and no untracked archive paths left behind by the archive, and the orchestrator's post-archive tracked-tree check passes instead of failing with `post_archive_dirty_tracked`
