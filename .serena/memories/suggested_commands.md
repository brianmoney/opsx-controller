# Commands
- Run tests from repo root: `python3 -m unittest discover -t . -s tests`.
- Validate one change: `openspec validate <change> --strict`; validate all: `openspec validate --all --strict`.
- Check generated native agents: `python3 scripts/generate-phase-agents.py --check`.
- Native model-level conduction uses `opsx-orchestrator`; deterministic compile/runner and supervisor commands are retired.
