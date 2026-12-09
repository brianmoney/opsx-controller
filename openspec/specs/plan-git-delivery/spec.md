# plan-git-delivery Specification

## Purpose

Define how `opsx-plan` optionally delivers a whole plan run on a dedicated git branch and, when configured, hands that branch off as a pull request under fail-closed orchestrator control.

## Requirements

### Requirement: This capability is retired and imposes no obligation

No requirement of this capability SHALL apply. No requirement SHALL require a delivery branch, a base ref, a recorded delivery identity, a resume-on-branch guard, a pull-request prerequisite check, a pull-request body, or a remote push.

Delivery is local only, and `plan-handoff-gate` owns that rule: commits and amendments are made on the local branch by `opsx-archiver` and `opsx-repo-hygiene`, with no push, remote branch, pull request, merge, or no-push waiver.

#### Scenario: No delivery configuration is required

- **WHEN** a plan declares no branch, base ref, or pull-request setting
- **THEN** no requirement treats that as an incomplete configuration and the run delivers locally

#### Scenario: No push or pull request is required

- **WHEN** a change is complete and archived
- **THEN** no requirement asks for a push, a remote branch, or a pull request
