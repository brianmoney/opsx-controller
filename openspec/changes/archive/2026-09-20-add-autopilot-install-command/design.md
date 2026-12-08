## Context

See `proposal.md` — Why. The installed runtime tree already carries both
templates (`systemd/opsx-autopilot.service.in`,
`systemd/opsx-autopilot.service.d/plan.conf.in`) and the runbook documents the
manual render procedure this command replaces. The CLI's global `--repo` and
standard plan resolution already apply to every operator command.

## Goals / Non-Goals

**Goals:**

- One deterministic command that leaves the autopilot unit bound, enabled, and
  ready to `start`, for any repository, plan, or unit name.
- Make the systemd-user `PATH` gap structurally impossible to reintroduce.
- Hermetic tests with no real systemd interaction.

**Non-Goals:**

- Starting the unit, changing the autopilot loop or config keys, or altering
  what the installer deploys.
- Provisioning unrelated units (the supervision service keeps its own
  provisioning document).
- Enabling lingering; that stays a documented operator prerequisite.

## Decisions

- **Subcommand under `autopilot`** (`opsx-plan autopilot install`) rather than
  a new top-level command: keeps the autopilot operator surface in one
  namespace and reuses the existing `--repo`/plan resolution. A separate
  `install-service` name was considered and rejected as ambiguous about which
  service it provisions.
- **Templates read from the installed runtime tree**, with the repo copy as a
  development fallback; the template root is injectable so tests do not depend
  on an installation. Rationale: installed data is what the shipped unit
  matches; reading the repo copy silently would let a stale install ship.
- **`PATH` derived from the invoking environment**, filtered to existing
  directories that provide `openspec`, the adapter client, or node, then
  appended to the systemd default directories and de-duplicated. Rationale:
  the caller's shell is the only reliable source of where the toolchain
  actually lives; hardcoding `%h` directories is wrong on other machines. An
  explicit `--path` override was rejected as shifting the same burden back to
  the operator — the problem this command removes.
- **Enable by default, never start**, with `--no-enable` to skip. The runbook
  already treats `enable` as the opt-in step that starts nothing; leaving
  enable to a second command would keep the multi-step burden.
- **Always rewrite the managed files** from the templates with a generated
  header, preserving any other drop-ins in the directory. No merge logic:
  stale hand-edits are overwritten by design, and the manual procedure remains
  the escape hatch for non-standard bindings.
- **Injectable `systemctl` runner and filesystem roots** for tests, matching
  the existing autopilot test seams (`runner`/`now_func`), so no test touches
  the user manager.

## Risks / Trade-offs

- [`PATH` captured at install time goes stale if the toolchain moves] →
  re-running `install` is the documented fix, and a broken unit surfaces as the
  known "OpenSpec CLI not found" journal diagnostic.
- [Operator edits to `plan.conf` are overwritten] → the file carries a
  generated header saying so; `--print` shows exactly what will be written.
- [`--unit-name` can collide with an unrelated unit] → the command only writes
  files for the exact name given and never touches other names.
- [No systemd user session (SSH without lingering)] → install still renders
  files and reports the `systemctl` failure; lingering stays an operator
  prerequisite documented in the runbook.
