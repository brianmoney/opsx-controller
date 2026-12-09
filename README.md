# opsx-controller

`opsx-controller` provides model-level OpenSpec plan conduction through the
native OpenCode `opsx-orchestrator`. Write plans in markdown; the orchestrator
coordinates change authoring, implementation, independent review, archive, and
handoff in dependency order.

There is one execution model: model-level conduction by `opsx-orchestrator`.
The deterministic runtime, TOML compiler/manifests, single-change runner,
autopilot/watcher, supervised-service runtime, controller-round distributions,
and DSH dispatch shim are retired. No compile or supervisor step is needed.
OpenSpec's upstream commands and skills continue to own per-change propose,
apply, archive, and verify operations.

## Use

Install the native OpenCode adapter and use the `opsx-orchestrator` agent with a
markdown plan. The standalone route is an already-authored change selected with
`START_CHANGE: <change-id>` (or `CHANGE: <change-id>` without `PLAN`). Plans are
authored against [the plan-authoring reference](core/plan-authoring.md). Human
gates, exact split authority, independent review, and local-only delivery remain
in force; see [AGENTS.md](AGENTS.md) for repository working rules.
`opsx-run` is retired; `opsx-split-materializer` is the authorized split writer
when an exact authorization or plan permission exists.
An exact `split_authorizations` entry names the parent, children, dependencies,
obligation mapping, and aggregate exit.

## Agents and adapters

Eight native OpenCode agents are generated from eight canonical bodies and eight
templates. Other adapter execution/worker distributions have been retired;
remaining adapter materials are limited to supported authoring and configuration
surfaces. See [the adapter reference](docs/adapters.md).

## Documentation

- [Plan authoring](core/plan-authoring.md)
- [Adapter reference](docs/adapters.md)
- [Phase protocol](core/phase-protocol.md)
- [Contribution guidance](CONTRIBUTING.md)

## Tests

```bash
python3 -m unittest discover -t . -s tests
```

## License

MIT — see [LICENSE](LICENSE).
