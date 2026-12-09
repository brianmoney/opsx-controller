## 1. CLI and implementation

- [x] 1.1 Add an `install` action to the `opsx-plan autopilot` command surface (`--plan`, `--unit-name`, `--print`, `--no-enable`) in the entrypoint, leaving the bare `autopilot` loop behavior and flags unchanged
- [x] 1.2 Implement the install module in `lib/orchestrator/`: resolve the repository and plan with the standard precedence, and locate the unit and drop-in templates in the installed runtime tree with the repo copy as a development fallback (template root injectable)
- [x] 1.3 Render the unit verbatim and the drop-in with `WorkingDirectory`, `Environment=OPSX_PLAN`, and a generated header
- [x] 1.4 Derive the `Environment=PATH=` line from the invoking environment: the directories providing `openspec`, the adapter client, and node, followed by the systemd default directories, de-duplicated in order
- [x] 1.5 Write the rendered files under `~/.config/systemd/user/` idempotently, honoring `--unit-name`
- [x] 1.6 Invoke `systemctl --user daemon-reload` and `enable` (unless `--no-enable`), never `start`, and exit nonzero with an stderr diagnostic on any resolution, render, or `systemctl` failure
- [x] 1.7 Implement `--print` to emit the rendered unit and drop-in to stdout without filesystem writes or `systemctl` invocations

## 2. Tests

- [x] 2.1 Render test: unit and drop-in content for a repo/plan pair, including `WorkingDirectory`, `OPSX_PLAN`, generated header, and a `PATH` line containing the toolchain directories
- [x] 2.2 Idempotency test: two installs of the same repo/plan produce byte-identical files and exit 0
- [x] 2.3 Dry-run test: `--print` writes nothing and performs no `systemctl` calls (injected runner)
- [x] 2.4 Alternate unit-name test: files are named for `--unit-name` and the default unit's files are untouched
- [x] 2.5 Failure tests: unresolvable plan exits nonzero, reports a diagnostic, and writes nothing; a failing `daemon-reload` exits nonzero with a diagnostic
- [x] 2.6 Never-start test: no invocation of `systemctl ... start` on the success path

## 3. Documentation and surfaces

- [x] 3.1 Rewrite runbook step 3 around `opsx-plan autopilot install`, keeping manual rendering as a fallback; update the troubleshooting `PATH` row to point at the command
- [x] 3.2 Update `skills/opsx-plan-ops/SKILL.md` and `adapters/codex-cli/plugin/skills/opsx-plan-ops/SKILL.md` to reference the install command
- [x] 3.3 Update `orchestrator/README.md` and `docs/opsx-plan-operator-workflow.md` autopilot sections with the new subcommand

## 4. Verification

- [x] 4.1 `openspec validate add-autopilot-install-command --strict`
- [x] 4.2 `python3 -m unittest discover -t . -s tests` and `node tests/opencode/test-opsx-usage-emitter.js` pass
- [x] 4.3 Manual smoke via `opsx-plan autopilot install --print` for a resolved plan; confirm the rendering without disturbing the live unit binding
- [x] 4.4 Reinstall with `bash install.sh --global --verify` so the installed runtime carries the subcommand
