# ====== Code Summary ======
# Tests of the access rule of the memory actions: every user can save and
# restore a lighting memory, only an administrator can erase one, and a call
# without a user (an automation, a script) always passes.

from __future__ import annotations

import pytest
from homeassistant.auth.models import User
from homeassistant.core import Context, HomeAssistant
from homeassistant.exceptions import Unauthorized

from custom_components.vivid_pilot.nodes import NodeKey

NODE = "salon__light"


async def _call(hass: HomeAssistant, action: str, user: User | None) -> None:
    context = Context(user_id=user.id if user else None)
    await hass.services.async_call(
        "vivid_pilot", action, {"node": NODE}, blocking=True, context=context
    )


def _stored(loaded) -> bool:
    return loaded.runtime_data.memory.summary(NodeKey.parse(NODE))["count"] > 0


async def _store_a_lighting(hass: HomeAssistant, home, loaded) -> None:
    hass.states.async_set(home["lamp"], "on", {"brightness": 120})
    await hass.async_block_till_done()
    await _call(hass, "save", None)
    assert _stored(loaded)


async def test_a_user_who_is_not_an_administrator_cannot_erase_a_memory(
    hass: HomeAssistant, home, loaded, hass_read_only_user: User
) -> None:
    """The call is refused and the memory is still there."""
    await _store_a_lighting(hass, home, loaded)
    with pytest.raises(Unauthorized):
        await _call(hass, "forget", hass_read_only_user)
    assert _stored(loaded)


async def test_a_user_who_is_not_an_administrator_can_save_and_restore(
    hass: HomeAssistant, home, loaded, hass_read_only_user: User
) -> None:
    """Saving and restoring stay open to every user."""
    hass.states.async_set(home["lamp"], "on", {"brightness": 120})
    await hass.async_block_till_done()
    await _call(hass, "save", hass_read_only_user)
    assert _stored(loaded)
    await _call(hass, "restore", hass_read_only_user)


async def test_an_automation_and_an_administrator_can_erase_a_memory(
    hass: HomeAssistant, home, loaded, hass_admin_user: User
) -> None:
    """A call without a user passes, and so does an administrator's."""
    await _store_a_lighting(hass, home, loaded)
    await _call(hass, "forget", None)
    assert not _stored(loaded)
    await _store_a_lighting(hass, home, loaded)
    await _call(hass, "forget", hass_admin_user)
    assert not _stored(loaded)
