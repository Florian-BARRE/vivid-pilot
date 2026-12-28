# ====== Code Summary ======
# Tests of the label groups on the full integration: a label put on phones
# builds their group (notification, positions, battery), adding a phone is
# putting the label, health data is never read, an unknown position is never
# an absence, any label groups lamps too, and a label can be left aside.

from __future__ import annotations

import pytest
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import label_registry as lr
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.vivid_pilot.const import DOMAIN
from custom_components.vivid_pilot.nodes import NodeKey

from ..support import tick

ANY_HOME = "binary_sensor.vivid_pilot_label_phones_any_home"
ALL_HOME = "binary_sensor.vivid_pilot_label_phones_all_home"
BATTERY = "sensor.vivid_pilot_label_phones_battery"
NOTIFY = "notify.vivid_pilot_label_phones_notify"


class Phones:
    """Fake phones of the mobile app, without a room."""

    def __init__(self, hass: HomeAssistant) -> None:
        self._hass = hass
        self._source = MockConfigEntry(domain="test_phones")
        self._source.add_to_hass(hass)
        self.label = lr.async_get(hass).async_create("Phones").label_id

    def add(self, name: str, position: str, battery: str) -> str:
        """Create a phone, health sensors included; return its device id."""
        device = dr.async_get(self._hass).async_get_or_create(
            config_entry_id=self._source.entry_id, identifiers={("test", name)}, name=name
        )
        self._entity(device.id, "notify", name, "unknown")
        self._entity(
            device.id, "device_tracker", name, position, entity_category=EntityCategory.DIAGNOSTIC
        )
        self._entity(device.id, "sensor", f"{name}_battery", battery, "battery")
        self._entity(device.id, "sensor", f"{name}_body_temperature", "36.8", "temperature")
        self._entity(device.id, "sensor", f"{name}_heart_rate", "61")
        return device.id

    def add_scale(self) -> str:
        """Create the scale of a health service; return its device id."""
        device = dr.async_get(self._hass).async_get_or_create(
            config_entry_id=self._source.entry_id, identifiers={("test", "scale")}, name="scale"
        )
        self._entity(device.id, "sensor", "scale_skin", "33.1", "temperature", "withings")
        self._entity(device.id, "sensor", "scale_battery", "70", "battery", "withings")
        return device.id

    def tag(self, device_id: str, *labels: str) -> None:
        dr.async_get(self._hass).async_update_device(device_id, labels=set(labels))

    def _entity(
        self,
        device_id: str,
        domain: str,
        uid: str,
        state: str,
        device_class=None,
        platform: str = "mobile_app",
        **kwargs,
    ) -> None:
        entry = er.async_get(self._hass).async_get_or_create(
            domain,
            platform,
            uid,
            suggested_object_id=uid,
            device_id=device_id,
            config_entry=self._source,
            original_device_class=device_class,
            **kwargs,
        )
        self._hass.states.async_set(entry.entity_id, state)


@pytest.fixture
async def phones(hass: HomeAssistant, home, loaded) -> Phones:
    """Two labelled phones: one at home, one away."""
    phones = Phones(hass)
    phones.tag(phones.add("alpha", "home", "80"), phones.label)
    phones.tag(phones.add("beta", "not_home", "12"), phones.label)
    await _settle(hass)
    return phones


def _label_device(hass: HomeAssistant) -> dr.DeviceEntry | None:
    """The virtual device of the Phones group."""
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    for device in dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id):
        if (DOMAIN, "label:phones") in device.identifiers:
            return device
    return None


async def _settle(hass: HomeAssistant) -> None:
    """Let the debounced rebuild happen."""
    await hass.async_block_till_done()
    await tick(hass)


async def test_label_builds_the_group(hass: HomeAssistant, phones: Phones) -> None:
    """The label alone gives the notification, position and battery entities."""
    assert hass.states.get(NOTIFY).attributes["entity_id"] == ["notify.alpha", "notify.beta"]
    assert hass.states.get(ANY_HOME).state == "on"
    assert hass.states.get(ALL_HOME).state == "off"
    battery = hass.states.get(BATTERY)
    assert battery.state == "12.0"
    assert battery.attributes["low"] == ["sensor.beta_battery"]
    # The group has a device of its own, named after the label, without a room.
    entry = er.async_get(hass).async_get(NOTIFY)
    device = dr.async_get(hass).async_get(entry.device_id)
    assert (device.name, device.model, device.area_id) == ("Phones", "Label", None)


