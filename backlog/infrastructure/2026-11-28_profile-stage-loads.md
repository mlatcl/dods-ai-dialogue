---
id: "2026-11-28_profile-stage-loads"
title: "Profile dialogue stage load times and lynguine loading behaviour"
status: "Completed"
priority: "High"
created: "2026-11-28"
last_updated: "2026-11-28"
category: "infrastructure"
related_cips: ["0001"]
owner: "Neil D. Lawrence"
dependencies: []
tags:
- backlog
- dataflow
- inherit
---

# Task: Profile dialogue stage load times and lynguine loading behaviour

> **Note**: Implements CIP-0001 (Minimise input loads and maximise inherit across dialogue stages).

## Description

Measure the load phase of each stage (`01_chunk` … `11_multiverse`) on the current corpus, and confirm whether lynguine loads declared sources lazily or in full. Also confirm that stale-data detection and the discovered DAG (referia CIP-0023) do not rely on reads we plan to drop.

## Acceptance Criteria

- [x] Per-stage load times recorded (before-change baseline)
- [x] Lazy or eager loading in lynguine documented
- [ ] Stale-data and DAG dependence on dropped reads documented (deferred to carry-context task)
- [x] Findings recorded in this task and fed back to CIP-0001 open questions

## Implementation Notes

Baseline numbers are needed to judge every later task and the YAML-to-parquet decision.

## Related

- CIP: 0001

## Progress Updates

### 2026-11-28
Task created with Proposed status from accepted CIP-0001.

### 2026-11-28 — Profiling results

Run on the current private corpus, one stage store at a time, with a
GPy test run competing for CPU, so absolute times are indicative only.
"Raw" is `yaml.load(..., CSafeLoader)` or `pq.read_table`; "lynguine" is
`lynguine.access.io.read_yaml` / `read_parquet`.

| Store | Size | Raw | Via lynguine |
|---|---|---|---|
| `chunks.yml` | 4.4 MB | 3.9 s | 61 s |
| `turns.yml` | 1.0 MB | 2.0 s (1.1 s repeat) | 14.6 s |
| `scores.yml` | 0.2 MB | 0.5 s | 6.8 s |
| `phrases.yml` | 16.6 MB | 23.8 s | 197 s |
| `grounds.yml` | 7.2 MB | 16.9 s | 158 s |
| `document_distance.yml` | 2.9 MB | 17.0 s | not run |
| `records.parquet` | 139 MB | 10.3 s | 59 s |
| `codebook.parquet` | 4.1 MB | 0.07 s | 2.4 s |
| `extracts.parquet` | 1.9 MB | 0.6 s | 1.4 s |

Findings:

1. **YAML is slow because of the loader, not the files.** lynguine's
   `read_yaml_file` calls `yaml.safe_load` (pure Python). Direct
   comparison: `scores.yml` 4.9 s vs 0.5 s, `turns.yml` 20.6 s vs 1.1 s
   with `CSafeLoader`, roughly 10-19x. Using `CSafeLoader` when available
   is a lynguine change and probably the largest single win.
2. **`records.parquet` is one row; 139 of its 139 MB is `embeddings`.**
   lynguine's `read_parquet` reads the whole table and converts it to
   Python lists (`_python_lists_from_parquet`): 59 s against 10 s raw.
3. **`select_columns` does not reduce I/O.** It is applied after the read
   (`io.py`, post-load `df.loc[:, select_columns]`), so
   "narrow parquet reads" does nothing until lynguine passes `columns=`
   to `pq.read_table`.
4. Stages that never use embeddings (`07_part_b`, `08_questions`,
   `09_validate`, plus `05_distance` and `06_compare` after CIP-0001
   step 2) still pay for them, because `records.parquet` stores
   embeddings in the same table.
5. Lazy vs eager: sources are read eagerly in full; no lazy path found.
   Stale-data and discovered-DAG dependence on dropped reads is not yet
   checked; see the carry-context task.

Consequences for CIP-0001:

- Dropping `chunks.yml` reads is still worthwhile (61 s per read in
  lynguine), but a faster YAML loader would shrink every YAML cost
  without touching stage files.
- The biggest cost is `records.parquet`. Splitting embeddings into their
  own store, or having lynguine honour column projection, matters more
  than the `inherit` work for eight stages.
- Both fixes are in lynguine, so they need a lynguine CIP; CIP-0001 should
  be updated to say so.

Addendum (same day): a full single-process run, which overlapped the
runs above, gave `phrases.yml` 197 s, `grounds.yml` 158 s,
`chunks.yml` 56 s, `turns.yml` 25 s, `scores.yml` 6 s and
`records.parquet` 146 s through lynguine (inflated by CPU contention;
the 59 s `records` figure above is the cleaner one). The ordering and the
conclusions are unchanged: `phrases.yml` and `grounds.yml` are the most
expensive YAML reads, so `09_validate`, `10_sequence` and `11_multiverse`
pay most.
