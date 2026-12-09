# Tasks: track-openspec-archive-history

Every task is complete only when the named command runs and produces the stated
result. Nothing is marked complete here: this file is the implementation
checklist, not evidence.

Ordering rule: the `.gitignore` edit and the back-fill land in **one** commit, and
nothing else lands before them. Removing the ignore rule without staging the 288
untracked archive files leaves a worktree that fails `tracked-tree-clean`
(auditor check 1) and the archiver's step-17 clean-tree check; committing the
back-fill without the rule edit is impossible, because `git add` refuses an
ignored pathset. This is one commit, in the order given by tasks 1.1 → 1.3.

Measured baseline at `b3d8e82`: 46 dated archive directories, 295 files
(251 `*.md`, 44 `.openspec.yaml`, no binaries or symlinks), 2.2 MB; 7 of those
files across 1 directory are already tracked (`92a16d5`), so 45 directories /
288 files (245 `*.md`, 43 `.openspec.yaml`) are the back-fill. The inventory is
**not uniform**: all 46 directories carry `proposal.md` and `tasks.md`, 42 carry
`design.md`, and 44 carry `.openspec.yaml`. The back-fill tracks what exists and
invents nothing. These counts rise by one directory when this change archives
itself.

## 1. Ignore-policy edit and archive back-fill

- [x] 1.1 Delete the ignore rule from `.gitignore`: remove the line
  `openspec/changes/archive/` (line 25, added by `f44cb3a`). Change nothing else,
  so the diff is exactly one removed line. Verify:
  `git check-ignore --no-index -q openspec/changes/archive/` now exits `1`
  (`echo $?`), `git status --porcelain --untracked-files=all --
  openspec/changes/archive | wc -l` reports `288`, `.opsx-run/` and `.opsx-plan/`
  are still ignored (`git check-ignore -q .opsx-run/ && git check-ignore -q
  .opsx-plan/` exits `0`), and `git diff -- .gitignore` shows one removed line.

- [x] 1.2 Stage the archive tree and the rule edit with one explicit pathspec:
  `git add -- openspec/changes/archive .gitignore`. Verify nothing outside that
  set is staged — `git diff --cached --name-only | grep -vE
  '^(openspec/changes/archive/|\.gitignore$)'` prints nothing; the staged set is
  289 paths (`git diff --cached --name-only | wc -l`); every archive path is an
  addition (`git diff --cached --name-status -- openspec/changes/archive | grep
  -v '^A'` prints nothing); and the 7 previously tracked files are absent from
  the staged set (`git diff --cached --name-only | grep -c
  '2026-12-06-fix-worker-permission-denial-reporting/'` reports `0`).

- [x] 1.3 Create the single back-fill commit — the rule edit and the 288 archived
  files, nothing else — with the subject
  `chore(openspec): track openspec/changes/archive/` and a body naming the
  policy reversal, `f44cb3a`'s trade-off, and `92a16d5`'s one-off exception.
  Verify: `git show --stat --oneline HEAD | tail -1` reports `289 files changed`,
  `git rev-parse --abbrev-ref HEAD` is unchanged, and the commit has no parent
  rewrite (`git rev-parse HEAD^` equals the revision that was `HEAD` before this
  task).

- [x] 1.4 Prove the back-fill is complete: `git ls-files openspec/changes/archive
  | wc -l` equals `find openspec/changes/archive -type f | wc -l` (`295` before
  this change archives), and `git ls-files openspec/changes/archive | cut -d/ -f4
  | sort -u | wc -l` equals `ls -d openspec/changes/archive/*/ | wc -l` (`46`
  before this change archives), so every dated directory is represented.

- [x] 1.5 Prove the tracked tree is clean at `HEAD`: `git status --porcelain
  --untracked-files=all -- openspec/changes/archive` prints nothing, and the only
  remaining untracked paths are this change's own authored artifacts, so
  auditor check 1 `tracked-tree-clean` (`git status --porcelain
  --untracked-files=all`) passes for everything the change owns.

