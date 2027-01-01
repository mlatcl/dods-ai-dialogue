---
id: "2027-01-01_vq-ignores-codebook-size"
title: "03_vq fits 64 clusters when n_vq is set to 40"
status: "Completed"
priority: "High"
created: "2027-01-01"
last_updated: "2027-01-01"
category: "bugs"
related_cips: ["0001"]
owner: "Neil D. Lawrence"
dependencies: []
tags:
- backlog
- vq
- parameters
---

# Task: 03_vq fits 64 clusters when n_vq is set to 40

## Description

`n_vq` is a setting in `_data/03_vq/parameters.yml`, and `03_vq` also saves it
as a result in `codebook.parquet`. When both hold a column of that name, the
page reads the result. With no codebook the result is blank, so the setting is
hidden, and vongole (CIP-000B) replaces the blank with its default of 64.
There is no warning.

Once a codebook is saved, its `n_vq` goes on hiding the setting: the page shows
the old number, and a new number typed on the page is saved in the codebook and
not in `parameters.yml`.

## Acceptance Criteria

- [x] With no codebook, Fit VQ makes the number of clusters that is set
- [x] The same holds with a codebook saved by the old page
- [x] A number changed on the page is saved in `parameters.yml`
- [x] The page says how many clusters the saved codebook has
- [x] Opening the page does not change a saved codebook
- [x] A test covers these without API calls
- [x] The smoke workflow passes

## Implementation Notes

`n_vq` is no longer a result of the page. An old codebook still has the column,
so the page skips it on reading (`ignore_columns`), and the next Save drops it.

The number of clusters in a codebook is the length of `codebook_phrases`, so it
does not need a column of its own.

This changes no saved codebook. A codebook of 64 clusters stays until someone
fits `03_vq` again, and `04_grain` to `06_compare` depend on it.

## Related

- CIP: 0001
- vongole CIP-0009 and CIP-000B, whose page checks found this

## Progress Updates

### 2027-01-01

Task created, and the page fixed with tests. On a copy of the real corpus, the
page opens on the saved 64-cluster codebook without changing it and shows the
setting of 40. Fit VQ then makes 40 clusters. `04_grain`, `05_distance` and
`06_compare` open as before.

The smoke workflow passes on `main` after PR 22 was merged. Task completed.
