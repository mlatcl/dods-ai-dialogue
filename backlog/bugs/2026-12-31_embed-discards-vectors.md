---
id: "2026-12-31_embed-discards-vectors"
title: "Embed on 02_embed pays for vectors and discards them"
status: "Completed"
priority: "High"
created: "2026-12-31"
last_updated: "2027-01-01"
category: "bugs"
related_cips: ["0001"]
owner: "Neil D. Lawrence"
dependencies: []
tags:
- backlog
- dataflow
- embeddings
---

# Task: Embed on 02_embed pays for vectors and discards them

## Description

Embed writes its result to `extraction_phrases`. On `02_embed` that column is
input from `02_extract`, so it is read-only. The write is dropped without an
error: the calls are made, the page reports no failure, and Save leaves
`records.parquet` as it was.

A corpus packed earlier is not damaged, but it cannot be embedded again.

## Acceptance Criteria

- [x] Embed writes to its own column, and Save packs it
- [x] Vectors are cached, so a second run does not pay again
- [x] Saving without embedding leaves an existing `records.parquet` alone
- [x] A test covers all three without API calls

## Implementation Notes

The same pattern as `dods-pub-dialogue`: `embedded_phrases`, held in
`_data/02_embed/_embed_cache.parquet`. `phrases.yml` still comes from
`extraction_phrases`, so it does not depend on Embed.

A cached vector is not marked when its unit is extracted again. After a new
extract, use Refresh all, or `referia run --refresh`.

That a dropped write raises no error is a fault in the tool, not this study.

## Related

- CIP: 0001

## Progress Updates

### 2027-01-01 (completed)

Merged in PR 19. The smoke workflow passes on `main`.