- [x] 1.6 Prove a fresh clone can read retained archived history:
  `git ls-tree --name-only HEAD:openspec/changes/archive/ | head` lists dated
  directory names (the `HEAD:<path>/` form enumerates children — verified: it
  prints `2026-12-06-fix-worker-permission-denial-reporting`, whereas
  `git ls-tree HEAD -- openspec/changes/archive` prints only the tree entry
  `openspec/changes/archive` and proves nothing);
  `git ls-tree -d --name-only HEAD:openspec/changes/archive/ | wc -l` reports
  `46` once the back-fill has landed (`1` before it), and
  `git show HEAD:openspec/changes/archive/2026-11-24-add-adaptive-plan-splitting/specs/adaptive-plan-splitting/spec.md
  | head -5` prints that archived delta's requirement text straight from `HEAD`,
  with no working-tree file read.

- [x] 1.7 Add the repository-policy regression guard as
  `tests/test_archive_tracking_policy.py`, a stdlib `unittest` module that locates
  the repository root from its own path and asserts three things: (a)
  `git check-ignore --no-index -q openspec/changes/archive/` exits **non-zero**,
  with a failure message naming the reintroduced ignore rule; (b) the tracked
  archive set **equals** the retained tree as a path set — `set(git ls-files
  openspec/changes/archive)` equals `set(find openspec/changes/archive -type f)`
  and the unique dated-directory path set derived from the tracked list equals
  `set(ls -d openspec/changes/archive/*/)`, asserted in both directions so a
  balanced substitution cannot keep cardinalities equal and pass, with the
  `missing`/`extra` deltas named in the failure message; (c) the probe is
  sensitive rather than vacuous — in a `tempfile` repository whose `.gitignore`
  contains `openspec/changes/archive/`, the same probe exits `0`. No other
  `tests/` path changes.

- [x] 1.8 Prove the guard runs green and cannot pass vacuously:
  `python3 -m unittest tests.test_archive_tracking_policy -v` exits `0` with
  three tests `ok`, and assertion (c)'s fixture demonstrates the flip (probe `0`
  with the rule, probe non-zero without it) inside the same run, so a later
  reintroduction of the rule fails assertion (a) rather than passing silently.
  Verify the guard is discovered by the suite default:
  `python3 -m unittest discover -t . -s tests -p 'test_archive_tracking_policy.py'`
  exits `0`.

- [x] 1.9 Prove the back-fill did not import the `f44cb3a` archives and did not
  lose any: `git diff --diff-filter=D --name-only HEAD^..HEAD` prints nothing,
  `git show
  f44cb3a^:openspec/changes/archive/2026-06-03-add-codex-cli-adapter/proposal.md
  > /dev/null` still exits `0` (the deleted content stays recoverable from
  history), and `git ls-tree -d --name-only HEAD:openspec/changes/archive/ | wc
  -l` reports `46`, not `77` — no deleted archive was restored into `HEAD`.

## 2. Contract delta and canonical Purpose

- [x] 2.1 Confirm the delta is coherent before archiving:
  `openspec validate track-openspec-archive-history --strict` exits `0`, every
  `### Requirement:` title under `## MODIFIED Requirements` in
  `specs/archive-commit-hygiene/spec.md` matches an existing title in
  `openspec/specs/archive-commit-hygiene/spec.md`, and every `## REMOVED
  Requirements` title exists there verbatim (`grep -F` each one).

- [x] 2.2 Replace the canonical Purpose paragraph in
  `openspec/specs/archive-commit-hygiene/spec.md` with the tracked-destination
  framing: the dated archive directory is tracked, the archive move, the
  change-directory deletion, and the synced specs are committed together for
  fresh-clone reproducibility, and `archive(<change>):` is required evidence.
  Verify: `grep -c "Where the dated archive directory is gitignored"
  openspec/specs/archive-commit-hygiene/spec.md` reports `0`, and the new text
  names both "tracked" and "fresh clone".

- [ ] 2.3 After this change archives, verify the canonical spec carries the new
  contract and none of the retired text:
  `grep -c "### Requirement: The dated archive directory is staged and committed with the archive commit" openspec/specs/archive-commit-hygiene/spec.md`
  reports `1`, `grep -c "The archive destination is never staged or committed"`
  reports `0`, `grep -c "never anything under the dated archive directory"`
  reports `0`, and `openspec validate archive-commit-hygiene --type spec
  --strict` exits `0`.

