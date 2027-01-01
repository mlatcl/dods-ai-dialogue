---
id: "2026-12-31_grain-open-save-loses-topics"
title: "Opening and saving 04_grain replaces the topics with one seed topic"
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
- grain
- data-loss
---

# Task: Opening and saving 04_grain replaces the topics with one seed topic

## Description

`04_grain` fits a single starting topic when it opens, for a study that has
none. It does so even when `scores.yml` already holds confirmed splits. Save,
or `referia run` over the stage, then writes the single topic over them, and
`05_distance` and `06_compare` use it when they are next run.

The page relied on `force_refit: false` to protect a saved fit. vongole now
accepts that argument and ignores it, so `refresh: true` on the same block
refits on every open.

## Acceptance Criteria

- [x] Opening and saving the page leaves saved topics unchanged
- [x] A study with no topics still gets one starting topic
- [x] A test covers both without API calls
- [x] The smoke workflow passes

## Implementation Notes

The precompute block now has `refresh: false`, so it runs only when the fields
are empty.

The topics are therefore not refitted when the codebook changes. After fitting
`03_vq` again, press **Reset** on `04_grain`.

## Related

- CIP: 0001

## Progress Updates

### 2027-01-01 (completed)

Merged in PR 20. The smoke workflow passes on `main`.
