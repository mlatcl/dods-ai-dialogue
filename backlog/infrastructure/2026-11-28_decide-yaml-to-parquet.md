---
id: "2026-11-28_decide-yaml-to-parquet"
title: "Decide whether to move phrases.yml and grounds.yml to parquet"
status: "Proposed"
priority: "Low"
created: "2026-11-28"
last_updated: "2026-11-28"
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
- [ ] Decision recorded (move, or stay on YAML, with reason)
- [ ] If moving: viewer and editing use of these stores checked first

## Implementation Notes

YAML is human-readable and viewer-editable; parquet is not. Weigh that against load cost.

## Related

- CIP: 0001

## Progress Updates

### 2026-11-28
Task created with Proposed status from accepted CIP-0001.
