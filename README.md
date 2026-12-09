# opsx-controller

`opsx-controller` uses the OpenCode `opsx-orchestrator` as its single execution
authority for plan-level and change-level conduction. See [adapter support and
installer details](docs/adapters.md) and [plan authoring](core/plan-authoring.md).

## Use

There are two native modes: conduct a named Markdown plan change by change, or
select an already-authored standalone change with `START_CHANGE: <slug>` (or
`CHANGE` with no `PLAN`). Supplying `PLAN` with `START_CHANGE`, or selecting more
than one slug, is a fail-closed input error before any worker starts. Upstream
OpenSpec owns per-change propose, apply, archive, and verify.
`opsx-split-materializer` performs only explicitly authorized plan splits.

## Model configuration

Resolution precedence, highest first:

```text
[adapters.<adapter>] repository
[adapters.<adapter>] user
[defaults] repository
[defaults] user
OPSX_<ROLE>_MODEL / OPSX_<ROLE>_VARIANT
```

The files are `~/.config/opsx-controller/models.toml` (user-global) and
`<repo>/.opsx-plan/models.toml` (repository-local, honoured only inside a Git
repository). For the same role, a configuration-file value outranks its ambient
environment variable. On a first run with no file, the installer seeds only the
four base roles from the environment and succeeds only when all four are
supplied; a seeded file is thereafter authoritative and is never rewritten.
Exit 1 means fix the configuration; exit 2 means the tool could not be run as
asked. The installer invokes `scripts/opsx-models --adapter <name>` from the
checkout; the ladder is defined in `lib/models/resolver.py`.

## Agents and adapters

OpenCode execution and the authoring-only adapter boundary are detailed in
[the adapter reference](docs/adapters.md).

## History and run state

`openspec/changes/archive/` is tracked durable history; `.opsx-run/` and
`.opsx-plan/` are ephemeral ignored state.

## Observability and cost

Worker-level token/cost attribution may be unavailable because the
ledger-reservation component was removed with the supervisor; that metric is
reported `not reported`, never estimated.

## Install, upgrade, and cleanup

See [installer inventory, verification, and manual upgrade cleanup](docs/adapters.md#install).

## Tests

```bash
python3 -m unittest discover -t . -s tests
```

## License

MIT — see [LICENSE](LICENSE).
