#!/usr/bin/env python3
"""Convert a corpus saved with packed stores to the parquet stores. No API calls.

Reads ``phrases.yml``, ``grounds.yml``, ``records.parquet``,
``extracts.parquet`` and ``codebook.parquet`` in ``_data/corpus/``. Writes

- ``phrases.parquet``: one row per phrase, with its vector;
- ``_data/02_embed/_embed_cache.parquet``: the same vectors by unit, so that
  Embed does not pay for them again;
- ``grounds.parquet``: one row per coded point.

The old files are left in place. If the stores do not line up it stops and
writes nothing. ``--check`` reports what would be written.

Usage (from study root, venv active):

    python scripts/convert_stores.py --check
    python scripts/convert_stores.py
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import yaml

ROOT = Path(__file__).resolve().parents[1]

# phrase fields that grounds.yml did not hold
POINT_CONTEXT = ("extract_text", "quote_support", "verified", "group", "session_type")


class ConvertError(Exception):
    """The saved stores do not line up."""


def load_rows(path: Path) -> list[dict]:
    """Rows of a YAML store."""
    if not path.is_file():
        raise ConvertError(f"{path.name} is missing")
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    with path.open(encoding="utf-8") as stream:
        rows = yaml.load(stream, Loader=loader) or []
    if not isinstance(rows, list):
        raise ConvertError(f"{path.name} is not a list of rows")
    return rows


def load_table(path: Path) -> list[dict]:
    """Rows of a parquet store. ParquetFile, so the folder is never a dataset."""
    if not path.is_file():
        raise ConvertError(f"{path.name} is missing")
    return pq.ParquetFile(path).read().to_pylist()


def phrase_rows(phrases: list[dict], records: list[dict]) -> list[dict]:
    """Phrases with their vectors, which only ``records.parquet`` holds."""
    if len(records) != 1:
        raise ConvertError("records.parquet does not hold exactly one row")
    if list(records[0]["phrases"]) != [row.get("phrase") for row in phrases]:
        raise ConvertError("records.parquet and phrases.yml hold different phrases")
    return [
        {**row, "embedding": vector}
        for row, vector in zip(phrases, records[0]["embeddings"], strict=True)
    ]


def cache_rows(extracts: list[dict], phrases: list[dict]) -> list[dict]:
    """What Embed would have cached: each unit's phrases with their vectors."""
    vectors = {row["phrase_id"]: row["embedding"] for row in phrases}
    out = []
    for unit in extracts:
        items = unit.get("extraction_phrases") or []
        missing = [p["phrase_id"] for p in items if p["phrase_id"] not in vectors]
        if missing:
            raise ConvertError(
                f"{len(missing)} phrases of one unit in extracts.parquet have no "
                "vector in records.parquet"
            )
        out.append(
            {
                "unit_id": unit["unit_id"],
                "embedded_phrases": [
                    {**p, "embedding": vectors[p["phrase_id"]]} for p in items
                ],
            }
        )
    return out


def point_rows(grounds: list[dict], phrases: list[dict]) -> list[dict]:
    """Coded points with the unit context, which only ``phrases.yml`` held."""
    by_id = {row["phrase_id"]: row for row in phrases}
    missing = [row["phrase_id"] for row in grounds if row["phrase_id"] not in by_id]
    if missing:
        raise ConvertError(
            f"{len(missing)} points in grounds.yml are not in phrases.yml"
        )
    return [
        {**{key: by_id[row["phrase_id"]].get(key) for key in POINT_CONTEXT}, **row}
        for row in grounds
    ]


def check_codebook(codebook: list[dict], phrases: list[dict]) -> None:
    """Later stages read cluster_ids and phrases.parquet by position."""
    if len(codebook) != 1:
        raise ConvertError("codebook.parquet does not hold exactly one row")
    if len(codebook[0]["cluster_ids"]) != len(phrases):
        raise ConvertError("codebook.parquet was fitted to a different set of phrases")


def build(data: Path) -> dict[Path, list[dict]]:
    """The rows to write, by file. Reads only."""
    corpus = data / "corpus"
    phrases = phrase_rows(
        load_rows(corpus / "phrases.yml"), load_table(corpus / "records.parquet")
    )
    check_codebook(load_table(corpus / "codebook.parquet"), phrases)
    return {
        corpus / "phrases.parquet": phrases,
        data / "02_embed" / "_embed_cache.parquet": cache_rows(
            load_table(corpus / "extracts.parquet"), phrases
        ),
        corpus / "grounds.parquet": point_rows(
            load_rows(corpus / "grounds.yml"), phrases
        ),
    }


def write(rows: list[dict], path: Path) -> None:
    """Write beside the target, then swap, so a failure leaves it whole."""
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_name(path.name + ".partial")
    names = dict.fromkeys(name for row in rows for name in row)
    table = pa.table({name: [row.get(name) for row in rows] for name in names})
    # Dictionary encoding makes the vectors about half as large again.
    vectors = {"embedding", "embedded_phrases"} & set(names)
    pq.write_table(table, partial, use_dictionary=not vectors)
    partial.replace(path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="write nothing")
    parser.add_argument(
        "--force", action="store_true", help="replace parquet stores already there"
    )
    parser.add_argument("--data", type=Path, default=ROOT / "_data", help="data folder")
    args = parser.parse_args(argv)
    done = args.data / "corpus" / "phrases.parquet"
    if done.exists() and not (args.check or args.force):
        print(f"error: {done.name} is already there; use --force", file=sys.stderr)
        return 1
    try:
        tables = build(args.data)
    except ConvertError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    for path, rows in tables.items():
        if not args.check:
            write(rows, path)
        verb = "Would write" if args.check else "Wrote"
        print(f"{verb} {path.relative_to(args.data)} ({len(rows)} rows)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
