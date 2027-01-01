---
id: "2026-12-31_installer-test-copies-local-stores"
title: "Installer test copies part of a local corpus"
status: "Completed"
priority: "High"
created: "2026-12-31"
last_updated: "2027-01-01"
category: "bugs"
related_cips: []
owner: "Neil D. Lawrence"
dependencies: []
tags:
- backlog
- tests
- ci
---

# Task: Installer test copies part of a local corpus

## Description

`tests/smoke/test_installer.py` runs the installer in a copy of the study. The
copy left out parquet files but kept the YAML stores beside them. In a study
that already has a corpus, as in CI, `seed_dummies.py` then finds part of a
corpus and refuses to write. On a working checkout the copy also put local
stores in the temporary folder.

## Acceptance Criteria

- [x] The copy holds only the data files that the repository tracks
- [x] A quick test checks this
- [x] The installer test passes in a study that is already seeded

## Progress Updates

### 2027-01-01 (completed)

Merged in PR 19. The smoke workflow passes on `main`.
