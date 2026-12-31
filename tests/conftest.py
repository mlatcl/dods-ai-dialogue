"""Fixtures shared by the tests."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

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
