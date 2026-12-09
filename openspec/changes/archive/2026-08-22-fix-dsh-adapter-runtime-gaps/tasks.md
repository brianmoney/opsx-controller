## 1. Validate the dsh preview contract

- [x] 1.1 Run a bounded local dsh headless check against the installed/pinned release with the current map-shaped patch.
- [x] 1.2 Verify the top-level array patch shape and the accepted model configuration fields.
- [x] 1.3 Verify the supported `reasoningEffort` path and record the dsh version and result in the design/implementation notes.

## 2. Update the dsh shim

- [x] 2.1 Emit the release-validated patch shape while preserving provider mapping and no-model behavior.
- [x] 2.2 Read each role's `OPSX_<ROLE>_VARIANT`, pass through supported values, apply the explicit alias map, and warn/drop unknown values.
- [x] 2.3 If required by verification, merge variant settings without overwriting unrelated operator settings.
- [x] 2.4 Sweep stale shim-owned model patch files older than one hour before writing a new patch.
- [x] 2.5 Add version-specific revalidation notes for `PINNED_DSH_PACKAGE`, `BUILTIN_PROVIDER_MAP`, and the patch-shape comment.

## 3. Make telemetry attribution explicit

- [x] 3.1 Add `model.attribution` to the telemetry record contract and set `configured` only for the dsh configuration fallback.
- [x] 3.2 Preserve `observed` attribution for runtime model sources and null attribution when identity is unavailable.
- [x] 3.3 Document dsh's current usage/cost measurement gap and configured-model attribution in operator-facing docs.

## 4. Add regression coverage

- [x] 4.1 Test dsh patch shape, provider mapping, variant pass-through, aliases, unknown labels, and empty variants.
- [x] 4.2 Test stale-patch removal, fresh/foreign-file preservation, and filesystem-error tolerance.
- [x] 4.3 Test telemetry attribution for configured fallback, observed identity, and unavailable identity.
- [x] 4.4 Run `python3 -m unittest discover -t . -s tests`.
- [x] 4.5 Run `node tests/opencode/test-opsx-usage-emitter.js`.
- [x] 4.6 Run `openspec validate fix-dsh-adapter-runtime-gaps --strict`.
