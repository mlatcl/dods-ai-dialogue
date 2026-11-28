---
id: "2026-11-28_profile-stage-loads"
title: "Profile dialogue stage load times and lynguine loading behaviour"
status: "Ready"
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

- [ ] Per-stage load times recorded (before-change baseline)
- [ ] Lazy or eager loading in lynguine documented
- [ ] Stale-data and DAG dependence on dropped reads documented
- [ ] Findings recorded in this task and fed back to CIP-0001 open questions

## Implementation Notes

Baseline numbers are needed to judge every later task and the YAML-to-parquet decision.

## Related

- CIP: 0001

## Progress Updates

### 2026-11-28
Task created with Proposed status from accepted CIP-0001.
