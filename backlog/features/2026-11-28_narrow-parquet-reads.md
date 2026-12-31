---
id: "2026-11-28_narrow-parquet-reads"
title: "Add select_columns to parquet inputs"
status: "Proposed"
priority: "Low"
created: "2026-11-28"
last_updated: "2026-12-31"
category: "features"
related_cips: ["0001"]
owner: "Neil D. Lawrence"
dependencies: ["2026-11-28_profile-stage-loads"]
tags:
- backlog
- dataflow
- inherit
---

# Task: Add select_columns to parquet inputs

> **Note**: Implements CIP-0001 (Minimise input loads and maximise inherit across dialogue stages).

## Description

Declare `select_columns` on every parquet input (notably `records.parquet` in eight stages) so each stage reads only the columns it uses.

## Acceptance Criteria

- [ ] Each parquet input lists the columns its stage uses
- [ ] Outputs identical to before
- [ ] Tests and smoke workflow pass

## Implementation Notes

Remember `unit_id` is the parquet index, not a column; do not list it in `select_columns`.

## Related

- CIP: 0001

## Progress Updates

### 2026-11-28
Task created with Proposed status from accepted CIP-0001.

### 2026-12-31
`records.parquet` is no longer written. 05, 06 and `siding_lens` list the
columns they read from `phrases.parquet`; only 05 reads the embeddings beside
`03_vq`. `siding_kind` inherits the table without them.
