---
id: "2026-12-31_repair-pages-current-stack"
title: "Repair the stage pages for the current referia and vongole"
status: "Completed"
priority: "High"
created: "2026-12-31"
last_updated: "2027-01-01"
category: "infrastructure"
related_cips: ["0001"]
owner: "Neil D. Lawrence"
dependencies: []
tags:
- backlog
- dataflow
- vongole
---

# Task: Repair the stage pages for the current referia and vongole

> **Note**: Related to CIP-0001 (Minimise input loads and maximise inherit across dialogue stages).

## Description

Admitted functions now see only the columns a page passes to them. Several
pages relied on a function finding its own data.

- `04_grain`, `05_distance`, `06_compare`, `08_questions`, `09_validate` and
  `11_multiverse` return 503.
- The buttons on the three sidings fail.
- `07_part_b` loads, but reports that there are no coded grounds.
- Rebuild on `01_turns` returns no turns, and Save then empties `turns.yml`.
- `scripts/run_multiverse.py` calls `get_value` with an argument it no longer
  takes.
- `scripts/install.sh` cannot install: referia needs a newer vongole than
  PyPI has, lynguine needs python-liquid 3, and all need Python 3.12.

## Acceptance Criteria

- [x] Every page loads, on a full corpus and on the synthetic smoke corpus
- [x] Each page passes its functions the columns they need
- [x] `10_sequence` runs the look-back test from the page
- [x] Saved results are reproduced, apart from random draws and results that
      were saved before the coding was complete
- [x] An existing corpus can be brought up to date without API calls
- [x] The smoke test opens every page
- [x] The smoke workflow passes

## Implementation Notes

Later stages read one row of aligned lists, written by Save on the stage
that owns the data. `scripts/pack_corpus.py` builds those packs from stores
saved earlier. `kinds`, `unit_ids`, `phrase_ids` and `verified` go in
`records.parquet`, so Part A does not depend on Part B.

The turns rebuild reads DOCX, which an admitted function may not do, so it
is `scripts/run_turns.py`. The pipeline graph on `11_multiverse` needs a
manifest that a page cannot supply; it waits for referia CIP-0023 Phase 3.

## Related

- CIP: 0001

## Progress Updates

### 2026-12-31
Task created and pages repaired. The smoke workflow needs a vongole `main`
whose stored evidence matches its code.

### 2027-01-01 (completed)

Merged in PR 19. The smoke workflow passes on `main`.
