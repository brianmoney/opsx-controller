# fix-worker-permission-denial-reporting

An OpenCode permission denial is supposed to be a named stage outcome, but the
parser matches only OpenCode's `ask`-path wording — and the archived change that
added it switched agents to the `deny` path in the same commit, so the detector
could never fire. One marker (`external_directory permission denied`) is not
OpenCode wording at all; it was invented in a test and then added to the
production list, making the test tautological.

The model-level conductor also has none of the delegated-shell and
denial-handling contract that the legacy `/opsx-ship` conductor carries, so it
can instruct `opsx-review` into a command form that agent denies (`source *`).

This change names the real wording in the requirement, adds the deny-path marker,
single-sources the tables, forbids retrying a named denial, and ports the
delegation contract to `opsx-orchestrator`.

No permission widening, no `external_directory` change, no gate relaxation.
