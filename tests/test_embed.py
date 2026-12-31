"""02_embed keeps the vectors it pays for. No API calls: the embedder is replaced."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pq = pytest.importorskip("pyarrow.parquet")
pytest.importorskip("referia")

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def study(tmp_path: Path) -> Path:
    """The tracked configs with a synthetic corpus; no private store is copied."""
    for page in ROOT.glob("*.md"):
        shutil.copy(page, tmp_path)
    for name in ("_config.yml", "local.example.yml"):
        shutil.copy(ROOT / name, tmp_path)
    shutil.copytree(ROOT / "scripts", tmp_path / "scripts")
    for params in ROOT.glob("_data/*/parameters.yml"):
        target = tmp_path / params.relative_to(ROOT)
        target.parent.mkdir(parents=True)
        shutil.copy(params, target)
    (tmp_path / "_data" / "corpus").mkdir()
    for name in ("constants.yml", "documents.example.yml", "pipeline.yml"):
        shutil.copy(ROOT / "_data" / "corpus" / name, tmp_path / "_data" / "corpus")
    subprocess.run(
        [sys.executable, "scripts/seed_dummies.py"], cwd=tmp_path, check=True
    )
    return tmp_path


@pytest.fixture
def embedder(monkeypatch) -> list[str]:
    """Stand-in for the paid call; records every text it is sent."""
    from vongole.functions import phrases

    sent: list[str] = []

    def fake(texts, **_):
        sent.extend(texts)
        return [[1.0, 0.5, float(i)] for i, _ in enumerate(texts)]

    monkeypatch.setattr(phrases, "llm_embed", fake)
    return sent


def _phrases(study: Path) -> list[dict]:
    path = study / "_data" / "corpus" / "phrases.parquet"
    return pq.ParquetFile(path).read().to_pylist()


def _open(study: Path):
    from referia.assess.pipeline_run import open_stage_reviewer

    return open_stage_reviewer(study / "02_embed.md", study)


def _press(reviewer) -> None:
    from referia.assess.runner import build_populate_compute_spec

    (spec,) = reviewer.resolve_execute_specs()
    failed = reviewer.run_populate_batch(
        list(reviewer._data.index),
        {"compute": build_populate_compute_spec(spec, spec["field"])},
    )
    assert not failed


def test_save_writes_what_embed_returned(study, embedder):
    reviewer = _open(study)
    _press(reviewer)
    assert embedder
    reviewer._data.save_flows()
    phrases = _phrases(study)
    assert [row["phrase"] for row in phrases] == embedder
    assert {len(row["embedding"]) for row in phrases} == {3}
    for column in ("doc_id", "filename", "group", "kind", "unit_id", "phrase_id"):
        assert None not in [row[column] for row in phrases], column


def test_vectors_are_there_when_the_page_opens_again(study, embedder):
    reviewer = _open(study)
    _press(reviewer)
    reviewer._data.save_flows()
    data = _open(study)._data
    for index in list(data.index):
        data.set_index(index)
        assert all(p["embedding"] for p in data.get_value_column("embedded_phrases"))


def test_saving_without_vectors_keeps_the_phrases(study, embedder):
    before = _phrases(study)
    (study / "_data" / "02_embed" / "_embed_cache.parquet").unlink()
    _open(study)._data.save_flows()
    assert _phrases(study) == before
    assert not embedder
