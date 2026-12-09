## REMOVED Requirements

### Requirement: Plan git delivery is explicitly configured and default-off

**Reason**: This requirement describes the deterministic runner's Git delivery state machine: branch and base-ref configuration, the recorded delivery identity, resume-on-branch guards, and pull-request creation. The runner, `lib/orchestrator/delivery.py`, and the plan state that recorded delivery identity are deleted by this change, and delivery is local-only.

**Migration**: None. Delivery is a local branch: `opsx-archiver` and `opsx-repo-hygiene` commit and amend with no push, remote branch, or pull request. `plan-handoff-gate` keeps that rule.

### Requirement: Plan state records authoritative git delivery identity

**Reason**: This requirement describes the deterministic runner's Git delivery state machine: branch and base-ref configuration, the recorded delivery identity, resume-on-branch guards, and pull-request creation. The runner, `lib/orchestrator/delivery.py`, and the plan state that recorded delivery identity are deleted by this change, and delivery is local-only.

**Migration**: None. Delivery is a local branch: `opsx-archiver` and `opsx-repo-hygiene` commit and amend with no push, remote branch, or pull request. `plan-handoff-gate` keeps that rule.

### Requirement: Branch creation requires a clean tracked tree

**Reason**: This requirement describes the deterministic runner's Git delivery state machine: branch and base-ref configuration, the recorded delivery identity, resume-on-branch guards, and pull-request creation. The runner, `lib/orchestrator/delivery.py`, and the plan state that recorded delivery identity are deleted by this change, and delivery is local-only.

**Migration**: None. Delivery is a local branch: `opsx-archiver` and `opsx-repo-hygiene` commit and amend with no push, remote branch, or pull request. `plan-handoff-gate` keeps that rule.

### Requirement: Resumed runs dispatch only from the recorded delivery branch

**Reason**: This requirement describes the deterministic runner's Git delivery state machine: branch and base-ref configuration, the recorded delivery identity, resume-on-branch guards, and pull-request creation. The runner, `lib/orchestrator/delivery.py`, and the plan state that recorded delivery identity are deleted by this change, and delivery is local-only.

**Migration**: None. Delivery is a local branch: `opsx-archiver` and `opsx-repo-hygiene` commit and amend with no push, remote branch, or pull request. `plan-handoff-gate` keeps that rule.

### Requirement: Archive verification remains valid on the recorded delivery branch

**Reason**: This requirement describes the deterministic runner's Git delivery state machine: branch and base-ref configuration, the recorded delivery identity, resume-on-branch guards, and pull-request creation. The runner, `lib/orchestrator/delivery.py`, and the plan state that recorded delivery identity are deleted by this change, and delivery is local-only.

**Migration**: None. Delivery is a local branch: `opsx-archiver` and `opsx-repo-hygiene` commit and amend with no push, remote branch, or pull request. `plan-handoff-gate` keeps that rule.

### Requirement: Pull-request delivery is completion-gated and orchestrator-owned

**Reason**: This requirement describes the deterministic runner's Git delivery state machine: branch and base-ref configuration, the recorded delivery identity, resume-on-branch guards, and pull-request creation. The runner, `lib/orchestrator/delivery.py`, and the plan state that recorded delivery identity are deleted by this change, and delivery is local-only.

**Migration**: None. Delivery is a local branch: `opsx-archiver` and `opsx-repo-hygiene` commit and amend with no push, remote branch, or pull request. `plan-handoff-gate` keeps that rule.

### Requirement: First delivery-enabled runs create and check out a dedicated plan branch

**Reason**: This requirement describes the deterministic runner's Git delivery state machine: branch and base-ref configuration, the recorded delivery identity, resume-on-branch guards, and pull-request creation. The runner, `lib/orchestrator/delivery.py`, and the plan state that recorded delivery identity are deleted by this change, and delivery is local-only.

**Migration**: None. Delivery is a local branch: `opsx-archiver` and `opsx-repo-hygiene` commit and amend with no push, remote branch, or pull request. `plan-handoff-gate` keeps that rule.

### Requirement: Recorded delivery branch identity is reused on later runs

**Reason**: This requirement describes the deterministic runner's Git delivery state machine: branch and base-ref configuration, the recorded delivery identity, resume-on-branch guards, and pull-request creation. The runner, `lib/orchestrator/delivery.py`, and the plan state that recorded delivery identity are deleted by this change, and delivery is local-only.

**Migration**: None. Delivery is a local branch: `opsx-archiver` and `opsx-repo-hygiene` commit and amend with no push, remote branch, or pull request. `plan-handoff-gate` keeps that rule.

### Requirement: `opsx-plan run --no-branch` is a constrained first-run override

