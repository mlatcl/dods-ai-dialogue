#!/usr/bin/env python3
"""Rebuild the speaker turns for 01_turns from the workshop DOCX.

A page cannot do this: the admitted function is given paragraphs and may
not read files. Writes ``turns.yml`` and ``turn_columns.parquet`` in
``_data/corpus/``. Nothing is written when no turns are found, so a missing
``files/`` folder cannot empty the saved stores. No API calls.

Facilitator names come from the gitignored ``local.yml`` as well as the
page's parameters. Without them, transcripts that label facilitators by
name count as unlabelled and are left out.

Usage (from study root, venv active):

    python scripts/run_turns.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import yaml
from stage import ROOT, Stage


def facilitator_names(on_page: list[str] | None, local: Path) -> list[str]:
    """The page's names, then those in ``local.yml`` that it lacks."""
    names = list(on_page or [])
    if local.is_file():
        private = yaml.safe_load(local.read_text(encoding="utf-8")) or {}
        names += private.get("facilitator_names") or []
    return list(dict.fromkeys(names))


def main() -> int:
    stage = Stage("01_turns.md")
    params = stage.values(
        "labelled_min_share", "treat_speaker_1_as_facilitator", "facilitator_names"
    )
    params["facilitator_names"] = facilitator_names(
        params["facilitator_names"], ROOT / "local.yml"
    )
    turns, md, n_turns = stage.compute._run_rebuild_speaker_turns(
        files_root=str(ROOT / "files"), **params
    )
    if not turns:
        print(f"error: no turns found, nothing written. {md}", file=sys.stderr)
        return 1
    stage.save(turns=turns, turns_md=md, n_turns=n_turns)
    print(f"Used {len(params['facilitator_names'])} facilitator names.")
    print(f"Wrote _data/corpus/turns.yml and turn_columns.parquet ({n_turns} turns)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
