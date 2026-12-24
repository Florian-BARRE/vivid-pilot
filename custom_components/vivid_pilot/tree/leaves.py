# ====== Code Summary ======
# LeafFactory: turns a registry entry into a TreeLeaf (name, category or
# manual override, options) and groups leaves by category in display order.
# Shared by the rooms (TreeBuilder) and the label groups (LabelBuilder).

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable, Iterable, Mapping
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .categories import Category, LeafSource
from .detector import Detection
from .model import CategoryNode, TreeLeaf

type Detect = Callable[[er.RegistryEntry], Detection | None]


class LeafFactory:
    """Build the leaves of the tree."""

    def __init__(self, hass: HomeAssistant) -> None:
        self._hass = hass

    def build(
        self,
        entry: er.RegistryEntry,
        device: dr.DeviceEntry | None,
        override: Mapping[str, Any],
        detect: Detect,
    ) -> TreeLeaf | None:
        """Build a leaf, or None when the entity has no category."""
        manual = Category.parse(override.get("category")) if override.get("category") else None
        if manual is not None:
            detection: Detection | None = Detection(manual, "set by hand")
            source = LeafSource.MANUAL
        else:
            detection = detect(entry)
            source = LeafSource.AUTO
        if detection is None:
            return None
        options = tuple(
            sorted((name, value) for name, value in override.items() if name != "category")
        )
        return TreeLeaf(
            entity_id=entry.entity_id,
            name=self._name(entry, device),
            category=detection.category,
            source=source,
            reason=detection.reason,
            device_id=entry.device_id,
            platform=entry.platform,
            options=options,
        )

    def is_orphan(self, entity_id: str) -> bool:
        """True for a registry entry no integration provides any more."""
        state = self._hass.states.get(entity_id)
        return state is not None and bool(state.attributes.get("restored"))

    @staticmethod
    def sort(leaves: Iterable[TreeLeaf]) -> tuple[TreeLeaf, ...]:
        """By name; the entity id breaks ties between leaves with the same name."""
        return tuple(sorted(leaves, key=lambda leaf: (leaf.name.casefold(), leaf.entity_id)))

    def group(
        self, leaves: Iterable[TreeLeaf], order: tuple[Category, ...]
    ) -> tuple[CategoryNode, ...]:
        """Group leaves by category, keeping the display order."""
        by_category: dict[Category, list[TreeLeaf]] = defaultdict(list)
        for leaf in leaves:
            by_category[leaf.category].append(leaf)
        return tuple(
            CategoryNode(category, self.sort(by_category[category]))
            for category in order
            if by_category.get(category)
        )

    def _name(self, entry: er.RegistryEntry, device: dr.DeviceEntry | None) -> str:
        """Prefer the live friendly name, then the registry names."""
        state = self._hass.states.get(entry.entity_id)
        if state is not None and state.name:
            return state.name
        device_name = (device.name_by_user or device.name) if device else None
        own = entry.name or entry.original_name
        if entry.has_entity_name and device_name:
            return f"{device_name} {own}" if own else device_name
        return own or device_name or entry.entity_id
