"""The packed column stores built from the saved stores."""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path

import pytest
import yaml

pq = pytest.importorskip("pyarrow.parquet")
import pyarrow as pa  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "pack_corpus", ROOT / "scripts" / "pack_corpus.py"
)
pack_corpus = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pack_corpus)

UNITS = [{"unit_id": "u1", "context": "Q?", "format": "chatbot"}]
TURNS = [
    {
        "turn_id": "t1",
        "doc_id": "d1",
        "turn_i": 0,
        "speaker": "s1",
        "text": "hello",
        "facilitator": False,
        "round": "r1",
    }
]
PHRASES = [
    {
        "phrase_id": f"p{i}",
        "unit_id": "u1",
        "phrase": f"phrase {i}",
        "kind": "concern",
        "verified": bool(i),
        "extract_text": f"text {i}",
    }
    for i in range(2)
]
# Coded in the other order, so that a join by position would show.
GROUNDS = [
    {
        "phrase_id": f"p{i}",
        "unit_id": "u1",
        "doc_id": "d1",
        "format": "workshop",
        "round": "r1",
        "phrase": f"phrase {i}",
        "quote": f"quote {i}",
        "kind": "concern",
        "verified": bool(i),
        "basis": "principle",
    }
    for i in (1, 0)
]


@pytest.fixture
def corpus(tmp_path: Path) -> Path:
    stores = {"chunks": UNITS, "turns": TURNS, "phrases": PHRASES, "grounds": GROUNDS}
    for name, rows in stores.items():
        (tmp_path / f"{name}.yml").write_text(yaml.safe_dump(rows), encoding="utf-8")
    table = pa.table({"Name": ["corpus"], "phrases": [["phrase 0", "phrase 1"]]})
    pq.write_table(table, tmp_path / "records.parquet")
    return tmp_path


def test_columns_line_up(corpus: Path):
    tables = pack_corpus.build(corpus)
    points = tables["phrase_grounds.parquet"].to_pylist()[0]
    assert points["phrase_ids"] == ["p1", "p0"]
    assert points["unit_texts"] == ["text 1", "text 0"]
    assert points["verified"] == [True, False]
    records = tables["records.parquet"].to_pylist()[0]
    assert records["phrase_ids"] == ["p0", "p1"]
    assert records["verified"] == [False, True]
    assert tables["turn_columns.parquet"].to_pylist()[0]["turn_facilitators"] == [False]
    assert tables["unit_contexts.parquet"].to_pylist()[0]["contexts"] == ["Q?"]


def test_missing_stores_give_empty_columns(tmp_path: Path):
    tables = pack_corpus.build(tmp_path)
    assert set(tables) == {
        "unit_contexts.parquet",
        "turn_columns.parquet",
        "phrase_grounds.parquet",
    }
    assert tables["phrase_grounds.parquet"].to_pylist()[0]["bases"] == []


def test_complete_records_are_left_alone(corpus: Path):
    first = pack_corpus.build(corpus)["records.parquet"]
    pack_corpus.write(first, corpus / "records.parquet")
    assert "records.parquet" not in pack_corpus.build(corpus)
    assert not list(corpus.glob("*.partial"))


def test_refuses_records_from_another_extract(corpus: Path):
    table = pa.table({"Name": ["corpus"], "phrases": [["phrase 1", "phrase 0"]]})
    pq.write_table(table, corpus / "records.parquet")
    with pytest.raises(pack_corpus.PackError, match="different phrases"):
        pack_corpus.build(corpus)


def test_refuses_codes_without_a_phrase(corpus: Path):
    (corpus / "phrases.yml").write_text(yaml.safe_dump(PHRASES[:1]), encoding="utf-8")
    with pytest.raises(pack_corpus.PackError, match="not in phrases.yml"):
        pack_corpus.build(corpus)


def test_failure_writes_nothing(corpus: Path, monkeypatch, capsys):
    (corpus / "phrases.yml").write_text("[]", encoding="utf-8")
    study = corpus / "study" / "_data"
    study.mkdir(parents=True)
    (study / "corpus").symlink_to(corpus)
    monkeypatch.setattr(pack_corpus, "ROOT", study.parent)
    assert pack_corpus.main() == 1
    assert "error:" in capsys.readouterr().err
    assert not (corpus / "phrase_grounds.parquet").exists()


@pytest.mark.parametrize(
    "page, columns",
    [
        ("01_chunk", pack_corpus.UNIT_COLUMNS),
        ("01_turns", pack_corpus.TURN_COLUMNS),
        ("07_grounds", pack_corpus.POINT_COLUMNS),
    ],
)
def test_script_matches_the_page(page: str, columns: dict):
    """The script and the page's own Save write the same columns."""
    text = (ROOT / f"{page}.md").read_text(encoding="utf-8")
    front = yaml.safe_load(re.match(r"---\n(.*?)\n---", text, re.S).group(1))
    assert front["pack"]["pack"]["columns"] == columns


def test_script_matches_the_records_page():
    text = (ROOT / "02_embed.md").read_text(encoding="utf-8")
    front = yaml.safe_load(re.match(r"---\n(.*?)\n---", text, re.S).group(1))
    declared = front["pack"]["pack"]["columns"]
    assert pack_corpus.RECORD_COLUMNS.items() <= declared.items()
