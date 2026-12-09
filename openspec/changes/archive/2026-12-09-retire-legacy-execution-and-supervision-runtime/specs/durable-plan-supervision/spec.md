## REMOVED Requirements

### Requirement: The supervisor ledger stores jobs, actions, and incidents under a versioned schema

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The protected job policy is versioned and revised only explicitly

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Supervision records have durable identities linked to existing runs

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The ledger lives in trusted storage outside any writable worktree

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The journal records intent before side effects and reconciles evidence

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Ledger writes are transactional and survive interruption

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: At most one supervised job owns a worktree

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The supervisor ledger does not change legacy execution state

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The supervision contract is documented as a client-neutral reference

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: A gated change's approval authority is human-only unless explicitly delegated

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The job policy carries versioned model-selection and allowlist payloads

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The model policy separates the allowlist-exempt supervisor from allowlisted supervised dispatch roles

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Dispatch model identity is action evidence with pure mismatch and retention decisions

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The trust root is the local OS owner and every model session runs in the worker domain

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Operator authority and worker actions use separate endpoints

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Service assets live outside the worktree and the repo copy is untrusted

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Backend capability detection fails closed

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: An activation probe is mandatory before supervision is enabled

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The contract documents the selected backend and the rejected alternatives

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The authority store is an explicit, validated service-owned file

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The restricted-process launcher is authenticated before use

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The activation probe requires verifiable execution evidence

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Repository-controlled code never executes as the service identity

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Permanent job ownership is distinct from the worktree execution lock

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The worktree execution lock enforces mutual exclusion between mutating processes

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Lock ownership is fenced by process identity, not a bare PID

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Stale owners are fenced only after verified quiescence

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Supervised executions persist fencing records in the supervisor ledger

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Lock release is durable or it is reported as failed

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Approval and acceptance receipts do not require the execution lock

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Ordinary runs use the lock without the supervision backend

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The job policy carries a versioned budgets and deadlines payload

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Every dispatched supervised model call is budget-counted against per-action and total limits

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Budget is reserved before dispatch and reconciled afterward without double billing

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Unknown or interrupted usage is retained and unpriceable dispatch is blocked

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Budget and incident-attempt accounting survives plan reset

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Execution deadlines exclude expected human waits

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Budget increases are explicit operator policy revisions

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Hard cost limits are enforced with stated headroom rather than false precision

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Transient budget failures use bounded backoff and human blockers are actionable state

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The broker is the sole approval authority for registered supervised jobs

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Approval and acceptance receipts bind to the exact checkpoint and material revision

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: A protected manifest snapshot and external registration record anchor supervised identity

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Resume revalidates material gate inputs before dispatch

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Supervised resets are bounded and worker-initiated resets are refused

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Pause and steer requests are durable broker receipts

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Every supervised stage dispatch flows through the journal lifecycle

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Supervised dispatch is gated on lock, authority, model policy, and budget before side effects

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Each action revalidates the immutable job plan and policy before dispatch

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Dispatch records carry session and process identity for both worker dispatch paths

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Unconfirmed outcomes are marked uncertain and reconciled from evidence in the engine

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Replay deduplicates and re-observes without claiming exactly-once effects

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Worker evidence and action requests are journaled through the worker endpoint

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The session bridge exposes a documented, version-checked session API

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The service owns supervised primary session lifetime

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The session bridge operates over the action journal

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Request and action identities are journaled before prompt side effects

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Streamed session events are hints reconciled against authoritative session state

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Reconnect briefing is composed from the authority store and the ledger

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Supervisor primary usage flows through the budget reserve and reconcile boundary

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Concrete supervised agents and the supervision skill are installed and verified

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Every supervised role runs under a constrained tool and subagent allowlist

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The primary session reads evidence and invokes only the tracked service tool

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Model credentials and network egress are enforced before a prompt executes

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Worker-initiated delegation is journaled on both dispatch paths

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: A spoofed or escalated worker is surfaced as a blocked policy violation

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Mechanical work routes to inexpensive agents and hard judgments return to the primary

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Supervised job registration persists the complete job record

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The lifecycle commands drive the supervised job state machine

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Pause and drain are explicit stop boundaries with defined in-flight disposition

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Cancellation is a terminal transaction with explicit effects

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: A human wait is durable job state with receipt-driven wake-up

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Supervised completion is verified from plan, archive, and check evidence

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The implement/review/archive loop remains the progression authority

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The supervised acceptance stage reviews real artifacts before archive

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Acceptance verdicts bind to an exact artifact revision

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Acceptance re-validates creation evidence at the reviewed revision

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Acceptance fix routes to the cheap fixer and a fresh acceptance

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Acceptance escalation returns the hard judgment to the primary

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The acceptance stage never releases a human gate or replaces the review gate

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Incidents have a durable lifecycle linked to their attempt signature

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Known failure classes map to bounded recovery paths

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Transient provider failures retry under a bound while permanent errors escalate

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Recovery follows a primary-chosen remedy, a cheap fixer, and independent verification

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Recovery effects are authorized by an operator-established standing grant

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Each failure class repairs without altering canonical intent or discarding unrelated work

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Partial archive and failed fast checks require fresh review

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: A root runtime defect is reported and never self-repaired

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Recovery attempts are bounded and durable across reset

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Operator surfaces project supervisor state read-only from the ledger

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The supervision projection exposes job, action, incident, evidence, usage, wait, and budget-limit state

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Steering requests carry a durable request identity and a safe-boundary acknowledgement

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Steering notifications are deduplicated across reboot and never lose a gate or approval

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Supervision identities stay distinct from and linked to the run identity

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Cost-per-correct-completion is a defined metric without empirical promises

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The watchdog is a deterministic service-owned loop with no control-channel dependency

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Liveness, progress, and deadline are independent watchdog signals

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Jobs are classified as live, quiet, stalled, dead, or an expected human wait

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The watchdog takes no model or recovery action during an expected human wait

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Boot reconciliation scans supervised jobs and reconnects before any respawn

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Reconstitution happens only after verified quiescence

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: An unreconciled uncertain action blocks reconstitution

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Restart backoff is persisted and bounds restart loops

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Reconstitution events are durable and append-only

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The watchdog leaves legacy runs and existing lifecycle behavior unchanged

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The supervision fault matrix is proven end to end with real processes and a loopback fake API

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The fault matrix covers the supervision failure scenarios with durable-correctness assertions

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Automated supervision checks run under a hermetic fixture guard

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The supervision service is packaged for Linux and installed disabled by default

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: Unattended supervision activation is an explicit operator step gated on the activation probe

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: `opsx-plan doctor` reports the supervision service, schema, and backend state

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