## 3. Forward behavior on the tracked branch

- [x] 3.1 Prove the orchestrator's evidence gate now requires the commit:
  `python3 -c "from pathlib import Path; from lib.orchestrator import groundtruth;
  print(groundtruth.archive_dir_ignored(Path('.')))"` prints `False`, which is
  what makes `verify_direct_archive_done` (`orchestrator/opsx-plan.py:1139`)
  reject an archive with no `archive(<change>):` commit.

- [x] 3.2 Prove the archiver takes the tracked branch and now has an explicit
  action for it: `git check-ignore --no-index -q openspec/changes/archive/; echo
  $?` prints `1`, so step 11's non-zero exit selects "the destination is tracked,
  and the moved directory belongs in the archive commit", and reading
  `core/phase-agents/archiver.md` step 13 confirms that branch is acted on by an
  explicit `git add -- openspec/changes/archive/YYYY-MM-DD-<change>` (never
  `git add -A`) with step 14 failing closed when the staged set holds no
  additions under the dated directory. The body edit is the canonical file only:
  `python3 scripts/generate-phase-agents.py --check` prints `ok: 22 generated
  file(s) up to date` and exits `0`, and no
  `adapters/*/agents/opsx-archiver.*`, `adapters/codex-cli/plugin/agents/`
  archiver copy, or `plugins/opsx-controller/agents/opsx-archiver.md` was
  hand-edited — each is a `python3 scripts/generate-phase-agents.py` output.

- [ ] 3.3 Prove this change's own archive is recorded durably:
  `git log -1 --format=%H --fixed-strings
  --grep="archive(track-openspec-archive-history):"` returns a commit,
  `git merge-base --is-ancestor <sha> HEAD` exits `0`, and
  `git show --name-only --format= <sha> | grep -cE
  '^openspec/changes/archive/[0-9]{4}-[0-9]{2}-[0-9]{2}-track-openspec-archive-history/'
  equals the file count of that dated directory — i.e. the dated directory went
  in with the archive commit rather than staying local.

- [ ] 3.4 Prove the worktree is clean after the archive:
  `git status --porcelain --untracked-files=all` prints nothing (or only
  explicitly allowed operator-owned paths), and both comparisons in task 1.4
  still report equal counts — now `295` plus this change's own dated directory
  on both sides, so the new archive is included rather than left local.

## 4. Documentation and discoverability

- [x] 4.1 Correct `orchestrator/README.md:302-314`: the gitignored case is no
  longer "as in this repo". State that this repository tracks the archive
  destination, that the commit is therefore required evidence, and keep the
  ignored case documented as a non-default repository arrangement. Verify:
  `grep -n "as in this repo" orchestrator/README.md` prints nothing, and
  `grep -n "openspec/changes/archive/" orchestrator/README.md` shows this
  repository named on the tracked side.

- [x] 4.2 Add the policy note to `AGENTS.md`, as a short section immediately
  before `## Maintainer Notes: deploy after every change`, stating that
  `openspec/changes/archive/` is tracked and SHALL NOT be re-ignored, that
  `.opsx-run/` and `.opsx-plan/` are the run-state ignores, and that the archives
  deleted in `f44cb3a` are recoverable from that commit's parent (`f44cb3a^`) but
  are not in `HEAD` and are not restored by this change. Verify:
  `grep -n "openspec/changes/archive/" AGENTS.md` shows the
  new note, `grep -n "f44cb3a" AGENTS.md` shows the deletion rationale and names
  `f44cb3a^` as the recovery point, and
  `grep -n "\.opsx-run/" AGENTS.md` still names the run-state ignore.

## 5. Suites, validation, and guards

- [x] 5.1 Run `python3 -m unittest discover -t . -s tests` from the repository
  root; it exits `0` with no failures and no errors, and the reported `OK`
  (skipped) count is recorded. No baseline test is modified and exactly one test
  file is added: `git diff --name-only <base>..HEAD | grep -c '^tests/'` reports
  `1`, and that one path is `tests/test_archive_tracking_policy.py`, matching
  `## Baseline test modifications` in `design.md`.

- [x] 5.2 Run `node tests/opencode/test-opsx-usage-emitter.js` from the
  repository root; it exits `0` and prints `failed: 0`.

