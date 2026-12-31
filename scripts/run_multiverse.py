#!/usr/bin/env python3
"""Run the analysis-choice product for 11_multiverse.

A page cannot call this yet: the function takes rows, not columns.
Writes ``_data/corpus/analysis_multiverse.yml``. No API calls.

Usage (from study root, venv active):

    python scripts/run_multiverse.py
"""

from __future__ import annotations

from stage import Stage


# What the function reads from each coded point.
POINT_COLUMNS = (
    "basis",
    "format",
    "doc_id",
    "round",
    "session_type",
    "quote_support",
    "unit_id",
    "extract_text",
)


def main() -> int:
    stage = Stage("11_multiverse.md")
    params = stage.values(
        "n_jsd_shuffles",
        "seed",
        "axis_definitions",
        "axis_weightings",
        "axis_exclusions",
        "axis_thresholds",
        "axis_rounds",
    )
    summary, md, n_configs = stage.compute._run_analysis_multiverse(
        points=stage.rows(*POINT_COLUMNS), **params
    )
    if not n_configs:
        print(md)
        return 1
    stage.save(multiverse_summary=summary, multiverse_md=md, n_configs=n_configs)
    print(f"Wrote _data/corpus/analysis_multiverse.yml (n_configs={n_configs})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
