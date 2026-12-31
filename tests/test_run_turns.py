"""The turns rebuild keeps saved stores safe and private names private."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


@pytest.fixture
def run_turns(monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    sys.modules.pop("run_turns", None)
    return importlib.import_module("run_turns")


class FakeStage:
    """Records what is saved, and what the compute was given."""

    turns: list = []

    def __init__(self, page):
        FakeStage.saved, FakeStage.given = None, None
        self.compute = self

    def values(self, *names):
        return dict.fromkeys(names)

    def _run_rebuild_speaker_turns(self, **given):
        FakeStage.given = given
        return self.turns, "why", len(self.turns)

    def save(self, **results):
        FakeStage.saved = results


def test_names_are_joined_without_repeats(run_turns, tmp_path):
    local = tmp_path / "local.yml"
    assert run_turns.facilitator_names(None, local) == []
    local.write_text("facilitator_names: [Alex, Sam]\n", encoding="utf-8")
    assert run_turns.facilitator_names(["Sam"], local) == ["Sam", "Alex"]


def test_nothing_is_saved_when_no_turns_are_found(run_turns, monkeypatch, capsys):
    monkeypatch.setattr(run_turns, "Stage", FakeStage)
    monkeypatch.setattr(FakeStage, "turns", [])
    assert run_turns.main() == 1
    assert FakeStage.saved is None
    assert "nothing written" in capsys.readouterr().err


def test_only_the_results_are_saved(run_turns, monkeypatch, tmp_path, capsys):
    (tmp_path / "local.yml").write_text(
        "facilitator_names: [Alex]\n", encoding="utf-8"
    )
    monkeypatch.setattr(run_turns, "Stage", FakeStage)
    monkeypatch.setattr(run_turns, "ROOT", tmp_path)
    monkeypatch.setattr(FakeStage, "turns", [{"turn_id": "t1"}])
    assert run_turns.main() == 0
    assert FakeStage.given["facilitator_names"] == ["Alex"]
    assert set(FakeStage.saved) == {"turns", "turns_md", "n_turns"}
    assert "Alex" not in capsys.readouterr().out
