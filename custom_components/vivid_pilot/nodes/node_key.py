# ====== Code Summary ======
# NodeKey: the identity of a node of the tree — "all", a room ("<area_id>"),
# a label group ("label:<label_id>") or a category of any of them
# ("<area_id>__<category>"). Used as the key of
# node settings and memories in the store, and inside generated unique ids.

from __future__ import annotations

from dataclasses import dataclass

from ..tree import Category

ALL_KEY = "all"
SEPARATOR = "__"
# Area ids are slugs, without ":": a label can never be taken for a room.
LABEL_PREFIX = "label:"


@dataclass(frozen=True, slots=True)
class NodeKey:
    """A node of the tree: the home, a room, a label group, or a category of one.

    "all" is the home, "all__led" every LED of the home, "salon" a room and
    "salon__led" the LEDs of that room, "label:phones" everything labelled
    "phones" and "label:phones__battery" its batteries. Area and label ids
    never contain "__".
    """

    area_id: str | None = None
    category: Category | None = None
    label_id: str | None = None

    @property
    def is_home(self) -> bool:
        return self.area_id is None and self.label_id is None and self.category is None

    @property
    def is_room(self) -> bool:
        return self.area_id is not None and self.category is None

    def __str__(self) -> str:
        base = f"{LABEL_PREFIX}{self.label_id}" if self.label_id else self.area_id or ALL_KEY
        if self.category is None:
            return base
        return f"{base}{SEPARATOR}{self.category.value}"

    @classmethod
    def parse(cls, raw: str) -> NodeKey:
        """Read a key written by __str__; raise ValueError on a bad key."""
        base, _, category = raw.partition(SEPARATOR)
        if not base or base == LABEL_PREFIX:
            raise ValueError(f"Invalid node key: {raw!r}")
        label = base.removeprefix(LABEL_PREFIX) if base.startswith(LABEL_PREFIX) else None
        area = None if label or base == ALL_KEY else base
        if not category:
            return cls(area_id=area, label_id=label)
        parsed = Category.parse(category)
        if parsed is None:
            raise ValueError(f"Invalid node category: {raw!r}")
        return cls(area_id=area, category=parsed, label_id=label)

    def unique_id(self, kind: str) -> str:
        """Stable unique id of a generated entity of this node."""
        return f"{self}{SEPARATOR}{kind}"

    def object_id(self, kind: str | None = None) -> str:
        """Suggested object id: vivid_pilot_<area | label_<id>>[_<category>][_<kind>]."""
        parts = ["vivid_pilot"]
        parts.append(f"label_{self.label_id}" if self.label_id else self.area_id or ALL_KEY)
        if self.category is not None:
            parts.append(self.category.value)
        if kind:
            parts.append(kind)
        return "_".join(parts)
