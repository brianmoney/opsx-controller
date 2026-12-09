# add-plan-handoff-gate Tasks

## 1. Contracts and fixtures

- [x] 1.1 Add a small handoff fixture under `tests/` (or use a temporary git repo in the test) that models: accepted source manifest, archive-only commit with `implementation_paths: 0`, uncommitted source, uncommitted plan, untracked `.opsx-run/`, and a perf script that defaults into an archived change directory.
- [x] 1.2 Add contract tests asserting `opsx-orchestrator` contains a mandatory Phase Transition Gate, `handoff_ready` in the definition of done and final report, a three-dispatch handoff reserve, and an explicit stop when archive-only is not waived.
- [x] 1.3 Add contract tests asserting `opsx-archiver` refuses an archive-only scope when source differs from the archive parent, and accepts the explicit implementation pathspec.

## 2. New read-only auditor

- [x] 2.1 Add `adapters/opencode/agents/opsx-integration-auditor.md` with `mode: all`, no edit, read/glob/grep, shell inspection only, no sub-agents, and a read-only contract.
- [x] 2.2 Implement the audit checklist: clean tracked tree, source manifest at `HEAD`, plan at `HEAD`, archive commit implementation paths, run-state ignore, evidence manifests at `HEAD`, perf/evidence scripts from `HEAD`, next-change intake/dependencies, branch/upstream or waiver, fresh-checkout focused checks.
- [x] 2.3 Define the final JSON contract: `status`, `handoff_ready`, `change`, `head`, `checks[]`, `blockers[]`, `next_action`.
- [x] 2.4 Add an auditor test that a known uncommitted source file produces `handoff_ready: false`, a blocker with the path, and no repository modification.

## 3. Scoped hygiene writer

- [x] 3.1 Add `adapters/opencode/agents/opsx-repo-hygiene.md` with edit/shell allowed, task denied, question denied, and an explicit “do not invent scope” contract.
- [x] 3.2 Implement explicit-pathspec commits: accepted implementation files, plan move/frontmatter, `.gitignore` for `.opsx-run/`, and handoff-blocking script/evidence repairs. Never stage unrelated source, user-owned files, secrets, generated state, or product-behavior fixes; a code defect requires a reviewed change.
- [x] 3.3 Require a clean post-commit report: commit SHA, paths staged, paths left unstaged with reasons, and the next audit input.
- [x] 3.4 Add a hygiene test: given an implementation path list and a dirty user-owned file, only the listed paths are committed and the user-owned file remains dirty.

## 4. Phase Transition Gate in the orchestrator

- [x] 4.1 In `adapters/opencode/agents/opsx-orchestrator.md`, add the gate after archive and before selecting the next change: dispatch `opsx-integration-auditor`; do not advance on `handoff_ready: false`.
- [x] 4.2 On a blocked audit, dispatch `opsx-repo-hygiene` with the exact blocker list, then a fresh audit; cap at two repair/audit rounds and stop with a report on the second failure.
- [x] 4.3 Add `handoff_ready` to the run ledger record and final report; forbid “no open blockers” while it is false or unknown.
- [x] 4.4 Add the handoff reserve: at least three dispatches per change, excluded from the review/implementation cap; stop if the budget cannot honor it.
- [x] 4.5 Treat an operator archive-only waiver as `handoff_ready: false` and a stop, not as completion; record the waiver verbatim.
- [x] 4.6 Add a “definition of done” section: committed implementation, committed plan, ignored run state, verified evidence, working next-phase scripts, and a successful audit.

## 5. Archiver scope

- [x] 5.1 In `core/phase-agents/archiver.md`, require an implementation scope when tracked/untracked source differs from the archive parent.
- [x] 5.2 Return blocked JSON naming the missing implementation scope and pending source paths; do not create an archive-only commit in that case.
- [x] 5.3 Update the canonical body and regenerate every adapter output with `python3 scripts/generate-phase-agents.py`.
- [x] 5.4 Add the archive-only refusal and explicit-scope acceptance tests from 1.3.

## 6. Reviewer coverage matrix

- [x] 6.1 In `adapters/opencode/agents/opsx-review.md`, require the orchestrator-supplied coverage matrix and a `coverage[]` array in the final JSON.
- [x] 6.2 Add the required case classes: expected read errors, cache-key collisions, maximum size, permission/malformed state, concurrency/no-write invariants, and next-phase compatibility.
- [x] 6.3 Require `covered` / `not-applicable` / `not-covered` with evidence; a writer-test-only review does not satisfy the requirement.
- [x] 6.4 Add a contract test that the reviewer prompt contains the matrix and coverage fields.

## 7. Orchestrator dispatch contract

- [x] 7.1 Require the review prompt to carry the matrix derived from the spec, design, and changed surfaces; do not use a generic checklist.
- [x] 7.2 Require the reviewer’s coverage array to be copied into the ledger and final report.
- [x] 7.3 Require the handoff audit to be a fresh session and never the writer, implementer, reviewer, or archiver.

## 8. Docs and install

- [x] 8.1 Document the Phase Transition Gate and both new agents in `AGENTS.md`, `README.md`, and `docs/adapters.md`.
- [x] 8.2 Document the operator story: archive-only is a stop, not a handoff; the next change starts only after `handoff_ready: true`.
- [x] 8.3 Run `bash install.sh --global --verify` after merge to deploy the agents and updated phase definitions.

## 9. Validation

- [x] 9.1 Run `python3 -m unittest discover -t . -s tests` and `node tests/opencode/test-opsx-usage-emitter.js` from the repository root; both pass.
- [x] 9.2 Run `python3 scripts/generate-phase-agents.py --check`; clean.
- [x] 9.3 Run `openspec validate add-plan-handoff-gate --strict`.
- [x] 9.4 Run the new handoff fixture end to end: blocked audit, hygiene repair, fresh audit passes, and the next change is selected only after `handoff_ready: true`.
