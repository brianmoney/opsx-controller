## REMOVED Requirements

### Requirement: The archive destination is never staged or committed

**Reason**: `openspec/changes/archive/` is no longer gitignored. The requirement
existed only to keep an ignored destination out of the archive commit; keeping it
would now forbid the durable record a fresh clone depends on.

**Migration**: Superseded by "The dated archive directory is staged and committed
with the archive commit". A newly archived dated directory is a member of the
explicit archive commit scope and is committed with the archive. The archiver's
step-11 probe (`git check-ignore --no-index -q openspec/changes/archive/`) exits
non-zero in this repository, so the worker takes the tracked branch; that branch
now carries an explicit `git add -- openspec/changes/archive/YYYY-MM-DD-<change>`
in step 13 and a fail-closed check in step 14, and `IMPLEMENTATION_PATHS` needs no
archive-destination entry beyond the dated directory itself.

### Requirement: Archive-commit evidence follows the ignore status of the destination

**Reason**: With the destination tracked unconditionally, the commit is required
evidence in every case. A conditional rule that can tolerate its absence is the
inconsistency this change removes.

**Migration**: Superseded by "An archive commit is required evidence of
completion". A repository that re-ignores the archive destination does not
trigger a runtime rejection: the gate reads the ignore rule, so re-adding the rule
silently restores the permissive behavior this requirement removes. The policy is
held by this repository's regression test
(`tests/test_archive_tracking_policy.py`), which asserts the rule is absent.

### Requirement: The archive commit includes the change-directory deletion

**Reason**: The staged set changes shape. The dated archive destination is now a
member of the archive commit, and the "nothing else in scope produces no commit"
branch no longer exists, because a tracked destination always gives the archive
something to stage. Two of this requirement's scenarios state behavior that the
tracked destination removes, so the requirement is replaced rather than amended.

**Migration**: Superseded by "The archive commit includes the change-directory
deletion and the dated archive destination". The tracked-check, the
never-stage-a-nonexistent-deletion rule, and the clean-worktree guarantee carry
over unchanged; the deletion and the destination are now committed together, and
no archive may end with an empty commit.

## ADDED Requirements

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

## MODIFIED Requirements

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
