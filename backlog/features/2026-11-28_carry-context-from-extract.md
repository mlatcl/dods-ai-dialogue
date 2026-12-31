---
id: "2026-11-28_carry-context-from-extract"
title: "Carry context columns forward from 02_extract; drop chunks.yml reads"
status: "Proposed"
priority: "High"
created: "2026-11-28"
last_updated: "2026-11-28"
category: "features"
related_cips: ["0001"]
owner: "Neil D. Lawrence"
dependencies: ["2026-11-28_profile-stage-loads"]
tags:
- backlog
- dataflow
- inherit
---

# Task: Carry context columns forward from 02_extract; drop chunks.yml reads

> **Note**: Implements CIP-0001 (Minimise input loads and maximise inherit across dialogue stages).

## Description

Extend `02_extract` output (`extracts.parquet`) with context columns (`format`, `round`, `session_type`, `participant_id`, `doc_id`, `filename`, `group`). Update `inherit` in `02_embed` and `07_grounds` and remove their `chunks.yml` reads. Check `08_questions`.

## Acceptance Criteria

- [ ] `extracts.parquet` carries the listed columns
- [ ] `02_embed` and `07_grounds` no longer declare `chunks.yml`
- [ ] `08_questions` assessed and updated or justified
- [ ] Outputs identical to before apart from added columns
- [ ] Tests and smoke workflow pass

## Implementation Notes

Corpus files need regenerating by re-running `02_extract` and `02_embed`.

## Related

- CIP: 0001

## Progress Updates

### 2026-11-28
Task created with Proposed status from accepted CIP-0001.

### 2026-12-31
`02_embed` and `07_grounds` now inherit from `02_extract`, so neither declares
`chunks.yml`. `extracts.parquet` does not carry the context columns: they
come down the inherited input, which still reads `chunks.yml` once. On a
synthetic corpus every store from `02_extract` to `09_validate` is unchanged.

`08_questions` inherits `01_chunk`, which owns the bot question it reads.
