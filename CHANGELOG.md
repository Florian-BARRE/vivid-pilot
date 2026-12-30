# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.8.0-beta.2] - 2026-12-30

### Fixed

- **A device that was away comes back into its groups.** A light unplugged while Home Assistant restarted, or while its integration reloaded, left its room's groups, totals and memories, and did not return with the device until the next change of a room, a device or a label. It now stays a member while its integration is not loaded, and an entity that did leave joins again as soon as it is back.

## [0.8.0-beta.1] - 2026-12-29

### Added

- **House packages behind the sign-in**: the file of the 3D house card of Vivid Cards can now sit in `vivid_pilot/houses/` in Home Assistant's configuration folder and be read at `/api/vivid_pilot/house/<name>.zip` by signed-in users only, administrators or not. Home Assistant's `www` folder is readable by anyone who knows the address, and its media folder refuses such a file. A restart of Home Assistant is needed after the update; see [house packages](docs/guides/vivid-cards.md#house-packages).

## [0.7.2] - 2026-12-28

### Changed

- **The panel's commands are for administrators only**, like the panel itself. A signed-in user who is not an administrator could call them directly and move a device to another room, change a setting or forget a memory; such a call is now refused. Nothing changes for an administrator, for the entities, the services or Vivid Cards.
- **Erasing a lighting memory is for administrators only** (`vivid_pilot.forget`). A signed-in user who is not an administrator is refused; saving and restoring stay open to everyone, and automations and scripts keep working. Vivid Cards never erases a memory, so nothing changes for the cards.

### Internal

- A release is published only when every check passes and the changelog has an entry for the version; a pre-release version (`0.8.0-beta.1`) is published as a pre-release.
- Structure guards (layers, file size, file header, tests at the path of what they test) and tests of the card contract with Vivid Cards (kinds, categories, attributes); `AGENTS.md` follows the same sections as Vivid Cards.

## [0.7.1] - 2026-12-25

### Fixed

- **On a phone, touching a room, a kind or a label opens its page**: on a narrow screen the page opened under the tree, almost off the screen, as if nothing had happened. The tree now shows first and the page takes its place, with **Back to the tree** to return; the Tree tab returns to it too. Nothing changes on a wide screen.

## [0.7.0] - 2026-12-24

### Added

- **Label groups**: put a Home Assistant label on devices, whatever their room, and Vivid Pilot turns it into a group. First use: the phones. One label gives one notification for all of them, *Someone home*, *Everyone home* and the lowest battery; adding a phone is putting the label on it.
- **New action "Notify a group"** (`vivid_pilot.notify`): pick the groups in a list, write the message; urgent, replace the previous one, open a page, picture. A phone out of reach, or a group that no longer exists, does not stop the others. Group notifications need Home Assistant 2026.5 or later.
- An unknown position is never counted as an absence, even while the mobile app is not loaded. Only the notification, position and battery of a phone are read, never its health data; the same holds for the common health services (Withings, Fitbit, Garmin Connect…).
- Any other label works too: lamps, LEDs, switches, openings, climate, batteries.
- **Labels in the panel**, under the rooms, with a page that explains them and how to create a group, and a switch to leave a label aside. A phone in a label group no longer shows under "No room".

## [0.6.2] - 2026-11-16

### Changed

- **The panel speaks your language**: every word of the panel follows the language of Home Assistant, English or French (English for any other), with dates and numbers written its way. It was French only.
- **Device names too**: the home device is "Home" in English and "Maison" in French, and the node models "Home" / "Room" or "Maison" / "Pièce", so an English Home Assistant no longer shows "Maison Switches". A device you renamed keeps its name.
- The documentation's panel pictures are in English, like the documentation.

## [0.6.1] - 2026-11-15

### Changed

- **No more cut names**: long names wrap instead of ending in "…" (devices, rooms, power sources, corrections, the entity sheet); in the graph they take two lines, with the full name on hover.
- **The space is used**: a lone card, or the last one of a row, stretches to the full width (e.g. "Ignorés" with many members).
- **Folding in the side tree**: a selected room can be folded again, every room can be folded at once, and a fold-all / unfold-all button sits under "Maison". Rooms fold and unfold with an animation.
- **Smoother**: views and tabs settle in when they change, cards come in one after the other, buttons answer the press, sheets open with a softer motion; gentler with reduced motion.

## [0.6.0] - 2026-11-13

### Changed

- **Panel redesign**: icons everywhere and less text. Tabs and the Cards / Graph switch carry icons; a room shows its power, lights and temperature as tiles, its memory as one line ("Memorised at 18:03") and its actions as icon buttons; each device shows its kind's icon, lit in the device's color when on, with a pencil when it was corrected by hand.
- The graph gets column titles, icon tiles and quieter links; the device sheet groups its settings in blocks with segmented choices and switches; the memories list shows icon actions and folds "How it works"; the utilities become tiles.
- **Icon in the Marketplace and in Home Assistant**: the integration ships its brand icon (Home Assistant 2026.3 and later).
- README with a banner and screenshots of the panel, made from a demo home (docs/design).

## [0.5.2] - 2026-11-13

### Added

- **Lamp and LED groups offer their members' colors**: color modes, color, color temperature and effects are merged like a Home Assistant light group, so a card (or the more-info dialog) shows the color picker and the effect list of a WLED group. Setting a color or an effect on the group sets it on every member.

## [0.5.1] - 2026-11-13

### Changed

- "Lights" are called lamps everywhere (entity names and panel), with a lamp icon: lamps, LEDs and switches stay three distinct things, as in Vivid Cards.

## [0.5.0] - 2026-11-13

### Added

- **Illuminance** category: mean, min and max per room and for the home.
- **Batteries** category, diagnostic battery sensors included: lowest level per room and for the home, with the low batteries listed; the low threshold (default 20 %) is set in Utilities.
- **Energy (kWh)** next to every power sensor (room, category, home): the power integrated over time, restored after restarts, usable in the Energy dashboard.
- **Card contract**: every generated entity carries `vivid_pilot_node` and `vivid_pilot_kind`, so Vivid Cards finds them without reading names.

## [0.4.1] - 2026-11-13

### Changed

- **No combined "Éclairage" group** any more, in the rooms or at home: lights and LEDs stay distinct. The home gets its own Lumières, LEDs and Interrupteurs groups. The old `light.vivid_pilot_<room>` and `light.vivid_pilot_all` entities are removed.
- The power card of a node becomes **"Puissance calculée"**: only what Vivid Pilot computes (WLED estimates, nominal powers), with live values; measured meters stay in their own card. A WLED line shows its generated power sensor.

## [0.4.0] - 2026-11-13

### Changed

- **Presence lighting removed**: automations belong in Home Assistant; the `switch.vivid_pilot_<room>_auto_lighting` entities and the Automations tab are gone, and entities Vivid Pilot no longer generates are removed from the registry.
- **Memorise gives feedback**: the panel says when nothing was stored because nothing is on, or because the memory is disabled. Unavailable members no longer block a capture.
- Memory tab explains when a state is stored automatically.
- **Power sources card** in each node: measured meters, WLED estimates and nominal powers with their live value and whether they are counted.

## [0.3.2] - 2026-11-13

### Added

- **Power source per light / LED / switch**, chosen in its sheet: Auto, existing meter, WLED estimate (estimated current × strip voltage), nominal power, or none. Choosing anything but the meter takes the device's meter out of totals, so an old template power sensor can be replaced without deleting it.
- The strip voltage only shows when the WLED estimate is used; the nominal power only when it is.

## [0.3.1] - 2026-11-13

### Changed

- Graph view uses the whole width of the panel.
- Detection reasons shown in French in the panel.

## [0.3.0] - 2026-11-13

### Added

- **Corrections from the panel**: every entity opens a sheet to change its category (or ignore it), move it to another room (its device, or the entity alone — this edits the HA area), and set its power options.
- **Generated entities**, attached to one virtual device per room placed in the room's area, all prefixed `vivid_pilot_`:
  - light groups for the home, each room, each room's lights and LEDs; switch group per room — turning a node on with no parameter restores its memory;
  - doors / windows / presence (on if any member is on);
  - climate mean, min and max (separate sensors, so each keeps long-term statistics);
  - power per room, category and home, without double counting: measured meters, WLED strips (estimated current × strip voltage), nominal power set by hand for unmetered lights, upstream meters and "counted" switch;
  - one scene per memory node (`…_state`).
- **Memory per node**: continuous, debounced, persisted; never stores an "all off" state; configurable categories and exclusions per node, separate group / memory membership; global switch and delay; services `vivid_pilot.save / restore / forget`.
- **Presence lighting** per room (off by default): restore on presence, turn off after a delay without presence.
- **Panel**: clickable categories, list or graph view, entity sheet, Memory tab (consult, enable / disable, restore, forget, settings), Automations tab, Utilities tab (rescan, generated entities, corrections). Logo with the Pilot badge. Layout fixes for long entity ids.
- Entities no integration provides any more (left in the registry) are left out; the tree is rebuilt once Home Assistant has fully started.

## [0.2.0] - 2026-11-13

### Added

- Registry-based detection: every entity is placed in the room of its area (its own, else its device's) and given a category (light, LED, switch, door, window, presence, temperature, humidity, pressure, CO₂, power) from its domain, platform and device class — never from its id or name.
- Live tree (Home → rooms → categories → entities), rebuilt automatically when entities, devices or areas change; manual overrides from the store win over detection.
- Left out: disabled entities, entities hidden by an integration, configuration / diagnostic entities, group entities.
- Websocket commands `vivid_pilot/tree/get` and `vivid_pilot/tree/subscribe`.
- Read-only panel: the tree, each node's categories with live values, "Sans pièce" and "Ignorés"; colours follow the Home Assistant theme (light, dark, custom).

## [0.1.0] - 2026-11-13

### Added

- Project skeleton: single config entry, persistent store, sidebar panel (Lit) connected through the `vivid_pilot/info` websocket command.
- Tooling: uv, ruff, pytest (pytest-homeassistant-custom-component), Vite + TypeScript + ESLint + Prettier for the panel.
- CI: checks, hassfest + HACS validation, automatic release with a HACS zip.

[Unreleased]: https://github.com/Florian-BARRE/vivid-pilot/compare/v0.7.2...HEAD
[0.7.2]: https://github.com/Florian-BARRE/vivid-pilot/releases/tag/v0.7.2
[0.7.1]: https://github.com/Florian-BARRE/vivid-pilot/releases/tag/v0.7.1
[0.7.0]: https://github.com/Florian-BARRE/vivid-pilot/releases/tag/v0.7.0
[0.6.2]: https://github.com/Florian-BARRE/vivid-pilot/releases/tag/v0.6.2
[0.6.1]: https://github.com/Florian-BARRE/vivid-pilot/releases/tag/v0.6.1
[0.6.0]: https://github.com/Florian-BARRE/vivid-pilot/releases/tag/v0.6.0
[0.5.2]: https://github.com/Florian-BARRE/vivid-pilot/releases/tag/v0.5.2
[0.5.1]: https://github.com/Florian-BARRE/vivid-pilot/releases/tag/v0.5.1
[0.5.0]: https://github.com/Florian-BARRE/vivid-pilot/releases/tag/v0.5.0
[0.4.1]: https://github.com/Florian-BARRE/vivid-pilot/releases/tag/v0.4.1
[0.4.0]: https://github.com/Florian-BARRE/vivid-pilot/releases/tag/v0.4.0
[0.3.2]: https://github.com/Florian-BARRE/vivid-pilot/releases/tag/v0.3.2
[0.3.1]: https://github.com/Florian-BARRE/vivid-pilot/releases/tag/v0.3.1
[0.3.0]: https://github.com/Florian-BARRE/vivid-pilot/releases/tag/v0.3.0
[0.2.0]: https://github.com/Florian-BARRE/vivid-pilot/releases/tag/v0.2.0
[0.1.0]: https://github.com/Florian-BARRE/vivid-pilot/releases/tag/v0.1.0
