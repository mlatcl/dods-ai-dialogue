---
id: "2026-11-28_decide-yaml-to-parquet"
title: "Decide whether to move phrases.yml and grounds.yml to parquet"
status: "In Progress"
priority: "Low"
created: "2026-11-28"
last_updated: "2026-12-31"
category: "infrastructure"
related_cips: ["0001"]
owner: "Neil D. Lawrence"
dependencies: ["2026-11-28_carry-context-from-extract","2026-11-28_fold-lookup-into-records","2026-11-28_narrow-parquet-reads"]
tags:
- backlog
- dataflow
- inherit
---

# Task: Decide whether to move phrases.yml and grounds.yml to parquet

> **Note**: Implements CIP-0001 (Minimise input loads and maximise inherit across dialogue stages).

## Description

After the other tasks, re-profile `09_validate` and `11_multiverse` and decide whether the phrase-grained YAML stores justify a format change. Record the decision; implement only if the numbers support it.

## Acceptance Criteria

- [ ] Re-profiled load times compared with baseline
- [x] Decision recorded (move, or stay on YAML, with reason)
- [x] If moving: viewer and editing use of these stores checked first

## Implementation Notes

YAML is human-readable and viewer-editable; parquet is not. Weigh that against load cost.

## Related

- CIP: 0001

## Progress Updates

### 2026-11-28
Task created with Proposed status from accepted CIP-0001.

### 2026-12-31
Decision (Neil): move both to parquet.

- Reason: stages pass data on by `inherit:`, so 05 to 11 now start from these
  tables. In the stage profile they were the slowest stores to read
  (`phrases.yml` 23.8 s, `grounds.yml` 16.9 s).
- `phrases.parquet` also holds the embeddings, so `records.parquet` goes, and
  with it the one-row packs written for 08, 09 and 10.
- What is lost: the two files can no longer be read or edited in a text editor.
  No page edits them. They are written by Save on `02_embed` and `07_grounds`,
  and those pages still show and edit the phrases and codes.
- `scripts/convert_stores.py` converts a saved corpus without API calls.

On a synthetic corpus the results of 03 to 11 and the three sidings are the
same before and after, and the same again from converted stores. Load times on
the real corpus have not been measured since the move.
