## Why

The dsh adapter currently drops configured reasoning variants, leaks generated
model patch files, and reports configured model identity without distinguishing
it from observed runtime identity. Its current patch format also needs
validation against the installed dsh preview release. These gaps undermine
reliable dsh execution and make model benchmarking results misleading.

## What Changes

- Make dsh model overrides use the patch format accepted by the validated dsh release.
- Pass supported role reasoning variants through to dsh, with explicit aliases and diagnostics for unsupported labels.
- Sweep stale opsx-generated dsh model patches before creating a new patch.
- Mark telemetry model identity as configured when it comes from the dsh configuration fallback rather than worker-observed data.
- Document dsh variant behavior, configured-model attribution, the current absence of dsh usage extraction, provider-map revalidation, and the validated dsh patch version.
- Add focused adapter and telemetry tests.

## Capabilities

### New Capabilities

### Modified Capabilities

- `plan-run-observability`: identify telemetry model identity that comes from configured dsh fallback data rather than observed worker output.

## Impact

- `adapters/dsh/bin/opsx-dsh-worker` and its unit tests.
- `lib/orchestrator/telemetry.py` and telemetry tests.
- dsh and observability documentation.
- The existing `plan-run-observability` telemetry contract gains an additive attribution field; existing readers remain compatible.