- [x] 5.3 Run `openspec validate track-openspec-archive-history --strict`; it
  exits `0`. If it fails, correct only this change's artifacts and re-run once.

- [x] 5.4 Run `openspec validate --all --strict`; it exits `0` and reports
  `Totals: 30 passed, 0 failed`. (Measured at `b3d8e82` with this change
  authored: `30 passed, 0 failed (30 items)`.)

- [x] 5.5 Run `python3 scripts/plan_validator.py
  openspec/plans/agent-first-architecture-overhaul-plan.md`; it exits `0` and
  prints no diagnostic, proving the plan was not edited and still validates.

- [x] 5.6 Prove the change's commits stay inside the accepted edit set. The only
  allowed paths are `.gitignore`, `openspec/changes/archive/**`,
  `openspec/changes/track-openspec-archive-history/**`,
  `openspec/specs/archive-commit-hygiene/spec.md`, `orchestrator/README.md`,
  `AGENTS.md`, `tests/test_archive_tracking_policy.py`,
  `core/phase-agents/archiver.md`, and the six regenerated archiver renders
  (`adapters/*/agents/opsx-archiver.*`,
  `adapters/codex-cli/plugin/agents/opsx-archiver.toml`,
  `plugins/opsx-controller/agents/opsx-archiver.md`). Verify:
  `git diff --name-only <base>..HEAD | grep -vE
  '^(\.gitignore$|openspec/changes/(archive|track-openspec-archive-history)/|openspec/specs/archive-commit-hygiene/spec\.md$|orchestrator/README\.md$|AGENTS\.md$|tests/test_archive_tracking_policy\.py$|core/phase-agents/archiver\.md$|(adapters/(opencode|claude-code|dsh)/agents/opsx-archiver\.(md|toml)|adapters/codex-cli/(agents|plugin/agents)/opsx-archiver\.toml|plugins/opsx-controller/agents/opsx-archiver\.md)$)'
  prints nothing, and separately `git diff --name-only <base>..HEAD | grep -E
  '^(lib/|orchestrator/opsx-plan\.py$|openspec/plans/)'` prints nothing, while
  `git diff --name-only <base>..HEAD | grep -E '^(core/phase-agents/|adapters/|plugins/)' | grep -vE
  '(^core/phase-agents/archiver\.md$|opsx-archiver\.(md|toml)$)'` prints nothing
  and `git diff --name-only <base>..HEAD | grep -E '^tests/' | grep
  -v '^tests/test_archive_tracking_policy\.py$'` prints nothing — no runtime
  module, no non-archiver phase-agent body, no non-archiver adapter artifact, no
  plan, and no other test.

- [x] 5.7 Prove no history was rewritten or deleted: `git log --oneline` still
  contains `f44cb3a` and `92a16d5` unchanged
  (`git cat-file -t 92a16d5` reports `commit`), the change's commits are ordinary
  non-merge commits on the same branch, and `git diff --diff-filter=D
  --name-only <base>..HEAD` lists only this change's own removed change
  directory (`openspec/changes/track-openspec-archive-history/`), so no archived
  file was deleted and no `f44cb3a` archive was restored.

- [x] 5.8 Prove delivery stayed local: record `git rev-parse origin/main` before
  the first commit and confirm it is byte-identical at the end (measured at
  authoring time: `92a16d5`), while `git rev-parse HEAD` is this change's archive
  commit; the change's own commit range is `git log --oneline b3d8e82..HEAD` —
  not `origin/main..HEAD`, because `origin/main` sits at `92a16d5` and that range
  also lists the four commits between `92a16d5` and `BASE_REV` (`0fd9d47`,
  `8dfef51`, `8c99ca8`, `b3d8e82`), which are not this change's — and every
  commit it lists belongs to this change, and no remote branch was created
  (`git branch -r --contains HEAD` names no branch introduced by this run).
  Nothing was pushed, amended, merged, or force-updated.
  Verify: `git log --oneline b3d8e82..HEAD | wc -l` matches the number of
  commits this change made, `git rev-parse origin/main` still prints
  `92a16d5...`, and `git log --oneline origin/main..HEAD` is the same list
  **plus** those four pre-existing commits.
