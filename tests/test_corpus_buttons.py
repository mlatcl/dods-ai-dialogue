"""A button that reads whole columns runs once, not once per row."""

from __future__ import annotations

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def _buttons(node):
    if isinstance(node, dict):
        if node.get("type") == "PopulateButton":
            yield node
        for value in node.values():
            yield from _buttons(value)
    elif isinstance(node, list):
        for value in node:
            yield from _buttons(value)


def test_buttons_on_corpus_results_declare_their_grain():
    """The input of such a page is phrase or point rows, thousands of them."""
    missing, seen = [], 0
    for page in sorted(ROOT.glob("*.md")):
        text = page.read_text(encoding="utf-8")
        match = re.match(r"\A---\n(.*?)\n---", text, re.S)
        front = yaml.safe_load(match.group(1)) if match else None
        if not isinstance(front, dict):
            continue
        reduces = (front.get("inherit") or {}).get("along") == "output" and (
            "select" in (front.get("output") or {})
        )
        if not reduces:
            continue
        for button in _buttons([front.get("viewer"), front.get("review")]):
            seen += 1
            if (button.get("args") or {}).get("grain") != "corpus":
                missing.append(f"{page.stem}: {button.get('field')}")
    assert seen, "found no corpus-grain buttons"
    assert not missing, missing
