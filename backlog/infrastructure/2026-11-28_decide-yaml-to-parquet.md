---
id: "2026-11-28_decide-yaml-to-parquet"
title: "Decide whether to move phrases.yml and grounds.yml to parquet"
status: "Completed"
priority: "Low"
created: "2026-11-28"
last_updated: "2027-01-01"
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

- [x] Re-profiled load times compared with baseline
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

### 2027-01-01
Load times measured on a copy of the real corpus. "Before" is the commit before
the move (`ab2880c^`), with its packed stores built by its own
`scripts/pack_corpus.py`. "After" is `83dd747`. Both used the same installed
referia, lynguine and vongole. Each figure is the median of five runs, each in a
new process, not counting Python imports.

| What | Before | After |
|---|---|---|
| Open `09_validate` | 0.72 s | 0.69 s |
| `09_validate`, Count word-list hits | 0.18 s | 0.14 s |
| Open `11_multiverse` | 0.41 s | 0.61 s |
| `scripts/run_multiverse.py`, whole run | 4.00 s | 1.28 s |

| Store, read through lynguine | Time |
|---|---|
| `phrases.yml` | 1.28 s |
| `records.parquet` | 0.82 s |
| `phrases.parquet` (replaces both) | 0.90 s |
| `grounds.yml` | 1.17 s |
| `phrase_grounds.parquet` | 0.14 s |
| `grounds.parquet` (replaces both) | 0.06 s |

- The saved results of both stages are the same before and after.
- The pages open in about the same time. `09_validate` already read a packed
  parquet store. `11_multiverse` is 0.2 s slower to open, because the page now
  loads the coded points; before, only the script read them.
- The gain is in `run_multiverse.py`, which no longer parses the two YAML files.
- Peak memory for a page is 55 to 80 MB higher (about 520 MB).
- The baseline in `2026-11-28_profile-stage-loads` (`phrases.yml` 23.8 s raw and
  197 s through lynguine) does not compare directly: it was taken on a busy
  machine with older software. The YAML files now read in under 1.5 s, so speed
  alone is a weaker reason for the move than it looked. One store in place of
  two, passed on by `inherit:`, still stands.

All criteria are met. Completed.
