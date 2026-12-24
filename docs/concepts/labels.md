<p align="center">
  <img src="../assets/headers/labels.jpg" alt="Label groups" width="100%" />
</p>

<sub><a href="../../README.md">Vivid Pilot</a> › <a href="../README.md">Documentation</a> › Label groups</sub>

# Label groups

A room gathers what is in one place. A **label** gathers what belongs together
wherever it is: all the phones, the Christmas lights, the garden sensors. Put a
Home Assistant label on devices, and Vivid Pilot turns it into a group, ready
for your automations.

<p align="center">
  <img src="../assets/panel/panel-label.png" alt="A label group in the panel" width="100%" />
</p>

## Group your phones

1. In Home Assistant, open *Settings → Devices*, then a phone.
2. Press the pencil and add a label, such as **Phones**.
3. Put the same label on the other phones.

The group appears by itself. **Adding a phone is putting the label on it**;
taking the label off removes it. The group goes away with its last member.

| Entity                                               | What it gives                                                                      |
| ---------------------------------------------------- | ---------------------------------------------------------------------------------- |
| `notify.vivid_pilot_label_<label>_notify`            | *Group notification*: one message for every phone                                  |
| `binary_sensor.vivid_pilot_label_<label>_any_home`   | *Someone home*: yes as soon as one is home, no when the last one leaves             |
| `binary_sensor.vivid_pilot_label_<label>_all_home`   | *Everyone home*: yes when all of them are                                          |
| `sensor.vivid_pilot_label_<label>_battery`           | *Lowest battery*, with the low ones listed                                         |

They belong to a virtual device named after the label, without a room.

- **An unknown position is never an absence.** When a phone has no known
  position and that could change the answer, the answer is *unknown*: "everybody
  left" is only said when it is certain.
- **Only the notification, the position and the battery of a phone are read.**
  Whatever else its app shares, health data included, never enters a group. The
  attributes say who is home or away, never where.
- Group notifications need Home Assistant 2026.5 or later: before, the mobile app
  has no notification entity.

## Send a message

Add the action **Vivid Pilot: Notify a group** to an automation, pick the groups
in the list and write the message. No entity id, no YAML. *Urgent* gets through a
sleeping phone or a focus mode; *More options* replaces the previous message,
stacks messages together, opens a page on tap or adds a picture.

```yaml
# The same, written by hand. A phone in two groups gets the message once.
action: vivid_pilot.notify
data:
  groups: notify.vivid_pilot_label_phones_notify
  title: Front door
  message: Left open for 10 minutes.
  tag: front-door
```

The standard `notify.send_message` works on the group too, with a title and a
message only. A phone that cannot be reached does not stop the others; the action
fails only when nobody could be reached.

## Any other label

Lamps, LEDs, switches, doors, windows, presence, climate and batteries get the
same [groups](groups.md) and [measures](measures.md) as in a room:
`light.vivid_pilot_label_christmas_light` turns every labelled lamp on or off.

- A label on a **device** brings its entities; a label on an **entity** brings
  that entity only. A label on an area does nothing: rooms already are groups.
- A device keeps its room and may wear several labels, so label groups overlap:
  they never count in the home's totals and have no power, energy or memory.

## Leave a label aside

Every label groups by default. For one that serves another purpose, turn off
**Use this label as a group** in its page of the panel: its entities disappear,
the label stays. To leave out one member only, such as the battery of a watch
paired with a phone, open it in the panel and choose **Ignore**.

## See also

- [Entities and services](../reference/entities.md): attributes and every field of the action.
- [The panel](../guides/panel.md): where labels are shown.
