# Phase Protocol

Plan-level conduction belongs to `opsx-orchestrator`, which dispatches native workers directly. Implementer and reviewer receive plan context and review findings, not `STATE_FILE` or `ROUND`; the archiver may receive `ROUND: 1` and `STATE_FILE: none`. Upstream OpenSpec owns per-change propose, apply, archive, and verify.

The implementer follows the plan-mode contract (`PLAN_PATH`, `ACCEPTANCE`, `BASE_REV`, `EVIDENCE_DIR`, `REVIEW_FINDINGS`, and `CYCLE`) and maintains field inventory. Review evaluates scoped changes and evidence. Archive validates readiness and explicit scope under orchestrator authority.
