# ====== Code Summary ======
# Tests of an absence: a light whose integration goes away and comes back (a
# strip unplugged, then plugged in again) keeps its place in the generated
# groups, with a real config entry that is reloaded while the strip is away.

from __future__ import annotations

from collections.abc import AsyncIterator
from dataclasses import dataclass, field

import pytest
from homeassistant.components.light import ColorMode, LightEntity
from homeassistant.config_entries import ConfigEntry, ConfigEntryState, ConfigFlow
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    MockModule,
    MockPlatform,
    mock_config_flow,
    mock_integration,
    mock_platform,
)

from custom_components.vivid_pilot.const import DOMAIN

from ..support import tick

GROUP = "light.vivid_pilot_bedroom_led"
DESK, SHELF = "light.wled_desk", "light.wled_shelf"


class _Strip(LightEntity):
    """A plain on / off strip."""

    _attr_should_poll = False
    _attr_color_mode = ColorMode.ONOFF
    _attr_is_on = True

    def __init__(self, uid: str) -> None:
        self._attr_unique_id = uid
        self._attr_supported_color_modes = {ColorMode.ONOFF}


@dataclass
class Strips:
    """Two strips, each with its own config entry, as WLED does."""

    hass: HomeAssistant
    unplugged: set[str] = field(default_factory=set)
    dropped: set[str] = field(default_factory=set)
    entries: dict[str, MockConfigEntry] = field(default_factory=dict)

    async def reload(self, name: str) -> ConfigEntryState:
        """Reload the strip's integration, as a restart would."""
        await self.hass.config_entries.async_reload(self.entries[name].entry_id)
        await self.hass.async_block_till_done()
        return self.entries[name].state

    async def rebuild(self) -> None:
        """An unrelated registry change rebuilds the tree."""
        areas = ar.async_get(self.hass)
        areas.async_create(f"Room {len(areas.areas)}")
        await self.settle()

    async def settle(self) -> None:
        await self.hass.async_block_till_done()
        await tick(self.hass)

    def members(self) -> list[str]:
        state = self.hass.states.get(GROUP)
        return state.attributes["entity_id"] if state else []


@pytest.fixture
async def strips(hass: HomeAssistant) -> AsyncIterator[Strips]:
    """A bedroom with two strips provided by a WLED stand-in, then Vivid Pilot."""
    strips = Strips(hass)

    async def setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
        if entry.title in strips.unplugged:
            raise ConfigEntryNotReady
        await hass.config_entries.async_forward_entry_setups(entry, [Platform.LIGHT])
        return True

    async def unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
        return await hass.config_entries.async_unload_platforms(entry, [Platform.LIGHT])

    async def setup_lights(
        hass: HomeAssistant, entry: ConfigEntry, add_entities: AddEntitiesCallback
    ) -> None:
        if entry.title not in strips.dropped:
            add_entities([_Strip(entry.title)])

    mock_integration(
        hass,
        MockModule("wled", async_setup_entry=setup_entry, async_unload_entry=unload_entry),
    )
    mock_platform(hass, "wled.config_flow", None)
    mock_platform(hass, "wled.light", MockPlatform(async_setup_entry=setup_lights))
    # Home Assistant refuses to set up an entry whose domain has no flow handler.
    with mock_config_flow("wled", ConfigFlow):
        bedroom = ar.async_get(hass).async_create("Bedroom").id
        registry = er.async_get(hass)
        for name in ("desk", "shelf"):
            entry = strips.entries[name] = MockConfigEntry(domain="wled", title=name)
            entry.add_to_hass(hass)
            entity = registry.async_get_or_create(
                "light", "wled", name, config_entry=entry, suggested_object_id=f"wled_{name}"
            )
            registry.async_update_entity(entity.entity_id, area_id=bedroom)
            await strips.reload(name)

        await async_setup_component(hass, "http", {})
        pilot = MockConfigEntry(domain=DOMAIN)
        pilot.add_to_hass(hass)
        assert await hass.config_entries.async_setup(pilot.entry_id)
        await strips.settle()
        assert strips.members() == [DESK, SHELF]
        yield strips


async def test_unplugged_strip_stays_in_its_group(hass: HomeAssistant, strips: Strips) -> None:
    """Its integration retries while the tree is rebuilt: still a member, then back."""
    strips.unplugged.add("desk")
    assert await strips.reload("desk") is ConfigEntryState.SETUP_RETRY
    await strips.rebuild()
    assert hass.states.get(DESK).state == "unavailable"
    assert sorted(strips.members()) == [DESK, SHELF]

    strips.unplugged.clear()
    assert await strips.reload("desk") is ConfigEntryState.LOADED
    await strips.settle()
    assert hass.states.get(DESK).state == "on"
    assert sorted(strips.members()) == [DESK, SHELF]


async def test_group_of_one_outlives_the_absence(hass: HomeAssistant, strips: Strips) -> None:
    """Every strip away: the group itself is not removed from the registry."""
    group_id = er.async_get(hass).async_get(GROUP).id
    strips.unplugged |= {"desk", "shelf"}
    for name in ("desk", "shelf"):
        await strips.reload(name)
    await strips.rebuild()
    assert sorted(strips.members()) == [DESK, SHELF]
    assert er.async_get(hass).async_get(GROUP).id == group_id


async def test_entity_no_longer_provided_leaves_then_returns(
    hass: HomeAssistant, strips: Strips
) -> None:
    """The integration is loaded without it: it leaves; its return alone brings it back."""
    strips.dropped.add("desk")
    assert await strips.reload("desk") is ConfigEntryState.LOADED
    await strips.rebuild()
    assert strips.members() == [SHELF]

    strips.dropped.clear()
    await strips.reload("desk")
    await strips.settle()
    assert sorted(strips.members()) == [DESK, SHELF]


async def test_entity_gone_during_the_absence_leaves(hass: HomeAssistant, strips: Strips) -> None:
    """Kept while its integration retries, it leaves once that one loads without it."""
    strips.unplugged.add("desk")
    await strips.reload("desk")
    await strips.rebuild()
    assert sorted(strips.members()) == [DESK, SHELF]

    strips.unplugged.clear()
    strips.dropped.add("desk")
    assert await strips.reload("desk") is ConfigEntryState.LOADED
    await strips.settle()
    assert strips.members() == [SHELF]


async def test_entity_without_config_entry_returns(hass: HomeAssistant, strips: Strips) -> None:
    """A YAML light has no config entry to ask: it leaves, and returns by its state."""
    registry = er.async_get(hass)
    lamp = registry.async_get_or_create("light", "wled", "yaml").entity_id
    registry.async_update_entity(lamp, area_id=registry.async_get(DESK).area_id)
    hass.states.async_set(lamp, "unavailable", {"restored": True})
    await strips.rebuild()
    assert lamp not in strips.members()

    hass.states.async_set(lamp, "on")
    await strips.settle()
    assert lamp in strips.members()
