# State and Checkpointing

The retired deterministic controller's `.opsx-plan` state schema and per-change `STATE_FILE` contract are not part of the supported workflow. Plan-level work is conducted by `opsx-orchestrator`; per-change OpenSpec artifacts remain authoritative for propose/apply/archive/verify. Do not create or require `.opsx-plan/<plan-name>.state.json`.
