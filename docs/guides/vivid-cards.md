<p align="center">
  <img src="../assets/headers/vivid-cards.jpg" alt="Vivid Pilot with Vivid Cards" width="100%" />
</p>

<sub><a href="../../README.md">Vivid Pilot</a> › <a href="../README.md">Documentation</a> › With Vivid Cards</sub>

# With Vivid Cards

[Vivid Cards](https://github.com/Florian-BARRE/vivid-cards) is the dashboard side
of Vivid Pilot: Lovelace cards and badges that glow with the state of your home.
**Vivid Pilot sorts the home, Vivid Cards shows it**: a card picks a room or a
group, and Vivid Pilot has already worked out the rest.

<p align="center">
  <img src="../assets/ecosystem.png" alt="Vivid Pilot builds, Vivid Cards shows" width="100%" />
</p>

## How a card finds its entities

Every card editor starts with **Source**: **Vivid Pilot** or **Manual**. With
Vivid Pilot, the card offers the rooms and groups of the tree, and reads the
entities through their `vivid_pilot_node` and `vivid_pilot_kind` attributes
([entities](../reference/entities.md#attributes)), never their names. With
Manual, you pick everything yourself; both share the same settings.

```yaml
type: custom:vivid-room-header
pilot: salon          # a room, or "all" for the home
```

```yaml
type: custom:vivid-led-group
pilot: salon__led     # the LEDs of the Salon
```

## Which card shows what

| Vivid Pilot builds                     | Shown by                                                                                                  |
| -------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| A room: lights, power, openings, climate, memory | [Room header](https://github.com/Florian-BARRE/vivid-cards/blob/main/docs/cards/room-header.md): title, power button that restores the room's memory, badges |
| LED groups and strip power             | [LED group](https://github.com/Florian-BARRE/vivid-cards/blob/main/docs/cards/led-group.md)                 |
| Lamp groups and their power            | [Lamp group](https://github.com/Florian-BARRE/vivid-cards/blob/main/docs/cards/lamp-group.md)               |
| Openings, presence, batteries, power   | [Status badges](https://github.com/Florian-BARRE/vivid-cards/blob/main/docs/badges/status-badges.md)        |
| Climate                                | [Climate badges](https://github.com/Florian-BARRE/vivid-cards/blob/main/docs/badges/climate-badges.md), [climate card](https://github.com/Florian-BARRE/vivid-cards/blob/main/docs/cards/climate.md) |
| Energy per room                        | [Electricity cards](https://github.com/Florian-BARRE/vivid-cards/blob/main/docs/guides/electricity.md)      |

## House packages

The 3D house card of Vivid Cards shows a **house package**: one `.zip` with the
3D model of the home and the list of what is in it. Such a file tells a lot
about a home, and Home Assistant has no place for it that asks for a sign-in:
its `www` folder (`/local/…`) is readable by anyone who knows the address, and
its media folder only takes sounds, videos and pictures. Vivid Pilot serves it
instead, to signed-in users only.

1. Create the folder `vivid_pilot/houses/` in Home Assistant's configuration
   folder (the one that holds `configuration.yaml`) and put the package in it,
   with the Samba, File editor or SSH app. No restart is needed for a file.
2. In the card, give the address `/api/vivid_pilot/house/<name>.zip`.

```yaml
type: custom:vivid-house-3d-card
package: /api/vivid_pilot/house/my-home.zip
```

| Rule | Value |
| --- | --- |
| Who reads a package | Any signed-in user of this Home Assistant, administrator or not; nobody else |
| Name of a file | Lower-case letters, digits, `-` and `_`, then `.zip` (64 characters before the extension at most); no sub-folder |
| Size | 100 MB at most, the bound of the card |
| Answers | `401` without a sign-in, `404` for a name that is not a package of the folder, `413` over the size |

The card reads the address with the account that is signed in: no token is
typed or stored. A package is protected, not encrypted: it is part of Home
Assistant's backups, and a copy left in `www` stays public — remove it.

## Label groups

[Label groups](../concepts/labels.md) have no card of their own yet: use them in
regular Home Assistant cards. They carry `vivid_pilot_label` and
`vivid_pilot_category` instead of `vivid_pilot_node`, so today's cards do not
take a label for a room.

## Without Vivid Cards

Vivid Pilot does not need Vivid Cards: its entities are regular Home Assistant
entities, usable by any card, automation or voice assistant. And Vivid Cards
works without Vivid Pilot, in manual mode. Together, a dashboard takes a few
taps.

## See also

- [Vivid Cards documentation](https://github.com/Florian-BARRE/vivid-cards/blob/main/docs/README.md)
- [Vivid Pilot and manual](https://github.com/Florian-BARRE/vivid-cards/blob/main/docs/guides/discovery.md), on the cards' side.
