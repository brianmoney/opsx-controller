# Adapter and execution model

The native OpenCode `opsx-orchestrator` is the sole execution authority and
conducts markdown plans directly. The deterministic `opsx-plan`/`opsx-run`
runtime, TOML compiler/manifests, autopilot/watcher, supervised-service
runtime, controller-round distribution, and DSH dispatch shim are retired. No
compile or supervisor step is needed.

Other retained adapter surfaces support authoring and configuration only; they
do not dispatch plan execution. Use `core/plan-authoring.md` for the shared
markdown plan guidance. Per-change propose/apply/archive/verify remain upstream
OpenSpec operations.
