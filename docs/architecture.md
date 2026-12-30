<p align="center">
  <img src="assets/headers/architecture.jpg" alt="Architecture" width="100%" />
</p>

<sub><a href="../README.md">Vivid Pilot</a> › <a href="README.md">Documentation</a> › Architecture</sub>

# Architecture

Vivid Pilot scans the Home Assistant registries, groups devices by room (HA areas), guesses their role, builds groups, aggregates and LED power, and keeps the last light state of each node. Everything is configured from a sidebar panel, with no YAML and no hand-made helpers.

## Principles

1. **Auto first, corrected by hand.** Everything is detected, every detection is visible in the panel, and everything can be corrected: role, room, exclusion, manual addition.
2. **Corrections always win** over detection; they are stored and survive restarts and rescans.
3. **Area membership, never ids or names.** A device belongs to a room because it is in that area (an entity's own area wins over its device's). Roles come from the registries: platform, device class, supported features. Generated entities are attached to the room's area too, and are found by area + role.
   Labels are the one other way to gather devices, and the user's own choice: see [label groups](#label-groups).
4. **Live.** Entity, device, area and label registry updates trigger a recompute; a lamp added to the "Living room" area joins it without a restart. An entity whose integration is not loaded stays; one its loaded integration no longer provides leaves. Neither changes a registry, so an integration that finishes loading and an entity that returns trigger a recompute too.
5. **Modular.** Independent modules: Rooms, Memory & scenes, then Utilities. Automations stay in Home Assistant: they use the generated groups, scenes and aggregates. A new module never changes the others.

## Building blocks

