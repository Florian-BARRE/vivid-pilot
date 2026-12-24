# ====== Code Summary ======
# TreeBuilder: builds a HomeTree from the entity, device and area registries
# plus the stored manual overrides. A leaf's room is its entity's area, else
# its device's area; its category is the override, else the detection. The
# label groups, the other branches of the tree, come from LabelBuilder.

from __future__ import annotations

import logging
from collections import defaultdict
from collections.abc import Mapping, Set
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .categories import CATEGORY_ORDER, Category
from .detector import CategoryDetector
from .label_builder import LabelBuilder
from .leaves import LeafFactory
from .model import HomeTree, LabelNode, RoomNode, TreeLeaf

_LOGGER = logging.getLogger(__name__)


class TreeBuilder:
    """Turn the registries and the overrides into a HomeTree."""

    def __init__(
        self, hass: HomeAssistant, detector: CategoryDetector, labels: LabelBuilder
    ) -> None:
        self._hass = hass
        self._detector = detector
        self._labels = labels
        self._leaves = LeafFactory(hass)

    def build(
        self, overrides: Mapping[str, Mapping[str, Any]], ungrouped: Set[str] = frozenset()
    ) -> HomeTree:
        """Build the tree from the current registries (ungrouped: labels switched off)."""
        _LOGGER.debug("START tree build (overrides=%d)", len(overrides))
        entities = er.async_get(self._hass)
        devices = dr.async_get(self._hass)
        areas = ar.async_get(self._hass)

        # 1. Place every candidate entity: area id (or None) -> leaves.
        by_area: dict[str | None, list[TreeLeaf]] = defaultdict(list)
        ignored: list[TreeLeaf] = []
        for entry in entities.entities.values():
            override = overrides.get(entry.entity_id, {})
            if not self._is_shown(entry, override) or self._leaves.is_orphan(entry.entity_id):
                continue
            device = devices.async_get(entry.device_id) if entry.device_id else None
            leaf = self._leaves.build(entry, device, override, self._detector.detect)
            if leaf is None:
                continue
            if leaf.category is Category.IGNORED:
                ignored.append(leaf)
                continue
            area_id = entry.area_id or (device.area_id if device else None)
            by_area[area_id].append(leaf)

        # 2. Group each known area's leaves by category, in display order.
        rooms = [
            self._room(area, by_area[area.id])
            for area in sorted(areas.async_list_areas(), key=lambda item: item.name.casefold())
            if by_area.get(area.id)
        ]
        # Leaves whose area no longer exists are treated as unassigned.
        known = {area.id for area in areas.async_list_areas()}
        unassigned = [
            leaf for area_id, leaves in by_area.items() if area_id not in known for leaf in leaves
        ]
        # 3. The label groups, beside the rooms.
        labels = self._labels.build(overrides, ungrouped)
        tree = HomeTree(
            rooms=tuple(rooms),
            unassigned=self._leaves.sort(self._to_sort(unassigned, labels)),
            ignored=self._leaves.sort(ignored),
            labels=labels,
        )
        _LOGGER.debug(
            "END tree build (rooms=%d, labels=%d, unassigned=%d, ignored=%d)",
            len(tree.rooms),
            len(tree.labels),
            len(tree.unassigned),
            len(tree.ignored),
        )
        return tree

    # ====== Helpers ======

    def _is_shown(self, entry: er.RegistryEntry, override: Mapping[str, Any]) -> bool:
        """Room candidates, plus what was ignored by hand (a phone's position too)."""
        if Category.parse(override.get("category")) is Category.IGNORED:
            return self._detector.is_usable(entry)
        return self._detector.is_candidate(entry)

    def _room(self, area: ar.AreaEntry, leaves: list[TreeLeaf]) -> RoomNode:
        """Group a room's leaves by category, keeping the display order."""
        return RoomNode(
            area_id=area.id,
            name=area.name,
            icon=area.icon,
            floor_id=area.floor_id,
            categories=self._leaves.group(leaves, CATEGORY_ORDER),
        )

    def _to_sort(self, leaves: list[TreeLeaf], labels: tuple[LabelNode, ...]) -> list[TreeLeaf]:
        """Leaves without a room, minus every one of a phone a label already groups."""
        grouped = {
            leaf.device_id
            for label in labels
            if label.grouped
            for node in label.categories
            for leaf in node.leaves
            if self._labels.is_personal(leaf)
        }
        return [
            leaf
            for leaf in leaves
            if not (self._labels.is_personal(leaf) and leaf.device_id in grouped)
        ]
