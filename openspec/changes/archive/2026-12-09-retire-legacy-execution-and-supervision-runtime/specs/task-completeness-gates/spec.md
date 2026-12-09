## REMOVED Requirements

### Requirement: Supervised repair verdicts never self-certify completion

**Reason**: This requirement governs the supervised acceptance-repair loop: a fixer's verdict is validated before it is consumed, a contradicting verifier blocks the repair, and every repair-consuming transition consumes the task-completeness gate. This change deletes `lib/supervisor` with the fixer, the verifier, and the acceptance stage, so no supervised repair verdict exists.

**Migration**: None. Repair under the native route is the orchestrator's fix-while-narrowing round: a fresh independent reviewer re-reviews the corrective diff, a strict-subset shrink with named closure evidence continues, and no shrink stops. The reviewer requirement in this capability and `plan-handoff-gate` own that rule, and `task-completeness-gates`'s native manual-marker, advancement, reviewer, archiver, and implementer requirements are unchanged.

### Requirement: Supervised completion reports pending manual tasks as an operator checklist

**Reason**: This requirement makes a supervised job's completion report pending manual tasks as an operator checklist on the supervised surfaces, with those tasks never failing the job. This change deletes the supervised job, its surfaces, and the supervision projection, so there is no supervised completion to report a checklist on.

**Migration**: None. The native archiver already reports a manual-only remainder as an operator checklist, which the retained "Archiver exempts manual tasks and reports an operator checklist" requirement covers; pending manual tasks continue not to block archive and continue to be disclosed.

### Requirement: Acceptance verdicts never self-certify completion

**Reason**: This requirement's entire subject is the acceptance stage and its fix route: an acceptance verdict, the verifier-independence predicate that validates a repair before it is consumed, and the review-to-archive transition the acceptance stage gates. Its only enforcement is `lib/supervisor/agent_contracts.repair_consumable` / `assert_repair_consumable` and the acceptance stage itself, and its only coverage is `tests/supervisor/test_agent_contracts.py`'s repair-consumption and verifier-independence cases. This change deletes `lib/supervisor` with the fixer, the verifier, and the acceptance stage, so the acceptance-fix route and every verifier-independence predicate retire with the supervisor: there is no acceptance verdict to withhold task completion, no repair to consume, and no acceptance stage to gate advancement.

**Migration**: None. The surviving native guarantees are reviewer independence — `core/phase-agents/review.md`'s fresh-independent-reviewer-for-every-round rule and `plan-handoff-gate`'s fresh-auditor rule — rather than repair-verdict consumability. No native transition consumes a repair verdict, and the retained "Reviewer enforces task completeness", "Archiver exempts manual tasks and reports an operator checklist", and "Implementer reports verified round progress without self-certifying change completeness" requirements keep task completeness with the implementer, reviewer, and archiver as before.
