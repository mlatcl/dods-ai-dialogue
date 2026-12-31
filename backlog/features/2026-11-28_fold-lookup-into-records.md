---
id: "2026-11-28_fold-lookup-into-records"
title: "Fold cluster_ids and kinds into records.parquet"
status: "Proposed"
priority: "Medium"
created: "2026-11-28"
last_updated: "2026-12-31"
category: "features"
related_cips: ["0001"]
owner: "Neil D. Lawrence"
dependencies: ["2026-11-28_carry-context-from-extract"]
tags:
- backlog
- dataflow
- inherit
---

# Task: Fold cluster_ids and kinds into records.parquet

> **Note**: Implements CIP-0001 (Minimise input loads and maximise inherit across dialogue stages).

## Description

Add `cluster_ids` and `kinds` to `records.parquet` (`02_embed` records output) so `05_distance` and `06_compare` can drop their codebook and phrases loads. `scores.yml` stays an explicit sidecar if its grain differs (referia CIP-0024 Class B).

## Acceptance Criteria

- [ ] `records.parquet` carries `cluster_ids` and `kinds`
- [ ] `05_distance` and `06_compare` no longer load codebook or phrases
- [ ] Outputs identical to before
- [ ] Tests and smoke workflow pass

## Implementation Notes

`cluster_ids` come from `03_vq`, which runs after `02_embed`; check ordering before choosing where they are added.

## Related

- CIP: 0001

## Progress Updates

### 2026-11-28
Task created with Proposed status from accepted CIP-0001.

### 2026-12-31
Overtaken by the move to parquet: `records.parquet` is no longer written.
`05_distance` and `06_compare` inherit the codebook through `04_grain` and read
document, format and kind from `phrases.parquet` with `store_args`. Neil to
decide whether to close this as superseded.
