## MODIFIED Requirements

### Requirement: Universal installer supports selection and verification flags

The universal installer SHALL accept `--global`, `--project <path>`, `--verify`,
and `--dry-run` with the same semantics as the adapter installers, and SHALL
accept an `--only <adapter>` flag that limits installation to a subset of
adapters. When `--only` is omitted, all four adapters SHALL be installed.

`--verify` SHALL be a verification mode that performs no write: it SHALL assert
that the retained inventory is present, and that no retired artifact that is
attributable to OPSX is present, for each selected adapter at the selected scope,
and it SHALL exit non-zero when either assertion fails. A retired path that is
present but matches no attribution tier SHALL be reported by path without failing,
because the installers are forbidden to remove it.

A retired path whose producing source this change deleted — the deterministic
executables, the runtime and supervisor packages, the sample pair, and the
supervised and controller-round execution agent copies — is source-absent, and the
files a previous install left at those paths carry no generated marker. `--verify`
on such a machine SHALL therefore report those paths and SHALL exit zero when the
retained inventory is present; it SHALL NOT report them as a failed removal, and it
SHALL NOT delete them. A clean install into an empty scope SHALL produce none of
them.

`--dry-run` SHALL be a preview mode that reports what would be installed and
removed and performs no write.

#### Scenario: Installing a subset with --only

- **WHEN** an operator runs `bash install.sh --global --only opencode`
- **THEN** only the opencode adapter is installed globally
- **AND** the claude-code, codex-cli, and dsh adapters are not installed

#### Scenario: Verify flag reports installation status

- **WHEN** an operator runs `bash install.sh --global --verify` after a
  successful install, and separately before any install
- **THEN** the first run reports the retained inventory as present and the
  retired inventory as absent and exits zero, and the second reports the missing
  retained paths and exits non-zero

#### Scenario: Verify flag exits non-zero when a retired artifact is present

- **WHEN** a retired artifact that is attributable — a byte-identical re-render of
  its source, a file carrying the generator marker, or a file at a declared legacy
  exact path — is present and the operator runs `bash install.sh --global --verify`
- **THEN** that path is reported and the exit status is non-zero

#### Scenario: Verify flag reports an unattributable file without failing

- **WHEN** the only retired-looking file on the machine matches neither attribution
  tier
- **THEN** `--verify` reports that path as unattributed, leaves it on disk, and
  still exits zero when the retained inventory is present

#### Scenario: Preview reports the plan and writes nothing

- **WHEN** an operator runs `bash install.sh --global --dry-run`
- **THEN** the report names each retained artifact it would install and each
  retired path it would remove or report
- **AND** no file or directory is created, modified, or deleted
