# ====== Code Summary ======
# Tests of the websocket API's access rule: every vivid_pilot/* command is
# for administrators only, like the panel that calls them.

from __future__ import annotations

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

COMMANDS: tuple[dict[str, object], ...] = (
    {"type": "vivid_pilot/info"},
    {"type": "vivid_pilot/subscribe"},
    {"type": "vivid_pilot/rescan"},
    {"type": "vivid_pilot/leaf/update", "entity_id": "light.lamp", "category": "ignored"},
    {"type": "vivid_pilot/leaf/area", "entity_id": "light.lamp", "area_id": None},
    {"type": "vivid_pilot/node/update", "node": "salon", "memory_enabled": False},
    {"type": "vivid_pilot/label/update", "label_id": "phones", "grouped": False},
    {"type": "vivid_pilot/memory/save", "node": "salon"},
    {"type": "vivid_pilot/memory/restore", "node": "salon"},
    {"type": "vivid_pilot/memory/forget", "node": "salon"},
    {"type": "vivid_pilot/group/turn_on", "node": "salon__light"},
    {"type": "vivid_pilot/group/turn_off", "node": "salon__light"},
    {"type": "vivid_pilot/settings/update", "battery_low": 50},
)


@pytest.mark.parametrize("command", COMMANDS, ids=lambda command: command["type"])
async def test_a_user_who_is_not_an_administrator_is_refused(
    hass: HomeAssistant,
    home,
    loaded,
    hass_ws_client,
    hass_read_only_access_token: str,
    command: dict[str, object],
) -> None:
    """Each command answers "unauthorized" and changes nothing."""
    client = await hass_ws_client(hass, hass_read_only_access_token)
    await client.send_json_auto_id(command)
    answer = await client.receive_json()
    assert not answer["success"]
    assert answer["error"]["code"] == "unauthorized"
    data = loaded.runtime_data.store.data
    assert (data.overrides, data.nodes, data.settings) == ({}, {}, {})
    assert er.async_get(hass).async_get(home["lamp"]).area_id is None


async def test_every_command_is_covered_by_the_access_test(hass: HomeAssistant, loaded) -> None:
    """A command added to the API must be added to COMMANDS above."""
    registered = {name for name in hass.data["websocket_api"] if name.startswith("vivid_pilot/")}
    assert registered == {command["type"] for command in COMMANDS}
