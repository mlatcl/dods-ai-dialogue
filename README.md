# dods-ai-dialogue

A [DODS](https://github.com/mlatcl/dods) study: chatbot versus in-person
workshop as elicitation formats.

This repository encodes the data science analysis in *An elicitation fallacy? Exploring the
role of AI in public dialogue*. It uses the DODS approach to data analysis to enable the pipeline to be analysed and rerun easily. 

The paper focusses on two approaches to public dialogue, one driven by
on line chatbots, the otherthrough in person discussion. The aim of
the analysis is to understand whether formats elicited similar
distributions of issues and conditions. The analysis suggests
contributions grounded in personal experience were more frequent in
the workshop whereas chatbot contributions were typically grounded in
general principles. There is also some indication that
experience-grounded workshop contributions follow each other.

## What is public, what is not

This repo holds the analysis: configs, prompts, parameters, the gap map,
and placeholder catalog shape.

Transcripts, facilitator names, quotes, embeddings, LLM caches, and
derived stores that contain them are not stored, they would need to be
provided by a private working copy. Copy `local.example.yml` to
`local.yml` and paste the same name list into
`_data/01_chunk/parameters.yml` and `_data/01_turns/parameters.yml`. Copy
`_data/corpus/documents.example.yml` to `_data/corpus/documents.yml` and fill
filenames from the private store. Put DOCX under `files/chatbot/` and
`files/workshops/`.

Do not commit `local.yml`, `_data/corpus/documents.yml`, or anything under
`files/` except the empty directory keepers.

## Stages

Run in directory order. Shared stores live in `_data/corpus/`.

1. `01_chunk` — catalog and segment units
2. `01_turns` — labelled workshop speaker turns (Access grain for 10)
3. `02_extract` — extract concern/benefit/condition phrases
4. `02_embed` — embed those phrases
5. `03_vq` — vector quantisation (`n_vq: 40`)
6. `04_grain` — lenses on the codebook
7. `05_distance` — extra EMD / MDS (not in the paper; the paper uses JSD)
8. `06_compare` — document-weighted CBC, lens shares, JSD (Part A)
9. `07_grounds` — Part B basis coding
10. `07_part_b` — Part B document-weighted shares (experience gap)
11. `08_questions` — chatbot question-type stress test
12. `09_validate` — word-list experience floor
13. `10_sequence` — stories-follow-stories
14. `11_multiverse` — analysis-choice product (page ready; not yet run)

Sidings (not in the paper): `siding_kind`, `siding_basis`, `siding_lens`.

Read `GAP.md` before treating 06 output as published Part A numbers.
For Jess: `METHODS_MAP.md` restates the paper methods broken into
these stages (her figures vs this grain).

## Edit on GitHub

`_config.yml` at the study root is a Jekyll-style site file. Referia
reads `ghub` from it and treats those keys as constants on every stage
(`github_edit_url`, `ghub_organization`, `ghub_repository`,
`ghub_branch`). The page header then shows Giki’s `[edit]` link to the
current markdown page on GitHub (`index.md`, `01_turns.md`, …). Analysis
knobs stay in `_data/<stage>/parameters.yml` and in
`_data/corpus/constants.yml`. `_config.yml` also sets `referia.urls: permalink`
so `/01_turns/` is `01_turns.md`, not a directory.

## Data layout

All writable analysis artefacts sit under `_data/`:

- `_data/corpus/` — shared stores (was `info/`): documents, chunks, phrases,
  extracts, codebook, Part A/B outputs, constants
- `_data/01_chunk/`, `_data/02_embed/`, … — per-stage `parameters.yml`, caches,
  and intermediate products

Stages pass data on by `inherit:`, and each store is written by one stage.
The tables that more than one stage uses are:

| Store | Written by | Holds |
|-------|------------|-------|
| `chunks.yml` | `01_chunk` | one row per unit |
| `turns.yml` | `01_turns` (`scripts/run_turns.py`) | one row per speaker turn |
| `extracts.parquet` | `02_extract` | one row per unit, with its phrases |
| `phrases.parquet` | `02_embed` | one row per phrase, with its embedding |
| `codebook.parquet` | `03_vq` | one row; `cluster_ids` follows the order of `phrases.parquet` |
| `grounds.parquet` | `07_grounds` | one row per coded point |

A stage that needs a second table of a different grain declares it as a
read-only store and reads columns from it with `store_args`: 05, 06 and
`siding_lens` read `phrases.parquet`, and 10 reads `turns.yml`.

Phrases and codes were `phrases.yml`, `grounds.yml` and `records.parquet`
before. Convert a corpus saved that way once. This makes no API calls, and it
leaves the old files in place:

```bash
python scripts/convert_stores.py
```

Stage *pages* stay at the repo root (`01_chunk.md`, …) for permalink URLs.
`_config.yml` excludes `_data` from the Pages build; only the small tracked
files under `_data/corpus/` (constants + documents example) ship publicly.

## GitHub Pages

The same markdown pages are a static site at
[mlatcl.github.io/dods-ai-dialogue](https://mlatcl.github.io/dods-ai-dialogue/).
That render is the page body (what each stage does), not the live
referia widgets. Personal stores are excluded from the build.

CI is GitHub’s Jekyll Pages workflow
(`.github/workflows/jekyll-gh-pages.yml`). Pushes to `main` run:

```bash
# equivalent of actions/jekyll-build-pages@v1
jekyll build --source ./ --destination ./_site --future
```

`baseurl` is `/dods-ai-dialogue`. Repo Settings → Pages must use
**GitHub Actions** as the source. Pull requests only build; they do
not deploy.

Locally:

```bash
jekyll serve --baseurl /dods-ai-dialogue
```

Open `http://127.0.0.1:4000/dods-ai-dialogue/`. Do not commit `_site/`.

## Restricted compute (CIP-0028 / CIP-0005 / CIP-0020)

Referia defaults to **restricted** YAML compute: only lynguine access
plus vongole-admitted names. After vongole CIP-0006 and lynguine
CIP-0020, stage YAML again calls:

- `segment_dialogue_units` (`01_chunk`), `llm_extract_phrases` (`02_extract`)
- `run_kind_reconstruction` / `run_basis_reconstruction` /
  `run_lens_reconstruction` (sidings)
- Grain Propose / Confirm / Undo / Fit and VQ Fit (vongole CIP-0005)
- `run_stories_follow_stories` (`10_sequence`, vongole CIP-0010)

The pages do not yet call `run_analysis_multiverse`,
`subject_grain_ensure_seed_names` or `subject_grain_name_focus_topic`. Use
`scripts/run_multiverse.py`, or Propose / `Compute._…` helpers.
`01_turns` cannot read the transcripts from a page either, so rebuild the
speaker turns with `scripts/run_turns.py`.

## Setup

Clone this study under a parent directory (conventionally `mlatcl/`):

```bash
mkdir -p mlatcl
cd mlatcl
git clone git@github.com:mlatcl/dods-ai-dialogue.git
cd dods-ai-dialogue
```

HTTPS works the same way if you prefer
(`https://github.com/mlatcl/dods-ai-dialogue.git`).

Referia needs **Python 3.12 or higher**. The installer checks that,
creates `.venv`, installs referia from GitHub `main` with the ``llm``
extra, and copies `local.example.yml` / `documents.example.yml` when
those targets are missing (not the PyPI `referia` 0.2.0 package — that
build does not yet include the dialogue pipeline or permalink-tree
serving):

```bash
./scripts/install.sh
# optional: ./scripts/install.sh --python python3.12
# optional smoke grain: ./scripts/install.sh --with-dummies
```

Equivalent manual steps:

```bash
python3 --version   # need 3.12+
python3 -m venv .venv
source .venv/bin/activate
python --version
pip install "referia[llm] @ git+https://github.com/lawrennd/referia.git" \
  "vongole[distance] @ git+https://github.com/lawrennd/vongole.git" \
  "lynguine @ git+https://github.com/lawrennd/lynguine.git"
cp local.example.yml local.yml
cp _data/corpus/documents.example.yml _data/corpus/documents.yml
```

If you are on an older referia commit without the ``llm`` extra, install
the same stack explicitly after referia:

```bash
pip install "git+https://github.com/lawrennd/referia.git"
pip install langchain langchain-core langchain-openai langchain-anthropic \
  langchain-text-splitters openai anthropic tenacity diskcache python-dotenv
```

You do not need a local clone of `lawrennd/referia` or `mlatcl/dods`.

Then fill `local.yml`, `documents.yml`, and `files/` from the private
store — or use `--with-dummies` for synthetic DOCX matching
`documents.example.yml` (existing real DOCX are left alone).

## API key

Extract and grounds call OpenAI (`gpt-4.1-mini` in this study). Referia
reads `OPENAI_API_KEY` from the process environment after loading a
`.env` file. It does not read lynguine credentials. Lynguine’s store
(`~/.lynguine/credentials/`, `LYNGUINE_CRED_*`, `${credential:KEY}` in
a flow) is for named sources such as Google Sheets, not for this LLM
path.

Create a `.env` in this study root:

```
OPENAI_API_KEY=sk-...
```

Referia loads dotenv when the LLM module imports, in this order:

1. A `.env` found by walking up from the current working directory
   (the study root is the usual place when you `cd` here before
   `referia serve`).
2. Otherwise `~/.env`. Use that when the study sits on a network
   filesystem such as OneDrive: walking those trees can time out.

This repo gitignores `.env` and `.venv/`. Do not put the key in a stage
markdown page or in `parameters.yml`.

## Run

`referia run` opens each stage in order, presses the buttons it lists under
`execute:`, and saves. Start with a dry run, which calls nothing:

```bash
referia run --root . --dry-run
```

`--to` and `--from` run part of the chain, with the stages it depends on or that
depend on it.

- `02_extract`, `02_embed` and `07_grounds` call OpenAI. Rows that already
  have a result are skipped unless `--refresh` is given.
- `04_grain` declares `execute: []`. Lens splits are confirmed by hand, so
  work that page yourself after a new codebook.
- `01_turns` and `11_multiverse` are run with `scripts/run_turns.py` and
  `scripts/run_multiverse.py`.
- After a new extract, run `--only 02_embed --refresh`. A stored vector is not
  marked when its phrase changes.
- `03_vq` keeps its codebook when the vectors change. Refit it with
  `--only 03_vq --refresh`.
- Keep the cache in `_data/01_turns/`. A run saves every stage, and without its
  cache `01_turns` saves an empty `turns.yml`. Keep those in `_data/02_embed/`
  and `_data/07_grounds/` too: without them a run pays for every unit again.

[Running and checking a study](https://github.com/mlatcl/dods/blob/main/docs/running-a-study.md)
has the details.

`tests/test_dataflow_architecture.py` checks the DODS data-flow rules.

## Serve

This study is many configs, so use root-server mode (`--root`), not
single-config `--directory`. Default host is `127.0.0.1`, default port
`8000`. From the study root with the venv active:

```bash
source .venv/bin/activate
referia serve --root . --host 127.0.0.1 --port 8000
```

`_config.yml` already sets `referia.urls: permalink`. You can pass
`--urls permalink` to force that mode. Do not serve this study in path
mode: the pages are no longer `_referia.md` inside each stage folder.

Open `http://127.0.0.1:8000/`. Each stage is a filename at the study
root (`/01_turns/` is `01_turns.md`).

## Smoke tests

After install, lint the referia pages, segment the dummy DOCX, and hit
the hub / `01_chunk` / `07_part_b` over the ASGI app:

```bash
./scripts/install.sh --with-dummies
source .venv/bin/activate
pip install pytest   # once, if needed
SMOKE_SKIP_INSTALLER=1 pytest tests -q
```

`tests/smoke/test_installer.py` (marker `slow`) re-runs the installer in
an isolated copy of the study. CI runs both paths in
`.github/workflows/smoke.yml`.

## Related

| Layer | Where |
|-------|--------|
| Approach | [mlatcl/dods](https://github.com/mlatcl/dods) |
| Tool | [lawrennd/referia](https://github.com/lawrennd/referia) |
| Paper package | [mlatcl/ai-dialogue-formats](https://github.com/mlatcl/ai-dialogue-formats) |
| This study | this repository |
