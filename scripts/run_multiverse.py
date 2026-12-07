#!/usr/bin/env python3
"""Stay-C driver: run_analysis_multiverse (lynguine CIP-0020).

Not admitted to restricted YAML. Load the 11_multiverse stage, call
``Compute._run_analysis_multiverse``, write the multiverse output store.

Usage (from study root, venv active):

    python scripts/run_multiverse.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    sys.path.insert(0, str(ROOT))
    from referia.assess.data import CustomDataFrame as Data
    from referia.config.interface import Interface

    iface = Interface.from_file(
        user_file="11_multiverse.md",
        directory=str(ROOT),
    )
    data = Data.from_flow(iface)
    compute = data._compute
    params = {
        "n_jsd_shuffles": data.get_value("n_jsd_shuffles"),
        "seed": data.get_value("seed"),
        "axis_definitions": data.get_value("axis_definitions"),
        "axis_weightings": data.get_value("axis_weightings"),
        "axis_exclusions": data.get_value("axis_exclusions"),
        "axis_thresholds": data.get_value("axis_thresholds"),
        "axis_rounds": data.get_value("axis_rounds"),
    }
    summary, md, n_configs = compute._run_analysis_multiverse(**params)
    data.set_value("multiverse_summary", summary)
    data.set_value("multiverse_md", md)
    data.set_value("n_configs", n_configs)
    data.save_flows()
    print(f"n_configs={n_configs}")
    if isinstance(md, str) and md:
        print(md[:500])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
