## ADDED Requirements

### Requirement: Installations resolve model configuration without the deterministic runner

Every global adapter installer, every project adapter installer, and the universal installer SHALL resolve and validate the four required model roles for the adapter being installed through the non-runner model-configuration entry point, through the controller source tree, before writing any installed artifact.

Installation SHALL NOT require the `opsx-plan`, `opsx-run`, or `opsx-watch-plan` executables to be present on `PATH`, and SHALL NOT invoke any of them to perform model setup.

When no configuration file exists and the ambient environment supplies all four required `OPSX_<ROLE>_MODEL` values, the install SHALL seed the user-global configuration file with exactly the four required roles and their resolved variants, and SHALL complete.

When a required role cannot be resolved — because no file exists and the environment is incomplete, or because an existing configuration file does not define it — the install SHALL abort with a non-zero exit before writing any installed artifact, SHALL name the unresolved role and the configuration file that must define it, and SHALL leave the existing configuration file unchanged.

When a present configuration file cannot be read or cannot be parsed as TOML, the install SHALL abort with a non-zero exit before writing any installed artifact, naming that file, and SHALL leave both the configuration file and the install destination tree unchanged.

A fail-closed install SHALL leave the entire install destination tree unchanged — every installed artifact and directory, not only the agent files.

Validation findings about identifier syntax or reasoning-variant labels SHALL be reported and SHALL NOT abort an installation, and an advisory variant label outside a documented set SHALL be installed verbatim rather than rejected.

An existing configuration that resolves all four required roles SHALL install the same effective models and variants it installed before this behavior existed.

#### Scenario: A fresh global install resolves with no runner on PATH

- **WHEN** an operator runs a global adapter install with no configuration file, all four `OPSX_<ROLE>_MODEL` values present, and no `opsx-plan` executable on `PATH`
- **THEN** the install seeds the user-global configuration file with the four required roles and completes successfully

#### Scenario: A fresh project install resolves with no runner on PATH

- **WHEN** an operator runs a project adapter install into an empty project with no configuration file, all four `OPSX_<ROLE>_MODEL` values present, and no `opsx-plan` executable on `PATH`
- **THEN** the install resolves models through the entry point and completes successfully

#### Scenario: An incomplete environment aborts before any install write

- **WHEN** an operator runs an install with no configuration file and at least one `OPSX_<ROLE>_MODEL` value missing
- **THEN** the install exits non-zero naming the missing roles, and no installed artifact is written

#### Scenario: An incomplete existing configuration aborts and is not rewritten

- **WHEN** an operator runs an install where an existing configuration file leaves a required role unresolved
- **THEN** the install exits non-zero naming the role and the file, no installed artifact is written, and the file's bytes are unchanged

#### Scenario: An existing four-role configuration installs identically

- **WHEN** an operator runs an install where an existing configuration file resolves all four required roles
- **THEN** the installed artifacts carry the same models and variants they carried before this behavior existed

#### Scenario: A configuration failure leaves the install destination unchanged

- **WHEN** an operator runs an install into a destination that already holds a previous install, and the configuration file is incomplete, unreadable, or unparseable
- **THEN** the install exits non-zero and every file and directory in the destination tree is byte-for-byte identical to what it was before the run

#### Scenario: An advisory variant label installs rather than aborting

- **WHEN** an operator runs an install whose resolved reviewer variant is `xhigh` or another label outside a documented advisory set
- **THEN** the install completes, the rendered artifact carries that label verbatim, and any finding about it is reported without changing the exit status
