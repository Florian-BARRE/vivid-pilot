# ====== Code Summary ======
# Tests of the card contract: what Vivid Cards reads from the generated
# entities (docs/reference/entities.md). Every entity names its node and its
# kind, each kind carries the attributes cards use, and the public values of
# EntityKind and of the categories are locked: a renamed or removed one fails
# here before it breaks a card. The cards' own copy of both lists is in the
# vivid-cards repository (tests/support/fixtures/pilot-contract.ts, compared
# there with src/core/pilot/).

from __future__ import annotations

from pathlib import Path

from homeassistant.core import HomeAssistant, State
from homeassistant.helpers import entity_registry as er

from custom_components.vivid_pilot.entities import FACTORIES, EntityKind
from custom_components.vivid_pilot.nodes import NodeKey
from custom_components.vivid_pilot.tree import CATEGORY_ORDER, LABEL_ONLY, Category

from ..support import tick

REFERENCE = Path(__file__).parents[2] / "docs" / "reference" / "entities.md"

# The published kinds. Adding one is a new feature of the contract; renaming
# or removing one breaks released cards and must be announced as such.
ROOM_KINDS = {
    "group",
    "state",
    "any",
    "mean",
    "min",
    "max",
    "power",
    "energy",
    "battery",
    "strip_power",
}
LABEL_KINDS = {"notify", "any_home", "all_home"}

# The published categories of a room or of the home, in the order cards list
# them; the same rule holds: add freely, never rename or remove.
ROOM_CATEGORIES = [
    "light",
    "led",
    "switch",
    "door",
    "window",
    "presence",
    "temperature",
    "humidity",
    "pressure",
    "co2",
    "illuminance",
    "battery",
    "power",
]
# Categories only a label group has, and the one that leaves the tree.
LABEL_CATEGORIES = {"notify", "tracker"}
OUT_OF_TREE = {"ignored"}

# Attributes cards read, per kind, beside the node and the kind.
ATTRIBUTES: dict[str, set[str]] = {
    "group": {"entity_id"},
    "state": {"entity_id", "saved_at"},
    "any": {"entity_id", "count_on", "members_on"},
    "mean": {"entity_id"},
    "min": {"entity_id", "source"},
    "max": {"entity_id", "source"},
    "power": set(),
    "energy": set(),
    "battery": {"entity_id", "source", "low", "low_count", "low_threshold"},
    "strip_power": {"light"},
}


def _generated(hass: HomeAssistant) -> list[State]:
    return [state for state in hass.states.async_all() if "vivid_pilot_kind" in state.attributes]


def test_the_published_kinds_are_locked() -> None:
    """The values of EntityKind are exactly the published ones."""
    assert {kind.value for kind in EntityKind} == ROOM_KINDS | LABEL_KINDS


def test_the_published_categories_are_locked() -> None:
    """The categories of a node key are exactly the published ones."""
    assert [category.value for category in CATEGORY_ORDER] == ROOM_CATEGORIES
    assert {category.value for category in LABEL_ONLY} == LABEL_CATEGORIES
    assert {category.value for category in Category} == (
        set(ROOM_CATEGORIES) | LABEL_CATEGORIES | OUT_OF_TREE
    )


def test_every_kind_has_an_entity_class_and_is_documented() -> None:
    """No kind without a factory (it would silently generate nothing) or a line of doc."""
    assert {kind for _, kind in FACTORIES} == set(EntityKind)
    reference = REFERENCE.read_text(encoding="utf-8")
    assert [kind.value for kind in EntityKind if f"`{kind.value}`" not in reference] == []


async def test_every_room_kind_names_its_node_and_carries_its_attributes(
    hass: HomeAssistant, home, loaded
) -> None:
    """Each kind a room generates, with the node cards look it up by."""
    # The shared home has no opening: add a door, the one kind it misses.
    registry = er.async_get(hass)
    door = registry.async_get_or_create(
        "binary_sensor", "zigbee", "door", original_device_class="door"
    ).entity_id
    registry.async_update_entity(door, area_id=home["salon"])
    hass.states.async_set(door, "on")
    await tick(hass)

    states = _generated(hass)
    seen: dict[str, State] = {}
    for state in states:
        attributes = state.attributes
        kind = attributes["vivid_pilot_kind"]
        # 1. The node is a readable key, never a label.
        key = NodeKey.parse(attributes["vivid_pilot_node"])
        assert key.label_id is None, state.entity_id
        # 2. The kind is a plain published string with its attributes.
        assert type(kind) is str and kind in ROOM_KINDS, state.entity_id
        assert ATTRIBUTES[kind] <= set(attributes), (state.entity_id, sorted(attributes))
        seen.setdefault(kind, state)
    assert set(seen) == ROOM_KINDS

    # 3. A few exact pairs, as a card asks for them.
    pairs = {
        (state.attributes["vivid_pilot_node"], state.attributes["vivid_pilot_kind"]): state
        for state in states
    }
    assert pairs[("salon__light", "group")].entity_id == "light.vivid_pilot_salon_light"
    assert pairs[("salon__light", "group")].attributes["entity_id"] == [home["lamp"]]
    assert pairs[("salon", "state")].entity_id == "scene.vivid_pilot_salon_state"
    assert pairs[("salon__door", "any")].attributes["members_on"] == [door]
    assert pairs[("salon__temperature", "min")].attributes["source"] == home["t1"]
    assert pairs[("all__battery", "battery")].entity_id == "sensor.vivid_pilot_all_battery"
    assert pairs[("salon", "strip_power")].attributes["light"] == home["strip"]
    assert ("all", "power") in pairs and ("all", "energy") in pairs