async def test_adding_and_removing_a_phone_is_the_label(
    hass: HomeAssistant, phones: Phones
) -> None:
    """Putting the label on a phone adds it; taking it off removes it."""
    gamma = phones.add("gamma", "home", "50")
    phones.tag(gamma, phones.label)
    await _settle(hass)
    assert "notify.gamma" in hass.states.get(NOTIFY).attributes["entity_id"]
    phones.tag(gamma)
    await _settle(hass)
    assert "notify.gamma" not in hass.states.get(NOTIFY).attributes["entity_id"]


@pytest.mark.parametrize("category", ["temperature", "battery"])
@pytest.mark.parametrize("sensor", ["sensor.alpha_heart_rate", "sensor.alpha_body_temperature"])
async def test_health_data_is_never_read(
    hass: HomeAssistant, phones: Phones, loaded, sensor: str, category: str
) -> None:
    """Only notification, position and battery, even with a correction by hand."""
    runtime = loaded.runtime_data
    runtime.store.data.overrides[sensor] = {"category": category}
    runtime.tree.async_rebuild_now()
    await _settle(hass)
    label = runtime.tree.tree.labels[0]
    assert [node.category.value for node in label.categories] == ["notify", "tracker", "battery"]
    assert hass.states.get("sensor.vivid_pilot_label_phones_temperature") is None
    batteries = [leaf.entity_id for leaf in label.categories[-1].leaves]
    assert batteries == ["sensor.alpha_battery", "sensor.beta_battery"]


async def test_health_services_share_their_battery_only(
    hass: HomeAssistant, phones: Phones, loaded
) -> None:
    """A labelled scale is a personal device too: no temperature from it."""
    phones.tag(phones.add_scale(), phones.label)
    await _settle(hass)
    label = loaded.runtime_data.tree.tree.labels[0]
    assert [node.category.value for node in label.categories] == ["notify", "tracker", "battery"]
    assert "sensor.scale_battery" in [leaf.entity_id for leaf in label.categories[-1].leaves]


@pytest.mark.parametrize(
    ("alpha", "any_home", "all_home"), [("home", "on", "unknown"), ("not_home", "unknown", "off")]
)
async def test_phone_not_loaded_stays_in_the_group(
    hass: HomeAssistant, phones: Phones, loaded, alpha: str, any_home: str, all_home: str
) -> None:
    """Rebuilding while its integration is not loaded keeps it, position unknown."""
    hass.states.async_set("device_tracker.alpha", alpha)
    for entity_id in ("device_tracker.beta", "notify.beta", "sensor.beta_battery"):
        hass.states.async_set(entity_id, "unavailable", {"restored": True})
    loaded.runtime_data.tree.async_rebuild_now()
    await _settle(hass)
    assert hass.states.get(ANY_HOME).state == any_home
    assert hass.states.get(ALL_HOME).state == all_home
    assert hass.states.get(ALL_HOME).attributes["members_unknown"] == ["device_tracker.beta"]
    assert "notify.beta" in hass.states.get(NOTIFY).attributes["entity_id"]


@pytest.mark.parametrize(
    ("alpha", "beta", "any_home", "all_home"),
    [
        ("home", "home", "on", "on"),
        ("home", "Office", "on", "off"),
        ("not_home", "not_home", "off", "off"),
        ("home", "unknown", "on", "unknown"),
        ("not_home", "unknown", "unknown", "off"),
        ("not_home", "unavailable", "unknown", "off"),
        ("unknown", "unknown", "unknown", "unknown"),
    ],
)
async def test_unknown_position_is_not_an_absence(
    hass: HomeAssistant, phones: Phones, alpha: str, beta: str, any_home: str, all_home: str
) -> None:
    hass.states.async_set("device_tracker.alpha", alpha, {"latitude": 1.0, "longitude": 2.0})
    hass.states.async_set("device_tracker.beta", beta)
    await hass.async_block_till_done()
    state = hass.states.get(ANY_HOME)
    assert (state.state, hass.states.get(ALL_HOME).state) == (any_home, all_home)
    assert not {"latitude", "longitude"} & set(state.attributes)


