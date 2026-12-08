## Why

`openspec/specs/` records what the system requires **now**. It cannot record what
changed, why a requirement was removed, or what the migration path was: that
text exists only in an archived change's delta and design. This repository
gitignores that text (`.gitignore:25`, introduced by `f44cb3a`, 2026-07-26,
which deleted 31 archived changes / 152 files and stated "new archives stay
local"), so an agent-first workflow has no way to answer "what happened here"
from a fresh clone.

The current state is worse than either policy taken consistently. Exactly one
archived directory (7 files, `92a16d5`) is tracked through a one-off force-add
whose own commit message says "no archived change has been tracked since
`f44cb3a`. That makes an archived change reproducible only from the working tree
it was archived in, not from a fresh clone." The other 45 dated directories —
288 files — are untracked, while the whole archive tree occupies 2.2 MB on disk.
So `HEAD` carries a partial record that reads as an arbitrary exception, and the
rest of the history is local-only.

The July 2026 rationale was presentation: prose-heavy archives made the
repository read as personal workflow output to a first-time visitor. That
concern is solvable in a sentence of documentation. Discarding reproducibility
is not: the record is absent from every clone, so a reader who needs it must
first locate the commit that deleted it. The 31 archives `f44cb3a` deleted are
still retrievable that way — `git show
f44cb3a^:openspec/changes/archive/2026-06-03-add-codex-cli-adapter/proposal.md`
reads one of them in full — but they are not in `HEAD`, and restoring them is a
separate decision this change deliberately does not take.

This is an operator-directed policy reversal, not a refactor: archived change
history is the durable record and belongs in history; `.opsx-run/` and
`.opsx-plan/` remain ephemeral and remain ignored.

## What Changes

- Remove `openspec/changes/archive/` from `.gitignore` (line 25).
- Back-fill the existing archive history in the same commit: the 288 untracked
  files across the 45 untracked dated directories become tracked, and the one
  already-tracked directory becomes ordinary (no special handling).
- Add a repository-policy regression test that fails if the ignore rule comes
  back or the back-fill leaves anything on disk untracked.
- Make the archival contract unconditional in `archive-commit-hygiene`:
  - the dated archive directory `openspec/changes/archive/YYYY-MM-DD-<change>/`
    is staged **and committed** with the archive commit, instead of never being
    staged;
  - the `archive(<change>):` commit is required evidence of completion, with the
    "ignored destination tolerates a missing archive commit" branch retired;
  - the dated archive directory becomes a member of the explicit archive commit
    scope;
  - the change-directory-deletion requirement is replaced so that its staged set
    includes the dated archive directory, its scenarios no longer say "never
    anything under the dated archive directory", and no archived change can end
    with an empty commit.
- Add a requirement recording that the archive tree retained on disk is tracked
  and readable from a fresh clone at `HEAD`, while run state stays ignored.
- Correct the prose that states this repository gitignores the archive
  (`orchestrator/README.md:302-314`) and add a short policy note to `AGENTS.md`
  so a future maintainer cannot silently re-add the ignore rule.
- **BREAKING** (operational, archive-time): an archive that leaves its dated
  directory unstaged is now an incomplete archive, and an archived change with
  no reachable `archive(<change>):` commit now fails instead of being logged as
  a note.

## Capabilities

### New Capabilities

<!-- None. This change amends an existing capability and introduces no new one. -->

### Modified Capabilities

- `archive-commit-hygiene`: the destination is staged and committed rather than
  never staged; the archive commit is unconditional required evidence; the dated
  archive directory joins the explicit archive commit scope; a new requirement
  records tracked, fresh-clone-readable archive history.

`codex-cli-adapter` is **not** listed: its archiver requirement already says the
archive commit contains "both the change-directory deletions and the dated
archive directory" (`openspec/specs/codex-cli-adapter/spec.md:131`, `:141`).
That text is unsatisfiable today and becomes correct under this change, so it
needs no delta. See `design.md` — Decisions — for the full reasoning.

## Impact

- `.gitignore` — one line removed; `.opsx-run/` and `.opsx-plan/` stay ignored.
- Repository history — one additive back-fill commit carrying the 288 archive
  files still untracked at authoring time (245 `*.md`, 43 `.openspec.yaml`)
  across 45 dated directories, plus `.gitignore`. No file is deleted and no
  history is rewritten.
- `openspec/specs/archive-commit-hygiene/spec.md` — Purpose paragraph replaced
  (a delta's `## Purpose` is ignored for an existing capability, so this is
  edited directly, as OpenSpec documents) and requirements updated through the
  delta.
- `orchestrator/README.md` — the "as in this repo" gitignored branch corrected.
- `AGENTS.md` — short policy note making the decision discoverable.
- `core/phase-agents/archiver.md` — the tracked branch gains its missing staging
  action (step 13 issues an explicit `git add -- <dated destination>`; step 14
  fails closed when it is absent), and the six rendered `opsx-archiver` copies
  under `adapters/` and `plugins/` are regenerated from it. The decision probe
  itself is unchanged.
- No source code, no `lib/orchestrator/` or `orchestrator/` change, no
  non-archiver phase body or adapter template change, no implementation-plan
  change. One new test file, `tests/test_archive_tracking_policy.py`, is the only
  `tests/` change.
- Future archives get larger: every archived change's directory now enters
  history. Expected cost is the same order as the current 2.2 MB.
