"""Open one stage page from a script, read its values, and save results.

For the computes that an admitted function cannot do, because they read
files or join stores of different grain.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


class Stage:
    """A stage page with its first row chosen."""

    def __init__(self, page: str, root: Path = ROOT):
        from referia.assess.data import CustomDataFrame
        from referia.config.interface import Interface

        interface = Interface.from_file(user_file=page, directory=str(root))
        self.data = CustomDataFrame.from_flow(interface)
        self.data.set_index(self.data.index[0])
        self.compute = self.data._compute

    def values(self, *names: str) -> dict[str, Any]:
        """The page's value for each name."""
        return {name: self.data.get_value_column(name) for name in names}

    def rows(self, *names: str) -> list[dict[str, Any]]:
        """Every row of the page's input, as the named columns."""
        columns = []
        for name in names:
            self.data.set_column(name)
            columns.append(list(self.data.get_column_values()))
        return [dict(zip(names, row)) for row in zip(*columns, strict=True)]

    def save(self, **results: Any) -> None:
        """Write the results to the page's own stores."""
        for name, value in results.items():
            self.data.set_column(name)
            self.data.set_value(value)
        self.data.save_flows()