async def test_card_contract(hass: HomeAssistant, phones: Phones) -> None:
    """Cards that only know rooms must not take a label for a room."""
    attributes = hass.states.get(BATTERY).attributes
    assert "vivid_pilot_node" not in attributes
    assert attributes["vivid_pilot_label"] == "phones"
    assert attributes["vivid_pilot_category"] == "battery"
    assert attributes["vivid_pilot_kind"] == "battery"
    # The kinds only a label has, each under its category.
    for entity_id, category, kind in (
        (NOTIFY, "notify", "notify"),
        (ANY_HOME, "tracker", "any_home"),
        (ALL_HOME, "tracker", "all_home"),
    ):
        attributes = hass.states.get(entity_id).attributes
        assert "vivid_pilot_node" not in attributes
        assert (attributes["vivid_pilot_label"], attributes["vivid_pilot_category"]) == (
            "phones",
            category,
        )
        assert attributes["vivid_pilot_kind"] == kind
        assert "entity_id" in attributes


async def test_labels_stay_out_of_the_home(hass: HomeAssistant, phones: Phones, loaded) -> None:
    """A phone joins no home total, and a grouped one is not left to sort."""
    members = hass.states.get("sensor.vivid_pilot_all_battery").attributes["entity_id"]
    assert not [entity_id for entity_id in members if "alpha" in entity_id]
    unassigned = [leaf.entity_id for leaf in loaded.runtime_data.tree.tree.unassigned]
    assert not [entity_id for entity_id in unassigned if "alpha" in entity_id]


async def test_any_label_groups_lamps(hass: HomeAssistant, home, loaded) -> None:
    """Generic: a label on a lamp's entity gives a light group, without memory."""
    label = lr.async_get(hass).async_create("Christmas").label_id
    er.async_get(hass).async_update_entity(home["lamp"], labels={label})
    await _settle(hass)
    group = hass.states.get("light.vivid_pilot_label_christmas_light")
    assert group.attributes["entity_id"] == [home["lamp"]]
    # The room keeps its lamp, and a label has no memory to save.
    room = hass.states.get("light.vivid_pilot_salon_light")
    assert room.attributes["entity_id"] == [home["lamp"]]
    hass.states.async_set(home["lamp"], "on")
    key = NodeKey.parse("label:christmas")
    assert loaded.runtime_data.memory.capture(key) == "disabled"


async def test_leaving_a_label_aside(
    hass: HomeAssistant, phones: Phones, loaded, hass_ws_client
) -> None:
    """The panel's switch removes the group and its device, then brings them back."""
    client = await hass_ws_client(hass)

    async def group(grouped: bool) -> None:
        await client.send_json_auto_id(
            {"type": "vivid_pilot/label/update", "label_id": phones.label, "grouped": grouped}
        )
        assert (await client.receive_json())["success"]
        await _settle(hass)

    await group(False)
    assert hass.states.get(NOTIFY) is None
    assert _label_device(hass) is None
    # Still listed, so that the panel can switch it on again.
    assert [label.grouped for label in loaded.runtime_data.tree.tree.labels] == [False]
    await group(True)
    assert hass.states.get(NOTIFY) is not None
    assert "label:phones" not in loaded.runtime_data.store.data.nodes

    await client.send_json_auto_id(
        {"type": "vivid_pilot/label/update", "label_id": "nope", "grouped": False}
    )
    assert not (await client.receive_json())["success"]


async def test_renaming_and_deleting_the_label(hass: HomeAssistant, phones: Phones) -> None:
    """The device follows the label's name and goes away with it."""
    lr.async_get(hass).async_update(phones.label, name="Family phones")
    await _settle(hass)
    device = _label_device(hass)
    assert device.name == "Family phones"
    lr.async_get(hass).async_delete(phones.label)
    await _settle(hass)
    assert hass.states.get(NOTIFY) is None
    assert _label_device(hass) is None


async def test_ignored_position_can_be_found_again(
    hass: HomeAssistant, phones: Phones, loaded
) -> None:
    """Ignoring a phone's position lists it under Ignored, where it is undone."""
    runtime = loaded.runtime_data
    runtime.store.data.overrides["device_tracker.beta"] = {"category": "ignored"}
    runtime.tree.async_rebuild_now()
    await _settle(hass)
    assert hass.states.get(ALL_HOME).state == "on"
    assert "device_tracker.beta" in [leaf.entity_id for leaf in runtime.tree.tree.ignored]


def test_node_keys_round_trip() -> None:
    """A label key never reads as a room key."""
    for raw in ("all", "all__led", "salon", "salon__led", "label:phones", "label:phones__battery"):
        assert str(NodeKey.parse(raw)) == raw
    assert NodeKey.parse("label:phones").area_id is None
    assert not NodeKey.parse("label:phones").is_home
    with pytest.raises(ValueError):
        NodeKey.parse("label:")
