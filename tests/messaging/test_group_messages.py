# ====== Code Summary ======
# Tests of the messages sent to a group: plain message, options and data
# through the mobile app's own action, one message per phone, a phone in
# failure that does not stop the others, bad targets. The mobile app is a
# stand-in: its native dependencies are not part of the test tools.

from __future__ import annotations

import logging
import sys
from types import ModuleType

import pytest
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import label_registry as lr
from pytest_homeassistant_custom_component.common import MockConfigEntry

from ..support import tick

PHONES = "notify.vivid_pilot_label_phones_notify"
FAMILY = "notify.vivid_pilot_label_family_notify"
SECRET = "https://push.invalid/token"


class FakeMobileApp:
    """Phones of the mobile app, and every message they were asked to show."""

    def __init__(self, hass: HomeAssistant, monkeypatch: pytest.MonkeyPatch) -> None:
        self._hass = hass
        self.broken: set[str] = set()
        self.rich: list[tuple[str, dict]] = []
        self.plain: list[tuple[str, dict]] = []
        util = ModuleType("homeassistant.components.mobile_app.util")
        util.get_notify_service = lambda _hass, webhook: f"mobile_app_{webhook}"
        package = ModuleType("homeassistant.components.mobile_app")
        monkeypatch.setitem(sys.modules, package.__name__, package)
        monkeypatch.setitem(sys.modules, util.__name__, util)
        hass.config.components.add("mobile_app")
        # Replaces the core action: the entities below exist in the registry only.
        hass.services.async_register("notify", "send_message", self._on_plain)

    def add(self, name: str, labels: set[str]) -> None:
        source = MockConfigEntry(domain="mobile_app", data={"webhook_id": name})
        source.add_to_hass(self._hass)
        devices = dr.async_get(self._hass)
        device = devices.async_get_or_create(
            config_entry_id=source.entry_id, identifiers={("mobile_app", name)}, name=name
        )
        devices.async_update_device(device.id, labels=labels)
        entry = er.async_get(self._hass).async_get_or_create(
            "notify",
            "mobile_app",
            name,
            suggested_object_id=name,
            device_id=device.id,
            config_entry=source,
        )
        self._hass.states.async_set(entry.entity_id, "unknown")
        self._hass.services.async_register("notify", f"mobile_app_{name}", self._on_rich)

    async def _on_rich(self, call: ServiceCall) -> None:
        self._receive(self.rich, call.service.removeprefix("mobile_app_"), call)

    async def _on_plain(self, call: ServiceCall) -> None:
        self._receive(self.plain, call.data["entity_id"].removeprefix("notify."), call)

    def _receive(self, inbox: list[tuple[str, dict]], name: str, call: ServiceCall) -> None:
        if name in self.broken:
            raise HomeAssistantError(f"Cannot reach {SECRET}")
        inbox.append((name, dict(call.data)))


@pytest.fixture
async def app(hass: HomeAssistant, loaded, monkeypatch: pytest.MonkeyPatch) -> FakeMobileApp:
    """Phones alpha and beta, labelled Phones; alpha is also in Family."""
    labels = lr.async_get(hass)
    phones, family = (labels.async_create(name).label_id for name in ("Phones", "Family"))
    app = FakeMobileApp(hass, monkeypatch)
    app.add("alpha", {phones, family})
    app.add("beta", {phones})
    await hass.async_block_till_done()
    await tick(hass)
    return app


async def _notify(hass: HomeAssistant, groups: str | list[str], **data) -> None:
    await hass.services.async_call(
        "vivid_pilot", "notify", {"groups": groups, "message": "Open", **data}, blocking=True
    )


async def test_group_entity_reaches_everyone(hass: HomeAssistant, app, loaded) -> None:
    """The group's notify entity sends the title and the message to each phone."""
    entity = hass.data["notify"].get_entity(PHONES)
    await entity.async_send_message("Open", "Door")
    assert [(name, data["title"], data["message"]) for name, data in app.plain] == [
        ("alpha", "Door", "Open"),
        ("beta", "Door", "Open"),
    ]


async def test_options_reach_each_phone_once(hass: HomeAssistant, app) -> None:
    """Plain fields become the app's data; a phone in two groups gets one message."""
    await _notify(
        hass,
        [PHONES, FAMILY],
        tag="door",
        thread="alerts",
        urgent=True,
        link="/lovelace/home",
        data={"actions": [{"action": "CLOSE", "title": "Close"}]},
    )
    assert [name for name, _ in app.rich] == ["alpha", "beta"]
    data = app.rich[0][1]["data"]
    assert (data["tag"], data["group"], data["priority"]) == ("door", "alerts", "high")
    assert data["clickAction"] == data["url"] == "/lovelace/home"
    assert data["actions"][0]["action"] == "CLOSE"


async def test_a_message_without_option_stays_plain(hass: HomeAssistant, app) -> None:
    """Nothing chosen: the standard action is enough, for any kind of device."""
    await _notify(hass, PHONES)
    assert [name for name, _ in app.plain] == ["alpha", "beta"]
    assert not app.rich


async def test_one_phone_in_failure_does_not_stop_the_others(
    hass: HomeAssistant, app, caplog: pytest.LogCaptureFixture
) -> None:
    """The other phone is notified; the log names the phone, never the cause's text."""
    app.broken = {"alpha"}
    caplog.set_level(logging.INFO, logger="custom_components.vivid_pilot")
    await _notify(hass, PHONES, tag="door")
    assert [name for name, _ in app.rich] == ["beta"]
    assert "notify.alpha" in caplog.text
    assert SECRET not in caplog.text


async def test_nobody_reached_is_an_error(hass: HomeAssistant, app) -> None:
    """The automation learns that no phone received the message."""
    hass.states.async_set("notify.alpha", "unavailable")
    app.broken = {"beta"}
    with pytest.raises(HomeAssistantError) as error:
        await _notify(hass, PHONES)
    assert error.value.translation_key == "nobody_notified"
    assert SECRET not in str(error.value)


async def test_only_groups_are_accepted(hass: HomeAssistant, app) -> None:
    """A phone or an unknown entity is refused with a clear reason."""
    with pytest.raises(ServiceValidationError) as error:
        await _notify(hass, "notify.alpha")
    assert error.value.translation_key == "not_a_group"
    assert not app.plain


async def test_a_vanished_group_does_not_stop_the_others(
    hass: HomeAssistant, app, caplog: pytest.LogCaptureFixture
) -> None:
    """Family has no phone left: Phones still gets the message, the log says why."""
    device = er.async_get(hass).async_get("notify.alpha").device_id
    dr.async_get(hass).async_update_device(device, labels={"phones"})
    await hass.async_block_till_done()
    await tick(hass)
    assert hass.states.get(FAMILY) is None
    await _notify(hass, [FAMILY, PHONES])
    assert [name for name, _ in app.plain] == ["alpha", "beta"]
    assert FAMILY in caplog.text


async def test_a_group_outlives_its_phones_not_loaded(hass: HomeAssistant, app, loaded) -> None:
    """The mobile app is not loaded: the group is still there, nobody is reached."""
    for entity_id in ("notify.alpha", "notify.beta"):
        hass.states.async_set(entity_id, "unavailable", {"restored": True})
    loaded.runtime_data.tree.async_rebuild_now()
    await tick(hass)
    assert hass.states.get(PHONES) is not None
    with pytest.raises(HomeAssistantError) as error:
        await _notify(hass, PHONES)
    assert error.value.translation_key == "nobody_notified"