- One config entry (`single_config_entry`); the config flow only confirms.
- Sidebar panel (admin only): a Lit web component registered with `panel_custom`, served from `custom_components/vivid_pilot/frontend`, talking to the integration through websocket commands (`vivid_pilot/…`). The commands are for administrators too: any other user gets `unauthorized`. One tab per module.
- `PilotStore` (`helpers.storage.Store`, `.storage/vivid_pilot`): overrides, settings and room memories.
- `PilotRuntime`: composition root; builds and starts every module.
- `HousePackageView` (`house/`): `GET /api/vivid_pilot/house/<name>.zip` serves the house packages of the Vivid Cards 3D card from `<config>/vivid_pilot/houses/`, to signed-in users only (any user, not only administrators: a dashboard is shown to everyone). It only reads: one flat folder, names of a fixed shape, 100 MB at most. The address is part of the card contract: see [house packages](guides/vivid-cards.md#house-packages).
- Tree engine: a `PilotTree` recomputes all → rooms and labels → categories → entities from the registries and the overrides, then adds or removes generated entities.

## Layers

Each sub-package imports only the ones below it, always through their facade (`__init__.py`); `runtime.py` alone assembles them. `tests/structure/imports/test_layers.py` holds the same table and fails on any other import.

| Sub-package | May import |
|---|---|
| `tree`, `storage`, `panel`, `house`, `messaging` | none |
| `nodes` | `tree` |
| `power` | `nodes`, `tree` |
| `memory` | `nodes`, `storage` |
| `control` | `memory`, `nodes`, `tree` |
| `entities` | `control`, `memory`, `messaging`, `nodes`, `power`, `tree` |
| `api` | `entities`, `messaging`, `nodes`, `tree` (and the runtime, for typing only) |

`const.py` and `language.py` are shared by all.

## Tree model

Everything Vivid Pilot builds hangs off one tree, rebuilt live from the areas and the detected categories:

```
all                                  the whole home
└── <room>                           one node per HA area (e.g. salon)
    ├── light       lamps and bulbs (plus outlets reclassified as light)
    ├── led         LED strips (WLED)
    ├── switch      switches and outlets that are not lights
    ├── door / window
    ├── presence
    └── temperature / humidity / pressure / co2
```

- **Leaves are the real HA entities**; every other node is generated. A node exists only while it has at least one member and disappears when empty.
- **Categories** (auto-detected, corrected by hand in the panel):

  | Category | Detection |
  |---|---|
  | `light` | `light` not from a strip platform (lamps, bulbs) |
  | `led` | `light` from the `wled` platform (or a platform configured as strip) |
  | `switch` | `switch` entities (outlets included) |
  | `door` / `window` | `binary_sensor` `door` / `garage_door` / `window`; generic `opening` contacts default to `window` |
  | `presence` | `binary_sensor` `motion` / `occupancy` / `presence` |
  | `temperature` / `humidity` / `pressure` / `co2` / `illuminance` | `sensor` with the matching device class |
  | `battery` | `sensor` with device class `battery`, diagnostic ones included (integrations file batteries as diagnostic) |
  | `power` sources | `sensor` with device class `power`, plus computed WLED power |
  | `ignored` | manual |

  Never candidates: disabled entities, entities hidden by an integration (e.g. the switch behind a `switch_as_x` light), configuration / diagnostic entities (except battery levels), `group` entities and Vivid Pilot's own entities.

  `light` and `led` are siblings, never nested. Typical correction: an outlet driving a lamp moves from `switch` to `light` (on/off member).
- **Aggregates go up one level at a time**: category → room → `all`. Commands are always sent straight to the leaves and node states are computed from the leaves, so there is no group-of-groups lag.

## Label groups

Beside the rooms, the tree holds one branch per Home Assistant label worn by a usable device or entity (`LabelBuilder`, `LabelNode`). The rules differ from a room's on purpose:

- **Every label groups by default**; the panel leaves one aside (`nodes["label:<id>"].grouped = false` in the store). Labels on areas are ignored.
- **A device has one room but several labels**, so label groups overlap: no home total, power, energy or memory.
- `LabelDetector` adds two categories that only exist under a label: `notify` (`notify` entities) and `tracker` (`device_tracker` entities). From a personal device (`PERSONAL_PLATFORMS`: the mobile app and the common health services) only `notify`, `tracker` and `battery` are accepted, and only when detection itself recognises them: a correction by hand can ignore such an entity, never turn a heart rate into a battery.
- **An entity whose integration is not loaded stays a member** (a room drops it): a phone without news is an unknown position, and its notification group does not vanish.
- **Node key** `label:<label_id>[__<category>]`: area ids have no `:`, so a label never reads as a room. Entity ids: `vivid_pilot_label_<label_id>_…`.
- `HomePresenceSensor` has three answers: an unknown position gives *unknown* whenever it could change the answer.
- `messaging/`: `GroupMessenger` sends to each member separately, in a bounded time, and raises only when nobody was reached. `notify.send_message` carries a title and a message only, so messages with data go through the mobile app's own action of each phone (`MobileAppActions`, the only code that knows the mobile app).
- `LabelDevices` renames the virtual device with its label and removes it with its group.

## Generated entities

Entity ids use the `vivid_pilot_` prefix (HA forbids hyphens in entity ids): `vivid_pilot_<room>_<category>[_<suffix>]`, and `vivid_pilot_all_…` at the top. Display names stay readable ("Salon · Lumières · État").

| Node | Entities |
|---|---|
| `<room>/light`, `<room>/led` | `light.vivid_pilot_<room>_<cat>` (group; its `entity_id` attribute lists the members, so cards can show each one), `scene.vivid_pilot_<room>_<cat>_state` (memory), `sensor.vivid_pilot_<room>_<cat>_power` |
| WLED strip (leaf) | `sensor.vivid_pilot_<strip>_power` = estimated current × voltage |
| `<room>/switch` | `switch.vivid_pilot_<room>_switch`, `scene…_switch_state` (memory), `sensor…_switch_power` |
| `<room>/door`, `window`, `presence` | `binary_sensor.vivid_pilot_<room>_<cat>`: `on` if any member is on; attributes `count_on`, `members_on` |
| `<room>/temperature` (same for humidity, pressure, co2) | three sensors: `…_temperature` (mean), `…_temperature_min`, `…_temperature_max`; attributes name the sensor holding the min / max |
| `<room>/illuminance` | like the climate measures: `…_illuminance` (mean), `…_illuminance_min`, `…_illuminance_max` |
| `<room>/battery` | `sensor.vivid_pilot_<room>_battery`: lowest level; attributes `source`, `low` (at or below the threshold, lowest first), `low_count`, `low_threshold` (setting `battery_low`, default 20 %) |
| `<room>/light`, `led`, `switch` energy | `sensor.vivid_pilot_<room>_<cat>_energy` (kWh) next to each power sensor |
| `<room>` | `scene.vivid_pilot_<room>_state`, `sensor.vivid_pilot_<room>_power`, `sensor.vivid_pilot_<room>_energy`. No combined light group: lights and LEDs stay distinct. |
| `all` | the same aggregates over every room (`light.vivid_pilot_all_light`, `light.vivid_pilot_all_led`, `switch.vivid_pilot_all_switch`, `scene.vivid_pilot_all_state`, `sensor.vivid_pilot_all_power`, `sensor.vivid_pilot_all_energy`, `sensor.vivid_pilot_all_battery`, min / mean / max of each measure…) |

- Each room has a virtual device "Room · <name>" placed in its area; its generated entities belong to it. `all` entities belong to a "Home" device without area.
- Stable `unique_id`s: `<area_id>__<category>__<kind>` (`all` for the top), and a `translation_key` per kind.
- **Card contract** (0.5.0): every generated entity's state carries `vivid_pilot_node` (`all`, `salon`, `salon__light`, `all__battery`…) and `vivid_pilot_kind` (`group`, `state`, `mean`, `min`, `max`, `any`, `power`, `energy`, `battery`, `strip_power`). Vivid Cards finds Pilot entities from these two attributes only — never from names or entity ids, so renaming never breaks a card. Groups, aggregates and scenes also list their members in `entity_id`. The kinds are the values of `EntityKind` (`entities/kinds.py`); `tests/entities/test_card_contract.py` locks them and the attributes of each kind, and Vivid Cards keeps its own copy of the list (`PilotKind`). A kind or an attribute can be added; renaming or removing one is a breaking change for released cards.
- **Card contract for labels**: `vivid_pilot_label` (label id), `vivid_pilot_category` and `vivid_pilot_kind` (`notify`, `any_home`, `all_home`, or a kind above), and no `vivid_pilot_node`: cards take any node they do not know for a room, so released cards ignore labels and future ones read these attributes.
- Climate min / max / mean are three separate sensors on purpose: only an entity's state gets long-term statistics, history graphs and the 7-day / 30-day charts Vivid Cards reads; attributes would be lost after the recorder purge. Min / max over time is not a separate entity: the long-term statistics of each sensor already keep the hourly min / mean / max.

## Power

- WLED strips: power (W) = estimated current (mA, WLED sensor found by device + `translation_key`) / 1000 × strip voltage (set per strip in the panel, default 5 V). It is an estimate that depends on WLED's current limiter setting.
- No double counting: each power source can declare an **upstream meter** ("already measured by…", e.g. a strip powered through a metering plug). A source with an upstream meter is left out of totals but keeps its own sensor. Each source can also be included or excluded from its totals.
- **Source choice** (0.3.2): each light / LED / switch picks its source in its sheet — auto (meter > WLED > nominal), meter, WLED estimate, nominal or none. Any explicit choice other than the meter takes the device's meters out of totals.
- Sums go up the tree: category → room → `all`.
- **Energy** (0.5.0): next to each power sensor, an energy sensor (kWh, `total_increasing`) integrates it over time: power holds between changes, so each step adds the previous watts × the elapsed time, closed at least every minute. The total is restored after a restart. Usable in the Energy dashboard and by the Vivid Cards bill cards.
- **Nominal power** (agreed 13 November 2026): a light or switch with no power information at all (e.g. a Hue bulb) can get a power set by hand in the panel, counted while it is on (optionally scaled by brightness).

## Memory (state of each node)

- **Every light / led / switch node and every room and `all` has its own memory**, exposed as `scene.vivid_pilot_…_state`. Activating the scene restores it; `light.turn_on` on the node's group with no data does the same; with data it behaves like a normal group.
- **Configurable per node**, at every level:
  - which categories the memory covers (default: `light` + `led`; `switch` can be added);
  - which detected members are excluded ("every light except this one").
  The group (what turning the node on / off commands) and the memory (what is restored) are separate lists, so a night light can be switched off with the room without being restored.
- **Updated continuously**: any state or attribute change of a member, debounced per node (2 s default), stores the state of the node's memory members — only when at least one is on and none is unavailable, never during a turn-off. Each node follows the rule independently: turning the LEDs off while the lamps stay on updates `salon_state` to "lamps on, LEDs off" while `salon_led_state` keeps the last LED colours.
- Persisted in the store (survives restarts, unlike `scene.create`); restored through `helpers.state.async_reproduce_state`.
- Configurable fallback when empty; services `vivid_pilot.save` / `restore` / `forget` targeting a node (`forget` is for administrators; a call without a user, such as an automation, passes).

## Panel

- The tree as an expandable graph: `all` → rooms → categories → entities.
- Per entity: category (menu or drag and drop), "counted in totals" and upstream meter, voltage for WLED strips, live value.
- Per node: its aggregates, its memory settings (categories, exclusions), a preview of the stored state with Restore / Forget.
- "Unassigned" section for devices without area; changing a room edits the HA area so the area stays the single source of truth.
