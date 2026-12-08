# Tasks: add-human-only-pause-flag

## 1. Loader validation and resolution

- [x] 1.1 In `lib/orchestrator/planref.py` `load_plan()`, parse
  `pause_before_human_only` per `[[changes]]` entry via
  `c.get("pause_before_human_only", ...)`, validate it with an
  `isinstance(..., bool)` check, and raise `base.PlanError` naming the key
  and the change id on a non-boolean value
- [x] 1.2 Raise `base.PlanError` naming the key and the change id when
  `pause_before_human_only = true` appears without `pause_before = true`
- [x] 1.3 Resolve the key into the loaded change configuration as a concrete
  bool (absent on a gated change → `True`; absent without a gate → `False`;
  explicit values preserved), leaving every pre-existing field's loading
  unchanged

## 2. Derived manifest preservation

- [x] 2.1 Add `pause_before_human_only` to the synthesized single-change
  config (`by_id`) in `orchestrator/opsx-plan.py`
- [x] 2.2 Serialize the key in `render_single_change_manifest()` only when a
  gated change delegates (`false`), never `true`
- [x] 2.3 Add the key to `_SERIALIZED_CHANGE_KEYS` so `_compare_configs()`
  round-trip verification covers it

## 3. Compiler guidance

- [x] 3.1 Add a `pause_before_human_only` row to the `[[changes]]` key table
  in `build_schema_guidance()` in `lib/orchestrator/compiler.py`, stating
  the human-only default, the delegation opt-out, and the valid-combination
  rule
- [x] 3.2 Extend the "Preserve manual gates" rule in
  `build_compile_prompt()` to cover both `pause_before` and
  `pause_before_human_only`

## 4. Canonical surfaces and documentation

- [x] 4.1 Exercise the key in the canonical sample pair: add
  `pause_before_human_only = false` on a gated change in
  `orchestrator/samples/sample-plan.toml` and describe it in
  `orchestrator/samples/sample-plan.md`
- [x] 4.2 Document the key in `core/plan-authoring.md` (machine-read compile
  convention and gates guidance) and keep
  `adapters/codex-cli/plugin/opsx-controller/plan-authoring.md`
  byte-identical
- [x] 4.3 Add the key to `skills/opsx-plan-manifest/references/schema.md`
  (key table and any gate prose) and keep
  `adapters/codex-cli/plugin/skills/opsx-plan-manifest/references/schema.md`
  byte-identical; confirm the auditor recognizes the key via its loader
  source derivation with no code change
- [x] 4.4 Document the key in `docs/opsx-plan-operator-workflow.md` (key
  table and `Manual gates: pause_before` section) and in the
  `orchestrator/README.md` manifest key list

## 5. Tests

- [x] 5.1 Create `tests/supervisor/test_pause_flag.py` asserting: the three
  resolution cases (absent-with-gate → human-only, explicit `true` with
  gate → human-only, explicit `false` with gate → delegated), a named error
  for `true` without `pause_before = true`, named errors for non-boolean
  values, and unchanged loading of a legacy manifest without the key
- [x] 5.2 Extend the derived-manifest tests so a delegated change's
  generated manifest serializes `pause_before_human_only = false` and
  survives the round-trip comparison
- [x] 5.3 Extend the compiler tests so schema guidance and the compile
  prompt are asserted to cover the key
- [x] 5.4 Extend the canonical sample tests so the exercised-field surface
  includes the key and the sample still loads and round-trips

## 6. Validation

- [x] 6.1 Run `python3 -m unittest discover -t . -s tests` from the
  repository root — all tests pass
- [x] 6.2 Run `node tests/opencode/test-opsx-usage-emitter.js` — passes
- [x] 6.3 Run `openspec validate add-human-only-pause-flag --strict` —
  passes
