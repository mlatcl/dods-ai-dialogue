---
layout: referia
permalink: /02_embed/
# =============================================================================
# Dialogue analysis — 02 embed (theme space)
# =============================================================================
#
# Embed is a different Address question from extract. Input is the extract
# (_data/corpus/extracts.parquet). This page adds a vector to each phrase and
# saves one row per phrase, phrases.parquet. Compute: llm_embed_extraction_phrases.
# =============================================================================

referia_config_version: 2
title: "AI dialogue formats — embed phrases"
description: >
  Address embeddings (+ Access explode). Read the extract from
  _data/corpus/extracts.parquet, embed those phrases, and save one row per
  phrase to _data/corpus/phrases.parquet. Extract is 02_extract.
date: 2026-10-29
seq: 25

# Units and their context come from 02_extract, along the chain.
inherit:
  directory: .
  filename: 02_extract.md
  ignore:
    - viewer
    - cache
    - filters
    - sort
    - display

display:
  layout: inline_list
  detail_field: extraction_phrases

parameters:
  type: yaml
  directory: _data/02_embed
  filename: parameters.yml
  index: index
  select: dialogue-v1

# Vectors, one row per unit. extraction_phrases is read-only here, so Embed
# writes a column of its own, and a later run does not pay for it again.
cache:
  type: parquet
  filename: _embed_cache.parquet
  directory: _data/02_embed
  index: unit_id
  strict_columns: false
  columns:
    - embedded_phrases

# One row per phrase that has a vector. A save with nothing embedded keeps the
# file that is there.
output:
  type: parquet
  filename: phrases.parquet
  directory: _data/corpus
  index: phrase_id
  strict_columns: false
  explode:
    field: embedded_phrases
    index: phrase_id
    drop_incomplete: true
    inherit:
      - unit_id
      - filename
      - group
      - format
      - round
      - session_type
      - participant_id
      - extract_text
  columns:
    - phrase_id
    - phrase
    - embedding
    - kind
    - chunk_id
    - doc_id
    - quote
    - quote_support
    - verified
    - unit_id
    - filename
    - group
    - format
    - round
    - session_type
    - participant_id
    - extract_text

store_status: true

viewer:
  - liquid: |
      ## Access / Assess / Address

      Nested loop on each unit: Access the extract, Address the
      embedding, Access the phrase table.

      **Access.** Data: `_data/corpus/extracts.parquet` from `02_extract` (nested
      `extraction_phrases`), with the units of `_data/corpus/chunks.yml`
      inherited alongside. Save writes
      `_data/corpus/phrases.parquet` (one row per phrase, with its embedding).

      **Assess.** None here. Quote support was assessed on `02_extract`.
      VQ coverage is `03_vq`.

      **Address.** Embeddings (`text-embedding-3-large`) are the theme
      space for VQ. That is not the extract question.

  - liquid: |
      ## Paper reconstruction

      Independent reconstruction of the embedding step that follows
      extract. Tweaks: `parameters.yml`.

      > These extracted contributions were then converted into numerical
      > representations (embeddings) using OpenAI’s text-embedding-3-large
      > model, which captures semantic similarity between phrases.

  - liquid: |
      ## Store status

      **Input** the extract inherited from `02_extract` (`_data/corpus/extracts.parquet`)

      **Output** `{% if store_status.output.exists %}{{ store_status.output.path }} · {{ store_status.output.size_human }}{% else %}absent — Embed then Save writes phrases.parquet{% endif %}`

      ## What this page is

      Each **row is one dialogue unit** already extracted on
      `02_extract`. **Embed** greys once that unit's phrases already
      have vectors. Check **Refresh embed** on the row to run a
      filled unit again. **Embed all** skips filled units.
      **Refresh all** overwrites every visible unit that has phrases,
      including those already embedded. Use it after a new extract: a
      stored vector is not marked when its phrase changes. **Save** writes
      `phrases.parquet`. Phrases without embeddings are left out; Save with
      nothing embedded keeps the existing file.

      `doc_id` is the conversation grain from `01_chunk`. Expand
      **Phrases** to read the text — do not paste quotes into git.

      LLM client diskcache is API-cost only.
      {% if store_status.llm_diskcache.exists %}
      **LLM diskcache** `{{ store_status.llm_diskcache.path }}` — {{ store_status.llm_diskcache.label }}
      {% endif %}

execute:
  - _embed

review:
  - type: Section
    title: Embed parameters
    entries:
      - type: HTML
        args:
          value: >
            <p class="chrome-hint"><strong>Embed</strong> needs
            <code>_data/corpus/extracts.parquet</code> from 02_extract.
            <strong>Embed all</strong> writes vectors onto every visible
            unit that has phrases and is not yet embedded.</p>
      - type: Dropdown
        field: embed_model
        args:
          description: Embed model
          options:
            - text-embedding-3-large
            - text-embedding-3-small

  - type: Section
    title: Embed store
    args:
      collapse: false
    entries:
      - type: HTML
        args:
          value: >
            <p class="chrome-hint"><strong>Refresh all</strong> re-embeds
            every visible unit that has phrases, including ones already
            embedded. <strong>Reload embed</strong> discards unsaved
            edits and re-reads the extract and saved vectors.</p>
      - type: PopulateButton
        field: _refresh_embed
        args:
          description: Refresh all
          skip_filled: false
          skip_empty: extraction_phrases
          target: embedded_phrases
          filled_key: embedding
          compute: &embed_compute
            function: llm_embed_extraction_phrases
            field: embedded_phrases
            refresh: true
            row_args:
              extraction_phrases: extraction_phrases
              model: embed_model
              pca_dim: embed_pca_dim
      - type: ReloadButton
        field: _reload
        args:
          description: Reload embed

  - type: PopulateButton
    field: _embed
    args:
      description: Embed
      all: true
      once: true
      refresh_if: refresh_embed
      batch: 200
      concurrency: 8
      once_blocked: Already embedded. Check Refresh embed to run again.
      skip_empty: extraction_phrases
      filled_key: embedding
      target: embedded_phrases
      requires: extraction_phrases
      compute: *embed_compute

  - type: Checkbox
    field: refresh_embed
    args:
      description: Refresh embed

  - type: SaveButton

  - type: Textarea
    field: notes
    args:
      description: Embed notes
---

# AI dialogue formats — embed phrases

Address embeddings (+ Access explode). Read the extract from _data/corpus/extracts.parquet, embed those phrases, and save one row per phrase to _data/corpus/phrases.parquet. Extract is 02_extract.

## Access / Assess / Address

Nested loop on each unit: Access the extract, Address the
embedding, Access the phrase table.

**Access.** Data: `_data/corpus/extracts.parquet` from `02_extract` (nested
`extraction_phrases`), with the units of `_data/corpus/chunks.yml`
inherited alongside. Save writes
`_data/corpus/phrases.parquet` (one row per phrase, with its embedding).

**Assess.** None here. Quote support was assessed on `02_extract`.
VQ coverage is `03_vq`.

**Address.** Embeddings (`text-embedding-3-large`) are the theme
space for VQ. That is not the extract question.

## Paper reconstruction

Independent reconstruction of the embedding step that follows
extract. Tweaks: `parameters.yml`.

> These extracted contributions were then converted into numerical
> representations (embeddings) using OpenAI’s text-embedding-3-large
> model, which captures semantic similarity between phrases.
