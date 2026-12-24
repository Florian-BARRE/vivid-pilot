# ====== Code Summary ======
# LabelDevices: keeps the virtual devices of the label groups equal to the
# specs. A renamed label renames its device, and the device of a label that no
# longer groups anything is removed, so no dead group stays in the pickers.

from __future__ import annotations

import logging

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr

from ..nodes import LABEL_PREFIX
from .catalog import DeviceKind, EntitySpec

_LOGGER = logging.getLogger(__name__)


class LabelDevices:
    """Rename and remove the devices of the label groups."""

    def __init__(self, hass: HomeAssistant, domain: str) -> None:
        self._hass = hass
        self._domain = domain

    @callback
    def update(self, specs: list[EntitySpec]) -> None:
        """Follow the labels of the new specs."""
        wanted = {
            spec.device.identifier: spec.device.name
            for spec in specs
            if spec.device.kind is DeviceKind.LABEL
        }
        registry = dr.async_get(self._hass)
        for device, identifier in self._devices(registry):
            name = wanted.get(identifier)
            if name is None:
                registry.async_remove_device(device.id)
                _LOGGER.info("END label device removal (device=%s)", identifier)
            elif device.name != name:
                registry.async_update_device(device.id, name=name)

    def _devices(self, registry: dr.DeviceRegistry) -> list[tuple[dr.DeviceEntry, str]]:
        """Our label devices already in the registry, with their identifier."""
        return [
            (device, identifier)
            for entry in self._hass.config_entries.async_entries(self._domain)
            for device in dr.async_entries_for_config_entry(registry, entry.entry_id)
            for domain, identifier in device.identifiers
            if domain == self._domain and identifier.startswith(LABEL_PREFIX)
        ]
