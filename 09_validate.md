---
layout: referia
permalink: /09_validate/
# =============================================================================
# Dialogue analysis — 09 word-list floor (CIP-001E)
# =============================================================================
#
# Transparent experience language in each point's own quote. No model.
# Own-words recode, hand-check sheets, and kappa vs the main run stay in
# the public package (05_validation) until a later CIP-001E slice.
# =============================================================================

referia_config_version: 2
title: "AI dialogue formats — word-list experience floor"
description: >
  Assess word-list floor on Part B. Flag quotes that contain
  first-person / family / work experience language. A floor, not the
  paper's 17.7 vs 4.1 (that is 07_part_b from 07 codes).
date: 2026-10-29
seq: 90

display:
  layout: side_by_side

parameters:
  type: yaml
  directory: _data/09_validate
  filename: parameters.yml
  index: index
  select: dialogue-v1

# Coded points come from 07_grounds, along the chain.
inherit:
  directory: .
  filename: 07_grounds.md
  along: output
  ignore:
    - viewer
    - cache
    - filters
    - sort
    - display

output:
  type: yaml
  filename: wordlist.yml
  directory: _data/corpus
  index: Name
  select: corpus
  strict_columns: false
  columns:
    - wordlist_rows
    - wordlist_md

store_status: true

viewer:
  - liquid: |
      ## Access / Assess / Address

      Nested loop: Access quotes, Assess explicit experience language,
      Address a floor on the Part B coding.

      **Access.** Data: each point's own supporting quote, from the
      coded points inherited from `07_grounds`. Writes
      `_data/corpus/wordlist.yml`. Local regex only.

      **Assess.** First-person / family / work markers in
      `parameters.yml` characterise how often experience language is
      even present in the quotes. Model-independent, reusable as a
      quality floor on any later experience coding.

      **Address.** A floor on 07's experience codes, not the paper's
      17.7 vs 4.1 estimator on 07_part_b (07 can code experience
      without those words, and can refuse them). Format-blind recode
      of 300 is not this page.

  - liquid: |
      ## Paper reconstruction

      Independent reconstruction of the **word-list** check only.
      Tweaks: `parameters.yml`.

      > First, we constructed a word list that set out explicit markers
      > of personal or other experience in supporting quotes. This
      > provided a model-independent check on the classification.

      The paper’s second check — format-blind recode of a sample of
      300 — is not this page. Leave it until you want that coding
      pass.

  - liquid: |
      ## What this page is

      One corpus row. Transparent regex over each point's **own quote**
      (first-person / family / work experience language in
      `parameters.yml`). No model. A **floor** on how often experience
      language is even present — not the paper's 17.7 vs 4.1 (that is
      07_part_b from 07 codes, which can code experience without those words, and
      can refuse them).

      **What you should see:** hit rates by format, optionally crossed
      with 07 bases when `grounds.parquet` exists.

      **Waiting on another stage:** own-words recode (format-blind
      second coding of labelled spring workshop points) and hand-check
      sheets. This page is the word-list floor only.

  - type: PopulateButton
    field: _run_wordlist
    args:
      grain: corpus
      description: Count word-list hits
      target: wordlist_md
      compute: &wl_compute
        function: run_wordlist_floor
        field:
          - wordlist_rows
          - wordlist_md
        refresh: true
        column_args:
          quotes: quote
          bases: basis
          groups: format
          doc_ids: doc_id

review:
  - type: precompute
    specifications:
      - function: run_wordlist_floor
        field:
          - wordlist_rows
          - wordlist_md
        refresh: true
        column_args:
          quotes: quote
          bases: basis
          groups: format
          doc_ids: doc_id

  - type: Markdown
    field: wordlist_md
    liquid: |
      {{ wordlist_md }}
---

# AI dialogue formats — word-list experience floor

Assess word-list floor on Part B. Flag quotes that contain first-person / family / work experience language. A floor, not the paper's 17.7 vs 4.1 (that is 07_part_b from 07 codes).

## Access / Assess / Address

Nested loop: Access quotes, Assess explicit experience language,
Address a floor on the Part B coding.

**Access.** Data: each point's own supporting quote, from the
coded points inherited from `07_grounds`. Writes
`_data/corpus/wordlist.yml`. Local regex only.

**Assess.** First-person / family / work markers in
`parameters.yml` characterise how often experience language is
even present in the quotes. Model-independent, reusable as a
quality floor on any later experience coding.

**Address.** A floor on 07's experience codes, not the paper's
17.7 vs 4.1 estimator on 07_part_b (07 can code experience
without those words, and can refuse them). Format-blind recode
of 300 is not this page.

## Paper reconstruction

Independent reconstruction of the **word-list** check only.
Tweaks: `parameters.yml`.

> First, we constructed a word list that set out explicit markers
> of personal or other experience in supporting quotes. This
> provided a model-independent check on the classification.

The paper’s second check — format-blind recode of a sample of
300 — is not this page. Leave it until you want that coding
pass.
