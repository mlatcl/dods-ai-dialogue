"""Smoke fixtures for the DODS study installer and referia configs."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
# The data files that the repository tracks. Any other is a local store.
TRACKED_CORPUS = {"constants.yml", "documents.example.yml", "pipeline.yml"}


def _venv_python(root: Path) -> Path:
    name = "Scripts" if os.name == "nt" else "bin"
    return root / ".venv" / name / ("python.exe" if os.name == "nt" else "python")


@pytest.fixture(scope="session")
def study_root() -> Path:
    return ROOT


@pytest.fixture(scope="session")
def venv_python(study_root: Path) -> Path:
    py = _venv_python(study_root)
    if not py.is_file():
        pytest.skip(
            "Study .venv missing; run ./scripts/install.sh --with-dummies first "
            "or use the smoke CI job"
        )
    return py


@pytest.fixture(scope="session")
def seeded_dummies(study_root: Path, venv_python: Path) -> Path:
    """Ensure catalog + synthetic DOCX exist (non-destructive for real files)."""
    subprocess.run(
        [str(venv_python), str(study_root / "scripts" / "seed_dummies.py")],
        cwd=study_root,
        check=True,
    )
    return study_root


@pytest.fixture
def isolated_study(tmp_path: Path) -> Path:
    """Copy a minimal study tree into tmp for installer isolation tests."""
    dst = tmp_path / "study"
    by_name = shutil.ignore_patterns(
        ".venv",
        ".git",
        "__pycache__",
        "*.pyc",
        ".env",
        "local.yml",
        "_site",
        "*.docx",
        "*.parquet",
        "*.log",
        ".llm_cache",
        "_private",
        "_runs",
        "_snapshots",
        "_variants",
        ".referia-run",
    )

    def ignore(folder: str, names: list[str]) -> set[str]:
        """Leave out every local store, so that the copy is a fresh checkout."""
        skip = by_name(folder, names)
        path = Path(folder)
        if path == ROOT / "_data" / "corpus":
            skip |= set(names) - TRACKED_CORPUS
        elif path.parent == ROOT / "_data":
            skip |= set(names) - {"parameters.yml"}
        return skip

    shutil.copytree(
        ROOT,
        dst,
        ignore=ignore,
        symlinks=False,
    )
    for sub in ("chatbot", "workshops"):
        d = dst / "files" / sub
        d.mkdir(parents=True, exist_ok=True)
        for p in d.glob("*.docx"):
            p.unlink()
    return dst
