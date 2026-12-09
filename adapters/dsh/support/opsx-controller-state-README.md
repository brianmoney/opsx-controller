# Opsx Controller Guidance (dsh)

The dsh adapter installs authoring guidance only: this `README.md` and the
shared `plan-authoring.md` reference. It does not install a worker shim, role
files, or an execution runtime.

Use the reference to author compilable implementation plans. It is available
project-first at `.opsx-controller/dsh/plan-authoring.md` and globally at
`~/.config/opsx-controller/dsh/plan-authoring.md`. Keep plan structure,
dependencies, and compile semantics aligned with that client-neutral source of
truth.

Per-change proposal, implementation, and archive work is provided by upstream
OpenSpec commands and skills. Run the upstream OpenSpec CLI directly for those
operations; do not expect this adapter to dispatch workers or execute a plan.
The project `AGENTS.md` remains the native source of project-specific guidance.

The `.opsx-controller/` directory may hold project authoring guidance and other
project-managed state, but this adapter installs no controller state file.
