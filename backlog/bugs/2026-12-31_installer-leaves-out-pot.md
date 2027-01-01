---
id: "2026-12-31_installer-leaves-out-pot"
title: "The installer leaves out POT, so 05_distance saves zero distances"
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
- installer
- data-loss
---

# Task: The installer leaves out POT, so 05_distance saves zero distances

## Description

`05_distance` needs the POT package for its document distances. vongole lists
it in the optional `distance` extra, which `scripts/install.sh` and the manual
steps in the README did not ask for.

The page reports no error. vongole returns a matrix of zeros, with a note in
the test results. `05_distance` calculates when it opens, so opening it and
pressing Save replaces good distances with zeros.

## Acceptance Criteria

- [x] `scripts/install.sh` and the README install `vongole[distance]`
- [x] A test calculates a distance and fails without POT
- [x] The installer test checks that POT is in a new environment
- [x] The smoke workflow passes

## Implementation Notes

An environment that is already installed needs `scripts/install.sh` again, or
`pip install "pot>=0.9.4"`.

That a missing package gives zeros instead of an error is a fault in vongole,
not this study.

## Progress Updates

### 2027-01-01 (completed)

Merged in PR 21. The smoke workflow passes on `main`.

vongole now raises an error when POT is missing (vongole PR 68).
