"""Opening and saving 04_grain keeps the topics already there. No API calls."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

pytest.importorskip("pyarrow.parquet")
pytest.importorskip("referia")

TOPICS = {
    "topic_keys": ["T0", "T1"],
    "topic_labels": {"T0": "First topic", "T1": "Second topic"},
    "topic_parent": {"T1": "T0"},
    "focus_topic": "T1",
}


def _scores(study: Path) -> Path:
    return study / "_data" / "corpus" / "scores.yml"


def _read(study: Path) -> dict:
    (row,) = yaml.safe_load(_scores(study).read_text(encoding="utf-8"))
    return row


def _open_and_save(study: Path) -> None:
    from referia.assess.pipeline_run import open_stage_reviewer

    open_stage_reviewer(study / "04_grain.md", study).save_flows()


def test_an_empty_study_is_given_one_topic(study):
    _scores(study).unlink(missing_ok=True)
    _open_and_save(study)
    assert _read(study)["topic_keys"] == ["T0"]


def test_open_and_save_keeps_the_topics(study):
    _scores(study).unlink(missing_ok=True)
    _open_and_save(study)
    seeded = _read(study)
    figure = seeded["uq_by_topic"]["T0"]
    split = {
        **seeded,
        **TOPICS,
        "responsibilities": [[0.25, 0.75] for _ in seeded["responsibilities"]],
        "uq_by_topic": {"T0": figure, "T1": figure},
    }
    _scores(study).write_text(yaml.safe_dump([split]), encoding="utf-8")

    _open_and_save(study)

    saved = _read(study)
    for field in (*TOPICS, "responsibilities", "uq_by_topic"):
        assert saved[field] == split[field], field
