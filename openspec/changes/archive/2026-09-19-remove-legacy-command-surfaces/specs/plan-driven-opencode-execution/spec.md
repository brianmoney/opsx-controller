## REMOVED Requirements

### Requirement: `/opsx-drive` remains available for manual single-change control

**Reason**: The `/opsx-drive` command surface is deleted by this change, so the
adapter no longer provides a manual `/opsx-drive <change-id>` controller. The
supported single-change entrypoint is `opsx-run <change-id>`, which drives the
direct implement-review-archive loop without a plan manifest.

**Migration**: Operators who drove one change manually with
`/opsx-drive <change-id>` should use `opsx-run <change-id>` instead. Plan runs
are unaffected because direct dispatch already owns the plan execution path.
