# CIP-0005 / CIP-0028 stack validation (private corpus)

Branch: cip0005-stack-validate
Date: 2026-12-06
Referia/vongole: editable local main in study `.venv`

## Automated gate

- `referia check --root . --format json` → error_count=0 (18 pages)
- `SMOKE_SKIP_INSTALLER=1 pytest tests/smoke -q` → 4 passed, 1 skipped
- Stage YAML: zero dropped Wave-2-C / restricted-miss function names

## Paper path HTTP load (private `_data/corpus/`)

- [x] `/` status=200 bytes=55569
- [x] `/01_chunk/` status=200 bytes=1451982
- [x] `/01_turns/` status=200 bytes=38859
- [x] `/02_extract/` status=200 bytes=107228
- [x] `/02_embed/` status=200 bytes=141757
- [x] `/03_vq/` status=200 bytes=4124443
- [x] `/04_grain/` status=200 bytes=74834
- [x] `/05_distance/` status=200 bytes=1580040
- [x] `/06_compare/` status=200 bytes=40045
- [x] `/07_grounds/` status=200 bytes=145147
- [x] `/07_part_b/` status=200 bytes=40596
- [x] `/08_questions/` status=200 bytes=37699
- [x] `/09_validate/` status=200 bytes=37374
- [x] `/10_sequence/` status=200 bytes=39247

## Notes

- Number parity with the paper is out of scope (GAP P0).
- YAML no longer calls Python-only helpers; existing stores used for load.
- Grain naming: Propose (`label_model ≠ stub`) or `Compute._subject_grain_*` from a driver.
- 03_vq / 04_grain admitted Address buttons remain (`subject_vq_fit`, `subject_grain_propose_split` / `confirm_split` / `undo_split` / `fit` / `reset`); fit/propose not force-refit in this pass (existing private stores loaded successfully).
- All 01–10 pages returned HTTP 200 with no restricted fail-closed / unregistered compute errors.

