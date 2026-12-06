## MODIFIED Requirements

### Requirement: Permission-rejected worker transcripts are reported actionably

For OpenCode-backed direct execution, `opsx-plan` MUST distinguish worker
transcripts that ended before final JSON because of an OpenCode permission
rejection from generic malformed worker output.

When a stage log contains no parseable final JSON object and includes
permission-rejection markers, the orchestrator MUST mark the stage output
invalid with an error reason that identifies a permission denial before JSON
output.

The permission-rejection marker table MUST match the wording OpenCode actually
emits on each of its rejection paths, and MUST distinguish them:

- the **deny** path, where a configured rule forbids the call, which emits
  `The user has specified a rule which prevents you from using this specific
  tool call`;
- the **ask** path, where an unattended run auto-rejects an unanswerable
  prompt, which emits `permission requested`, `auto-rejecting`, and
  `The user rejected permission`.

The table MUST NOT contain a marker that is not attested in OpenCode's own
output. A marker that describes the controller's interpretation of a failure
rather than OpenCode's text MUST be removed, or retained only as an explicitly
labelled non-OpenCode alias.

The marker tables MUST be defined once and shared by every consumer, so that
`opsx-plan` and autopilot cannot disagree about what a denial looks like.

#### Scenario: A rule-denied shell command is reported as a permission denial
- **WHEN** a worker log has no final JSON object and contains
  `The user has specified a rule which prevents you from using this specific
  tool call`
- **THEN** `opsx-plan` records the stage as invalid output with a reason
  indicating that permission was denied before JSON output, and does not record
  the generic `expected a final JSON object line` reason

#### Scenario: External-directory prompt is auto-rejected
- **WHEN** a worker log has no final JSON object and contains an auto-rejected
  `external_directory` permission request
- **THEN** `opsx-plan` records the stage as invalid output with a reason
  indicating that permission was denied before JSON output

#### Scenario: A named permission denial is not retried
- **WHEN** a stage parse failure carries a permission-denial reason
- **THEN** `_is_retriable_invalid_output` reports it as non-retriable, so the
  stage is not re-attempted in place on a failure no retry can correct

#### Scenario: Every OpenCode-sourced marker is attested
- **WHEN** the marker tables are checked against an installed OpenCode binary
- **THEN** each marker attributed to OpenCode is present in that binary, and a
  marker that is absent fails the check rather than passing silently

#### Scenario: Marker tables cannot drift
- **WHEN** `opsx-plan` and autopilot resolve the permission-rejection or
  provider-failure markers
- **THEN** they resolve the same shared definition, and a test asserts their
  identity

#### Scenario: Valid final JSON remains authoritative
- **WHEN** a worker log contains noisy transcript lines and a valid final JSON
  object line
- **THEN** `opsx-plan` parses the JSON payload and does not report a
  permission-denial parse error
