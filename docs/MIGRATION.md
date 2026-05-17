# Schema migration v0.1 → v0.2 (facade)

## What was generalized

- `JobCategory` now includes `FACADE_RENOVATION`
- `ScopeBrief` accepts **either** interior wet-room specs (`shower_spec`, `partition_wall`, …) **or** `facade_scope` without interior room models
- `PricingReadiness` criteria branch on `is_facade` — drainage/partition checks skipped; scaffolding/surface checks added

## What was added

- `FacadeScope` model: scaffolding, Haussmannian flag, protected zone, déclaration préalable, Bâtiments de France, copropriété
- `TaskType.SCAFFOLDING`, `TaskType.FACADE_REPAIR`
- `src/donizo_scope/facade.py` — `build_facade_scope_brief()` template builder
- `tests/test_facade_migration.py`

## What was deprecated

- Nothing removed. Interior fields remain optional.

## Why v0.1 did not fully generalize

Initial schema centered **room-based transformations** (showers, partitions, drainage). Facade ravalement is **envelope-surface** scoped with **zero rooms**, different permits, and scaffolding as primary access — not a special case of `ShowerSpec`.

## Backward compatibility

- Wine bar shower pipeline unchanged
- All pre-migration pytest tests pass
- `extraction_metadata.schema_version` bumped to `0.2.0` only for facade builder output
- JSON consumers should check `job_category` before reading `shower_spec`
