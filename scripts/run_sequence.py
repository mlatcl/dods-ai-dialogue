#!/usr/bin/env python3
"""Stay-C driver: run_stories_follow_stories (lynguine CIP-0020).

Not admitted to restricted YAML. Load the 10_sequence stage, call
``Compute._run_stories_follow_stories``, write ``_data/corpus/sequence.yml``.

Usage (from study root, venv active):

    python scripts/run_sequence.py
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
        user_file="10_sequence.md",
        directory=str(ROOT),
    )
    data = Data.from_flow(iface)
    compute = data._compute
    params = {
        "lookbacks": data.get_value("lookbacks"),
        "n_shuffles": data.get_value("n_shuffles"),
        "seed": data.get_value("seed"),
        "labelled_round": data.get_value("labelled_round"),
        "cross_unit_only": data.get_value("cross_unit_only"),
    }
    rows, md, n_turns = compute._run_stories_follow_stories(**params)
    data.set_value("sequence_rows", rows)
    data.set_value("sequence_md", md)
    data.set_value("n_sequence_turns", n_turns)
    data.save_flows()
    out = ROOT / "_data" / "corpus" / "sequence.yml"
    print(f"Wrote {out.relative_to(ROOT)} (n_sequence_turns={n_turns})")
    if isinstance(md, str) and md and not rows:
        print(md[:500])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
