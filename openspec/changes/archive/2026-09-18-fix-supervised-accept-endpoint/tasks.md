## 1. Expose operator acceptance on the broker endpoint

- [x] 1.1 Add `_operator_accept` to `lib/supervisor/endpoints.py`: resolve the mutable job, build the operator principal from the peer credentials, and record receipts through `broker.record_acceptance` in one transaction.
- [x] 1.2 Register `"accept"` in `OPERATOR_HANDLERS` so the verb is reachable only from the operator endpoint, leaving the worker-actions table and the tables' disjointness unchanged.
- [x] 1.3 Test the verb over the real dispatch surface: drive `{"verb": "accept", ...}` through `broker_client.serve_one` and assert the durable `acceptance` receipt plus projection regeneration.
- [x] 1.4 Align the fake transport's accept response key with the real handler (`accepted`).

## 2. Validation

- [x] 2.1 Run `python3 -m unittest discover -t . -s tests` and `node tests/opencode/test-opsx-usage-emitter.js` from the repository root; both must pass.
- [x] 2.2 Run `openspec validate fix-supervised-accept-endpoint --strict`.
- [x] 2.3 Maintainer note: after merge, re-run `bash install.sh --global --verify` and restart `opsx-supervise.service` so the installed runtime serves the new verb.
