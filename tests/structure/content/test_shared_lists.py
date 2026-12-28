# ====== Code Summary ======
# Guards on the lists written in two places, which nothing else keeps in
# step: the categories (Python enumeration and the panel's `CategoryId`) and
# the translations (strings.json, English and French).
# Scope: finds a value added on one side only; it compares names, not meanings.

from __future__ import annotations

import json
import re
from collections.abc import Iterator
from typing import Any

from custom_components.vivid_pilot.tree import Category

from ...support import INTEGRATION, ROOT

PANEL_TYPES = ROOT / "frontend" / "src" / "tree" / "types.ts"
PANEL_CATEGORIES = ROOT / "frontend" / "src" / "tree" / "categories.ts"


def _keys(tree: dict[str, Any], prefix: str = "") -> Iterator[str]:
    """Every leaf key of a translation file, as a dotted path."""
    for key, value in tree.items():
        if isinstance(value, dict):
            yield from _keys(value, f"{prefix}{key}.")
        else:
            yield f"{prefix}{key}"


def _translation(name: str) -> dict[str, Any]:
    return json.loads((INTEGRATION / name).read_text(encoding="utf-8"))


def test_the_panel_knows_the_same_categories_as_the_integration() -> None:
    """A category added in tree/categories.py is added to the panel's types too."""
    source = PANEL_TYPES.read_text(encoding="utf-8")
    union = re.search(r"export type CategoryId =(.*?);", source, re.DOTALL)
    assert union is not None, "CategoryId not found in frontend/src/tree/types.ts"
    assert set(re.findall(r'"(\w+)"', union.group(1))) == {category.value for category in Category}


def test_every_shown_category_has_its_display_data_in_the_panel() -> None:
    """Label, icon and colour of each category that reaches the panel."""
    source = PANEL_CATEGORIES.read_text(encoding="utf-8")
    table = source[source.index("export const CATEGORIES") :]
    described = set(re.findall(r"^  (\w+): \{", table, re.MULTILINE))
    assert described == {category.value for category in Category}


def test_the_translations_have_the_same_keys() -> None:
    """strings.json is the English source; French follows it key for key."""
    strings = _translation("strings.json")
    assert _translation("translations/en.json") == strings
    assert set(_keys(_translation("translations/fr.json"))) == set(_keys(strings))
