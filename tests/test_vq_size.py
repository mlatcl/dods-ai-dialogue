"""03_vq fits the number of clusters that is set. No API calls."""

from __future__ import annotations

import html
import re
from pathlib import Path

import pytest
import yaml

pq = pytest.importorskip("pyarrow.parquet")
pytest.importorskip("referia")

SET, OLD, TYPED = 3, 4, 5


@pytest.fixture
def small(study: Path) -> Path:
    """The synthetic study, asking for SET clusters and with none fitted."""
    _write_size(study, SET)
    _codebook(study).unlink()
    return study


def _parameters(study: Path) -> Path:
    return study / "_data" / "03_vq" / "parameters.yml"


def _codebook(study: Path) -> Path:
    return study / "_data" / "corpus" / "codebook.parquet"


def _size(study: Path) -> int:
    (row,) = yaml.safe_load(_parameters(study).read_text(encoding="utf-8"))
    return row["n_vq"]


def _write_size(study: Path, size: int | None) -> None:
    (row,) = yaml.safe_load(_parameters(study).read_text(encoding="utf-8"))
    _parameters(study).write_text(
        yaml.safe_dump([{**row, "n_vq": size}]), encoding="utf-8"
    )


def _row(study: Path) -> dict:
    (row,) = pq.ParquetFile(_codebook(study)).read().to_pylist()
    return row


def _clusters(study: Path) -> int:
    row = _row(study)
    assert len(set(row["cluster_ids"])) == len(row["codebook_phrases"])
    return len(row["codebook_phrases"])


def _n_phrases(study: Path) -> int:
    path = study / "_data" / "corpus" / "phrases.parquet"
    return pq.ParquetFile(path).metadata.num_rows


def _add_old_column(study: Path) -> None:
    """Give the codebook the ``n_vq`` column that the page used to save."""
    path = _codebook(study)
    table = pq.ParquetFile(path).read()
    if "n_vq" in table.column_names:
        table = table.drop_columns(["n_vq"])
    pq.write_table(table.append_column("n_vq", [[OLD]]), path)


def _page(study: Path, *, fit: bool = False, typed: int | None = None) -> str:
    """Open 03_vq in a new app; optionally type a size, then fit and save."""
    from fastapi.testclient import TestClient
    from referia.web.app import create_app

    phrases = study / "_data" / "corpus" / "phrases.parquet"
    index = pq.ParquetFile(phrases).read(["phrase_id"]).to_pylist()[0]["phrase_id"]
    with TestClient(create_app(directory=str(study), user_file="03_vq.md")) as client:
        page = client.get("/")
        assert page.status_code == 200
        posts = []
        if typed is not None:
            posts.append(("/field/n_vq", {"n_vq": str(typed), "index": index}))
        if fit:
            posts.append(
                ("/populate/_fit_vq", {"index": index, "_referia_scope": "panel"})
            )
            posts.append(("/save", {}))
        for url, data in posts:
            answer = client.post(url, data=data)
            assert answer.status_code == 200
            assert "failed" not in answer.text
    return html.unescape(re.sub(r"<[^>]+>", "", page.text))


def test_a_first_fit_uses_the_size_that_is_set(small):
    assert _n_phrases(small) > TYPED
    _page(small, fit=True)
    assert _clusters(small) == SET
    assert _size(small) == SET


def test_a_blank_size_uses_the_default(small):
    _write_size(small, None)
    _page(small, fit=True)
    assert _clusters(small) == min(64, _n_phrases(small))


def test_a_size_typed_on_the_page_is_used_and_saved(small):
    _page(small, fit=True, typed=TYPED)
    assert _clusters(small) == TYPED
    assert _size(small) == TYPED


def test_an_old_codebook_does_not_hide_the_size(study):
    _write_size(study, OLD)
    _page(study, fit=True)
    _add_old_column(study)
    _write_size(study, SET)
    before = _codebook(study).read_bytes()

    text = _page(study)
    assert f"{OLD} cells from {_n_phrases(study)} phrases" in text
    assert _codebook(study).read_bytes() == before

    _page(study, fit=True)
    assert _clusters(study) == SET
    assert "n_vq" not in _row(study)

    _page(study, fit=True, typed=TYPED)
    assert _clusters(study) == TYPED
    assert _size(study) == TYPED
