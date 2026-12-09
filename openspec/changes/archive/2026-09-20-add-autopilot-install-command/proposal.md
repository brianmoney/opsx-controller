## Why

Binding the autopilot systemd user unit to a repository and plan is a manual,
multi-step procedure (runbook step 3): copy the unit template, render the
drop-in with `envsubst`, remember to add the toolchain `PATH` line,
`daemon-reload`, and `enable`. Agents tasked with unattended setup must
hand-roll all of it, and a missed `PATH` line makes the unit exit 2 in a
systemd retry loop (observed 2026-09-19 during the first live autopilot run).
The controller already owns the templates and the runtime; it should own the
binding.

## What Changes

- Add an `opsx-plan autopilot install` subcommand that binds the unit to a
  repository and plan:
  - resolves the plan with the standard precedence and resolves the repository
    from `--repo`/cwd;
  - renders `~/.config/systemd/user/opsx-autopilot.service` and
    `~/.config/systemd/user/opsx-autopilot.service.d/plan.conf` from the
    installed templates, idempotently;
  - embeds an `Environment=PATH=` line derived from the invoking environment
    (the directories that provide `openspec`, the adapter client, and node), so
    the systemd user manager's bare `PATH` no longer breaks preflight;
  - runs `systemctl --user daemon-reload` and optionally `enable`, and never
    `start`s the unit.
- `--print` renders to stdout without writing anything; `--unit-name <name>`
  supports alternate bindings (for example a second per-repo unit) instead of
  the shipped `opsx-autopilot` name.
- Replace runbook step 3 with the command and keep the manual rendering
  procedure as a fallback; point the `opsx-plan-ops` skill (and its codex
  mirror) at it. No change to the autopilot loop, configuration keys, or
  installer packaging.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `plan-operator-cli`: adds a requirement that `opsx-plan autopilot install`
  renders the unit and plan drop-in for a resolved repository and plan,
  embeds the toolchain `PATH`, is idempotent, supports a no-write dry run, and
  never starts the unit.

## Impact

- `orchestrator/opsx-plan.py` and a `lib/orchestrator` module for the new
  subcommand; CLI dispatch and help.
- `tests/orchestrator/` for render, idempotency, `PATH` derivation, dry-run,
  and never-start behavior.
- `docs/opsx-autopilot-runbook.md`, `skills/opsx-plan-ops/SKILL.md`, and
  `adapters/codex-cli/plugin/skills/opsx-plan-ops/SKILL.md`.
- No plan-manifest schema, state-format, or installer-artifact changes.
