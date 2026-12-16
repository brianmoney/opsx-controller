# Claude Code Plugin

This plugin packages the Claude Code adapter in a shareable Claude plugin
layout.

Local development and testing:

```bash
claude --plugin-dir ./plugins/opsx-controller
```

Then invoke the plugin skills as:

```text
/opsx-controller:opsx-plan <planning request>
```

Plugin contents:

- `skills/opsx-plan/SKILL.md`: implementation-plan authoring entrypoint
- `agents/opsx-plan-author.md`: implementation-plan authoring agent

This plugin packages plan authoring only. Execution is model-level conduction by
`opsx-orchestrator`; per-change propose, apply, archive, and verify work goes
through upstream OpenSpec. The retired deterministic runner, compiler, manifest,
supervisor, and plugin execution agents are not supported.

Validator note:

- `/opsx-controller:opsx-plan` authors the markdown plan document in Claude
  Code, following the shared reference `core/plan-authoring.md`.
- Authoring uses the read-only structural validator, not a compile step: run
  `scripts/opsx-validate <doc>` from a repository checkout,
  `.opsx-controller/bin/opsx-validate <doc>` after a project install,
  `~/.local/bin/opsx-validate <doc>` after a global install, or
  `opsx-validate <doc>` when it is on `PATH`. There is no compile step, no
  compile adapter, no `controller` model, and no TOML manifest involved.
- If no validator entry point resolves, the skill must report that the document
  was authored but not validated, naming the missing entry point; `exit 2` means
  the check could not run at all, which is an environment problem rather than an
  authoring defect.

This plugin is intentionally self-contained so it can be tested with
`--plugin-dir` and later published to a Claude plugin marketplace.