**Reason**: This requirement describes the deterministic runner's Git delivery state machine: branch and base-ref configuration, the recorded delivery identity, resume-on-branch guards, and pull-request creation. The runner, `lib/orchestrator/delivery.py`, and the plan state that recorded delivery identity are deleted by this change, and delivery is local-only.

**Migration**: None. Delivery is a local branch: `opsx-archiver` and `opsx-repo-hygiene` commit and amend with no push, remote branch, or pull request. `plan-handoff-gate` keeps that rule.

### Requirement: Pull-request delivery prerequisites are checked at run start

**Reason**: This requirement describes the deterministic runner's Git delivery state machine: branch and base-ref configuration, the recorded delivery identity, resume-on-branch guards, and pull-request creation. The runner, `lib/orchestrator/delivery.py`, and the plan state that recorded delivery identity are deleted by this change, and delivery is local-only.

**Migration**: None. Delivery is a local branch: `opsx-archiver` and `opsx-repo-hygiene` commit and amend with no push, remote branch, or pull request. `plan-handoff-gate` keeps that rule.

### Requirement: Completed PR-enabled plans push the recorded branch and open exactly one pull request

**Reason**: This requirement describes the deterministic runner's Git delivery state machine: branch and base-ref configuration, the recorded delivery identity, resume-on-branch guards, and pull-request creation. The runner, `lib/orchestrator/delivery.py`, and the plan state that recorded delivery identity are deleted by this change, and delivery is local-only.

**Migration**: None. Delivery is a local branch: `opsx-archiver` and `opsx-repo-hygiene` commit and amend with no push, remote branch, or pull request. `plan-handoff-gate` keeps that rule.

### Requirement: Pull-request body is generated from plan report evidence

**Reason**: This requirement describes the deterministic runner's Git delivery state machine: branch and base-ref configuration, the recorded delivery identity, resume-on-branch guards, and pull-request creation. The runner, `lib/orchestrator/delivery.py`, and the plan state that recorded delivery identity are deleted by this change, and delivery is local-only.

**Migration**: None. Delivery is a local branch: `opsx-archiver` and `opsx-repo-hygiene` commit and amend with no push, remote branch, or pull request. `plan-handoff-gate` keeps that rule.

### Requirement: Pull-request delivery outcome is persisted and `--no-pr` can suppress one run

**Reason**: This requirement describes the deterministic runner's Git delivery state machine: branch and base-ref configuration, the recorded delivery identity, resume-on-branch guards, and pull-request creation. The runner, `lib/orchestrator/delivery.py`, and the plan state that recorded delivery identity are deleted by this change, and delivery is local-only.

**Migration**: None. Delivery is a local branch: `opsx-archiver` and `opsx-repo-hygiene` commit and amend with no push, remote branch, or pull request. `plan-handoff-gate` keeps that rule.

### Requirement: Operator documentation covers plan git-delivery configuration and guards

**Reason**: This requirement describes the deterministic runner's Git delivery state machine: branch and base-ref configuration, the recorded delivery identity, resume-on-branch guards, and pull-request creation. The runner, `lib/orchestrator/delivery.py`, and the plan state that recorded delivery identity are deleted by this change, and delivery is local-only.

**Migration**: None. Delivery is a local branch: `opsx-archiver` and `opsx-repo-hygiene` commit and amend with no push, remote branch, or pull request. `plan-handoff-gate` keeps that rule.

### Requirement: Operator documentation identifies delivery overrides and completion handoff

**Reason**: This requirement describes the deterministic runner's Git delivery state machine: branch and base-ref configuration, the recorded delivery identity, resume-on-branch guards, and pull-request creation. The runner, `lib/orchestrator/delivery.py`, and the plan state that recorded delivery identity are deleted by this change, and delivery is local-only.

**Migration**: None. Delivery is a local branch: `opsx-archiver` and `opsx-repo-hygiene` commit and amend with no push, remote branch, or pull request. `plan-handoff-gate` keeps that rule.

## ADDED Requirements

### Requirement: This capability is retired and imposes no obligation

No requirement of this capability SHALL apply. No requirement SHALL require a delivery branch, a base ref, a recorded delivery identity, a resume-on-branch guard, a pull-request prerequisite check, a pull-request body, or a remote push.

Delivery is local only, and `plan-handoff-gate` owns that rule: commits and amendments are made on the local branch by `opsx-archiver` and `opsx-repo-hygiene`, with no push, remote branch, pull request, merge, or no-push waiver.

#### Scenario: No delivery configuration is required

- **WHEN** a plan declares no branch, base ref, or pull-request setting
- **THEN** no requirement treats that as an incomplete configuration and the run delivers locally

#### Scenario: No push or pull request is required

- **WHEN** a change is complete and archived
- **THEN** no requirement asks for a push, a remote branch, or a pull request

