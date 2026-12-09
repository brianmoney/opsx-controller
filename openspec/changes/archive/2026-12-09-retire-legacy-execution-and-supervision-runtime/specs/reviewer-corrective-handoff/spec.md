## REMOVED Requirements

### Requirement: Corrective handoffs persist across retry dispatch

**Reason**: This requirement is about the deterministic controller's durable
`last_review.fix_prompt` and `latest_fix_prompt` persistence in
`lib/orchestrator/state.py`, and about supplying the stored value as
`LATEST_FIX_PROMPT` to the next dispatch. This change deletes that state module
and the runner that read it, so nothing persists or replays a fix prompt through
controller state.

**Migration**: None. The native reviewer `fix_prompt` contract in this capability
is unchanged: a failed review handoff is complete in the stage reply, a fix round
receives it as its input, and the orchestrator's run ledger records the round.
There is no durable fix-prompt field to clear, and no `LATEST_FIX_PROMPT`
environment variable is supplied.
