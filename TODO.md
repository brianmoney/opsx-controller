# TODO

## User pricing override

Allow users to override or add pricing entries via a personal catalog file that
merges with the repository catalog. Missing files should be a no-op.

## Native OpenCode model configuration

Continue to keep model configuration independent from execution: plan-level
execution is conducted by the native OpenCode `opsx-orchestrator`. The retired
deterministic runtime, TOML compiler/manifests, runner, watcher/autopilot, and
supervised-service runtime are not planned for restoration.
