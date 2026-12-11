# openspec-cli-compatibility Specification

## Purpose

Defines which OpenSpec CLI release the repository supports. It covers where
the upstream workflow skills live, how native agents find upstream apply
guidance, and how the repository's own specs stay valid under that CLI's
strict checks.

## Requirements

### Requirement: OpenSpec 2.3 is the supported CLI baseline

The repository SHALL declare OpenSpec CLI 2.3.0 or newer as its supported
baseline in operator documentation. That documentation SHALL instruct
maintainers to:

- upgrade the CLI on every host before running `openspec update` in a
  checkout;
- preview with `openspec update --dry-run` first;
- keep the upstream skills in project scope.

#### Scenario: Operator reads the upgrade guidance

- **WHEN** a maintainer reads `README.md` or `docs/adapters.md` for OpenSpec
  setup
- **THEN** the documentation names 2.3.0 as the minimum supported CLI version
- **AND** it lists upgrading every host, running `openspec update --dry-run`,
  and choosing project scope, in that order

### Requirement: Upstream OpenSpec skills are project-scoped and untracked

`openspec/config.yaml` SHALL record `skillsScope: project`. The repository
SHALL ignore `/.agents/` so generated upstream skill copies and links are
never committed. An `opsx-*` skill folder that an opsx-controller installer
places in the same folder SHALL remain outside upstream's replacement scope.

#### Scenario: Project-scope update leaves the worktree clean

- **WHEN** a maintainer runs `openspec update` with OpenSpec 2.3.0 in a clean
  checkout and keeps project scope
- **THEN** `git status --short` lists no path under `.agents/`, `.claude/`,
  `.opencode/`, or `.codex/`
- **AND** `openspec/config.yaml` contains `skillsScope: project`

### Requirement: The implementer resolves apply guidance from the skill first

The OpenCode implementer SHALL try exact Read paths in this order:

1. `<repo>/.agents/skills/openspec-apply-change/SKILL.md`
2. `<expanded-home>/.agents/skills/openspec-apply-change/SKILL.md`
3. The legacy `opsx-apply.md` command paths.

It SHALL use the first path that exists, continue when none exists, and keep
its Skill tool permission denied. The home-scope path is outside the agent's
workspace, so `permission.external_directory` SHALL allow
`~/.agents/skills/**` and keep `"*": deny`.

#### Scenario: Only the 2.x skill exists

- **WHEN** the implementer runs in a checkout where `openspec update` removed
  `.opencode/commands/opsx-apply.md`
- **AND** `.agents/skills/openspec-apply-change/SKILL.md` exists
- **THEN** the implementer reads apply guidance from that skill file

#### Scenario: The home-scope skill is readable and the boundary still denies

- **WHEN** the only apply guidance that exists is
  `<expanded-home>/.agents/skills/openspec-apply-change/SKILL.md`
- **THEN** the implementer reads it, because its `external_directory` map
  allows `~/.agents/skills/**`
- **AND** an unrelated external path still resolves to deny, because the `"*"`
  entry stays in the map

#### Scenario: No apply guidance is installed

- **WHEN** none of the candidate paths exists
- **THEN** the implementer continues with the change artifacts as its
  authority and does not invoke the Skill tool

### Requirement: Shipped guidance names OpenSpec 2.x skills

Shipped adapter templates, plugin skills, and plan-authoring guidance SHALL
name the upstream workflows as these 2.x skills:

- `/openspec-propose`
- `/openspec-apply-change`
- `/openspec-archive-change`

Codex guidance SHALL use the `$openspec-…` form. No shipped file SHALL name a
retired 1.x spelling of these commands. Controller-owned names such as
`/opsx-plan`, `$opsx-plan`, `opsx-validate`, and the `/opsx-archive-no-prompt`
helper are not upstream names and are outside this requirement.

#### Scenario: Shipped payloads are scanned for retired names

- **WHEN** the test suite scans tracked files under `adapters/`, `core/`, and
  `plugins/`
- **THEN** no file contains a retired colon form (`/opsx:propose`,
  `/opsx:apply`, `/opsx:archive`), hyphen form (`/opsx-propose`,
  `/opsx-apply`, `/opsx-archive`), or Codex form (`$openspec-apply`,
  `$openspec-archive`)
- **AND** Codex guidance names `$openspec-apply-change` and
  `$openspec-archive-change`

### Requirement: Main specs stay green under the supported baseline

With OpenSpec 2.3.0 or newer, `openspec validate --all --strict` SHALL exit 0
for the repository's main specs:

- no main-spec requirement description exceeds 500 characters;
- no Purpose is a `TBD` placeholder.

The main specs SHALL NOT regress that green baseline, and no spec delta SHALL
alter another capability's requirement text. The rewrites that made the main
specs green are owned by the archived series planned in
`openspec/plans/archived/requirement-length-plan.md`.

#### Scenario: Release gate on the upgraded CLI

- **WHEN** the integration auditor runs `openspec validate --all --strict`
  with OpenSpec 2.3.0 at `HEAD`
- **THEN** the command exits 0 with zero failed spec items

#### Scenario: The capability stays inside its own scope

- **WHEN** a reader opens the `openspec-cli-compatibility` capability in the
  main specs after this change's delta is synced
- **THEN** every requirement in it covers the CLI baseline, skill placement,
  apply-guidance resolution, or shipped naming
- **AND** no requirement in it restates or replaces another capability's
  requirement text, and the main specs still pass `openspec validate --all
  --strict`