### Requirement: The operator endpoint exposes acceptance as a durable receipt

**Reason**: The supervision ledger, watchdog, recovery, budget, service, endpoint, and supervised-role requirements describe `lib/supervisor` and the `opsx-supervise` service. This change deletes that package with its service unit, its shims, its model roles, and the four supervised OpenCode agents, so no code, command, or install path can satisfy the requirement. The native OpenCode `opsx-orchestrator` keeps its own run ledger, human gates, acceptance tiers, fix-while-narrowing convergence, and handoff record, and needs no supervised service.

**Migration**: None. Supervision is unsupported. A pre-existing supervisor store, `.opsx-run/` run state, and adapter controller state are left on disk untouched and are neither converted nor migrated; plan- and change-level work runs under the model-level `opsx-orchestrator`.

## ADDED Requirements

### Requirement: This capability is retired and imposes no obligation

No requirement of this capability SHALL apply. This capability SHALL be treated as retired: it SHALL impose no obligation on plan execution, review, archive, handoff, model configuration, installation, or documentation, and no requirement derived from it SHALL require a supervision ledger, a supervised job, a watchdog, a supervised service, a supervised agent, a broker-mediated approval, or a supervision projection.

The native execution authority is the OpenCode `opsx-orchestrator`, whose run ledger, human gates, acceptance tiers, review convergence, split materialization, and handoff record are owned by `plan-handoff-gate`, `task-completeness-gates`, `adaptive-plan-splitting`, and `reviewer-corrective-handoff`. Data already written to a supervisor store SHALL be left in place and SHALL NOT be read as authority for a native run.

#### Scenario: No supervision surface is required

- **WHEN** an operator plans, authorizes, archives, or hands off a change
- **THEN** no requirement of this capability asks for a supervision service, ledger, supervised agent, or projection, and the native run completes without one

#### Scenario: Existing supervision data is inert

- **WHEN** a machine still holds a supervisor store or a supervised job record from a previous install
- **THEN** it is neither read as run authority nor modified, and the native route proceeds from the repository state

