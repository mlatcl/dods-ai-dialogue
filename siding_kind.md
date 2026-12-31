---
layout: referia
permalink: /siding_kind/
# =============================================================================
# Dialogue analysis — siding: extract kind reconstruction (CIP-001F)
# =============================================================================
#
# Not a numbered pipeline stage. Reads _data/corpus/phrases.yml; writes
# _data/corpus/kind_check.yml. Does not change extract, pack, or grain.
# =============================================================================

referia_config_version: 2
title: "AI dialogue formats — siding: extract kind check"
description: >
  Assess extract-kind consistency (siding Address). Off the main line.
  Five-fold bag-of-words reconstruction of concern / benefit /
  condition labels from phrase text (tf-idf + logistic regression).
  Chance vs collapse vs consistent. Does not rerun extract.
date: 2026-10-29
seq: 200

display:
  layout: side_by_side

parameters:
  type: yaml
  directory: _data/siding_kind
  filename: parameters.yml
  index: index
  select: dialogue-v1

# Tiny one-row store. Do not load records.parquet (embeddings) for this check.
input:
  type: yaml
  filename: constants.yml
  directory: _data/corpus
  index: index
  select: dialogue-v1

# Phrases packed by 02_embed: one row, shared by the whole page.
constants:
  type: parquet
  filename: records.parquet
  directory: _data/corpus
  index: Name
  select: corpus
  select_columns:
    - Name
    - phrases
    - groups
    - doc_ids
    - phrase_ids
    - verified
    - kinds

output:
  type: yaml
  filename: kind_check.yml
  directory: _data/corpus
  index: index
  strict_columns: false
  columns:
    - kind_check
    - kind_confusion
    - kind_coefs
    - kind_flags
    - kind_check_md
    - n_kind_phrases

store_status: true

viewer:
  - liquid: |
      ## Access / Assess / Address

      Siding: Access the phrase table, Assess whether kinds are
      lexical, Address a reconstruction check. Not in the paper.

      **Access.** Data: `_data/corpus/phrases.yml` (phrase text and extract
      `kind`). Does not load the embedding pack. Writes
      `_data/corpus/kind_check.yml`.

      **Assess.** Five-fold tf-idf + linear model vs majority /
      shuffled-label / document-grouped baselines. Flags chance,
      collapse (≥ 0.95), or useful consistency. Characterises whether
      concern / benefit / condition is recoverable from words.

      **Address.** Can a bag-of-words model recover extract kinds from
      phrase text? Independent check on this extract, not an experiment
      to hand back as hers. Does not rerun 02.

  - liquid: |
      ## Paper reconstruction

      **Not in the paper.** Pipeline siding: can a bag-of-words model
      recover extract kinds (concern / benefit / condition) from phrase
      text? Independent check on this extract, not an experiment to
      hand back as hers.

  - liquid: |
      ## Store status

      **Output** `{% if store_status.output.exists %}{{ store_status.output.path }} · {{ store_status.output.mtime }} · {{ store_status.output.size_human }}{% else %}absent — Run the check to write kind_check.yml{% endif %}`

  - liquid: |
      ## What this page is

      A **siding**, not stage 12. This page does **not** load the
      embedding pack. **Run kind check** reads `phrases.yml` then fits
      a bag-of-words classifier with 5-fold stratified
      cross-validation and asks whether those labels are reconstructable
      from the phrase text.

      **What you should see** after the button: accuracy vs majority /
      shuffled-label / (if enough documents) document-grouped baselines;
      per-kind F1; a confusion matrix; optional n-gram weights; flags.
      On this extract there are about 11k phrases, kinds nearly even
      (concern / benefit / condition). Chance is ~0.33. Useful
      consistency is well above that and below 0.95.

      This does not change 02_extract. Do not paste phrase text into git.
      Out-of-fold errors are listed as `phrase_id`s only.

  - type: PopulateButton
    field: _run_kind_check
    args:
      description: Run 5-fold kind check
      target: kind_check_md
      compute: &kind_compute
        function: run_kind_reconstruction
        field:
          - kind_check
          - kind_confusion
          - kind_coefs
          - kind_flags
          - kind_check_md
          - n_kind_phrases
        refresh: true
        row_args:
          phrases: phrases
          groups: groups
          doc_ids: doc_ids
          phrase_ids: phrase_ids
          verified: verified
          kinds: kinds
          n_folds: n_folds
          seed: seed
          model: model
          ngram_min: ngram_min
          ngram_max: ngram_max
          min_df: min_df
          max_features: max_features
          C: C
          verified_only: verified_only

review:
  - type: Dropdown
    field: model
    args:
      description: Linear family (same question)
      options: ["logreg", "nb", "linearsvc"]

  - type: BoundedIntText
    field: n_folds
    args:
      description: Stratified folds
      min: 2
      max: 10

  - type: BoundedIntText
    field: seed
    args:
      description: CV shuffle seed
      min: 0
      max: 999999

  - type: Checkbox
    field: verified_only
    args:
      description: Drop unverified quotes (quote_support < 0.8)

  - type: Markdown
    field: kind_check_md
    liquid: |
      {{ kind_check_md }}

  - type: SaveButton
---

# AI dialogue formats — siding: extract kind check

Assess extract-kind consistency (siding Address). Off the main line. Five-fold bag-of-words reconstruction of concern / benefit / condition labels from phrase text (tf-idf + logistic regression). Chance vs collapse vs consistent. Does not rerun extract.

## Access / Assess / Address

Siding: Access the phrase table, Assess whether kinds are
lexical, Address a reconstruction check. Not in the paper.

**Access.** Data: `_data/corpus/phrases.yml` (phrase text and extract
`kind`). Does not load the embedding pack. Writes
`_data/corpus/kind_check.yml`.

**Assess.** Five-fold tf-idf + linear model vs majority /
shuffled-label / document-grouped baselines. Flags chance,
collapse (≥ 0.95), or useful consistency. Characterises whether
concern / benefit / condition is recoverable from words.

**Address.** Can a bag-of-words model recover extract kinds from
phrase text? Independent check on this extract, not an experiment
to hand back as hers. Does not rerun 02.

## Paper reconstruction

**Not in the paper.** Pipeline siding: can a bag-of-words model
recover extract kinds (concern / benefit / condition) from phrase
text? Independent check on this extract, not an experiment to
hand back as hers.
