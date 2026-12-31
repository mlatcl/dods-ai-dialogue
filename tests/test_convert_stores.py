"""A corpus saved with packed stores is converted without loss."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest
import yaml

pq = pytest.importorskip("pyarrow.parquet")

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "convert_stores", ROOT / "scripts" / "convert_stores.py"
)
convert = importlib.util.module_from_spec(spec)
spec.loader.exec_module(convert)

ITEMS = [
    {"phrase_id": f"p{i}", "phrase": f"phrase {i}", "kind": "concern"} for i in range(2)
]
PHRASES = [
    {
        **item,
        "unit_id": "u1",
        "doc_id": "d1",
        "group": "workshop",
        "session_type": "breakout",
        "quote_support": 0.8 + i / 10,
        "verified": bool(i),
        "extract_text": f"text {i}",
    }
    for i, item in enumerate(ITEMS)
]
# Coded in the other order, so that a join by position would show.
GROUNDS = [
    {"phrase_id": f"p{i}", "unit_id": "u1", "quote": f"quote {i}", "basis": "principle"}
    for i in (1, 0)
]


@pytest.fixture
def data(tmp_path: Path) -> Path:
    corpus = tmp_path / "corpus"
    corpus.mkdir()
    for name, rows in {"phrases": PHRASES, "grounds": GROUNDS}.items():
        (corpus / f"{name}.yml").write_text(yaml.safe_dump(rows), encoding="utf-8")
    tables = {
        "records": [
            {
                "Name": "corpus",
                "phrases": ["phrase 0", "phrase 1"],
                "embeddings": [[1.0, 0.0], [0.0, 1.0]],
            }
        ],
        "extracts": [
            {"unit_id": "u1", "extraction_phrases": ITEMS},
            {"unit_id": "u2", "extraction_phrases": []},
        ],
        "codebook": [{"Name": "corpus", "cluster_ids": [1, 0], "vq_mass": [1.0, 1.0]}],
    }
    for name, rows in tables.items():
        convert.write(rows, corpus / f"{name}.parquet")
    return tmp_path


def test_rows_line_up(data: Path):
    assert convert.main(["--data", str(data)]) == 0
    phrases = convert.load_table(data / "corpus" / "phrases.parquet")
    assert [row["embedding"] for row in phrases] == [[1.0, 0.0], [0.0, 1.0]]
    assert [row["extract_text"] for row in phrases] == ["text 0", "text 1"]
    points = convert.load_table(data / "corpus" / "grounds.parquet")
    assert [row["phrase_id"] for row in points] == ["p1", "p0"]
    assert [row["extract_text"] for row in points] == ["text 1", "text 0"]
    assert [row["verified"] for row in points] == [True, False]
    cache = convert.load_table(data / "02_embed" / "_embed_cache.parquet")
    assert [p["embedding"] for p in cache[0]["embedded_phrases"]] == [
        [1.0, 0.0],
        [0.0, 1.0],
    ]
    assert not cache[1]["embedded_phrases"]
    assert not list(data.rglob("*.partial"))


def test_check_writes_nothing(data: Path, capsys):
    before = sorted(data.rglob("*"))
    assert convert.main(["--data", str(data), "--check"]) == 0
    assert sorted(data.rglob("*")) == before
    assert "Would write corpus/phrases.parquet (2 rows)" in capsys.readouterr().out


def test_does_not_replace_a_converted_corpus(data: Path):
    assert convert.main(["--data", str(data)]) == 0
    assert convert.main(["--data", str(data)]) == 1
    assert convert.main(["--data", str(data), "--force"]) == 0


@pytest.mark.parametrize(
    ("store", "rows", "message"),
    [
        (
            "records",
            [{"phrases": ["phrase 1", "phrase 0"], "embeddings": [[1.0], [0.0]]}],
            "different phrases",
        ),
        ("codebook", [{"cluster_ids": [0]}], "different set of phrases"),
        (
            "extracts",
            [{"unit_id": "u1", "extraction_phrases": [{"phrase_id": "p9"}]}],
            "no vector",
        ),
    ],
)
def test_refuses_stores_that_do_not_line_up(data, capsys, store, rows, message):
    convert.write(rows, data / "corpus" / f"{store}.parquet")
    assert convert.main(["--data", str(data)]) == 1
    assert message in capsys.readouterr().err
    assert not (data / "corpus" / "phrases.parquet").exists()


def test_refuses_codes_without_a_phrase(data: Path, capsys):
    extra = [*GROUNDS, {"phrase_id": "p9", "basis": "principle"}]
    path = data / "corpus" / "grounds.yml"
    path.write_text(yaml.safe_dump(extra), encoding="utf-8")
    assert convert.main(["--data", str(data)]) == 1
    assert "not in phrases.yml" in capsys.readouterr().err
