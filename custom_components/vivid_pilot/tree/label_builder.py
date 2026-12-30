# ====== Code Summary ======
# LabelBuilder: builds one LabelNode per Home Assistant label worn by at least
# one usable device or entity. A label on a device brings the device's
# entities; a label on an entity brings that entity only. Labels put on areas
# are left aside: rooms already are branches of the tree. A device may wear
# several labels, so label groups overlap and never feed the home's totals.

from __future__ import annotations

import logging
from collections import defaultdict
from collections.abc import Mapping, Set
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import label_registry as lr

from .categories import LABEL_CATEGORY_ORDER
from .label_detector import LabelDetector
from .leaves import LeafFactory
from .model import LabelNode, TreeLeaf

_LOGGER = logging.getLogger(__name__)


class LabelBuilder:
    """Turn the registries and the overrides into the label groups."""

    def __init__(self, hass: HomeAssistant, detector: LabelDetector) -> None:
        self._hass = hass
        self._detector = detector
        self._leaves = LeafFactory(hass)

    def build(
        self, overrides: Mapping[str, Mapping[str, Any]], ungrouped: Set[str]
    ) -> tuple[LabelNode, ...]:
        """Build the label groups; labels in ungrouped are kept but switched off."""
        labels = lr.async_get(self._hass)
        by_label: dict[str, list[TreeLeaf]] = defaultdict(list)
        for entry, device in self._labelled():
            leaf = self._leaf(entry, device, overrides.get(entry.entity_id, {}))
            if leaf is None:
                continue
            for label_id in entry.labels | (device.labels if device else set()):
                by_label[label_id].append(leaf)

        nodes = [
            LabelNode(
                label_id=label.label_id,
                name=label.name,
                icon=label.icon,
                color=label.color,
                grouped=label.label_id not in ungrouped,
                categories=categories,
            )
            for label in sorted(labels.async_list_labels(), key=lambda item: item.name.casefold())
            if (categories := self._leaves.group(by_label[label.label_id], LABEL_CATEGORY_ORDER))
        ]
        _LOGGER.debug("END label build (labels=%d)", len(nodes))
        return tuple(nodes)

    def is_personal(self, leaf: TreeLeaf) -> bool:
        """True for a leaf of a personal device (a phone), which belongs to no room."""
        return self._detector.is_personal(leaf.platform)

    # ====== Helpers ======

    def _labelled(self) -> list[tuple[er.RegistryEntry, dr.DeviceEntry | None]]:
        """Candidate entities wearing a label, themselves or through their device."""
        devices = dr.async_get(self._hass)
        found = []
        for entry in er.async_get(self._hass).entities.values():
            device = devices.async_get(entry.device_id) if entry.device_id else None
            if not entry.labels and not (device and device.labels):
                continue
            # Unlike in a room, an entity its loaded integration no longer provides
            # stays a member: a phone without news is an unknown position, not an absence.
            if self._detector.is_candidate(entry):
                found.append((entry, device))
        return found

    def _leaf(
        self,
        entry: er.RegistryEntry,
        device: dr.DeviceEntry | None,
        override: Mapping[str, Any],
    ) -> TreeLeaf | None:
        leaf = self._leaves.build(entry, device, override, self._detector.detect)
        if leaf is None or not self._detector.allows(entry, leaf.category):
            return None
        return leaf
