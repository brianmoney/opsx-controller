## REMOVED Requirements

### Requirement: Implementer phase agent source

**Reason**: This requirement constrains the shipped Codex implementer `.toml` agent and its model placeholder. This change deletes `adapters/codex-cli/agents/opsx-implementer.toml`, its template, its plugin copy, and the generator entry that rendered it, so the file it constrains no longer exists.

**Migration**: None. Codex installs no execution agent. Plan- and change-level execution runs under the OpenCode `opsx-orchestrator`, whose implementer body `phase-agent-generation` owns.

### Requirement: Reviewer phase agent source

**Reason**: This requirement constrains the shipped Codex reviewer `.toml` agent and its model placeholder. This change deletes `adapters/codex-cli/agents/opsx-reviewer.toml`, its template, its plugin copy, and the generator entry that rendered it, so the file it constrains no longer exists.

**Migration**: None. Codex installs no execution agent; review is dispatched by the OpenCode `opsx-orchestrator` to its native `opsx-review` agent.

### Requirement: Archiver phase agent source

**Reason**: This requirement constrains the shipped Codex archiver `.toml` agent, its staging rules, and its model placeholder. This change deletes `adapters/codex-cli/agents/opsx-archiver.toml`, its template, its plugin copy, and the generator entry that rendered it, so the file it constrains no longer exists.

**Migration**: None. Codex installs no execution agent; archive is dispatched by the OpenCode `opsx-orchestrator` to `opsx-archiver`, and the staging and clean-tree rules live in `archive-commit-hygiene`.

### Requirement: Durable state file

**Reason**: This requirement defines the JSON execution state the Codex controller read and wrote across stages, and its fail-closed behavior on malformed state. The controller is deleted by this change, so no Codex run writes or reads that file.

**Migration**: None. Existing state files are retained as history and are not converted; native run state is `.opsx-run/`, which the orchestrator owns.

### Requirement: Core contract preservation

**Reason**: This requirement asserts that the Codex workflow matches the other adapters' stage set, review gate, and finding handling under the deterministic controller. Neither the controller nor a Codex execution path remains, so the parity assertion has no subject.

**Migration**: None. `conductor-delegation-contract` names the single execution authority and `phase-agent-generation` owns the one canonical body per native role.

### Requirement: Codex plans require the direct stage invokes

**Reason**: This requirement forbids a Codex plan from falling back to legacy drive mode by requiring its direct stage invokes. There is no Codex plan-run, no stage invoke, and no legacy drive mode left to choose between, so the guard has no subject.

**Migration**: None. A Codex plan is an authoring artifact only; running it is the OpenCode `opsx-orchestrator`'s job, and the Codex authoring skill already states that Codex plan-run is unsupported.
