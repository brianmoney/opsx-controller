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
/opsx-controller:opsx-ship <change-id> [STEPS: ...]
```

Plugin contents:

- `skills/opsx-plan/SKILL.md`: implementation-plan authoring entrypoint
- `skills/opsx-ship/SKILL.md`: one-change conclusion conductor (author,
  implement, verify, review, archive) that delegates every unit of work to a
  sub-agent and whose `allowed-tools` exclude the file-editing tools and grant
  no `Bash` at all
- `agents/opsx-implementer.md`: implementation phase agent
- `agents/opsx-reviewer.md`: review phase agent
- `agents/opsx-archiver.md`: archive phase agent
- `agents/opsx-plan-author.md`: implementation-plan authoring agent

This plugin packages the Claude Code adapter's plan-level orchestration surface
and its implement/review/archive phase agents. Plan documents are authored
against the shared client-neutral reference `core/plan-authoring.md`. Per-change
propose, apply, archive, and verify work goes through upstream OpenSpec; the
plugin's phase agents are invoked by `opsx-plan` through its configured direct
stage invokes, not directly by the user.

Validator note:

- `/opsx-controller:opsx-plan` authors the markdown plan document in Claude
  Code, following the shared reference `core/plan-authoring.md`.
- Authoring uses the read-only structural validator, not a compile step: run
  `scripts/opsx-validate <doc>` from a repository checkout, or `opsx-validate
  <doc>` once it is on `PATH`. There is no compile step, no compile adapter, no
  `controller` model, and no TOML manifest involved.
- If no validator entry point resolves, the skill must report that the document
  was authored but not validated, naming the missing entry point; `exit 2` means
  the check could not run at all, which is an environment problem rather than an
  authoring defect.

This plugin is intentionally self-contained so it can be tested with
`--plugin-dir` and later published to a Claude plugin marketplace.
