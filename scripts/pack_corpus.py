#!/usr/bin/env python3
"""Build the packed column stores from the saved stores. No API calls.

Later stages read one row of aligned lists. The stage that owns the data
writes that row on Save. A corpus saved before the packs were declared has
none of them; this script builds them without running any stage again.

Reads ``chunks.yml``, ``turns.yml``, ``phrases.yml`` and ``grounds.yml`` in
``_data/corpus/``. Writes ``unit_contexts.parquet``, ``turn_columns.parquet``
and ``phrase_grounds.parquet`` there, and adds the kind, unit, phrase id and
verified columns to ``records.parquet``. It stops, and writes nothing, if
the saved stores do not line up.

Usage (from study root, venv active):

    python scripts/pack_corpus.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import yaml

ROOT = Path(__file__).resolve().parents[1]

# column in the pack -> field on the saved row; the same names as the
# ``pack.columns`` blocks in 01_chunk, 01_turns, 02_embed and 07_grounds.
UNIT_COLUMNS = {"contexts": "context", "formats": "format", "unit_ids": "unit_id"}
TURN_COLUMNS = {
    "turn_doc_ids": "doc_id",
    "turn_indices": "turn_i",
    "turn_speakers": "speaker",
    "turn_texts": "text",
    "turn_facilitators": "facilitator",
    "turn_rounds": "round",
}
POINT_COLUMNS = {
    "phrase_ids": "phrase_id",
    "unit_ids": "unit_id",
    "doc_ids": "doc_id",
    "groups": "format",
    "rounds": "round",
    "kinds": "kind",
    "phrases": "phrase",
    "quotes": "quote",
    "verified": "verified",
    "unit_texts": "extract_text",
    "bases": "basis",
}
RECORD_COLUMNS = {
    "kinds": "kind",
    "unit_ids": "unit_id",
    "phrase_ids": "phrase_id",
    "verified": "verified",
}
TYPES = {
    "turn_indices": pa.int64(),
    "turn_facilitators": pa.bool_(),
    "verified": pa.bool_(),
}


class PackError(Exception):
    """The saved stores do not line up."""


def load_rows(path: Path) -> list[dict]:
    """Rows of a YAML store; none when the file is missing."""
    if not path.is_file():
        return []
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    with path.open(encoding="utf-8") as stream:
        rows = yaml.load(stream, Loader=loader) or []
    if not isinstance(rows, list):
        raise PackError(f"{path.name} is not a list of rows")
    return rows


def _column(name: str, values: list) -> pa.Array:
    return pa.array([values], type=pa.list_(TYPES.get(name, pa.string())))


def pack(rows: list[dict], columns: dict[str, str]) -> pa.Table:
    """One ``corpus`` row holding each column as a list."""
    data = {"Name": pa.array(["corpus"])}
    for name, field in columns.items():
        data[name] = _column(name, [row.get(field) for row in rows])
    return pa.table(data)


def point_rows(grounds: list[dict], phrases: list[dict]) -> list[dict]:
    """Coded points with the unit text, which only ``phrases.yml`` holds."""
    texts = {row["phrase_id"]: row.get("extract_text") for row in phrases}
    missing = [row["phrase_id"] for row in grounds if row["phrase_id"] not in texts]
    if missing:
        raise PackError(
            f"{len(missing)} points in grounds.yml are not in phrases.yml. "
            "Run 07_grounds again."
        )
    return [{**row, "extract_text": texts[row["phrase_id"]]} for row in grounds]


def extend_records(records: pa.Table, phrases: list[dict]) -> pa.Table:
    """Add the phrase columns that an older ``records.parquet`` lacks."""
    wanted = [name for name in RECORD_COLUMNS if name not in records.column_names]
    if not wanted:
        return records
    if records.num_rows != 1:
        raise PackError("records.parquet does not hold exactly one row")
    packed = records.column("phrases")[0].as_py()
    if packed != [row.get("phrase") for row in phrases]:
        raise PackError(
            "records.parquet and phrases.yml hold different phrases. "
            "Embed and Save 02_embed again."
        )
    for name in wanted:
        values = [row.get(RECORD_COLUMNS[name]) for row in phrases]
        records = records.append_column(name, _column(name, values))
    return records


def write(table: pa.Table, path: Path) -> None:
    """Write beside the target, then swap, so a failure leaves it whole."""
    partial = path.with_name(path.name + ".partial")
    # Dictionary encoding makes the embeddings about half as large again.
    pq.write_table(
        table, partial, use_dictionary="embeddings" not in table.column_names
    )
    partial.replace(path)


def build(corpus: Path) -> dict[str, pa.Table]:
    """The tables to write, by file name. Reads only."""
    phrases = load_rows(corpus / "phrases.yml")
    grounds = load_rows(corpus / "grounds.yml")
    tables = {
        "unit_contexts.parquet": pack(load_rows(corpus / "chunks.yml"), UNIT_COLUMNS),
        "turn_columns.parquet": pack(load_rows(corpus / "turns.yml"), TURN_COLUMNS),
        "phrase_grounds.parquet": pack(point_rows(grounds, phrases), POINT_COLUMNS),
    }
    records = corpus / "records.parquet"
    if records.is_file():
        # ParquetFile, so that the folder is never read as a dataset.
        before = pq.ParquetFile(records).read()
        after = extend_records(before, phrases)
        if after is not before:
            tables["records.parquet"] = after
    return tables


def main() -> int:
    corpus = ROOT / "_data" / "corpus"
    try:
        tables = build(corpus)
    except PackError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    for name, table in tables.items():
        write(table, corpus / name)
        print(f"Wrote _data/corpus/{name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
