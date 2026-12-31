#!/usr/bin/env python3
"""Seed synthetic DOCX and catalog wiring for smoke runs.

Reads ``_data/corpus/documents.example.yml`` (or existing ``documents.yml``)
and writes missing transcript files under ``files/`` using lynguine's
synthetic builders. Does not overwrite existing DOCX (real private
transcripts stay put). Optionally refreshes empty ``facilitator_names``
in the 01 stage parameter stores so workshop segmentation matches the
dummy speaker label ``Facilitator``.

Usage (from study root, venv active with referia/lynguine installed):

    python scripts/seed_dummies.py
    python scripts/seed_dummies.py --force-docx
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml
from convert_stores import cache_rows, write

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "_data" / "corpus" / "documents.example.yml"
DOCUMENTS = ROOT / "_data" / "corpus" / "documents.yml"
PHRASES = ROOT / "_data" / "corpus" / "phrases.parquet"
LOCAL_EXAMPLE = ROOT / "local.example.yml"
LOCAL = ROOT / "local.yml"
PARAM_FILES = (
    ROOT / "_data" / "01_chunk" / "parameters.yml",
    ROOT / "_data" / "01_turns" / "parameters.yml",
)
DUMMY_FACILITATOR = "Facilitator"


def _load_rows(path: Path) -> list[dict]:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if raw is None:
        return []
    if not isinstance(raw, list):
        raise SystemExit(f"expected a YAML list in {path}")
    return [row for row in raw if isinstance(row, dict)]


def _ensure_catalog(*, force: bool) -> list[dict]:
    if force or not DOCUMENTS.is_file():
        DOCUMENTS.write_text(EXAMPLE.read_text(encoding="utf-8"), encoding="utf-8")
        print(f"Wrote {DOCUMENTS.relative_to(ROOT)}")
    else:
        print(f"Keeping {DOCUMENTS.relative_to(ROOT)}")
    return _load_rows(DOCUMENTS)


def _ensure_local(*, force: bool) -> None:
    if force or not LOCAL.is_file():
        LOCAL.write_text(LOCAL_EXAMPLE.read_text(encoding="utf-8"), encoding="utf-8")
        print(f"Wrote {LOCAL.relative_to(ROOT)}")
    else:
        print(f"Keeping {LOCAL.relative_to(ROOT)}")


def _write_docx(path: Path, *, format_name: str, force: bool) -> str:
    from lynguine.tests.fixtures.documents.builders import (
        make_chatbot_transcript,
        make_workshop_transcript,
    )

    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_file() and not force:
        return "kept"
    if format_name == "chatbot":
        make_chatbot_transcript(path)
    elif format_name == "workshop":
        make_workshop_transcript(path)
    else:
        raise SystemExit(f"unknown format {format_name!r} for {path}")
    return "wrote"


def _patch_facilitator_names() -> None:
    """Set facilitator_names to the dummy label when the list is empty."""
    for path in PARAM_FILES:
        rows = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(rows, list) or not rows:
            continue
        row = rows[0]
        if not isinstance(row, dict):
            continue
        names = row.get("facilitator_names")
        if names:
            print(f"Keeping facilitator_names in {path.relative_to(ROOT)}")
            continue
        row["facilitator_names"] = [DUMMY_FACILITATOR]
        path.write_text(
            yaml.safe_dump(rows, sort_keys=False, allow_unicode=True),
            encoding="utf-8",
        )
        print(
            f"Set facilitator_names: [{DUMMY_FACILITATOR!r}] in "
            f"{path.relative_to(ROOT)}"
        )


def _synthetic_rows() -> tuple[list[dict], list[dict], list[dict]]:
    """Units, phrases and coded points for six invented documents."""
    kinds = ("concern", "benefit", "condition", "concern")
    bases = ("personal_experience", "principle", "principle", "professional_knowledge")
    units, phrases, grounds = [], [], []
    for d in range(6):
        fmt = "workshop" if d % 2 else "chatbot"
        doc = {"doc_id": f"doc{d}", "format": fmt, "group": fmt, "round": "dummy"}
        doc |= {"filename": f"doc{d}.docx", "session_type": "dummy"}
        doc |= {"participant_id": f"person{d}"}
        unit = {"unit_id": f"doc{d}::0", **doc, "text": f"Synthetic unit {d}."}
        unit |= {"extract_text": unit["text"], "context": "What do you think?"}
        units.append(unit)
        for i, kind in enumerate(kinds):
            point = {
                "phrase_id": f"{unit['unit_id']}::{i}",
                "phrase": f"synthetic {kind} {i}",
                "kind": kind,
                "quote": f"synthetic quote {i} from {d}",
                "quote_support": 1.0,
                "verified": True,
                "chunk_id": unit["unit_id"],
                "unit_id": unit["unit_id"],
                **doc,
            }
            phrases.append({**point, "extract_text": unit["text"]})
            grounds.append(
                {
                    **point,
                    "basis": bases[(i + d) % len(bases)],
                    "extract_text": unit["text"],
                }
            )
    return units, phrases, grounds


def _ensure_minimal_corpus(*, force: bool) -> None:
    """A tiny synthetic corpus, so that every later stage can open.

    Written only when there is no corpus: a real one is never touched.
    """
    import numpy as np

    corpus = PHRASES.parent
    corpus.mkdir(parents=True, exist_ok=True)
    if PHRASES.is_file() and not force:
        print(f"Keeping {PHRASES.relative_to(ROOT)} and the stores beside it")
        return

    units, phrases, grounds = _synthetic_rows()
    n_cells, n_lenses = 4, 2
    cells = [i % n_cells for i in range(len(phrases))]
    centres = np.eye(n_cells)
    rng = np.random.default_rng(0)
    embeddings = centres[cells] + 0.05 * rng.normal(size=(len(phrases), n_cells))
    phrases = [
        {**row, "embedding": vector}
        for row, vector in zip(phrases, embeddings.tolist(), strict=True)
    ]
    keep = ("phrase_id", "phrase", "kind", "quote", "quote_support", "verified")
    extracts = [
        {
            "unit_id": unit["unit_id"],
            "extraction_payload": "synthetic",
            "extraction_phrases": [
                {key: p[key] for key in (*keep, "chunk_id", "doc_id")}
                for p in phrases
                if p["unit_id"] == unit["unit_id"]
            ],
        }
        for unit in units
    ]
    codebook = {
        "Name": "corpus",
        "cluster_ids": cells,
        "codebook_embeddings": centres.tolist(),
        "codebook_phrases": [f"synthetic cell {c}" for c in range(n_cells)],
        "vq_mass": [float(cells.count(c)) for c in range(n_cells)],
    }
    tables = {
        corpus / "extracts.parquet": extracts,
        corpus.parent / "02_embed" / "_embed_cache.parquet": cache_rows(
            extracts, phrases
        ),
        corpus / "codebook.parquet": [codebook],
        corpus / "grounds.parquet": grounds,
        PHRASES: phrases,
    }
    scores = {
        "Name": "corpus",
        "focus_topic": "T1",
        "topic_keys": ["T1", "T2"],
        "topic_labels": {"T1": "Synthetic one", "T2": "Synthetic two"},
        "topic_parent": {},
        "topic_tree": "",
        "responsibilities": [
            [float(c % n_lenses == lens) for lens in range(n_lenses)]
            for c in range(n_cells)
        ],
        "uq_by_topic": {},
        "uq_spec": {},
    }
    stores = {
        corpus / "chunks.yml": units,
        corpus / "scores.yml": [scores],
    }
    if not force:
        # records.parquet and the .yml tables are from before convert_stores.py.
        older = ("records.parquet", "phrases.yml", "grounds.yml")
        for path in (*stores, *tables, *(corpus / name for name in older)):
            if path.is_file():
                raise SystemExit(
                    f"error: {path.relative_to(ROOT)} exists without "
                    "phrases.parquet. Refusing to put a synthetic corpus beside "
                    "it. Run scripts/convert_stores.py for an older corpus."
                )
    for path, rows in stores.items():
        text = yaml.safe_dump(rows, sort_keys=False, allow_unicode=True)
        path.write_text(text, encoding="utf-8")
    # phrases.parquet goes last: it marks a complete corpus.
    for path, rows in tables.items():
        write(rows, path)
    print("Wrote a synthetic corpus to _data/corpus/")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--force-docx",
        action="store_true",
        help="Overwrite existing DOCX under files/ with synthetic transcripts",
    )
    parser.add_argument(
        "--force-catalog",
        action="store_true",
        help="Overwrite documents.yml and local.yml from the examples",
    )
    parser.add_argument(
        "--skip-params",
        action="store_true",
        help="Do not touch facilitator_names in stage parameters.yml",
    )
    parser.add_argument(
        "--force-corpus",
        action="store_true",
        help="Replace the corpus stores, real ones included, with synthetic ones",
    )
    args = parser.parse_args(argv)

    if not EXAMPLE.is_file():
        print(f"error: missing {EXAMPLE}", file=sys.stderr)
        return 1

    _ensure_local(force=args.force_catalog)
    rows = _ensure_catalog(force=args.force_catalog)
    if not rows:
        print("error: catalog is empty", file=sys.stderr)
        return 1

    wrote = kept = 0
    for row in rows:
        filename = row.get("filename")
        fmt = row.get("format") or row.get("group")
        if not filename or not fmt:
            print(f"error: row missing filename/format: {row!r}", file=sys.stderr)
            return 1
        path = ROOT / "files" / str(filename)
        action = _write_docx(path, format_name=str(fmt), force=args.force_docx)
        print(f"  {action:5s} files/{filename}")
        if action == "wrote":
            wrote += 1
        else:
            kept += 1

    _ensure_minimal_corpus(force=args.force_corpus)

    if not args.skip_params:
        _patch_facilitator_names()

    print(f"Dummy seed done ({wrote} written, {kept} kept).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
